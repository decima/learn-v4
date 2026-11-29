#!/usr/bin/env python3
"""Seed PostgreSQL database `space_travel` from SWAPI (Star Wars API)."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import urllib.request

SWAPI_PLANETS_URL = "https://swapi.info/api/planets"
SWAPI_PEOPLE_URL = "https://swapi.info/api/people"
PG_CONTAINER = os.environ.get("PG_CONTAINER", "tp-postgres")


def fetch_json(url: str) -> list[dict]:
    req = urllib.request.Request(url, headers={"User-Agent": "learn-henri-run-seeder/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def parse_int(value: str | None) -> str:
    if not value:
        return "NULL"
    cleaned = str(value).replace(",", "").strip()
    if cleaned.isdigit():
        return cleaned
    return "NULL"


def parse_float(value: str | None) -> str:
    if not value:
        return "NULL"
    cleaned = str(value).replace(",", "").strip()
    try:
        return str(float(cleaned))
    except ValueError:
        return "NULL"


def extract_id(url: str | None) -> str:
    if not url:
        return "NULL"
    match = re.search(r"/(\d+)/?$", url)
    return match.group(1) if match else "NULL"


def sql_str(value: str | None, allow_unknown: bool = False) -> str:
    if value is None or str(value).strip() == "":
        return "NULL"
    cleaned = str(value).strip()
    if not allow_unknown and cleaned.lower() in ("unknown", "n/a", "none"):
        return "NULL"
    escaped = cleaned.replace("'", "''")
    return f"'{escaped}'"


def build_sql(planets: list[dict], people: list[dict]) -> str:
    lines: list[str] = [
        "BEGIN;",
        "DROP TABLE IF EXISTS people;",
        "DROP TABLE IF EXISTS planets;",
        """
        CREATE TABLE planets (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            rotation_period INTEGER,
            orbital_period INTEGER,
            diameter INTEGER,
            climate TEXT,
            gravity TEXT,
            terrain TEXT,
            surface_water NUMERIC,
            population BIGINT
        );
        """,
        """
        CREATE TABLE people (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            height INTEGER,
            mass NUMERIC,
            hair_color TEXT,
            skin_color TEXT,
            eye_color TEXT,
            birth_year TEXT,
            gender TEXT,
            planet_id INTEGER REFERENCES planets(id)
        );
        """,
    ]

    for planet in planets:
        pid = extract_id(planet.get("url"))
        if pid == "NULL":
            continue
        lines.append(
            "INSERT INTO planets (id, name, rotation_period, orbital_period, diameter, climate, gravity, terrain, surface_water, population) VALUES "
            f"({pid}, {sql_str(planet.get('name'), allow_unknown=True)}, {parse_int(planet.get('rotation_period'))}, "
            f"{parse_int(planet.get('orbital_period'))}, {parse_int(planet.get('diameter'))}, "
            f"{sql_str(planet.get('climate'))}, {sql_str(planet.get('gravity'))}, "
            f"{sql_str(planet.get('terrain'))}, {parse_float(planet.get('surface_water'))}, "
            f"{parse_int(planet.get('population'))});"
        )

    for person in people:
        uid = extract_id(person.get("url"))
        if uid == "NULL":
            continue
        lines.append(
            "INSERT INTO people (id, name, height, mass, hair_color, skin_color, eye_color, birth_year, gender, planet_id) VALUES "
            f"({uid}, {sql_str(person.get('name'), allow_unknown=True)}, {parse_int(person.get('height'))}, "
            f"{parse_float(person.get('mass'))}, {sql_str(person.get('hair_color'))}, "
            f"{sql_str(person.get('skin_color'))}, {sql_str(person.get('eye_color'))}, "
            f"{sql_str(person.get('birth_year'))}, {sql_str(person.get('gender'))}, "
            f"{extract_id(person.get('homeworld'))});"
        )

    lines.append("GRANT SELECT ON ALL TABLES IN SCHEMA public TO students;")
    lines.append("COMMIT;")
    return "\n".join(lines)


def main() -> None:
    print("[space_travel] Téléchargement SWAPI (planets + people)...")
    planets = fetch_json(SWAPI_PLANETS_URL)
    people = fetch_json(SWAPI_PEOPLE_URL)
    sql = build_sql(planets, people)

    print(f"[space_travel] Injection dans PostgreSQL ({len(planets)} planètes, {len(people)} personnages)...")
    proc = subprocess.run(
        ["docker", "exec", "-i", PG_CONTAINER, "psql", "-v", "ON_ERROR_STOP=1", "-U", "postgres", "-d", "space_travel"],
        input=sql,
        text=True,
        capture_output=True,
        check=False,
    )
    if proc.returncode != 0:
        print(proc.stderr, file=sys.stderr)
        sys.exit(proc.returncode)
    print("[space_travel] OK.")


if __name__ == "__main__":
    main()
