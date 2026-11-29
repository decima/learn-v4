#!/usr/bin/env python3
"""Seed PostgreSQL database `imdb` (curated fast dataset covering all TP1 Ex3 questions)."""

from __future__ import annotations

import os
import subprocess
import sys

PG_CONTAINER = os.environ.get("PG_CONTAINER", "tp-postgres")

SQL_SEED = """
BEGIN;

DROP TABLE IF EXISTS principals;
DROP TABLE IF EXISTS movie_genres;
DROP TABLE IF EXISTS genres;
DROP TABLE IF EXISTS movies;
DROP TABLE IF EXISTS people;

CREATE TABLE people (
    id TEXT PRIMARY KEY,
    primary_name TEXT NOT NULL,
    birth_year INTEGER,
    death_year INTEGER
);

CREATE TABLE movies (
    id TEXT PRIMARY KEY,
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
    movie_id TEXT REFERENCES movies(id) ON DELETE CASCADE,
    genre_id INTEGER REFERENCES genres(id) ON DELETE CASCADE,
    PRIMARY KEY (movie_id, genre_id)
);

CREATE TABLE principals (
    movie_id TEXT REFERENCES movies(id) ON DELETE CASCADE,
    person_id TEXT REFERENCES people(id) ON DELETE CASCADE,
    category TEXT NOT NULL,
    PRIMARY KEY (movie_id, person_id, category)
);

CREATE INDEX idx_people_name ON people(primary_name);
CREATE INDEX idx_principals_category ON principals(category);

INSERT INTO genres (name) VALUES
    ('Drama'), ('Comedy'), ('Action'), ('Sci-Fi'), ('Thriller'), ('Adult'), ('Documentary'), ('Biography');

INSERT INTO people (id, primary_name, birth_year, death_year) VALUES
    ('nm0000142', 'Clint Eastwood', 1930, NULL),
    ('nm0000233', 'Quentin Tarantino', 1963, NULL),
    ('nm0000229', 'Steven Spielberg', 1946, NULL),
    ('nm0000631', 'Ridley Scott', 1937, NULL),
    ('nm0000125', 'Sean Connery', 1930, 2020),
    ('nm0000005', 'Ingmar Bergman', 1918, 2007),
    ('nm0000014', 'Olivia de Havilland', 1916, 2020),
    ('nm0000018', 'Kirk Douglas', 1916, 2020),
    ('nm0001627', 'Christopher Plummer', 1929, 2021),
    ('nm0000901', 'Jean-Paul Belmondo', 1933, 2021),
    ('nm0000983', 'Mel Brooks', 1926, NULL),
    ('nm0001813', 'Dick Van Dyke', 1925, NULL),
    ('nm0000338', 'Norman Lloyd', 1914, 2021),
    ('nm0000050', 'Henri-Georges Clouzot', 1907, 1977),
    ('nm0893659', 'Henri Verneuil', 1920, 2002),
    ('nm0100001', 'Henri Larget', 1991, NULL),
    ('nm0100002', 'Paul Larget', 1965, NULL),
    ('nm0797415', 'Rocco Siffredi', 1964, NULL),
    ('nm0001001', 'Moana Pozzi', 1961, 1994),
    ('nm0001002', 'Kelly Trump', 1970, NULL),
    ('nm0001003', 'Katsuni', 1979, NULL),
    ('nm0001004', 'Belladonna', 1981, NULL),
    ('nm0000138', 'Leonardo DiCaprio', 1974, NULL),
    ('nm0000093', 'Brad Pitt', 1963, NULL),
    ('nm0000151', 'Morgan Freeman', 1937, NULL),
    ('nm0000438', 'Gene Hackman', 1930, 2025),
    ('nm0000116', 'James Cameron', 1954, NULL),
    ('nm0000217', 'Martin Scorsese', 1942, NULL),
    ('nm0000399', 'David Fincher', 1962, NULL),
    ('nm0000190', 'Matthew McConaughey', 1969, NULL);

INSERT INTO movies (id, title_type, primary_title, is_adult, start_year, runtime_minutes) VALUES
    ('tt0105695', 'movie', 'Unforgiven', FALSE, 1992, 130),
    ('tt1205489', 'movie', 'Gran Torino', FALSE, 2008, 116),
    ('tt0110912', 'movie', 'Pulp Fiction', FALSE, 1994, 154),
    ('tt0361748', 'movie', 'Inglourious Basterds', FALSE, 2009, 153),
    ('tt0107290', 'movie', 'Jurassic Park', FALSE, 1993, 127),
    ('tt0078748', 'movie', 'Alien', FALSE, 1979, 117),
    ('tt0083658', 'movie', 'Blade Runner', FALSE, 1982, 117),
    ('tt0046268', 'movie', 'Le Salaire de la peur', FALSE, 1953, 131),
    ('tt0057311', 'movie', 'Mélodie en sous-sol', FALSE, 1963, 118),
    ('tt0053472', 'movie', 'À bout de souffle', FALSE, 1960, 90),
    ('tt0072431', 'movie', 'Young Frankenstein', FALSE, 1974, 106),
    ('tt0094012', 'movie', 'Spaceballs', FALSE, 1987, 96),
    ('tt0114369', 'movie', 'Se7en', FALSE, 1995, 127),
    ('tt0137523', 'movie', 'Fight Club', FALSE, 1999, 139),
    ('tt0120338', 'movie', 'Titanic', FALSE, 1997, 194),
    ('tt0816692', 'movie', 'Interstellar', FALSE, 2014, 169),
    ('tt0993846', 'movie', 'The Wolf of Wall Street', FALSE, 2013, 180),
    ('tt9000001', 'movie', 'Rocco: Animal Trainer 1', TRUE, 1999, 110),
    ('tt9000002', 'movie', 'Rocco: Animal Trainer 2', TRUE, 2000, 115),
    ('tt9000003', 'movie', 'Rocco in Budapest', TRUE, 2001, 105),
    ('tt9000004', 'movie', 'Rocco: The Documentary', FALSE, 2016, 105);

INSERT INTO movie_genres (movie_id, genre_id)
SELECT m.id, g.id FROM (VALUES
    ('tt0105695', 'Drama'), ('tt1205489', 'Drama'),
    ('tt0110912', 'Thriller'), ('tt0110912', 'Drama'),
    ('tt0361748', 'Action'), ('tt0361748', 'Drama'),
    ('tt0107290', 'Sci-Fi'), ('tt0107290', 'Action'),
    ('tt0078748', 'Sci-Fi'), ('tt0078748', 'Thriller'),
    ('tt0083658', 'Sci-Fi'), ('tt0083658', 'Drama'),
    ('tt0046268', 'Thriller'), ('tt0046268', 'Drama'),
    ('tt0057311', 'Thriller'), ('tt0053472', 'Drama'),
    ('tt0072431', 'Comedy'), ('tt0094012', 'Comedy'), ('tt0094012', 'Sci-Fi'),
    ('tt0114369', 'Thriller'), ('tt0137523', 'Drama'),
    ('tt0120338', 'Drama'), ('tt0816692', 'Sci-Fi'),
    ('tt0993846', 'Biography'), ('tt0993846', 'Comedy'),
    ('tt9000001', 'Adult'), ('tt9000002', 'Adult'), ('tt9000003', 'Adult'),
    ('tt9000004', 'Documentary')
) AS pairs(mid, gname)
JOIN movies m ON m.id = pairs.mid
JOIN genres g ON g.name = pairs.gname;

INSERT INTO principals (movie_id, person_id, category) VALUES
    ('tt0105695', 'nm0000142', 'actor'),
    ('tt0105695', 'nm0000142', 'director'),
    ('tt0105695', 'nm0000151', 'actor'),
    ('tt0105695', 'nm0000438', 'actor'),
    ('tt1205489', 'nm0000142', 'actor'),
    ('tt1205489', 'nm0000142', 'director'),
    ('tt0110912', 'nm0000233', 'director'),
    ('tt0110912', 'nm0000233', 'actor'),
    ('tt0361748', 'nm0000233', 'director'),
    ('tt0361748', 'nm0000093', 'actor'),
    ('tt0107290', 'nm0000229', 'director'),
    ('tt0078748', 'nm0000631', 'director'),
    ('tt0083658', 'nm0000631', 'director'),
    ('tt0046268', 'nm0000050', 'director'),
    ('tt0057311', 'nm0893659', 'director'),
    ('tt0053472', 'nm0000901', 'actor'),
    ('tt0072431', 'nm0000983', 'director'),
    ('tt0094012', 'nm0000983', 'director'),
    ('tt0094012', 'nm0000983', 'actor'),
    ('tt0114369', 'nm0000399', 'director'),
    ('tt0114369', 'nm0000093', 'actor'),
    ('tt0114369', 'nm0000151', 'actor'),
    ('tt0137523', 'nm0000399', 'director'),
    ('tt0137523', 'nm0000093', 'actor'),
    ('tt0120338', 'nm0000116', 'director'),
    ('tt0120338', 'nm0000138', 'actor'),
    ('tt0816692', 'nm0000190', 'actor'),
    ('tt0993846', 'nm0000217', 'director'),
    ('tt0993846', 'nm0000138', 'actor'),
    ('tt9000001', 'nm0797415', 'actor'),
    ('tt9000001', 'nm0797415', 'director'),
    ('tt9000001', 'nm0001001', 'actress'),
    ('tt9000001', 'nm0001002', 'actress'),
    ('tt9000002', 'nm0797415', 'actor'),
    ('tt9000002', 'nm0797415', 'director'),
    ('tt9000002', 'nm0001002', 'actress'),
    ('tt9000002', 'nm0001003', 'actress'),
    ('tt9000003', 'nm0797415', 'actor'),
    ('tt9000003', 'nm0001004', 'actress'),
    ('tt9000004', 'nm0797415', 'self');

GRANT SELECT ON ALL TABLES IN SCHEMA public TO students;
COMMIT;
"""


def main() -> None:
    print("[imdb] Injection du jeu de données IMDB de TP dans PostgreSQL...")
    proc = subprocess.run(
        ["docker", "exec", "-i", PG_CONTAINER, "psql", "-v", "ON_ERROR_STOP=1", "-U", "postgres", "-d", "imdb"],
        input=SQL_SEED,
        text=True,
        capture_output=True,
        check=False,
    )
    if proc.returncode != 0:
        print(proc.stderr, file=sys.stderr)
        sys.exit(proc.returncode)
    print("[imdb] OK.")


if __name__ == "__main__":
    main()
