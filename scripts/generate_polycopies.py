#!/usr/bin/env python3
"""Generate complete module polycopiés (.qmd -> Typst PDF) directly from source chapters/TPs.

Guarantees zero drift between individual course/TP pages and the full printed booklet.
"""

from __future__ import annotations

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

POLYCOPIES = [
    {
        "output": ROOT / "courses/fr-data-struct/polycopie-structures-de-donnees.qmd",
        "title": "Structures de données — Polycopié complet",
        "subtitle": "Types de données, formats d'échange, structures récursives, TPs et évaluation",
        "base_dir": ROOT / "courses/fr-data-struct",
        "parts": [
            ("Types de données", "1_data_types.qmd"),
            ("Formats de données", "2_formats.qmd"),
            ("Listes, arbres et graphes", "3_list_trees_graphs.qmd"),
            ("TP 1 — Types de données", "exercices/1_tp_data_types.qmd"),
            ("TP 2 — Formats de données", "exercices/2_tp_formats.qmd"),
            ("TP 3 — Listes, arbres et graphes", "exercices/3_tp_list_trees_graphs.qmd"),
            ("Évaluation — Aventure textuelle", "exercices/eval_fr_data_struct.qmd"),
        ],
    },
    {
        "output": ROOT / "courses/fr-databases/polycopie-bases-de-donnees.qmd",
        "title": "Bases de données (SQL & NoSQL) — Polycopié complet",
        "subtitle": "PostgreSQL, Redis, MongoDB, Elasticsearch, Neo4j, Conclusion, TPs et évaluation",
        "base_dir": ROOT / "courses/fr-databases",
        "parts": [
            ("PostgreSQL", "postgresql.qmd"),
            ("Redis", "redis.qmd"),
            ("MongoDB", "mongodb.qmd"),
            ("Elasticsearch", "elasticsearch.qmd"),
            ("Neo4j", "neo4j.qmd"),
            ("Conclusion & ouverture", "conclusion.qmd"),
            ("TP 1 — PostgreSQL", "exercices/1_tp_postgresql.qmd"),
            ("TP 2 — Redis", "exercices/2_tp_redis.qmd"),
            ("TP 3 — MongoDB", "exercices/3_tp_mongodb.qmd"),
            ("TP 4 — Elasticsearch", "exercices/4_tp_elasticsearch.qmd"),
            ("TP 5 — Neo4j", "exercices/5_tp_neo4j.qmd"),
            ("Évaluation — Netflix Viewer", "evaluation.qmd"),
        ],
    },
]

FRONTMATTER_RE = re.compile(r"^---\n.*?\n---\n?", re.DOTALL)
ACTION_BAR_RE = re.compile(r":::\s*\{\.content-visible when-format=\"html\" \.action-bar\}.*?:::\n?", re.DOTALL)


def strip_frontmatter_and_actionbar(text: str) -> str:
    text = FRONTMATTER_RE.sub("", text, count=1)
    text = ACTION_BAR_RE.sub("", text)
    return text.strip()


def shift_headings(text: str) -> str:
    """Shift markdown headings down by 1 level outside fenced code blocks so each chapter is H1."""
    out = []
    in_fence = False
    fence_char = ""
    for line in text.splitlines():
        stripped = line.lstrip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            ch = stripped[:3]
            if not in_fence:
                in_fence = True
                fence_char = ch
            elif stripped.startswith(fence_char):
                in_fence = False
            out.append(line)
            continue
        if not in_fence and re.match(r"^#{1,5}\s+", line):
            out.append("#" + line)
        else:
            out.append(line)
    return "\n".join(out)


def fix_relative_paths(text: str, rel_file: str) -> str:
    """Adjust relative image/asset paths when including files from exercices/."""
    if "/" in rel_file:
        # From exercices/ file: ../images/ -> images/, ../../../resources/ -> ../../resources/
        text = text.replace("](../images/", "](images/")
        text = text.replace('src="../images/', 'src="images/')
        text = text.replace("](../../../resources/", "](../../resources/")
        text = text.replace("](../../../assets/", "](../../assets/")
    return text


def build_polycopie(spec: dict) -> None:
    chunks = [
        f"""---
title: "{spec['title']}"
subtitle: "{spec['subtitle']}"
author: "Henri Larget — v4.h91.co"
date: "2026"
format:
  typst:
    toc: true
    toc-depth: 2
    section-numbering: 1.1.1
---
"""
    ]
    for idx, (chapter_title, rel_file) in enumerate(spec["parts"]):
        src_path = spec["base_dir"] / rel_file
        if not src_path.exists():
            print(f"WARN: missing {src_path}", file=sys.stderr)
            continue
        body = src_path.read_text(encoding="utf-8")
        body = strip_frontmatter_and_actionbar(body)
        body = fix_relative_paths(body, rel_file)
        body = shift_headings(body)
        if idx > 0:
            chunks.append("\n{{< pagebreak >}}\n")
        chunks.append(f"\n# {chapter_title}\n\n{body}\n")

    spec["output"].write_text("\n".join(chunks), encoding="utf-8")
    print(f"Generated polycopié: {spec['output'].relative_to(ROOT)}")


def main() -> int:
    for spec in POLYCOPIES:
        build_polycopie(spec)
    return 0


if __name__ == "__main__":
    sys.exit(main())
