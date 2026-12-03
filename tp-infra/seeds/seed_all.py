#!/usr/bin/env python3
"""Orchestrateur de seeding idempotent pour les bases de données des TPs BDD."""

from __future__ import annotations

import argparse
import pathlib
import subprocess
import sys

SEEDS_DIR = pathlib.Path(__file__).resolve().parent

SEEDERS = {
    "space_travel": SEEDS_DIR / "seed_space_travel.py",
    "imdb": SEEDS_DIR / "seed_imdb.py",
    "boardgames": SEEDS_DIR / "seed_elasticsearch_boardgames.py",
    "dnd5e_fr": SEEDS_DIR / "seed_elasticsearch_dnd5e_fr.py",
    "festivals": SEEDS_DIR / "seed_elasticsearch_festivals.py",
    "lego": SEEDS_DIR / "seed_neo4j_lego.py",
    "students": SEEDS_DIR / "seed_neo4j_students.py",
}


def main() -> None:
    parser = argparse.ArgumentParser(description="Peuple les bases de données des TPs BDD.")
    parser.add_argument(
        "--only",
        help=f"Liste séparée par virgules parmi : {', '.join(SEEDERS.keys())}",
        default=",".join(SEEDERS.keys()),
    )
    parser.add_argument("--full", action="store_true", help="Mode catalogue complet (ex: Rebrickable entier)")
    args = parser.parse_args()

    targets = [t.strip() for t in args.only.split(",") if t.strip()]
    for target in targets:
        if target not in SEEDERS:
            print(f"Seeder inconnu : {target}", file=sys.stderr)
            sys.exit(1)

    for target in targets:
        cmd = [sys.executable, "-u", str(SEEDERS[target])]
        if args.full and target == "lego":
            cmd.append("--full")
        print(f"=== Exécution du seeder : {target} ===")
        res = subprocess.run(cmd, check=False)
        if res.returncode != 0:
            print(f"[ERREUR] Le seeder `{target}` a échoué (code {res.returncode}).", file=sys.stderr)
            sys.exit(res.returncode)

    print("=== Tous les seeders ont réussi. ===")


if __name__ == "__main__":
    main()
