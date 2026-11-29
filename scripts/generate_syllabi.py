#!/usr/bin/env python3
"""Generate Qualiopi-compliant syllabus .qmd files (HTML + Typst A4 Landscape) from YAML data."""

from __future__ import annotations

import html
import pathlib
import sys
import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "formations" / "CCI" / "2" / "data"
OUT_DIR = ROOT / "formations" / "CCI" / "2"

METHOD_BADGE_HTML = {
    "Présentation": "bg-primary",
    "Travaux Pratiques": "bg-success",
    "Échange": "bg-secondary",
    "Questionnaire": "bg-info text-dark",
    "Évaluation": "bg-warning text-dark",
}

METHOD_BADGE_TYPST = {
    "Présentation": ('rgb("#dbeafe")', 'rgb("#1e40af")'),
    "Travaux Pratiques": ('rgb("#dcfce7")', 'rgb("#166534")'),
    "Échange": ('rgb("#f1f5f9")', 'rgb("#334155")'),
    "Questionnaire": ('rgb("#e0f2fe")', 'rgb("#0369a1")'),
    "Évaluation": ('rgb("#fef3c7")', 'rgb("#92400e")'),
}


def typst_escape(text: str) -> str:
    return (
        text.replace("\\", "\\\\")
        .replace("#", "\\#")
        .replace("$", "\\$")
        .replace("@", "\\@")
        .replace("<", "\\<")
        .replace(">", "\\>")
        .replace("*", "\\*")
        .replace("_", "\\_")
    )


def build_html_section(d: dict) -> str:
    q = d["qualiopi"]
    objectives_li = "\n".join(f"  <li>{html.escape(o)}</li>" for o in q["objectives"])

    rows_html = []
    for s in d["sessions"]:
        n = len(s["rows"])
        obj_bullets = "".join(f"<li>{html.escape(i)}</li>" for i in s["objective_items"])
        obj_cell = f"<strong>{html.escape(s['objective_title'])}</strong><ul class='mb-0 ps-3 small'>{obj_bullets}</ul>"
        for idx, r in enumerate(s["rows"]):
            badge_cls = METHOD_BADGE_HTML.get(r["method"], "bg-secondary")
            mat = html.escape(r["material_label"])
            if r["material_href"]:
                target = ' target="_blank" rel="noopener"' if r["material_href"].startswith("http") else ""
                mat = f'<a href="{html.escape(r["material_href"])}"{target}>{mat}</a>'
            tr = ["    <tr>"]
            if idx == 0:
                tr.append(
                    f'      <td rowspan="{n}" class="text-center fw-bold align-middle">'
                    f'{html.escape(s["day"])}<br><small class="text-muted">{html.escape(s["duration"])}</small></td>'
                )
                tr.append(f'      <td rowspan="{n}" class="align-middle">{obj_cell}</td>')
            tr.append(f'      <td>{html.escape(r["content"])}</td>')
            tr.append(f'      <td class="text-center text-nowrap font-monospace small">{html.escape(r["duration"])}</td>')
            tr.append(f'      <td>{mat}</td>')
            tr.append(f'      <td class="text-center"><span class="badge {badge_cls}">{html.escape(r["method"])}</span></td>')
            tr.append("    </tr>")
            rows_html.append("\n".join(tr))

    return f"""
:::: {{.content-visible when-format="html"}}

```{{=html}}
<div class="qualiopi-box">
<div class="row g-3">
  <div class="col-md-3"><strong>Formateur</strong><br>{html.escape(d['trainer'])}</div>
  <div class="col-md-3"><strong>Formation</strong><br>{html.escape(d['formation'])} ({html.escape(d['year'])})</div>
  <div class="col-md-3"><strong>Volume horaire</strong><br>{html.escape(d['duration'])}</div>
  <div class="col-md-3"><strong>Évaluation</strong><br>{html.escape(d['evaluation'])}</div>
</div>
<hr class="my-2">
<div class="row g-3 small">
  <div class="col-md-6">
    <strong>Public visé :</strong> {html.escape(q['public'])}<br>
    <strong>Prérequis :</strong> {html.escape(q['prerequisites'])}<br>
    <strong>Accessibilité :</strong> {html.escape(q['accessibility'])}
  </div>
  <div class="col-md-6">
    <strong>Méthodes pédagogiques :</strong> {html.escape(q['methods'])}<br>
    <strong>Modalités d'évaluation &amp; suivi :</strong> {html.escape(q['assessment'])}
  </div>
</div>
<div class="mt-2 small">
  <strong>Objectifs pédagogiques opérationnels (Qualiopi) :</strong>
  <ul class="mb-0 mt-1">
{objectives_li}
  </ul>
</div>
</div>

<h3>Déroulé détaillé des séances</h3>

<table class="table table-bordered table-sm align-middle">
  <thead class="table-light">
    <tr>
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
```

::::
"""


def build_typst_section(d: dict) -> str:
    q = d["qualiopi"]
    obj_lines = " · ".join(typst_escape(o) for o in q["objectives"])

    typst_rows = []
    for s in d["sessions"]:
        n = len(s["rows"])
        obj_bullets = "\n".join(f"- {typst_escape(i)}" for i in s["objective_items"])
        for idx, r in enumerate(s["rows"]):
            bg, fg = METHOD_BADGE_TYPST.get(r["method"], ('rgb("#f1f5f9")', 'rgb("#334155")'))
            badge = f'box(fill: {bg}, inset: (x: 4pt, y: 2pt), radius: 3pt, text(size: 6.8pt, weight: "semibold", fill: {fg})[{typst_escape(r["method"])}])'
            if idx == 0:
                typst_rows.append(
                    f'  table.cell(rowspan: {n}, align: center + horizon, fill: rgb("#eef2ff"))[*'
                    f'{typst_escape(s["day"])}* \\ #text(size: 7pt, fill: rgb("#475569"))[{typst_escape(s["duration"])}]],'
                )
                typst_rows.append(
                    f'  table.cell(rowspan: {n}, align: left + horizon)[*{typst_escape(s["objective_title"])}* \\ #text(size: 7.2pt)[{obj_bullets}]],'
                )
            typst_rows.append(f'  [{typst_escape(r["content"])}],')
            typst_rows.append(f'  align(center)[#text(font: ("IBM Plex Mono", "DejaVu Sans Mono"), size: 7.2pt)[{typst_escape(r["duration"])}]],')
            typst_rows.append(f'  [#text(size: 7.3pt)[{typst_escape(r["material_label"])}]],')
            typst_rows.append(f'  align(center)[#{badge}],')

    return f"""
```{{=typst}}
#block(
  width: 100%,
  fill: rgb("#eef2ff"),
  stroke: 0.75pt + rgb("#c7d2fe"),
  radius: 5pt,
  inset: (x: 10pt, y: 6pt),
)[
  #grid(
    columns: (1fr, 1.1fr, 1.4fr, 1fr),
    column-gutter: 8pt,
    [#text(size: 7pt, fill: rgb("#475569"))[Formateur] \\ *{typst_escape(d['trainer'])}*],
    [#text(size: 7pt, fill: rgb("#475569"))[Volume horaire] \\ *{typst_escape(d['duration'])}*],
    [#text(size: 7pt, fill: rgb("#475569"))[Évaluation] \\ *{typst_escape(d['evaluation'])}*],
    [#text(size: 7pt, fill: rgb("#475569"))[Ressources en ligne] \\ #link("{d['resources_url']}")[#text(weight: "bold", fill: rgb("#4338ca"))[{d['resources_url'].replace('https://', '')}]]],
  )
  #v(2pt)
  #line(length: 100%, stroke: 0.4pt + rgb("#c7d2fe"))
  #v(2pt)
  #text(size: 6.9pt)[
    *Public & Prérequis :* {typst_escape(q['public'])} {typst_escape(q['prerequisites'])} \\
    *Objectifs opérationnels :* {obj_lines} \\
    *Méthodes & Suivi Qualiopi :* {typst_escape(q['methods'])} {typst_escape(q['assessment'])}
  ]
]

#v(5pt)

#set table(
  stroke: 0.45pt + rgb("#cbd5e1"),
  inset: (x: 4.5pt, y: 3.2pt),
  align: left + horizon,
)
#show table: set text(size: 7.5pt, hyphenate: false)

#table(
  columns: (6.5%, 22.5%, 34%, 6.5%, 18.5%, 12%),
  fill: (_, y) => if y == 0 {{ rgb("#312e81") }} else if calc.odd(y) {{ white }} else {{ rgb("#f8fafc") }},
  table.header(
    align(center)[#text(fill: white, weight: "bold")[Jour]],
    [#text(fill: white, weight: "bold")[Objectifs de la journée]],
    [#text(fill: white, weight: "bold")[Séquence & contenu]],
    align(center)[#text(fill: white, weight: "bold")[Durée]],
    [#text(fill: white, weight: "bold")[Support / Ressource]],
    align(center)[#text(fill: white, weight: "bold")[Méthode]],
  ),
{chr(10).join(typst_rows)}
)
```
"""


def render_syllabus(yml_path: pathlib.Path) -> pathlib.Path:
    data = yaml.safe_load(yml_path.read_text(encoding="utf-8"))
    out_path = OUT_DIR / f"{yml_path.stem}.qmd"
    content = f"""---
title: "{data['title']}"
subtitle: "Déroulé pédagogique Qualiopi — {data['formation']} ({data['duration']})"
format:
  html:
    toc: false
  typst:
    papersize: a4
    toc: false
    number-sections: false
    section-numbering: ""
    include-in-header: ../../../_typst/syllabus-landscape.typ
    title-block-style: none
---

::: {{.content-visible when-format="html" .action-bar}}
[📄 Télécharger le déroulé Qualiopi (PDF A4 Paysage)]({data['pdf_filename']}){{.btn .btn-primary .btn-sm}} [{data['module_label']}]({data['module_link']}){{.btn .btn-outline-secondary .btn-sm}} [📋 Tous les déroulés](../../index.qmd){{.btn .btn-outline-secondary .btn-sm}}
:::
{build_html_section(data)}
{build_typst_section(data)}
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
