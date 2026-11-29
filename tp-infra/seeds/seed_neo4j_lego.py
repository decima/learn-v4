#!/usr/bin/env python3
"""Seed Neo4j (DozerDB) database `lego` from Rebrickable CSV downloads."""

from __future__ import annotations

import base64
import csv
import gzip
import io
import json
import os
import sys
import urllib.error
import urllib.request

NEO4J_HTTP_URL = os.environ.get("NEO4J_HTTP_URL", "http://localhost:7474").rstrip("/")
NEO4J_ADMIN_USER = os.environ.get("NEO4J_ADMIN_USER", "neo4j")
NEO4J_ADMIN_PASSWORD = os.environ.get("NEO4J_ADMIN_PASSWORD", "tp_neo4j_admin_2026")
NEO4J_STUDENT_PASSWORD = os.environ.get("NEO4J_STUDENT_PASSWORD", "tp_students_2026")

REBRICKABLE_BASE = "https://cdn.rebrickable.com/media/downloads"
REQUIRED_SET_NUMS = {"21325-1", "10165-1", "10166-1"}  # Medieval Blacksmith, Elf Boy, Elf Girl


def cypher(database: str, statements: list[dict]) -> dict:
    token = base64.b64encode(f"{NEO4J_ADMIN_USER}:{NEO4J_ADMIN_PASSWORD}".encode()).decode()
    url = f"{NEO4J_HTTP_URL}/db/{database}/tx/commit"
    body = json.dumps({"statements": statements}).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={
            "Authorization": f"Basic {token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as err:
        detail = err.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Neo4j HTTP {err.code} on {database}: {detail}") from err

    if data.get("errors"):
        raise RuntimeError(f"Cypher error on {database}: {data['errors']}")
    return data


def download_csv_gz(filename: str) -> list[dict[str, str]]:
    url = f"{REBRICKABLE_BASE}/{filename}"
    req = urllib.request.Request(url, headers={"User-Agent": "learn-henri-run-seeder/1.0"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        raw = gzip.decompress(resp.read()).decode("utf-8")
    return list(csv.DictReader(io.StringIO(raw)))


def batched(rows: list[dict], size: int = 500):
    for i in range(0, len(rows), size):
        yield rows[i : i + size]


def setup_system_db() -> None:
    print("[lego] Création de la base `lego` et de l'utilisateur `students` (DozerDB)...")
    cypher("system", [{"statement": "CREATE DATABASE lego IF NOT EXISTS"}])
    try:
        cypher(
            "system",
            [
                {
                    "statement": (
                        f"CREATE USER students IF NOT EXISTS SET PASSWORD '{NEO4J_STUDENT_PASSWORD}' "
                        "CHANGE NOT REQUIRED"
                    )
                }
            ],
        )
    except RuntimeError as err:
        print(f"[lego] Note création user students (Community RBAC): {err}")


def main() -> None:
    full_mode = "--full" in sys.argv
    setup_system_db()

    print("[lego] Téléchargement des CSV Rebrickable...")
    colors = download_csv_gz("colors.csv.gz")
    themes = download_csv_gz("themes.csv.gz")
    sets = download_csv_gz("sets.csv.gz")
    inventories = download_csv_gz("inventories.csv.gz")
    parts = download_csv_gz("parts.csv.gz")
    inv_parts = download_csv_gz("inventory_parts.csv.gz")

    police_theme_ids = {t["id"] for t in themes if t["name"] == "Police"}
    if full_mode:
        selected_sets = sets
    else:
        selected_sets = [
            s
            for s in sets
            if s["set_num"] in REQUIRED_SET_NUMS
            or s["name"] in ("Medieval Blacksmith", "Elf Boy", "Elf Girl")
            or s["theme_id"] in police_theme_ids
        ]
        selected_ids = {s["set_num"] for s in selected_sets}
        for s in sets:
            if len(selected_sets) >= 200:
                break
            if s["set_num"] not in selected_ids and int(s.get("num_parts") or 0) > 50:
                selected_sets.append(s)
                selected_ids.add(s["set_num"])

    selected_set_nums = {s["set_num"] for s in selected_sets}

    # Latest inventory per set
    set_to_inv: dict[str, str] = {}
    for inv in inventories:
        if inv["set_num"] in selected_set_nums:
            set_to_inv[inv["set_num"]] = inv["id"]
    inv_to_set = {v: k for k, v in set_to_inv.items()}

    filtered_inv_parts = [
        ip for ip in inv_parts if ip["inventory_id"] in inv_to_set and ip.get("is_spare") != "t"
    ]
    used_part_nums = {ip["part_num"] for ip in filtered_inv_parts}
    selected_parts = [p for p in parts if p["part_num"] in used_part_nums]

    print(
        f"[lego] Chargement dans Neo4j (`lego`): {len(colors)} couleurs, {len(themes)} thèmes, "
        f"{len(selected_sets)} sets, {len(selected_parts)} pièces, {len(filtered_inv_parts)} liens..."
    )

    cypher("lego", [{"statement": "MATCH (n) DETACH DELETE n"}])
    cypher(
        "lego",
        [
            {"statement": "CREATE CONSTRAINT color_id IF NOT EXISTS FOR (c:Color) REQUIRE c.id IS UNIQUE"},
            {"statement": "CREATE CONSTRAINT theme_id IF NOT EXISTS FOR (t:Theme) REQUIRE t.id IS UNIQUE"},
            {"statement": "CREATE CONSTRAINT set_num IF NOT EXISTS FOR (s:Set) REQUIRE s.set_num IS UNIQUE"},
            {"statement": "CREATE CONSTRAINT part_num IF NOT EXISTS FOR (p:Part) REQUIRE p.part_num IS UNIQUE"},
        ],
    )

    for batch in batched(colors):
        cypher(
            "lego",
            [
                {
                    "statement": (
                        "UNWIND $rows AS row "
                        "MERGE (c:Color {id: toInteger(row.id)}) "
                        "SET c.name = row.name, c.rgb = row.rgb, c.is_trans = (row.is_trans = 't')"
                    ),
                    "parameters": {"rows": batch},
                }
            ],
        )

    for batch in batched(themes):
        cypher(
            "lego",
            [
                {
                    "statement": (
                        "UNWIND $rows AS row "
                        "MERGE (t:Theme {id: toInteger(row.id)}) "
                        "SET t.name = row.name"
                    ),
                    "parameters": {"rows": batch},
                }
            ],
        )

    for batch in batched(selected_sets):
        cypher(
            "lego",
            [
                {
                    "statement": (
                        "UNWIND $rows AS row "
                        "MERGE (s:Set {set_num: row.set_num}) "
                        "SET s.name = row.name, s.year = toInteger(row.year), s.num_parts = toInteger(row.num_parts) "
                        "WITH s, row "
                        "MATCH (t:Theme {id: toInteger(row.theme_id)}) "
                        "MERGE (s)-[:IN_THEME]->(t)"
                    ),
                    "parameters": {"rows": batch},
                }
            ],
        )

    for batch in batched(selected_parts):
        cypher(
            "lego",
            [
                {
                    "statement": (
                        "UNWIND $rows AS row "
                        "MERGE (p:Part {part_num: row.part_num}) "
                        "SET p.name = row.name"
                    ),
                    "parameters": {"rows": batch},
                }
            ],
        )

    enriched_links = [
        {
            "set_num": inv_to_set[ip["inventory_id"]],
            "part_num": ip["part_num"],
            "color_id": int(ip["color_id"]),
            "quantity": int(ip["quantity"]),
        }
        for ip in filtered_inv_parts
    ]

    for batch in batched(enriched_links, size=1000):
        cypher(
            "lego",
            [
                {
                    "statement": (
                        "UNWIND $rows AS row "
                        "MATCH (s:Set {set_num: row.set_num}) "
                        "MATCH (p:Part {part_num: row.part_num}) "
                        "MATCH (c:Color {id: row.color_id}) "
                        "CREATE (item:InventoryPart {quantity: row.quantity}) "
                        "CREATE (s)-[:CONTAINS {quantity: row.quantity}]->(item) "
                        "CREATE (item)-[:OF_PART]->(p) "
                        "CREATE (item)-[:HAS_COLOR]->(c)"
                    ),
                    "parameters": {"rows": batch},
                }
            ],
        )

    print("[lego] OK.")


if __name__ == "__main__":
    main()
