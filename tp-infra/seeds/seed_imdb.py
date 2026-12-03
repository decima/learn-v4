#!/usr/bin/env python3
"""Seed PostgreSQL database `imdb` with the FULL official IMDb dataset (datasets.imdbws.com).

Usage:
    python3 -u seeds/seed_imdb.py              # Full IMDb dataset (~14M people, ~11M titles, ~90M principals)
    python3 -u seeds/seed_imdb.py --sample     # Fast curated 20-movie sample for quick offline tests
"""

from __future__ import annotations

import gzip
import os
import pathlib
import subprocess
import sys
import time
import urllib.request

PG_CONTAINER = os.environ.get("PG_CONTAINER", "tp-postgres")
IMDB_BASE_URL = "https://datasets.imdbws.com"
CACHE_DIR = pathlib.Path(os.environ.get("IMDB_CACHE_DIR", "/tmp/imdb_data"))

IMDB_FILES = (
    "name.basics.tsv.gz",
    "title.basics.tsv.gz",
    "title.principals.tsv.gz",
)


class IdBitset:
    """Compact bitset for IMDb numeric IDs (nmXXXXXXX / ttXXXXXXX) using ~10 MB RAM."""

    def __init__(self, initial_bits: int = 80_000_000) -> None:
        self._buf = bytearray((initial_bits >> 3) + 1)

    def add(self, n: int) -> None:
        idx = n >> 3
        if idx >= len(self._buf):
            self._buf.extend(b"\x00" * (idx - len(self._buf) + 2_000_000))
        self._buf[idx] |= 1 << (n & 7)

    def __contains__(self, n: int) -> bool:
        idx = n >> 3
        if idx >= len(self._buf):
            return False
        return bool(self._buf[idx] & (1 << (n & 7)))


def copy_escape(s: str) -> str:
    if "\\" in s:
        s = s.replace("\\", "\\\\")
    if "\t" in s:
        s = s.replace("\t", "\\t")
    if "\n" in s:
        s = s.replace("\n", "\\n")
    if "\r" in s:
        s = s.replace("\r", "\\r")
    return s


def parse_int_or_null(s: str) -> str:
    if not s or s == "\\N":
        return "\\N"
    if s.isdigit() or (len(s) > 1 and s[0] == "-" and s[1:].isdigit()):
        val = int(s)
        if -2147483648 <= val <= 2147483647:
            return s
    return "\\N"


def psql_exec(sql: str) -> None:
    proc = subprocess.run(
        ["docker", "exec", "-i", PG_CONTAINER, "psql", "-v", "ON_ERROR_STOP=1", "-U", "postgres", "-d", "imdb"],
        input=sql,
        text=True,
        capture_output=True,
        check=False,
    )
    if proc.returncode != 0:
        print(proc.stderr, file=sys.stderr)
        sys.exit(proc.returncode)


def open_copy_proc(copy_sql: str) -> subprocess.Popen:
    return subprocess.Popen(
        [
            "docker",
            "exec",
            "-i",
            PG_CONTAINER,
            "psql",
            "-v",
            "ON_ERROR_STOP=1",
            "-U",
            "postgres",
            "-d",
            "imdb",
            "-c",
            copy_sql,
        ],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )


def finish_copy_proc(proc: subprocess.Popen, label: str) -> None:
    assert proc.stdin is not None
    proc.stdin.close()
    proc.stdin = None
    _, err = proc.communicate()
    if proc.returncode != 0:
        print(f"[imdb] Erreur COPY {label}:\n{err.decode('utf-8', errors='replace')}", file=sys.stderr)
        sys.exit(proc.returncode)


def download_if_needed(filename: str) -> pathlib.Path:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    dest = CACHE_DIR / filename
    if dest.exists() and dest.stat().st_size > 1_000_000:
        print(f"[imdb] Fichier en cache utilisé : {dest} ({dest.stat().st_size / (1024*1024):.1f} Mo)")
        return dest
    url = f"{IMDB_BASE_URL}/{filename}"
    print(f"[imdb] Téléchargement de {url}...")
    req = urllib.request.Request(url, headers={"User-Agent": "learn-henri-run-seeder/1.0"})
    tmp = dest.with_suffix(".part")
    with urllib.request.urlopen(req, timeout=300) as resp, tmp.open("wb") as out:
        while True:
            chunk = resp.read(1024 * 1024)
            if not chunk:
                break
            out.write(chunk)
    tmp.rename(dest)
    print(f"[imdb] Téléchargé : {dest} ({dest.stat().st_size / (1024*1024):.1f} Mo)")
    return dest


def seed_full() -> None:
    t_total = time.time()
    paths = {name: download_if_needed(name) for name in IMDB_FILES}

    print("[imdb] Création du schéma (sans contraintes/index pendant le COPY)...")
    psql_exec(
        """
        DROP TABLE IF EXISTS principals;
        DROP TABLE IF EXISTS movie_genres;
        DROP TABLE IF EXISTS genres;
        DROP TABLE IF EXISTS movies;
        DROP TABLE IF EXISTS people;

        CREATE TABLE people (
            id TEXT NOT NULL,
            primary_name TEXT NOT NULL,
            birth_year INTEGER,
            death_year INTEGER
        );

        CREATE TABLE movies (
            id TEXT NOT NULL,
            title_type TEXT NOT NULL,
            primary_title TEXT NOT NULL,
            is_adult BOOLEAN NOT NULL DEFAULT FALSE,
            start_year INTEGER,
            runtime_minutes INTEGER
        );

        CREATE TABLE genres (
            id SERIAL PRIMARY KEY,
            name TEXT UNIQUE NOT NULL
        );

        CREATE TABLE movie_genres (
            movie_id TEXT NOT NULL,
            genre_id INTEGER NOT NULL
        );

        CREATE TABLE principals (
            movie_id TEXT NOT NULL,
            person_id TEXT NOT NULL,
            category TEXT NOT NULL
        );
        """
    )

    # 1. Load people
    t0 = time.time()
    print("[imdb] Import de `people` (name.basics.tsv.gz)...")
    valid_people = IdBitset()
    people_count = 0
    proc = open_copy_proc("COPY people (id, primary_name, birth_year, death_year) FROM STDIN")
    assert proc.stdin is not None
    buf: list[str] = []
    with gzip.open(paths["name.basics.tsv.gz"], "rt", encoding="utf-8", errors="replace") as fh:
        next(fh)  # header
        for line in fh:
            parts = line.rstrip("\r\n").split("\t")
            if len(parts) < 4:
                continue
            nconst, primary_name, birth_year, death_year = parts[0], parts[1], parts[2], parts[3]
            if not nconst.startswith("nm") or not primary_name or primary_name == "\\N":
                continue
            try:
                valid_people.add(int(nconst[2:]))
            except ValueError:
                continue
            buf.append(
                f"{nconst}\t{copy_escape(primary_name)}\t{parse_int_or_null(birth_year)}\t{parse_int_or_null(death_year)}\n"
            )
            people_count += 1
            if len(buf) >= 20_000:
                proc.stdin.write("".join(buf).encode("utf-8"))
                buf.clear()
    if buf:
        proc.stdin.write("".join(buf).encode("utf-8"))
        buf.clear()
    finish_copy_proc(proc, "people")
    print(f"[imdb] `people` OK : {people_count:,} lignes ({time.time() - t0:.1f}s)")

    # 2. Load movies + collect genres & movie_genres
    t0 = time.time()
    print("[imdb] Import de `movies` + extraction des genres (title.basics.tsv.gz)...")
    valid_movies = IdBitset()
    genres_map: dict[str, int] = {}
    movies_count = 0
    mg_count = 0
    mg_tmp_path = CACHE_DIR / "movie_genres.tsv"

    proc = open_copy_proc(
        "COPY movies (id, title_type, primary_title, is_adult, start_year, runtime_minutes) FROM STDIN"
    )
    assert proc.stdin is not None
    mg_buf: list[str] = []
    with (
        gzip.open(paths["title.basics.tsv.gz"], "rt", encoding="utf-8", errors="replace") as fh,
        mg_tmp_path.open("w", encoding="utf-8") as mg_out,
    ):
        next(fh)  # header
        for line in fh:
            parts = line.rstrip("\r\n").split("\t")
            if len(parts) < 9:
                continue
            tconst = parts[0]
            title_type = parts[1]
            primary_title = parts[2]
            is_adult_raw = parts[4]
            start_year = parts[5]
            runtime = parts[7]
            genres_raw = parts[8]
            if not tconst.startswith("tt") or not title_type or not primary_title or primary_title == "\\N":
                continue
            try:
                valid_movies.add(int(tconst[2:]))
            except ValueError:
                continue
            is_adult = "t" if is_adult_raw == "1" else "f"
            buf.append(
                f"{tconst}\t{copy_escape(title_type)}\t{copy_escape(primary_title)}\t{is_adult}\t"
                f"{parse_int_or_null(start_year)}\t{parse_int_or_null(runtime)}\n"
            )
            movies_count += 1
            if genres_raw and genres_raw != "\\N":
                seen_g: set[int] = set()
                for gname in genres_raw.split(","):
                    gname = gname.strip()
                    if not gname or gname == "\\N":
                        continue
                    gid = genres_map.get(gname)
                    if gid is None:
                        gid = len(genres_map) + 1
                        genres_map[gname] = gid
                    if gid not in seen_g:
                        seen_g.add(gid)
                        mg_buf.append(f"{tconst}\t{gid}\n")
                        mg_count += 1
            if len(buf) >= 20_000:
                proc.stdin.write("".join(buf).encode("utf-8"))
                buf.clear()
            if len(mg_buf) >= 50_000:
                mg_out.write("".join(mg_buf))
                mg_buf.clear()
    if buf:
        proc.stdin.write("".join(buf).encode("utf-8"))
        buf.clear()
    if mg_buf:
        with mg_tmp_path.open("a", encoding="utf-8") as mg_out:
            mg_out.write("".join(mg_buf))
        mg_buf.clear()
    finish_copy_proc(proc, "movies")
    print(f"[imdb] `movies` OK : {movies_count:,} lignes, {len(genres_map)} genres ({time.time() - t0:.1f}s)")

    # 3. Load genres & movie_genres
    t0 = time.time()
    print(f"[imdb] Import de `genres` ({len(genres_map)}) et `movie_genres` ({mg_count:,})...")
    genre_values = ", ".join(
        f"({gid}, '{gname.replace(chr(39), chr(39)*2)}')"
        for gname, gid in sorted(genres_map.items(), key=lambda kv: kv[1])
    )
    psql_exec(
        f"INSERT INTO genres (id, name) VALUES {genre_values}; "
        "SELECT setval(pg_get_serial_sequence('genres', 'id'), COALESCE((SELECT MAX(id) FROM genres), 1));"
    )
    proc = open_copy_proc("COPY movie_genres (movie_id, genre_id) FROM STDIN")
    assert proc.stdin is not None
    with mg_tmp_path.open("rb") as mg_in:
        while True:
            chunk = mg_in.read(4 * 1024 * 1024)
            if not chunk:
                break
            proc.stdin.write(chunk)
    finish_copy_proc(proc, "movie_genres")
    mg_tmp_path.unlink(missing_ok=True)
    print(f"[imdb] `movie_genres` OK ({time.time() - t0:.1f}s)")

    # 4. Load principals (deduplicated per tconst + referential integrity checked via bitsets)
    t0 = time.time()
    print("[imdb] Import de `principals` (title.principals.tsv.gz)...")
    principals_count = 0
    skipped_fk = 0
    skipped_dup = 0
    cur_tconst = ""
    seen_pairs: set[tuple[str, str]] = set()
    monotonic_tconst = True
    prev_t_num = -1

    proc = open_copy_proc("COPY principals (movie_id, person_id, category) FROM STDIN")
    assert proc.stdin is not None
    with gzip.open(paths["title.principals.tsv.gz"], "rt", encoding="utf-8", errors="replace") as fh:
        next(fh)  # header
        for line in fh:
            parts = line.rstrip("\r\n").split("\t")
            if len(parts) < 4:
                continue
            tconst, nconst, category = parts[0], parts[2], parts[3]
            if not tconst.startswith("tt") or not nconst.startswith("nm") or not category or category == "\\N":
                continue
            try:
                t_num = int(tconst[2:])
                n_num = int(nconst[2:])
            except ValueError:
                continue
            if t_num not in valid_movies or n_num not in valid_people:
                skipped_fk += 1
                continue
            if tconst != cur_tconst:
                if t_num < prev_t_num:
                    monotonic_tconst = False
                prev_t_num = t_num
                cur_tconst = tconst
                seen_pairs.clear()
            pair = (nconst, category)
            if pair in seen_pairs:
                skipped_dup += 1
                continue
            seen_pairs.add(pair)
            buf.append(f"{tconst}\t{nconst}\t{copy_escape(category)}\n")
            principals_count += 1
            if len(buf) >= 50_000:
                proc.stdin.write("".join(buf).encode("utf-8"))
                buf.clear()
                if principals_count % 10_000_000 == 0:
                    print(f"[imdb] `principals` : {principals_count:,} lignes ({time.time() - t0:.1f}s)...")
    if buf:
        proc.stdin.write("".join(buf).encode("utf-8"))
        buf.clear()
    finish_copy_proc(proc, "principals")
    print(
        f"[imdb] `principals` OK : {principals_count:,} lignes "
        f"(ignorés: {skipped_fk:,} FK, {skipped_dup:,} doublons) ({time.time() - t0:.1f}s)"
    )

    # 5. Constraints, indexes & permissions
    t0 = time.time()
    print("[imdb] Création des clés primaires, clés étrangères, index et ANALYZE...")
    dedup_sql = ""
    if not monotonic_tconst:
        print("[imdb] Note: déduplication globale de `principals` (tconst non strictement monotone)...")
        dedup_sql = """
        CREATE TABLE principals_dedup AS SELECT DISTINCT movie_id, person_id, category FROM principals;
        DROP TABLE principals;
        ALTER TABLE principals_dedup RENAME TO principals;
        """

    psql_exec(
        f"""
        SET maintenance_work_mem = '2GB';
        SET max_parallel_maintenance_workers = 4;

        {dedup_sql}

        ALTER TABLE people ADD PRIMARY KEY (id);
        ALTER TABLE movies ADD PRIMARY KEY (id);
        ALTER TABLE movie_genres ADD PRIMARY KEY (movie_id, genre_id);
        ALTER TABLE principals ADD PRIMARY KEY (movie_id, person_id, category);

        ALTER TABLE movie_genres
            ADD CONSTRAINT fk_movie_genres_movie FOREIGN KEY (movie_id) REFERENCES movies(id) ON DELETE CASCADE NOT VALID,
            ADD CONSTRAINT fk_movie_genres_genre FOREIGN KEY (genre_id) REFERENCES genres(id) ON DELETE CASCADE NOT VALID;

        ALTER TABLE principals
            ADD CONSTRAINT fk_principals_movie FOREIGN KEY (movie_id) REFERENCES movies(id) ON DELETE CASCADE NOT VALID,
            ADD CONSTRAINT fk_principals_person FOREIGN KEY (person_id) REFERENCES people(id) ON DELETE CASCADE NOT VALID;

        CREATE INDEX idx_people_name ON people(primary_name);
        CREATE INDEX idx_people_death_year ON people(death_year) WHERE death_year IS NOT NULL;
        CREATE INDEX idx_movies_title_type ON movies(title_type);
        CREATE INDEX idx_movie_genres_genre_id ON movie_genres(genre_id);
        CREATE INDEX idx_principals_category ON principals(category);
        CREATE INDEX idx_principals_person_id ON principals(person_id);

        GRANT SELECT ON ALL TABLES IN SCHEMA public TO students;
        ANALYZE;
        """
    )
    print(f"[imdb] Index et contraintes OK ({time.time() - t0:.1f}s).")
    print(f"[imdb] Import complet terminé en {time.time() - t_total:.1f}s !")


SQL_SAMPLE_SEED = """
BEGIN;
DROP TABLE IF EXISTS principals;
DROP TABLE IF EXISTS movie_genres;
DROP TABLE IF EXISTS genres;
DROP TABLE IF EXISTS movies;
DROP TABLE IF EXISTS people;

CREATE TABLE people (id TEXT PRIMARY KEY, primary_name TEXT NOT NULL, birth_year INTEGER, death_year INTEGER);
CREATE TABLE movies (id TEXT PRIMARY KEY, title_type TEXT NOT NULL, primary_title TEXT NOT NULL, is_adult BOOLEAN NOT NULL DEFAULT FALSE, start_year INTEGER, runtime_minutes INTEGER);
CREATE TABLE genres (id SERIAL PRIMARY KEY, name TEXT UNIQUE NOT NULL);
CREATE TABLE movie_genres (movie_id TEXT REFERENCES movies(id) ON DELETE CASCADE, genre_id INTEGER REFERENCES genres(id) ON DELETE CASCADE, PRIMARY KEY (movie_id, genre_id));
CREATE TABLE principals (movie_id TEXT REFERENCES movies(id) ON DELETE CASCADE, person_id TEXT REFERENCES people(id) ON DELETE CASCADE, category TEXT NOT NULL, PRIMARY KEY (movie_id, person_id, category));
CREATE INDEX idx_people_name ON people(primary_name);
CREATE INDEX idx_principals_category ON principals(category);
INSERT INTO genres (name) VALUES ('Drama'), ('Comedy'), ('Action'), ('Sci-Fi'), ('Thriller');
INSERT INTO people (id, primary_name, birth_year, death_year) VALUES
    ('nm0000142', 'Clint Eastwood', 1930, NULL),
    ('nm0000093', 'Brad Pitt', 1963, NULL),
    ('nm0000399', 'David Fincher', 1962, NULL),
    ('nm0000233', 'Quentin Tarantino', 1963, NULL);
INSERT INTO movies (id, title_type, primary_title, is_adult, start_year, runtime_minutes) VALUES
    ('tt0105695', 'movie', 'Unforgiven', FALSE, 1992, 130),
    ('tt0137523', 'movie', 'Fight Club', FALSE, 1999, 139),
    ('tt0361748', 'movie', 'Inglourious Basterds', FALSE, 2009, 153);
INSERT INTO movie_genres (movie_id, genre_id)
SELECT m.id, g.id FROM (VALUES ('tt0105695','Drama'),('tt0137523','Drama'),('tt0361748','Action')) AS p(mid,gname)
JOIN movies m ON m.id = p.mid JOIN genres g ON g.name = p.gname;
INSERT INTO principals (movie_id, person_id, category) VALUES
    ('tt0105695', 'nm0000142', 'actor'), ('tt0105695', 'nm0000142', 'director'),
    ('tt0137523', 'nm0000399', 'director'), ('tt0137523', 'nm0000093', 'actor'),
    ('tt0361748', 'nm0000233', 'director'), ('tt0361748', 'nm0000093', 'actor');
GRANT SELECT ON ALL TABLES IN SCHEMA public TO students;
COMMIT;
"""


def main() -> None:
    if "--sample" in sys.argv:
        print("[imdb] Injection du jeu de données sample dans PostgreSQL...")
        psql_exec(SQL_SAMPLE_SEED)
        print("[imdb] OK (sample).")
    else:
        seed_full()


if __name__ == "__main__":
    main()
