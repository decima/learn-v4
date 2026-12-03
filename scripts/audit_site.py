#!/usr/bin/env python3
"""Automated quality, link, decommission, UI-chrome, privacy, and tp-infra audit for learn-v4."""

from __future__ import annotations

import pathlib
import posixpath
import py_compile
import re
import sys
import tempfile
import urllib.parse
import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"

PII_PATTERNS = [
    (re.compile(r"h\.larget@gmail\.com", re.I), "Personal email leaked"),
    (re.compile(r"06[\s.]?81[\s.]?79[\s.]?05[\s.]?20"), "Personal phone number leaked"),
    (re.compile(r"\*{4,}2K"), "Partial plaintext password leaked"),
    (re.compile(r"course\.larget\.fr", re.I), "External legacy URL leaked (course.larget.fr)"),
]

LEGACY_MARKER_PATTERNS = [
    (re.compile(r":::"), "Leftover Quarto fenced div ':::'"),
    (re.compile(r"when-format\s*="), "Leftover Quarto 'when-format='"),
    (re.compile(r"when-profile\s*="), "Leftover Quarto 'when-profile='"),
    (re.compile(r"\{=html\}"), "Leftover Pandoc raw '{=html}'"),
    (re.compile(r"\{=typst\}"), "Leftover Pandoc raw '{=typst}'"),
    (re.compile(r"\{\.callout-"), "Leftover Quarto '{.callout-'"),
    (re.compile(r"\{\.column"), "Leftover Quarto '{.column'"),
    (re.compile(r"title-slide-attributes"), "Leftover Reveal.js 'title-slide-attributes'"),
    (re.compile(r"<reveal\b|</reveal>|<reveal/>", re.I), "Leftover legacy '<reveal>' tag"),
    (re.compile(r"<columns\b|</columns>|<column\b|</column>", re.I), "Leftover legacy '<columns>/<column>' tag"),
    (re.compile(r"<hideOnSlides\b|</hideOnSlides>", re.I), "Leftover legacy '<hideOnSlides>' tag"),
    (re.compile(r"\.qmd(?=[#?)\s\"'])", re.I), "Unconverted '.qmd' link"),
    (re.compile(r"\{width="), "Unconverted Pandoc '{width=' attribute"),
    (re.compile(r"\$2\^7\s*=\s*128\$"), "Unconverted raw LaTeX '$2^7 = 128$'"),
    (re.compile(r"<textarea\b", re.I), "Raw '<textarea>' outside code fence"),
    (re.compile(r"</aside>", re.I), "Stray '</aside>' tag"),
]

UI_CHROME_BANS = [
    (re.compile(r"module-meta"), "Decorative 'module-meta' filler"),
    (re.compile(r"@media\s+print", re.I), "Technical jargon '@media print'"),
    (re.compile(r"\bbespoke\b", re.I), "Technical jargon 'Bespoke'"),
    (re.compile(r"Web\s*[·•]\s*PDF\s*[·•]\s*Slides", re.I), "Decorative label 'Web · PDF · Slides'"),
    (re.compile(r"slides\s+projetables", re.I), "Decorative label 'slides projetables'"),
    (re.compile(r"compil[ée]s?\s+depuis\s+une\s+source\s+unique", re.I), "Decorative label 'compilés depuis une source unique'"),
    (re.compile(r"\bquarto\b", re.I), "Legacy tool mention 'Quarto'"),
    (re.compile(r"\btypst\b", re.I), "Legacy tool mention 'Typst'"),
    (re.compile(r"\breveal\.?js\b", re.I), "Legacy tool mention 'Reveal.js'"),
    (re.compile(r"\bdaisyui\b", re.I), "Technical jargon 'DaisyUI'"),
    (re.compile(r"\btailwind", re.I), "Technical jargon 'Tailwind'"),
    (re.compile(r"\btp-infra\b", re.I), "Internal repo directory jargon 'tp-infra' in UI chrome"),
]

FENCE_OPEN_RE = re.compile(r"^[ ]{0,3}(`{3,}|~{3,})(.*)$")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*(?:\{#([A-Za-z0-9_.-]+)\})?\s*$")
EXPLICIT_ID_RE = re.compile(r"\{#([A-Za-z0-9_.-]+)\}")
HTML_ID_RE = re.compile(r"""\bid\s*=\s*(?:"([^"]+)"|'([^']+)')""", re.I)

MD_LINK_RE = re.compile(r"(!?)\[((?:[^\[\]]|\[[^\]]*\])*)\]\(([^)\n]+)\)")
SHORTCODE_ATTR_RE = re.compile(r"""\{\{<[^>]+?(?:src|href)\s*=\s*(?:"([^"]+)"|'([^']+)')[^>]*>\}\}""")
HTML_ATTR_RE = re.compile(r"""<(?:img|a|source|video|iframe|embed)\b[^>]+?(?:src|href)\s*=\s*(?:"([^"]+)"|'([^']+)')""", re.I)


def split_frontmatter(raw_text: str) -> tuple[str | None, dict | None, str, str | None]:
    """Return (fm_raw, fm_dict, body, error_msg)."""
    norm = raw_text.replace("\r\n", "\n")
    if not norm.startswith("---\n"):
        return None, None, norm, "missing YAML frontmatter opening '---'"
    m = re.search(r"\n---(?:\n|$)", norm[3:])
    if not m:
        return None, None, norm, "missing YAML frontmatter closing '---'"
    fm_raw = norm[4 : 3 + m.start()]
    body = norm[3 + m.end() :]
    try:
        data = yaml.safe_load(fm_raw)
    except yaml.YAMLError as exc:
        return fm_raw, None, body, f"invalid YAML frontmatter: {exc}"
    if not isinstance(data, dict):
        return fm_raw, None, body, "YAML frontmatter is not a mapping"
    title = data.get("title")
    if not isinstance(title, str) or not title.strip():
        return fm_raw, data, body, "YAML frontmatter missing non-empty 'title'"
    return fm_raw, data, body, None


def strip_fences(text: str) -> str:
    """Remove CommonMark fenced code blocks (``` or ~~~) while preserving line structure."""
    out: list[str] = []
    in_fence = False
    fence_char = ""
    fence_len = 0

    for line in text.splitlines(keepends=True):
        stripped_nl = line.rstrip("\n")
        if in_fence:
            if re.match(rf"^[ ]{{0,3}}{re.escape(fence_char)}{{{fence_len},}}[ \t]*$", stripped_nl):
                in_fence = False
                fence_char = ""
                fence_len = 0
            continue
        m = FENCE_OPEN_RE.match(stripped_nl)
        if m:
            marker, info = m.group(1), m.group(2)
            if marker[0] == "`" and "`" in info:
                out.append(line)
                continue
            in_fence = True
            fence_char = marker[0]
            fence_len = len(marker)
            continue
        out.append(line)

    return "".join(out)


def strip_inline_code(text: str) -> str:
    """Strip CommonMark inline backtick code spans without crossing blank lines."""
    out: list[str] = []
    i = 0
    n = len(text)
    while i < n:
        if text[i] != "`":
            out.append(text[i])
            i += 1
            continue
        j = i
        while j < n and text[j] == "`":
            j += 1
        tick_len = j - i
        k = j
        matched_end = -1
        while k < n:
            if text[k] == "\n" and k + 1 < n and text[k + 1] == "\n":
                break
            if text[k] == "`":
                m = k
                while m < n and text[m] == "`":
                    m += 1
                if m - k == tick_len:
                    matched_end = m
                    break
                k = m
                continue
            k += 1
        if matched_end != -1:
            out.append(" ")
            i = matched_end
        else:
            out.append(text[i:j])
            i = j
    return "".join(out)


def goldmark_heading_slug(heading_text: str) -> str:
    """Match Hugo/Goldmark autoHeadingIDType='github' slugification."""
    t = re.sub(r"<[^>]+>", "", heading_text)
    t = re.sub(r"!\[([^\]]*)\]\([^)]+\)", r"\1", t)
    t = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", t)
    t = t.replace("`", "").replace("*", "").replace("_", "")
    chars: list[str] = []
    for ch in t.strip().lower():
        if ch == " ":
            chars.append("-")
        elif ch in ("-", "_") or ch.isalnum():
            chars.append(ch)
    return "".join(chars)


def md_to_route(md_path: pathlib.Path) -> str:
    rel = md_path.relative_to(CONTENT).as_posix()
    if rel == "_index.md":
        return "/"
    if rel.endswith("/_index.md"):
        return "/" + rel[: -len("_index.md")]
    if rel.endswith("/index.md"):
        return "/" + rel[: -len("index.md")]
    return "/" + rel[: -len(".md")] + "/"


def collect_anchors(body_no_fences: str) -> set[str]:
    anchors: set[str] = set()
    counts: dict[str, int] = {}
    for line in body_no_fences.splitlines():
        hm = HEADING_RE.match(line)
        if hm:
            explicit = hm.group(3)
            base = explicit.lower() if explicit else goldmark_heading_slug(hm.group(2))
            if base:
                if base not in counts:
                    counts[base] = 0
                    anchors.add(base)
                else:
                    counts[base] += 1
                    anchors.add(f"{base}-{counts[base]}")
    for m in EXPLICIT_ID_RE.finditer(body_no_fences):
        anchors.add(m.group(1).lower())
    for m in HTML_ID_RE.finditer(body_no_fences):
        val = m.group(1) or m.group(2)
        if val:
            anchors.add(val.lower())
    return anchors


def clean_raw_target(raw: str) -> str:
    t = raw.strip()
    if not t:
        return ""
    if t.startswith("<") and ">" in t:
        return t[1 : t.index(">")].strip()
    return t.split()[0].strip()


def audit_decommission() -> list[str]:
    errors: list[str] = []
    legacy_paths = [
        "_quarto.yml",
        "_typst",
        "styles.scss",
        "slides.scss",
        "index.pdf",
        "index.qmd",
        "license.qmd",
        "courses",
        "about",
        "guide",
        "_site",
        ".quarto",
    ]
    for lp in legacy_paths:
        if (ROOT / lp).exists():
            errors.append(f"[DECOMMISSION] Legacy Quarto/Typst path still exists: {lp}")

    excluded_dirs = {".git", "node_modules", "public", "tests"}
    for qmd in sorted(ROOT.rglob("*.qmd")):
        if any(part in excluded_dirs for part in qmd.parts):
            continue
        errors.append(f"[DECOMMISSION] Leftover .qmd file: {qmd.relative_to(ROOT)}")

    required_paths = [
        "hugo.toml",
        "content",
        "themes/simple_learn",
        "assets",
        "resources",
        "fonts",
        "formations/CCI/2/data/data-structures.yml",
        "formations/CCI/2/data/databases.yml",
    ]
    for rp in required_paths:
        if not (ROOT / rp).exists():
            errors.append(f"[REQUIRED] Required path missing: {rp}")

    return errors


def audit_content_md() -> list[str]:
    errors: list[str] = []
    if not CONTENT.exists():
        return ["[CONTENT] content/ directory is missing"]

    md_files = sorted(CONTENT.rglob("*.md"))
    if not md_files:
        return ["[CONTENT] No Markdown files found under content/"]

    parsed_pages: list[tuple[pathlib.Path, dict | None, str, str]] = []
    page_anchors: dict[str, set[str]] = {}
    file_to_route: dict[pathlib.Path, str] = {}

    for md in md_files:
        raw_text = md.read_text(encoding="utf-8", errors="ignore")
        _, fm_data, body, fm_err = split_frontmatter(raw_text)
        rel = md.relative_to(ROOT)
        if fm_err:
            errors.append(f"[FRONTMATTER] {rel}: {fm_err}")

        route = md_to_route(md)
        file_to_route[md] = route
        body_no_fences = strip_fences(body)
        anchors = collect_anchors(body_no_fences)
        page_anchors[route] = anchors

        if fm_data and isinstance(fm_data.get("aliases"), list):
            for alias in fm_data["aliases"]:
                if isinstance(alias, str) and alias.strip():
                    al = alias.strip()
                    if not al.startswith("/"):
                        al = "/" + al
                    page_anchors[al] = anchors
                    if not al.endswith("/"):
                        page_anchors[al + "/"] = anchors

        parsed_pages.append((md, fm_data, raw_text, body_no_fences))

    for md, fm_data, raw_text, body_no_fences in parsed_pages:
        rel = md.relative_to(ROOT)
        self_route = file_to_route[md]

        # PII / legacy URL leaks checked across full raw text
        for pat, desc in PII_PATTERNS:
            if pat.search(raw_text):
                errors.append(f"[PRIVACY] {rel}: {desc}")

        clean_body = strip_inline_code(body_no_fences)

        # Forbidden Quarto/Typst/legacy markers outside code & frontmatter
        for pat, desc in LEGACY_MARKER_PATTERNS:
            if pat.search(clean_body):
                errors.append(f"[MARKER] {rel}: {desc}")

        # Collect all local references (links, images, cover, shortcodes, HTML src/href)
        targets: list[tuple[str, str]] = []
        if fm_data and isinstance(fm_data.get("cover"), str) and fm_data["cover"].strip():
            targets.append(("cover", fm_data["cover"].strip()))

        for m in MD_LINK_RE.finditer(clean_body):
            kind = "image" if m.group(1) == "!" else "link"
            targets.append((kind, clean_raw_target(m.group(3))))

        for m in SHORTCODE_ATTR_RE.finditer(clean_body):
            val = m.group(1) or m.group(2) or ""
            targets.append(("shortcode", clean_raw_target(val)))

        for m in HTML_ATTR_RE.finditer(clean_body):
            val = m.group(1) or m.group(2) or ""
            targets.append(("html", clean_raw_target(val)))

        page_dir_rel = md.parent.relative_to(CONTENT).as_posix()

        for kind, target in targets:
            if not target or target.startswith(("http://", "https://", "mailto:", "tel:", "data:", "javascript:", "{{")):
                continue

            before_frag, has_frag, frag = target.partition("#")
            path_only, _, _ = before_frag.partition("?")

            if not path_only:
                if has_frag and frag:
                    frag_norm = urllib.parse.unquote(frag).lower()
                    if frag_norm not in page_anchors.get(self_route, set()):
                        errors.append(f"[ANCHOR] {rel} ({kind}): broken self-anchor '#{frag}'")
                continue

            if path_only.startswith("/"):
                norm = posixpath.normpath(path_only)
            else:
                joined = path_only if page_dir_rel == "." else f"{page_dir_rel}/{path_only}"
                norm_rel = posixpath.normpath(joined)
                if norm_rel == ".." or norm_rel.startswith("../"):
                    errors.append(f"[LINK] {rel} ({kind}): path escapes content root '{target}'")
                    continue
                norm = "/" if norm_rel == "." else "/" + norm_rel.lstrip("/")

            resolved_route: str | None = None
            resolved = False

            # 1. Static mounts (/assets/, /resources/, /fonts/)
            if norm.startswith(("/assets/", "/resources/", "/fonts/")):
                if (ROOT / norm.lstrip("/")).is_file():
                    resolved = True
            # 2. Content static / bundle files
            if not resolved and norm != "/" and (CONTENT / norm.lstrip("/")).is_file():
                resolved = True
                if norm.endswith(".md"):
                    resolved_route = md_to_route(CONTENT / norm.lstrip("/"))
            # 3. Hugo routes
            if not resolved:
                norm_route = norm if norm.endswith("/") else norm + "/"
                norm_no_slash = norm.rstrip("/")
                if norm_route in page_anchors:
                    resolved = True
                    resolved_route = norm_route
                elif norm in page_anchors:
                    resolved = True
                    resolved_route = norm
                elif norm_no_slash:
                    rel_stem = norm_no_slash.lstrip("/")
                    for cand in (
                        CONTENT / f"{rel_stem}.md",
                        CONTENT / rel_stem / "_index.md",
                        CONTENT / rel_stem / "index.md",
                    ):
                        if cand.is_file():
                            resolved = True
                            resolved_route = md_to_route(cand)
                            break
                    if not resolved and rel_stem.endswith("/polycopie.html"):
                        section_dir = rel_stem[: -len("/polycopie.html")]
                        if (CONTENT / section_dir / "_index.md").is_file() or (ROOT / "public" / rel_stem).is_file():
                            resolved = True

            if not resolved:
                errors.append(f"[BROKEN_{kind.upper()}] {rel}: unresolved local target '{target}' (normalized '{norm}')")
                continue

            if has_frag and frag and resolved_route is not None:
                frag_norm = urllib.parse.unquote(frag).lower()
                if frag_norm not in page_anchors.get(resolved_route, set()):
                    errors.append(f"[ANCHOR] {rel} ({kind}): broken fragment '{target}' on route '{resolved_route}'")

    return errors


def audit_ui_chrome() -> list[str]:
    errors: list[str] = []
    targets: list[pathlib.Path] = []

    hugo_toml = ROOT / "hugo.toml"
    if hugo_toml.is_file():
        targets.append(hugo_toml)

    layouts_dir = ROOT / "themes" / "simple_learn" / "layouts"
    if layouts_dir.exists():
        targets.extend(sorted(layouts_dir.rglob("*.html")))

    for fixed in (
        CONTENT / "_index.md",
        CONTENT / "courses" / "_index.md",
        CONTENT / "courses" / "archives" / "_index.md",
    ):
        if fixed.is_file():
            targets.append(fixed)

    for sub in ("formations", "about", "guide"):
        sub_dir = CONTENT / sub
        if sub_dir.exists():
            targets.extend(sorted(sub_dir.rglob("*.md")))

    data_dir = ROOT / "formations" / "CCI" / "2" / "data"
    if data_dir.exists():
        targets.extend(sorted(data_dir.glob("*.yml")))

    for path in targets:
        rel = path.relative_to(ROOT)
        text = path.read_text(encoding="utf-8", errors="ignore")
        if path.suffix in (".toml", ".yml"):
            for pat, desc in PII_PATTERNS:
                if pat.search(text):
                    errors.append(f"[PRIVACY] {rel}: {desc}")
        if path.suffix == ".html":
            text = re.sub(r"<script\b[^>]*>.*?</script>", "", text, flags=re.I | re.S)
            text = re.sub(r"<style\b[^>]*>.*?</style>", "", text, flags=re.I | re.S)
            text = re.sub(r"\{\{.*?\}\}", "", text, flags=re.S)
        for pat, desc in UI_CHROME_BANS:
            if pat.search(text):
                errors.append(f"[UI_CHROME] {rel}: {desc}")

    return errors


def audit_themes_pii() -> list[str]:
    errors: list[str] = []
    themes_dir = ROOT / "themes"
    if not themes_dir.exists():
        return ["[THEMES] themes/ directory is missing"]

    text_exts = {".html", ".css", ".js", ".ts", ".toml", ".yaml", ".yml", ".md", ".svg", ".txt", ".json"}
    for path in sorted(themes_dir.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in text_exts:
            continue
        rel = path.relative_to(ROOT)
        text = path.read_text(encoding="utf-8", errors="ignore")
        for pat, desc in PII_PATTERNS:
            if pat.search(text):
                errors.append(f"[PRIVACY] {rel}: {desc}")
    return errors


def audit_tp_infra() -> list[str]:
    errors: list[str] = []
    tp_dir = ROOT / "tp-infra"
    if not tp_dir.exists():
        return ["[INFRA] tp-infra/ directory is missing"]
    if not (tp_dir / "docker-compose.yml").is_file():
        errors.append("[INFRA] tp-infra/docker-compose.yml is missing")

    py_files = sorted(p for p in tp_dir.rglob("*.py") if "__pycache__" not in p.parts)
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = pathlib.Path(tmpdir)
        for idx, py in enumerate(py_files):
            rel = py.relative_to(ROOT)
            try:
                py_compile.compile(str(py), cfile=str(tmp_path / f"{idx}.pyc"), doraise=True)
            except py_compile.PyCompileError as exc:
                errors.append(f"[SYNTAX] {rel}: {exc}")

    for path in sorted(tp_dir.rglob("*")):
        if not path.is_file() or "__pycache__" in path.parts:
            continue
        if path.suffix.lower() in {".pyc", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".zip", ".gz", ".tar", ".pdf", ".woff", ".woff2", ".ttf"}:
            continue
        try:
            txt = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        if "18085" in txt:
            errors.append(f"[PORT] {path.relative_to(ROOT)}: leftover port 18085 (should be 8085)")

    return errors


def audit_print_style_templates() -> list[str]:
    errors: list[str] = []
    head_html = ROOT / "themes" / "simple_learn" / "layouts" / "_partials" / "head.html"
    if head_html.is_file():
        head_txt = head_html.read_text(encoding="utf-8", errors="ignore")
        for m in re.finditer(r"<style\b[^>]*>.*?</style>", head_txt, re.I | re.S):
            if "jsonify" in m.group(0):
                errors.append("[PRINT_CSS] themes/simple_learn/layouts/_partials/head.html: jsonify inside <style> emits invalid CSS \\u00XX escapes")
        for line in head_txt.splitlines():
            if "<style" in line and "jsonify" in line:
                errors.append("[PRINT_CSS] themes/simple_learn/layouts/_partials/head.html: jsonify used to build <style> CSS")
                break

    pub_dir = ROOT / "public"
    if pub_dir.is_dir():
        print_style_re = re.compile(r"<style\b[^>]*\bmedia\s*=\s*(?:[\"']print[\"']|print\b)[^>]*>(.*?)</style>", re.I | re.S)
        json_escape_re = re.compile(r"\\u00[0-9a-fA-F]{2}")
        for html_file in sorted(pub_dir.rglob("*.html")):
            txt = html_file.read_text(encoding="utf-8", errors="ignore")
            for m in print_style_re.finditer(txt):
                css_body = m.group(1)
                if json_escape_re.search(css_body):
                    errors.append(f"[PRINT_CSS] {html_file.relative_to(ROOT)}: JSON \\u00XX escape in <style media='print'>: {css_body!r}")
                if "ZgotmplZ" in css_body:
                    errors.append(f"[PRINT_CSS] {html_file.relative_to(ROOT)}: ZgotmplZ in <style media='print'>")
    return errors


def main() -> int:
    errors = (
        audit_decommission()
        + audit_content_md()
        + audit_ui_chrome()
        + audit_themes_pii()
        + audit_print_style_templates()
        + audit_tp_infra()
    )
    if errors:
        print(f"Audit FAILED with {len(errors)} issue(s):")
        for e in errors:
            print("  -", e)
        return 1
    print("Audit PASSED: 0 decommission/content/link/UI-chrome/privacy/tp-infra issues found.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
