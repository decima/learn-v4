#!/usr/bin/env python3
"""Crée les bases Neo4j personnelles : formateur + etu1..etuN (N = STUDENT_COUNT)."""

from __future__ import annotations

import os

from seed_neo4j_lego import cypher

TEACHER_ACCOUNT = os.environ.get("TEACHER_ACCOUNT", "decima")
STUDENT_COUNT = int(os.environ.get("STUDENT_COUNT", "15"))


def account_names() -> list[str]:
    return [TEACHER_ACCOUNT, *(f"etu{number}" for number in range(1, STUDENT_COUNT + 1))]


def main() -> None:
    for name in account_names():
        cypher("system", [{"statement": f"CREATE DATABASE `{name}` IF NOT EXISTS"}])
        print(f"[students] Base `{name}` prête.")


if __name__ == "__main__":
    main()
