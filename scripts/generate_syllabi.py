#!/usr/bin/env python3
"""Generate Qualiopi-compliant syllabus Hugo Markdown files from YAML data."""

from __future__ import annotations

import html
import pathlib
import re
import sys
import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "formations" / "CCI" / "2" / "data"
OUT_DIR = ROOT / "content" / "formations" / "CCI" / "2"

METHOD_BADGE = {
    "Présentation": "badge-primary",
    "Travaux Pratiques": "badge-success",
    "Échange": "badge-neutral",
    "Questionnaire": "badge-info",
    "Évaluation": "badge-warning",
}

POLYCOPIE_URLS = {
    "data-structures": "/courses/fr-data-struct/polycopie.html",
    "databases": "/courses/fr-databases/polycopie.html",
}


def to_hugo_url(href: str) -> str:
    """Convert legacy HTML/Markdown relative hrefs in YAML data to clean Hugo routes."""
    if not href or href.startswith(("http://", "https://", "/", "#")):
        return href
    path, sep, fragment = href.partition("#")
    cleaned = re.sub(r"^(?:\.\./)+", "", path)
    cleaned = re.sub(r"(?:index)?\.(?:html|md)$", "", cleaned)
    cleaned = cleaned.strip("/")
    base = f"/{cleaned}/" if cleaned else "/"
    return f"{base}#{fragment}" if sep else base


def format_inline_code(escaped_text: str) -> str:
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped_text)


def build_syllabus_html(d: dict, stem: str) -> str:
    q = d["qualiopi"]
    module_url = to_hugo_url(d["module_link"])
    polycopie_url = POLYCOPIE_URLS.get(stem, module_url)
    accessibility_html = format_inline_code(html.escape(q["accessibility"]))
    objectives_li = "".join(f"<li>{html.escape(o)}</li>" for o in q["objectives"])

    rows_html: list[str] = []
    for s in d["sessions"]:
        n = len(s["rows"])
        obj_bullets = "".join(f"<li>{html.escape(i)}</li>" for i in s["objective_items"])
        obj_cell = (
            f"<strong>{html.escape(s['objective_title'])}</strong>"
            f"<ul class=\"list-disc pl-4 mt-1 mb-0 space-y-0.5 text-xs\">{obj_bullets}</ul>"
        )
        for idx, r in enumerate(s["rows"]):
            badge_cls = METHOD_BADGE.get(r["method"], "badge-neutral")
            mat = html.escape(r["material_label"])
            if r["material_href"]:
                href = to_hugo_url(r["material_href"])
                target = ' target="_blank" rel="noopener noreferrer"' if href.startswith("http") else ""
                mat = f'<a href="{html.escape(href)}" class="link link-primary"{target}>{mat}</a>'
            tr = ["  <tr>"]
            if idx == 0:
                tr.append(
                    f'    <td rowspan="{n}" class="text-center font-bold align-middle whitespace-nowrap">'
                    f'{html.escape(s["day"])}<br><span class="text-xs font-normal opacity-70">{html.escape(s["duration"])}</span></td>'
                )
                tr.append(f'    <td rowspan="{n}" class="align-middle">{obj_cell}</td>')
            tr.append(f'    <td>{html.escape(r["content"])}</td>')
            tr.append(f'    <td class="text-center whitespace-nowrap font-mono text-xs">{html.escape(r["duration"])}</td>')
            tr.append(f'    <td>{mat}</td>')
            tr.append(f'    <td class="text-center"><span class="badge badge-sm whitespace-nowrap {badge_cls}">{html.escape(r["method"])}</span></td>')
            tr.append("  </tr>")
            rows_html.append("\n".join(tr))

    res_url = html.escape(d["resources_url"])
    res_label = html.escape(d["resources_url"].replace("https://", ""))

    # Keep zero blank lines and max 2-space indent so Goldmark renders raw HTML directly (never <pre><code>).
    return f"""<div class="flex flex-wrap gap-2 mb-5 not-prose print:hidden">
  <a href="{html.escape(module_url)}" class="btn btn-outline btn-primary btn-sm">{html.escape(d['module_label'])}</a>
  <a href="{html.escape(polycopie_url)}" class="btn btn-outline btn-sm">📚 Polycopié complet</a>
  <a href="/formations/CCI/2/" class="btn btn-ghost btn-sm">📋 Tous les déroulés</a>
</div>

<div class="qualiopi-box not-prose">
  <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 print:grid-cols-4 gap-3 text-sm">
    <div><span class="text-xs opacity-70 block">Formateur</span><strong>{html.escape(d['trainer'])}</strong></div>
    <div><span class="text-xs opacity-70 block">Formation</span><strong>{html.escape(d['formation'])} ({html.escape(d['year'])})</strong></div>
    <div><span class="text-xs opacity-70 block">Volume horaire</span><strong>{html.escape(d['duration'])}</strong></div>
    <div><span class="text-xs opacity-70 block">Évaluation</span><strong>{html.escape(d['evaluation'])}</strong></div>
  </div>
  <hr class="my-3 border-base-300">
  <div class="grid grid-cols-1 md:grid-cols-2 print:grid-cols-2 gap-3 text-xs leading-relaxed">
    <div>
      <p class="mb-1"><strong>Public visé :</strong> {html.escape(q['public'])}</p>
      <p class="mb-1"><strong>Prérequis :</strong> {html.escape(q['prerequisites'])}</p>
      <p class="mb-0"><strong>Accessibilité :</strong> {accessibility_html}</p>
    </div>
    <div>
      <p class="mb-1"><strong>Méthodes pédagogiques :</strong> {html.escape(q['methods'])}</p>
      <p class="mb-1"><strong>Modalités d'évaluation &amp; suivi :</strong> {html.escape(q['assessment'])}</p>
      <p class="mb-0"><strong>Ressources en ligne :</strong> <a href="{res_url}" class="link link-primary" target="_blank" rel="noopener noreferrer">{res_label}</a></p>
    </div>
  </div>
  <div class="mt-3 text-xs">
    <strong>Objectifs pédagogiques opérationnels (Qualiopi) :</strong>
    <ul class="list-disc pl-5 mt-1 mb-0 space-y-0.5">{objectives_li}</ul>
  </div>
</div>

## Déroulé détaillé des séances

<div class="overflow-x-auto print:overflow-visible not-prose">
<table class="table table-xs w-full border border-base-300 [&_th]:border [&_td]:border [&_th]:border-base-300 [&_td]:border-base-300">
  <thead>
    <tr class="bg-base-200">
      <th class="text-center">Jour</th>
      <th>Objectifs de la journée</th>
      <th>Séquence &amp; contenu</th>
      <th class="text-center">Durée</th>
      <th>Support / Ressource</th>
      <th class="text-center">Méthode</th>
    </tr>
  </thead>
  <tbody>
{chr(10).join(rows_html)}
  </tbody>
</table>
</div>
"""


def render_syllabus(yml_path: pathlib.Path) -> pathlib.Path:
    data = yaml.safe_load(yml_path.read_text(encoding="utf-8"))
    stem = yml_path.stem
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUT_DIR / f"{stem}.md"
    weight = 10 if stem == "data-structures" else 20
    content = f"""---
title: "{data['title']}"
subtitle: "Déroulé pédagogique Qualiopi — {data['formation']} · {data['duration']}"
type: "syllabus"
weight: {weight}
toc: false
slides: false
printLayout: "landscape"
---

{build_syllabus_html(data, stem)}
"""
    out_path.write_text(content.lstrip(), encoding="utf-8")
    return out_path


def main() -> int:
    if not DATA_DIR.exists():
        return 0
    for yml in sorted(DATA_DIR.glob("*.yml")):
        out = render_syllabus(yml)
        print(f"Generated syllabus: {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
