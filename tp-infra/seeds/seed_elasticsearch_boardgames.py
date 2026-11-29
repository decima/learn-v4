#!/usr/bin/env python3
"""Seed Elasticsearch index `boardgames` with 100% of the BoardGameGeek dataset + 384-dim embeddings."""

from __future__ import annotations

import ast
import csv
import html
import io
import json
import os
import sys
import time
import urllib.error
import urllib.request

ES_URL = os.environ.get("ES_URL", "http://localhost:9200").rstrip("/")
EMBEDDER_URL = os.environ.get("EMBEDDER_URL", "http://localhost:8085").rstrip("/")
INDEX_NAME = "boardgames"

BGG_DETAILS_URL = (
    "https://raw.githubusercontent.com/rfordatascience/tidytuesday/main/data/2022/2022-01-25/details.csv"
)
BGG_RATINGS_URL = (
    "https://raw.githubusercontent.com/rfordatascience/tidytuesday/main/data/2022/2022-01-25/ratings.csv"
)

MAPPING = {
    "mappings": {
        "properties": {
            "bgg_id": {"type": "integer"},
            "name": {
                "type": "text",
                "fields": {"keyword": {"type": "keyword", "ignore_above": 256}},
            },
            "description": {"type": "text"},
            "year_published": {"type": "integer"},
            "min_players": {"type": "integer"},
            "max_players": {"type": "integer"},
            "playing_time": {"type": "integer"},
            "min_age": {"type": "integer"},
            "categories": {"type": "keyword"},
            "mechanics": {"type": "keyword"},
            "designers": {"type": "keyword"},
            "publishers": {"type": "keyword"},
            "owned": {"type": "integer"},
            "rating_average": {"type": "float"},
            "bayes_average": {"type": "float"},
            "users_rated": {"type": "integer"},
            "rank": {"type": "integer"},
            "embedding": {
                "type": "dense_vector",
                "dims": 384,
                "index": True,
                "similarity": "cosine",
                "index_options": {"type": "int8_hnsw"},
            },
        }
    }
}


def http_json(method: str, url: str, payload: bytes | None = None, content_type: str = "application/json") -> dict:
    headers = {"Content-Type": content_type, "User-Agent": "learn-henri-run-seeder/1.0"}
    req = urllib.request.Request(url, data=payload, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as err:
        detail = err.read().decode("utf-8", errors="replace")
        if method == "DELETE" and err.code == 404:
            return {}
        raise RuntimeError(f"HTTP {err.code} on {method} {url}: {detail}") from err


def download_csv(url: str) -> list[dict[str, str]]:
    req = urllib.request.Request(url, headers={"User-Agent": "learn-henri-run-seeder/1.0"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        raw = resp.read().decode("utf-8", errors="replace")
    csv.field_size_limit(10 * 1024 * 1024)
    return list(csv.DictReader(io.StringIO(raw)))


def parse_int(value: str | None) -> int | None:
    if not value or value in ("NA", "null", ""):
        return None
    try:
        return int(float(value))
    except ValueError:
        return None


def parse_float(value: str | None) -> float | None:
    if not value or value in ("NA", "null", ""):
        return None
    try:
        return round(float(value), 4)
    except ValueError:
        return None


def parse_list(value: str | None) -> list[str]:
    if not value or value in ("NA", "null", ""):
        return []
    try:
        parsed = ast.literal_eval(value)
        if isinstance(parsed, list):
            return [html.unescape(str(item)).strip() for item in parsed if str(item).strip()]
    except (ValueError, SyntaxError):
        return []
    return []


def wait_for_embedder(timeout_sec: int = 180) -> None:
    deadline = time.time() + timeout_sec
    while time.time() < deadline:
        try:
            health = http_json("GET", f"{EMBEDDER_URL}/health")
            if health.get("status") == "ok":
                print(f"[boardgames] Embedder prêt ({health.get('model')}, dims={health.get('dims')}).")
                return
        except Exception:
            pass
        time.sleep(2)
    raise RuntimeError(f"Embedder indisponible sur {EMBEDDER_URL} après {timeout_sec}s")


def embed_batch(texts: list[str]) -> list[list[float]]:
    body = json.dumps({"texts": texts, "mode": "passage"}).encode("utf-8")
    res = http_json("POST", f"{EMBEDDER_URL}/embed-batch", body)
    return res["vectors"]


def build_embed_text(doc: dict) -> str:
    cats = ", ".join(doc.get("categories", [])[:6])
    mechs = ", ".join(doc.get("mechanics", [])[:6])
    desc = (doc.get("description") or "")[:500]
    parts = [doc["name"]]
    if cats:
        parts.append(f"Categories: {cats}")
    if mechs:
        parts.append(f"Mechanics: {mechs}")
    if desc:
        parts.append(desc)
    return ". ".join(parts)


def main() -> None:
    skip_vectors = "--no-vectors" in sys.argv
    if not skip_vectors:
        wait_for_embedder()

    print("[boardgames] Téléchargement du catalogue complet BoardGameGeek (details + ratings)...")
    details_rows = download_csv(BGG_DETAILS_URL)
    ratings_rows = download_csv(BGG_RATINGS_URL)
    ratings_by_id = {row["id"]: row for row in ratings_rows if row.get("id")}

    docs: list[dict] = []
    for row in details_rows:
        bgg_id = parse_int(row.get("id"))
        name = html.unescape((row.get("primary") or "").strip())
        if not bgg_id or not name:
            continue
        rating = ratings_by_id.get(str(bgg_id), {})
        doc = {
            "bgg_id": bgg_id,
            "name": name,
            "description": html.unescape((row.get("description") or "").strip()),
            "year_published": parse_int(row.get("yearpublished")),
            "min_players": parse_int(row.get("minplayers")),
            "max_players": parse_int(row.get("maxplayers")),
            "playing_time": parse_int(row.get("playingtime")),
            "min_age": parse_int(row.get("minage")),
            "categories": parse_list(row.get("boardgamecategory")),
            "mechanics": parse_list(row.get("boardgamemechanic")),
            "designers": parse_list(row.get("boardgamedesigner")),
            "publishers": parse_list(row.get("boardgamepublisher"))[:10],
            "owned": parse_int(row.get("owned")),
            "rating_average": parse_float(rating.get("average")),
            "bayes_average": parse_float(rating.get("bayes_average")),
            "users_rated": parse_int(rating.get("users_rated")),
            "rank": parse_int(rating.get("rank")),
        }
        docs.append({k: v for k, v in doc.items() if v is not None})

    print(f"[boardgames] {len(docs)} jeux préparés. (Re)création de l'index `{INDEX_NAME}`...")
    http_json("DELETE", f"{ES_URL}/{INDEX_NAME}")
    http_json("PUT", f"{ES_URL}/{INDEX_NAME}", json.dumps(MAPPING).encode("utf-8"))

    batch_size = 256
    t0 = time.time()
    indexed = 0
    for i in range(0, len(docs), batch_size):
        chunk = docs[i : i + batch_size]
        if not skip_vectors:
            vectors = embed_batch([build_embed_text(d) for d in chunk])
            for doc, vec in zip(chunk, vectors):
                doc["embedding"] = vec

        lines: list[str] = []
        for doc in chunk:
            lines.append(json.dumps({"index": {"_index": INDEX_NAME, "_id": str(doc["bgg_id"])}}))
            lines.append(json.dumps(doc))
        payload = ("\n".join(lines) + "\n").encode("utf-8")
        res = http_json("POST", f"{ES_URL}/_bulk", payload, content_type="application/x-ndjson")
        if res.get("errors"):
            print(f"[boardgames] Attention: erreurs bulk autour de l'offset {i}", file=sys.stderr)
        indexed += len(chunk)
        if indexed % 2560 == 0 or indexed == len(docs):
            elapsed = time.time() - t0
            rate = indexed / max(elapsed, 0.1)
            print(f"[boardgames] {indexed}/{len(docs)} indexés ({rate:.0f} docs/s, {elapsed:.1f}s)...")

    http_json("POST", f"{ES_URL}/{INDEX_NAME}/_refresh")
    print(f"[boardgames] OK ({indexed} jeux indexés dans `{INDEX_NAME}` en {time.time() - t0:.1f}s).")


if __name__ == "__main__":
    main()
