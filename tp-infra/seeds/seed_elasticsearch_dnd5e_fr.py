#!/usr/bin/env python3
"""Seed Elasticsearch index `dnd5e_fr` with French D&D 5e SRD (Foundry VTT FR) + 384-dim embeddings."""

from __future__ import annotations

import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

ES_URL = os.environ.get("ES_URL", "http://localhost:9200").rstrip("/")
EMBEDDER_URL = os.environ.get("EMBEDDER_URL", "http://localhost:8085").rstrip("/")
INDEX_NAME = "dnd5e_fr"

BASE_RAW_URL = "https://raw.githubusercontent.com/adgranger/foundryvtt-dnd5e-lang-fr-fr/6.1.x/compendium_fr"

PACKS = [
    ("dnd5e.spells.json", "sort"),
    ("dnd5e.monsters.json", "monstre"),
    ("dnd5e.items.json", "objet"),
    ("dnd5e.classes.json", "classe"),
    ("dnd5e.classfeatures.json", "capacite_classe"),
    ("dnd5e.monsterfeatures.json", "capacite_monstre"),
    ("dnd5e.races.json", "race"),
    ("dnd5e.feats24.json", "don"),
    ("dnd5e.backgrounds.json", "historique"),
]

HTML_TAG_RE = re.compile(r"<[^>]+>")
FOUNDRY_LINK_RE = re.compile(r"@\w+\[[^\]]+\]\{([^}]+)\}")
FOUNDRY_INLINE_RE = re.compile(r"\[\[[^\]]+\]\]")
WHITESPACE_RE = re.compile(r"\s+")

MAPPING = {
    "mappings": {
        "properties": {
            "name": {
                "type": "text",
                "analyzer": "french",
                "fields": {"keyword": {"type": "keyword", "ignore_above": 256}},
            },
            "original_name": {
                "type": "text",
                "fields": {"keyword": {"type": "keyword", "ignore_above": 256}},
            },
            "category": {"type": "keyword"},
            "description": {"type": "text", "analyzer": "french"},
            "materials": {"type": "text", "analyzer": "french"},
            "habitat": {"type": "keyword"},
            "requirements": {"type": "keyword"},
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


def clean_html(raw: str | None) -> str:
    if not raw:
        return ""
    text = FOUNDRY_LINK_RE.sub(r"\1", str(raw))
    text = FOUNDRY_INLINE_RE.sub("", text)
    text = HTML_TAG_RE.sub(" ", text)
    text = html.unescape(text)
    return WHITESPACE_RE.sub(" ", text).strip()


def extract_monster_text(entry: dict) -> str:
    parts = [clean_html(entry.get("description"))]
    items = entry.get("items")
    if isinstance(items, dict):
        for item_val in items.values():
            if not isinstance(item_val, dict):
                continue
            item_name = clean_html(item_val.get("name"))
            item_desc = clean_html(item_val.get("description"))
            if item_name or item_desc:
                parts.append(f"{item_name}: {item_desc}" if item_name else item_desc)
    return " ".join(p for p in parts if p).strip()


def build_embed_text(doc: dict) -> str:
    parts = [f"{doc['name']} ({doc['category']})"]
    if doc.get("materials"):
        parts.append(f"Composantes: {doc['materials']}")
    if doc.get("habitat"):
        parts.append(f"Habitat: {doc['habitat']}")
    if doc.get("description"):
        parts.append(doc["description"][:600])
    return ". ".join(parts)


def embed_batch(texts: list[str]) -> list[list[float]]:
    body = json.dumps({"texts": texts, "mode": "passage"}).encode("utf-8")
    return http_json("POST", f"{EMBEDDER_URL}/embed-batch", body)["vectors"]


def main() -> None:
    print("[dnd5e_fr] Téléchargement des compendiums D&D 5e FR...")
    docs: list[dict] = []

    for filename, category in PACKS:
        data = http_json("GET", f"{BASE_RAW_URL}/{filename}")
        entries = data.get("entries", {})
        for key, entry in entries.items():
            if not isinstance(entry, dict):
                continue
            name = clean_html(entry.get("name"))
            if not name:
                continue
            desc = extract_monster_text(entry) if category == "monstre" else clean_html(entry.get("description"))
            doc: dict = {
                "id": f"{category}:{key}",
                "name": name,
                "original_name": str(key),
                "category": category,
                "description": desc,
            }
            if entry.get("materials"):
                doc["materials"] = clean_html(entry.get("materials"))
            if entry.get("habitat"):
                doc["habitat"] = clean_html(entry.get("habitat"))
            if entry.get("requirements"):
                doc["requirements"] = clean_html(entry.get("requirements"))
            docs.append({k: v for k, v in doc.items() if v != ""})

    print(f"[dnd5e_fr] {len(docs)} entrées FR collectées. (Re)création de l'index `{INDEX_NAME}`...")
    http_json("DELETE", f"{ES_URL}/{INDEX_NAME}")
    http_json("PUT", f"{ES_URL}/{INDEX_NAME}", json.dumps(MAPPING).encode("utf-8"))

    batch_size = 128
    t0 = time.time()
    indexed = 0
    for i in range(0, len(docs), batch_size):
        chunk = docs[i : i + batch_size]
        vectors = embed_batch([build_embed_text(d) for d in chunk])
        lines: list[str] = []
        for doc, vec in zip(chunk, vectors):
            doc_id = doc.pop("id")
            doc["embedding"] = vec
            lines.append(json.dumps({"index": {"_index": INDEX_NAME, "_id": doc_id}}))
            lines.append(json.dumps(doc, ensure_ascii=False))
        payload = ("\n".join(lines) + "\n").encode("utf-8")
        res = http_json("POST", f"{ES_URL}/_bulk", payload, content_type="application/x-ndjson")
        if res.get("errors"):
            print(f"[dnd5e_fr] Attention: erreurs bulk à l'offset {i}", file=sys.stderr)
        indexed += len(chunk)
        if indexed % 512 == 0 or indexed == len(docs):
            print(f"[dnd5e_fr] {indexed}/{len(docs)} indexés ({time.time() - t0:.1f}s)...")

    http_json("POST", f"{ES_URL}/{INDEX_NAME}/_refresh")
    print(f"[dnd5e_fr] OK ({indexed} entrées D&D 5e FR indexées dans `{INDEX_NAME}` en {time.time() - t0:.1f}s).")


if __name__ == "__main__":
    main()
