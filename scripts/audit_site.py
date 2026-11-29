#!/usr/bin/env python3
"""Automated quality & privacy audit for learn-v4 Quarto sources and tp-infra."""

from __future__ import annotations

import pathlib
import py_compile
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

FORBIDDEN_PATTERNS = [
    (re.compile(r"<reveal\b|<reveal/>", re.I), "Leftover Hugo <reveal> tag"),
    (re.compile(r"<columns\b|<column\b", re.I), "Leftover Hugo <columns>/<column> tag"),
    (re.compile(r"<hideOnSlides\b", re.I), "Leftover Hugo <hideOnSlides> tag"),
    (re.compile(r"h\.larget@gmail\.com", re.I), "Personal email leaked"),
    (re.compile(r"\*{4,}2K"), "Partial plaintext password leaked"),
    (re.compile(r"https?://course\.larget\.fr/"), "External legacy image URL (course.larget.fr)"),
]

IMG_MD_RE = re.compile(r"!\[[^\]]*\]\(([^)]+)\)")


def audit_qmd_files() -> list[str]:
    errors: list[str] = []
    qmd_files = [
        p for p in ROOT.rglob("*.qmd")
        if "_site" not in p.parts and ".quarto" not in p.parts and "tp-infra" not in p.parts
    ]
    for qmd in sorted(qmd_files):
        rel = qmd.relative_to(ROOT)
        text = qmd.read_text(encoding="utf-8", errors="ignore")
        for pat, desc in FORBIDDEN_PATTERNS:
            if pat.search(text):
                errors.append(f"[CONTENT] {rel}: {desc}")
        # Strip fenced code blocks and inline code spans before checking image links
        clean_text = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
        clean_text = re.sub(r"`[^`\n]+`", "", clean_text)
        # Check local relative images exist
        for m in IMG_MD_RE.finditer(clean_text):
            target = m.group(1).strip().split()[0].strip("<>")
            if target.startswith(("http://", "https://", "data:", "#")):
                continue
            if target.startswith("/"):
                img_path = ROOT / target.lstrip("/")
            else:
                img_path = (qmd.parent / target).resolve()
            if not img_path.exists():
                errors.append(f"[IMAGE] {rel}: missing image '{target}'")
    return errors


def audit_tp_infra() -> list[str]:
    errors: list[str] = []
    tp_dir = ROOT / "tp-infra"
    if not tp_dir.exists():
        return ["[INFRA] tp-infra/ directory is missing"]
    for py in sorted(tp_dir.rglob("*.py")):
        rel = py.relative_to(ROOT)
        try:
            py_compile.compile(str(py), doraise=True)
        except py_compile.PyCompileError as e:
            errors.append(f"[SYNTAX] {rel}: {e}")
        txt = py.read_text(encoding="utf-8", errors="ignore")
        if "18085" in txt:
            errors.append(f"[PORT] {rel}: leftover port 18085 (should be 8085)")
    return errors


def main() -> int:
    errors = audit_qmd_files() + audit_tp_infra()
    if errors:
        print(f"Audit FAILED with {len(errors)} issue(s):")
        for e in errors:
            print("  -", e)
        return 1
    print("Audit PASSED: 0 content/privacy/image/tp-infra issues found.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
