#!/usr/bin/env python3
"""Seed Elasticsearch index `festivals` from official French Ministry of Culture CSV (data.gouv.fr)."""

from __future__ import annotations

import csv
import io
import json
import os
import sys
import urllib.error
import urllib.request

ES_URL = os.environ.get("ES_URL", "http://localhost:9200").rstrip("/")
FESTIVALS_CSV_URL = (
    "https://static.data.gouv.fr/resources/liste-des-festivals-en-france/"
    "20250827-132958/festivals-global-festivals-pl.csv"
)
INDEX_NAME = "festivals"

MAPPING = {
    "mappings": {
        "properties": {
            "nom_du_festival": {
                "type": "text",
                "fields": {"keyword": {"type": "keyword", "ignore_above": 256}},
            },
            "discipline_dominante": {"type": "keyword"},
            "sous_categorie_musique": {"type": "keyword"},
            "region_principale_de_deroulement": {"type": "keyword"},
            "departement_principal_de_deroulement": {"type": "keyword"},
            "commune_principale_de_deroulement": {"type": "keyword"},
            "annee_de_creation_du_festival": {"type": "integer"},
            "site_internet_du_festival": {"type": "keyword"},
            "geocodage_xy": {"type": "geo_point"},
        }
    }
}


def http_request(method: str, url: str, body: bytes | None = None, content_type: str = "application/json") -> dict:
    headers = {"Content-Type": content_type, "User-Agent": "learn-henri-run-seeder/1.0"}
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as err:
        detail = err.read().decode("utf-8", errors="replace")
        if method == "DELETE" and err.code == 404:
            return {}
        raise RuntimeError(f"HTTP {err.code} on {method} {url}: {detail}") from err


def parse_year(raw: str | None) -> int | None:
    if not raw:
        return None
    digits = "".join(ch for ch in raw if ch.isdigit())
    if len(digits) >= 4:
        year = int(digits[:4])
        if 1800 <= year <= 2030:
            return year
    return None


def parse_geo(raw: str | None) -> dict | None:
    if not raw or "," not in raw:
        return None
    parts = [p.strip() for p in raw.split(",", 1)]
    try:
        lat, lon = float(parts[0]), float(parts[1])
        if -90.0 <= lat <= 90.0 and -180.0 <= lon <= 180.0:
            return {"lat": lat, "lon": lon}
    except ValueError:
        return None
    return None


def normalize_row(row: dict[str, str]) -> dict:
    def clean(key: str) -> str | None:
        val = (row.get(key) or "").strip()
        return val if val else None

    doc: dict = {
        "nom_du_festival": clean("Nom du festival"),
        "discipline_dominante": clean("Discipline dominante"),
        "sous_categorie_musique": clean("Sous-catégorie musique"),
        "region_principale_de_deroulement": clean("Région principale de déroulement"),
        "departement_principal_de_deroulement": clean("Département principal de déroulement"),
        "commune_principale_de_deroulement": clean("Commune principale de déroulement"),
        "site_internet_du_festival": clean("Site internet du festival"),
    }
    year = parse_year(clean("Année de création du festival"))
    if year is not None:
        doc["annee_de_creation_du_festival"] = year

    geo = parse_geo(clean("Géocodage xy"))
    if geo is not None:
        doc["geocodage_xy"] = geo

    return {k: v for k, v in doc.items() if v is not None}


def main() -> None:
    print("[festivals] Téléchargement du CSV officiel (data.gouv.fr)...")
    req = urllib.request.Request(FESTIVALS_CSV_URL, headers={"User-Agent": "learn-henri-run-seeder/1.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        text = resp.read().decode("utf-8-sig")

    # Strip any double BOM sometimes present in Ministry of Culture exports
    text = text.lstrip("\ufeff")
    rows = list(csv.DictReader(io.StringIO(text), delimiter=";"))
    print(f"[festivals] {len(rows)} lignes lues. (Re)création de l'index `{INDEX_NAME}`...")

    http_request("DELETE", f"{ES_URL}/{INDEX_NAME}")
    http_request("PUT", f"{ES_URL}/{INDEX_NAME}", json.dumps(MAPPING).encode("utf-8"))

    chunk_size = 500
    indexed = 0
    for i in range(0, len(rows), chunk_size):
        lines: list[str] = []
        for row in rows[i : i + chunk_size]:
            doc = normalize_row(row)
            if not doc.get("nom_du_festival"):
                continue
            lines.append(json.dumps({"index": {"_index": INDEX_NAME}}))
            lines.append(json.dumps(doc))
            indexed += 1
        if not lines:
            continue
        payload = ("\n".join(lines) + "\n").encode("utf-8")
        res = http_request("POST", f"{ES_URL}/_bulk", payload, content_type="application/x-ndjson")
        if res.get("errors"):
            print("[festivals] Attention: certaines lignes du bulk ont retourné une erreur.", file=sys.stderr)

    http_request("POST", f"{ES_URL}/{INDEX_NAME}/_refresh")
    print(f"[festivals] OK ({indexed} documents indexés dans `{INDEX_NAME}`).")


if __name__ == "__main__":
    main()
