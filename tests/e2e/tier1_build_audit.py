"""Tier 1: Build, Audit, Decommission, Config, tp-infra, and public/ Artifact Hygiene Tests."""

from __future__ import annotations

import html.parser
import os
import pathlib
import py_compile
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import urllib.parse
import zipfile

import yaml

THIS_DIR = pathlib.Path(__file__).resolve().parent
if str(THIS_DIR) not in sys.path:
    sys.path.insert(0, str(THIS_DIR))

import manifest  # noqa: E402


SCRIPT_STYLE_RE = re.compile(
    r"<(script|style)\b[^>]*>.*?</\1>", re.IGNORECASE | re.DOTALL
)
PRINT_STYLE_RE = re.compile(
    r"<style\b[^>]*\bmedia\s*=\s*(?:[\"']print[\"']|print\b)[^>]*>(.*?)</style>",
    re.IGNORECASE | re.DOTALL,
)
JSON_U00_ESCAPE_RE = re.compile(r"\\u00[0-9a-fA-F]{2}")
PRE_RE = re.compile(r"<pre\b[^>]*>.*?</pre>", re.IGNORECASE | re.DOTALL)
ARTICLE_TAG_RE = re.compile(r"<(/?)article\b[^>]*>", re.IGNORECASE)
ARTICLE_OR_ASIDE_TAG_RE = re.compile(r"<(/?)(article|aside)\b[^>]*>", re.IGNORECASE)
ASIDE_TAG_RE = re.compile(r"<(/?)aside\b[^>]*>", re.IGNORECASE)
HTML_LANG_RE = re.compile(
    r"<html\b[^>]*\blang\s*=\s*(?:[\"']([^\"']+)[\"']|([^\s>]+))", re.IGNORECASE
)
PDF_HREF_RE = re.compile(
    r'href\s*=\s*(?:["\']([^"\'#?]+\.pdf)(?:[?#][^"\']*)?["\']|([^\s>"\'#?]+\.pdf)(?:[?#][^\s>"\']*)?(?=[\s>]))',
    re.IGNORECASE,
)
SLIDE_TRIGGER_RE = re.compile(
    r'startPresentation\s*\(|data-slides-trigger|data-action\s*=\s*(?:["\']slides["\']|slides(?=[\s>]))',
    re.IGNORECASE,
)
PRESENTATION_CLASS_RE = re.compile(
    r'''\bclass\s*=\s*(?:["'](?:[^"'>]*\s)?presentation(?:\s[^"'>]*)?["']|presentation(?=[\s>]))''',
    re.IGNORECASE,
)


def strip_scripts_and_styles(html_text: str) -> str:
    return SCRIPT_STYLE_RE.sub("", html_text)


def _check_aside_balance(fragment: str) -> str | None:
    depth = 0
    for m in ASIDE_TAG_RE.finditer(fragment):
        if not m.group(1):
            depth += 1
        else:
            if depth == 0:
                return "Stray </aside> closing tag in prose"
            depth -= 1
    if depth != 0:
        return f"Unclosed <aside> tag ({depth} unclosed)"
    return None


def _extract_top_level_articles(fragment: str) -> list[str]:
    """Extract inner HTML of each top-level <article>...</article> using depth tracking."""
    blocks: list[str] = []
    depth = 0
    content_start = -1
    for m in ARTICLE_TAG_RE.finditer(fragment):
        is_close = bool(m.group(1))
        if not is_close:
            if depth == 0:
                content_start = m.end()
            depth += 1
        elif depth > 0:
            depth -= 1
            if depth == 0 and content_start != -1:
                blocks.append(fragment[content_start:m.start()])
                content_start = -1
    if depth > 0 and content_start != -1:
        blocks.append(fragment[content_start:])
    return blocks


def _check_article_aside_balance(fragment: str) -> str | None:
    """Check <aside> balance inside every <article> level (handling nested <article class='presentation'>)."""
    art_aside_stack: list[int] = []
    for m in ARTICLE_OR_ASIDE_TAG_RE.finditer(fragment):
        is_close = bool(m.group(1))
        tag = m.group(2).lower()
        if tag == "article":
            if not is_close:
                art_aside_stack.append(0)
            elif art_aside_stack:
                d = art_aside_stack.pop()
                if d != 0:
                    return f"Unclosed <aside> tag ({d} unclosed) inside <article>"
        elif tag == "aside" and art_aside_stack:
            if not is_close:
                art_aside_stack[-1] += 1
            else:
                if art_aside_stack[-1] == 0:
                    return "Stray </aside> closing tag in prose inside <article>"
                art_aside_stack[-1] -= 1
    for d in art_aside_stack:
        if d != 0:
            return f"Unclosed <aside> tag ({d} unclosed) inside <article>"
    return None


_UI_VOID_TAGS: frozenset[str] = frozenset({
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
})
_UI_BLOCK_TAGS: frozenset[str] = frozenset({
    "p", "div", "article", "aside", "main", "section", "header", "footer", "nav",
    "h1", "h2", "h3", "h4", "h5", "h6",
    "ul", "ol", "li", "dl", "dt", "dd",
    "table", "thead", "tbody", "tfoot", "tr", "td", "th", "caption",
    "blockquote", "pre", "figure", "figcaption", "details", "summary",
    "br", "hr", "dialog",
})
# Inline UI/control tags that separate adjacent badges/links/buttons in minified HTML
# (keeping typographic inline tags like sup, sub, strong, em, b, i, code unseparated).
_UI_SEPARATOR_TAGS: frozenset[str] = _UI_BLOCK_TAGS | frozenset({
    "span", "a", "button", "label", "option", "select",
})
_UI_CHROME_TAGS: frozenset[str] = frozenset({"title", "header", "footer", "nav", "aside", "button"})
_UI_CHROME_CLASSES: frozenset[str] = frozenset({
    "action-bar", "hero-banner", "module-cards", "module-card",
    "module-meta", "discord-corner-card", "badge",
})
_META_DESC_KEYS: frozenset[str] = frozenset({
    "description", "og:description", "twitter:description", "og:title", "twitter:title",
})


class _UIJargonInspector(html.parser.HTMLParser):
    """Collects visible non-<pre> text and student-facing UI chrome/meta text."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._skip_depth = 0
        self._ui_depth = 0
        self._pres_depth = 0
        self._button_depth = 0
        # Stack items: (tag, is_ui, is_pres, is_button)
        self._tag_stack: list[tuple[str, bool, bool, bool]] = []
        self.visible_parts: list[str] = []
        self.ui_parts: list[str] = []
        self.meta_texts: list[str] = []

    def _ui_active(self) -> bool:
        return (self._ui_depth > 0 and self._pres_depth == 0) or self._button_depth > 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        attr_map = {k.lower(): (v if v is not None else "") for k, v in attrs}

        if t in {"script", "style", "pre"}:
            self._skip_depth += 1

        if t == "meta":
            meta_key = (attr_map.get("name") or attr_map.get("property") or "").lower()
            if meta_key in _META_DESC_KEYS and attr_map.get("content"):
                self.meta_texts.append(attr_map["content"])

        cls_tokens = set(attr_map.get("class", "").lower().split())
        is_pres = t == "article" and "presentation" in cls_tokens
        is_ui = (t in _UI_CHROME_TAGS) or bool(cls_tokens & _UI_CHROME_CLASSES)
        is_btn = t == "button"
        if t not in _UI_VOID_TAGS:
            self._tag_stack.append((t, is_ui, is_pres, is_btn))
            if is_ui:
                self._ui_depth += 1
            if is_pres:
                self._pres_depth += 1
            if is_btn:
                self._button_depth += 1

        if self._skip_depth == 0:
            if t in _UI_SEPARATOR_TAGS:
                self.visible_parts.append(" ")
                if self._ui_active():
                    self.ui_parts.append(" ")
            if self._ui_active():
                for ak in ("aria-label", "title", "alt"):
                    val = attr_map.get(ak, "").strip()
                    if val:
                        self.ui_parts.extend((" ", val, " "))

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t in {"script", "style", "pre"} and self._skip_depth > 0:
            self._skip_depth -= 1

        if self._skip_depth == 0 and t in _UI_SEPARATOR_TAGS:
            self.visible_parts.append(" ")
            if self._ui_active():
                self.ui_parts.append(" ")

        for idx in range(len(self._tag_stack) - 1, -1, -1):
            if self._tag_stack[idx][0] == t:
                popped = self._tag_stack[idx:]
                del self._tag_stack[idx:]
                for _, was_ui, was_pres, was_btn in popped:
                    if was_ui and self._ui_depth > 0:
                        self._ui_depth -= 1
                    if was_pres and self._pres_depth > 0:
                        self._pres_depth -= 1
                    if was_btn and self._button_depth > 0:
                        self._button_depth -= 1
                break

    def handle_data(self, data: str) -> None:
        if self._skip_depth == 0:
            self.visible_parts.append(data)
            if self._ui_active():
                self.ui_parts.append(data)


def _is_course_content_label(rel_label: str) -> bool:
    norm = "/" + rel_label.strip("/")
    if norm.endswith("/index.html"):
        norm = norm[:-10] or "/"
    elif norm == "/index.html":
        norm = "/"
    return norm.startswith("/courses/fr-") or norm.startswith("/courses/archives/")


def scan_ui_jargon_and_filler(html_text: str, rel_label: str) -> list[str]:
    """Detect technical stack jargon or decorative filler labels in student-facing UI/content."""
    inspector = _UIJargonInspector()
    inspector.feed(html_text)
    inspector.close()

    visible_text = " ".join("".join(inspector.visible_parts).split())
    ui_text = " ".join("".join(inspector.ui_parts + [" "] + inspector.meta_texts).split())

    found: list[str] = []
    seen_descs: set[str] = set()

    for pattern, desc in manifest.UI_GLOBAL_JARGON_PATTERNS:
        if pattern.search(visible_text) and desc not in seen_descs:
            seen_descs.add(desc)
            found.append(f"{rel_label}: {desc}")

    for pattern, desc in manifest.UI_CHROME_STACK_JARGON_PATTERNS:
        if pattern.search(ui_text) and desc not in seen_descs:
            seen_descs.add(desc)
            found.append(f"{rel_label}: {desc} in UI chrome/meta")

    if not _is_course_content_label(rel_label):
        for pattern, desc in manifest.UI_CHROME_STACK_JARGON_PATTERNS:
            if pattern.search(visible_text) and desc not in seen_descs:
                seen_descs.add(desc)
                found.append(f"{rel_label}: {desc} on student-facing page")

    return found


def scan_html_hygiene(html_text: str, rel_label: str) -> list[str]:
    """Return list of hygiene/privacy/dead-PDF/UI-jargon violations for a rendered HTML string."""
    violations: list[str] = []
    body_text = strip_scripts_and_styles(html_text)
    body_no_pre = PRE_RE.sub("", body_text)
    for pattern, desc in manifest.BANNED_HTML_PATTERNS:
        desc_l = desc.lower()
        if "leaked" in desc_l or "legacy" in desc_l:
            target = html_text
        elif "quarto" in desc_l or "pandoc" in desc_l or "shortcode" in desc_l:
            target = body_no_pre
        else:
            target = body_text
        if pattern.search(target):
            violations.append(f"{rel_label}: {desc}")

    aside_err = _check_aside_balance(body_no_pre)
    if aside_err:
        violations.append(f"{rel_label}: {aside_err}")
    else:
        art_err = _check_article_aside_balance(body_no_pre)
        if art_err:
            violations.append(f"{rel_label}: {art_err}")

    lang_m = HTML_LANG_RE.search(html_text)
    if lang_m:
        lang_raw = lang_m.group(1) or lang_m.group(2) or ""
        lang_val = lang_raw.lower()
        if lang_val.startswith("en"):
            violations.append(f"{rel_label}: <html lang='{lang_raw}'> must be French (fr-FR), not English")

    for pdf_m in PDF_HREF_RE.finditer(body_text):
        href = pdf_m.group(1) or pdf_m.group(2) or ""
        href_l = href.strip().lower()
        if href_l.startswith(("http://", "https://")):
            host = urllib.parse.urlsplit(href_l).hostname or ""
            if host not in {"v4.h91.co", "course.larget.fr", "localhost", "127.0.0.1"}:
                continue
        filename = pathlib.PurePosixPath(href).name
        if filename not in manifest.ALLOWED_PDF_FILENAMES:
            violations.append(f"{rel_label}: dead/legacy Typst PDF link '{href}'")

    for pm in PRINT_STYLE_RE.finditer(html_text):
        css_body = pm.group(1)
        if JSON_U00_ESCAPE_RE.search(css_body):
            violations.append(f"{rel_label}: invalid JSON \\u00XX escape inside <style media='print'>")
        if "ZgotmplZ" in css_body:
            violations.append(f"{rel_label}: ZgotmplZ sanitization failure inside <style media='print'>")

    violations.extend(scan_ui_jargon_and_filler(html_text, rel_label))
    return violations


def inspect_netflix_zip(zip_path: pathlib.Path) -> list[str]:
    """Validate netflix-report.zip contains strictly CONTENT_INTERACTION/ViewingActivity.csv."""
    errors: list[str] = []
    if not zip_path.is_file():
        return [f"Missing archive: {zip_path}"]
    try:
        with zipfile.ZipFile(zip_path, "r") as zf:
            names = [n for n in zf.namelist() if not n.endswith("/")]
            if set(names) != manifest.NETFLIX_ZIP_ALLOWED_ENTRIES:
                errors.append(
                    f"netflix-report.zip entries mismatch: got {names}, expected {sorted(manifest.NETFLIX_ZIP_ALLOWED_ENTRIES)}"
                )
            elif zf.getinfo("CONTENT_INTERACTION/ViewingActivity.csv").file_size == 0:
                errors.append("netflix-report.zip ViewingActivity.csv is empty")
    except zipfile.BadZipFile as exc:
        errors.append(f"netflix-report.zip is not a valid ZIP: {exc}")
    return errors


def check_tp_infra_dir(tp_dir: pathlib.Path) -> list[str]:
    """Validate tp-infra/ file count (164), 13 Python files compile, port 8085 (no 18085), valid YAML."""
    errors: list[str] = []
    if not tp_dir.is_dir():
        return [f"Missing tp-infra directory: {tp_dir}"]

    all_files = [p for p in tp_dir.rglob("*") if p.is_file() and "__pycache__" not in p.parts]
    if len(all_files) != manifest.TP_INFRA_FILE_COUNT:
        errors.append(
            f"tp-infra file count mismatch: got {len(all_files)}, expected {manifest.TP_INFRA_FILE_COUNT}"
        )

    py_files = sorted(p for p in tp_dir.rglob("*.py") if "__pycache__" not in p.parts)
    if len(py_files) != manifest.TP_INFRA_PY_COUNT:
        errors.append(
            f"tp-infra Python file count mismatch: got {len(py_files)}, expected {manifest.TP_INFRA_PY_COUNT}"
        )

    for py in py_files:
        try:
            py_compile.compile(str(py), doraise=True)
        except py_compile.PyCompileError as exc:
            errors.append(f"tp-infra syntax error in {py.relative_to(tp_dir)}: {exc}")

    for f in all_files:
        if f.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".zip", ".pdf", ".woff2"}:
            continue
        txt = f.read_text(encoding="utf-8", errors="ignore")
        if manifest.TP_INFRA_BANNED_PORT in txt:
            errors.append(f"tp-infra banned port {manifest.TP_INFRA_BANNED_PORT} found in {f.relative_to(tp_dir)}")

    compose_path = tp_dir / "docker-compose.yml"
    if not compose_path.is_file():
        errors.append("Missing tp-infra/docker-compose.yml")
    else:
        try:
            data = yaml.safe_load(compose_path.read_text(encoding="utf-8"))
            if not isinstance(data, dict) or "services" not in data:
                errors.append("tp-infra/docker-compose.yml missing top-level 'services' key")
        except yaml.YAMLError as exc:
            errors.append(f"tp-infra/docker-compose.yml invalid YAML: {exc}")

    return errors


class Tier1BuildAuditTests(unittest.TestCase):
    """Tier 1 isolated checks covering F1–F16 build, audit, decommission, and public/ invariants."""

    repo_root: pathlib.Path | None
    public_dir: pathlib.Path | None
    skip_build: bool

    @classmethod
    def setUpClass(cls) -> None:
        repo_env = os.environ.get("E2E_REPO_ROOT")
        pub_env = os.environ.get("E2E_PUBLIC_DIR")
        cls.repo_root = pathlib.Path(repo_env).resolve() if repo_env else THIS_DIR.parents[1]
        cls.public_dir = pathlib.Path(pub_env).resolve() if pub_env else (cls.repo_root / "public")
        cls.skip_build = os.environ.get("E2E_SKIP_BUILD", "0") == "1"
        cls.base_url_only = os.environ.get("E2E_BASE_URL_ONLY", "0") == "1"

    def _require_repo(self) -> pathlib.Path:
        if self.base_url_only or self.repo_root is None or not self.repo_root.is_dir():
            self.skipTest("Repo-root checks skipped in base-url-only mode")
        return self.repo_root

    def _require_public(self) -> pathlib.Path:
        if self.base_url_only or self.public_dir is None or not self.public_dir.is_dir():
            self.skipTest(f"public directory checks skipped or not present: {self.public_dir}")
        return self.public_dir

    # --- F14 / F1: Hugo Build & Output Completeness ---
    def test_f14_hugo_build_to_scratch_succeeds(self) -> None:
        repo = self._require_repo()
        if self.skip_build:
            self.skipTest("E2E_SKIP_BUILD=1")
        hugo_toml = repo / "hugo.toml"
        self.assertTrue(hugo_toml.is_file(), f"Missing hugo.toml at {hugo_toml}")
        hugo_bin = shutil.which("hugo")
        self.assertIsNotNone(hugo_bin, "hugo binary not found in PATH")

        with tempfile.TemporaryDirectory(prefix="learn-v4-hugo-build-") as tmp:
            proc = subprocess.run(
                [hugo_bin, "--gc", "--minify", "--destination", tmp],
                cwd=str(repo),
                capture_output=True,
                text=True,
                timeout=120,
            )
            self.assertEqual(
                proc.returncode,
                0,
                f"hugo --gc --minify failed (exit {proc.returncode}):\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}",
            )
            built = pathlib.Path(tmp)
            self.assertTrue((built / "index.html").is_file(), "Scratch Hugo build missing index.html")
            self.assertTrue((built / "404.html").is_file(), "Scratch Hugo build missing 404.html")

    def test_f14_makefile_dockerfile_ci_updated_for_hugo(self) -> None:
        repo = self._require_repo()
        makefile = repo / "Makefile"
        self.assertTrue(makefile.is_file(), "Missing Makefile")
        mk_txt = makefile.read_text(encoding="utf-8")
        for target in ("build", "preview", "check", "syllabi", "polycopies", "clean", "tp-up", "tp-seed", "tp-down"):
            self.assertRegex(
                mk_txt,
                rf"(?m)^{re.escape(target)}\s*:",
                f"Makefile missing target '{target}:'",
            )
        self.assertNotIn("quarto render", mk_txt, "Makefile still invokes quarto render")

        help_proc = subprocess.run(
            ["make", "help"], cwd=str(repo), capture_output=True, text=True, timeout=15
        )
        self.assertEqual(help_proc.returncode, 0, f"make help failed: {help_proc.stderr}")

        dockerfile = repo / "Dockerfile"
        self.assertTrue(dockerfile.is_file(), "Missing Dockerfile")
        df_txt = dockerfile.read_text(encoding="utf-8")
        self.assertIn("hugo", df_txt.lower(), "Dockerfile does not mention hugo")
        self.assertIn("nginx", df_txt.lower(), "Dockerfile does not use nginx")
        self.assertNotIn("quarto", df_txt.lower(), "Dockerfile still references quarto")

        compose = repo / "docker-compose.yml"
        self.assertTrue(compose.is_file(), "Missing docker-compose.yml")
        compose_data = yaml.safe_load(compose.read_text(encoding="utf-8"))
        self.assertIsInstance(compose_data, dict, "docker-compose.yml must parse as YAML mapping")
        self.assertNotIn("quarto", compose.read_text(encoding="utf-8").lower())

        ci_path = repo / ".github" / "workflows" / "build.yml"
        self.assertTrue(ci_path.is_file(), "Missing .github/workflows/build.yml")
        ci_txt = ci_path.read_text(encoding="utf-8")
        yaml.safe_load(ci_txt)
        self.assertIn("hugo", ci_txt.lower(), "CI workflow does not reference hugo")
        self.assertNotIn("quarto", ci_txt.lower(), "CI workflow still references quarto")

    # --- F6: Live Preview .expose Config ---
    def test_f06_expose_configured_for_hugo_v4(self) -> None:
        repo = self._require_repo()
        expose = repo / ".expose"
        self.assertTrue(expose.is_file(), "Missing .expose")
        txt = expose.read_text(encoding="utf-8")
        data = yaml.safe_load(txt)
        self.assertIsNotNone(data, ".expose must be valid YAML")
        self.assertNotIn("quarto", txt.lower(), ".expose still references quarto")
        self.assertIn("hugo server", txt, ".expose must run hugo server for v4")
        self.assertIn("4200", txt, ".expose must bind v4 on port 4200")
        self.assertIn("v4.h91.co", txt, ".expose must configure https://v4.h91.co")
        self.assertIn("edit-v4", txt, ".expose must preserve edit-v4")

    # --- F15: Automated Audit Script ---
    def test_f15_audit_site_script_passes_and_targets_markdown(self) -> None:
        repo = self._require_repo()
        audit_py = repo / "scripts" / "audit_site.py"
        self.assertTrue(audit_py.is_file(), "Missing scripts/audit_site.py")
        py_compile.compile(str(audit_py), doraise=True)
        audit_src = audit_py.read_text(encoding="utf-8")
        self.assertIn(".md", audit_src, "scripts/audit_site.py must audit .md content")
        self.assertIn("content", audit_src, "scripts/audit_site.py must scan content/")

        proc = subprocess.run(
            [sys.executable, str(audit_py)],
            cwd=str(repo),
            capture_output=True,
            text=True,
            timeout=60,
        )
        self.assertEqual(
            proc.returncode,
            0,
            f"scripts/audit_site.py failed (exit {proc.returncode}):\n{proc.stdout}\n{proc.stderr}",
        )

    # --- F10: Generators Syntax & Output ---
    def test_f10_generators_compile_cleanly(self) -> None:
        repo = self._require_repo()
        for rel in ("scripts/generate_polycopies.py", "scripts/generate_syllabi.py"):
            p = repo / rel
            self.assertTrue(p.is_file(), f"Missing generator: {rel}")
            py_compile.compile(str(p), doraise=True)
            txt = p.read_text(encoding="utf-8")
            self.assertNotIn(".qmd", txt, f"{rel} still targets .qmd files")

    # --- F16: Quarto/Typst Decommission & tp-infra Preservation ---
    def test_f16_quarto_typst_decommissioned(self) -> None:
        repo = self._require_repo()
        qmd_files = [
            p
            for p in repo.rglob("*.qmd")
            if ".git" not in p.parts and "tests" not in p.parts
        ]
        self.assertEqual(
            qmd_files,
            [],
            f"Leftover .qmd files found: {[str(p.relative_to(repo)) for p in qmd_files]}",
        )
        for fname in manifest.DECOMMISSION_REMOVED_FILES:
            self.assertFalse((repo / fname).exists(), f"Leftover Quarto/Sass file: {fname}")
        for dname in manifest.DECOMMISSION_REMOVED_DIRS:
            self.assertFalse((repo / dname).exists(), f"Leftover Typst directory: {dname}")
        self.assertFalse((repo / ".quarto").exists(), "Leftover .quarto cache directory")

    def test_f16_tp_infra_intact_and_valid(self) -> None:
        repo = self._require_repo()
        tp_dir = repo / "tp-infra"
        errors = check_tp_infra_dir(tp_dir)
        self.assertEqual(errors, [], "\n".join(errors))

        # Check 8085 present in key tp-infra files
        for rel in (
            "docker-compose.yml",
            ".env.example",
            "embedder/server.py",
            "search-lab/server.py",
            "seeds/seed_elasticsearch_dnd5e_fr.py",
            "seeds/seed_elasticsearch_boardgames.py",
        ):
            p = tp_dir / rel
            self.assertTrue(p.is_file(), f"Missing tp-infra/{rel}")
            self.assertIn(
                manifest.TP_INFRA_REQUIRED_PORT,
                p.read_text(encoding="utf-8"),
                f"tp-infra/{rel} missing port {manifest.TP_INFRA_REQUIRED_PORT}",
            )

        test_engine = tp_dir / "search-lab" / "test_template_engine.py"
        if test_engine.is_file():
            proc = subprocess.run(
                [sys.executable, str(test_engine)],
                cwd=str(test_engine.parent),
                capture_output=True,
                text=True,
                timeout=30,
            )
            self.assertEqual(
                proc.returncode,
                0,
                f"tp-infra/search-lab/test_template_engine.py failed:\n{proc.stdout}\n{proc.stderr}",
            )

    # --- Built public/ Completeness, Assets, Slide Gate, Print CSS & Hygiene ---
    def test_public_all_110_routes_built(self) -> None:
        pub = self._require_public()
        self.assertTrue((pub / "index.html").is_file(), "public/index.html missing")
        self.assertTrue((pub / "404.html").is_file(), "public/404.html missing")

        missing: list[str] = []
        for route in manifest.ALL_EXPECTED_ROUTES:
            html_path, _ = manifest.resolve_route_in_public(pub, route)
            if html_path is None:
                missing.append(route)
        self.assertEqual(missing, [], f"Missing built HTML routes in public/: {missing}")

        # Zero .qmd or _quarto artifacts shipped in public/
        bad_artifacts = [
            str(p.relative_to(pub))
            for p in pub.rglob("*")
            if p.is_file() and (p.suffix == ".qmd" or p.name in {"_quarto.yml", "styles.scss", "slides.scss"})
        ]
        self.assertEqual(bad_artifacts, [], f"Forbidden Quarto artifacts in public/: {bad_artifacts}")

    def test_public_static_assets_and_netflix_zip(self) -> None:
        pub = self._require_public()
        missing = [
            rel for rel in manifest.iter_all_static_asset_paths()
            if not (pub / rel.lstrip("/")).is_file()
        ]
        self.assertEqual(missing, [], f"Missing static assets in public/: {missing}")

        css_files = list(pub.rglob("*.css"))
        self.assertGreater(len(css_files), 0, "No compiled CSS files found in public/")
        combined_css = "\n".join(p.read_text(encoding="utf-8", errors="ignore") for p in css_files)
        self.assertIn("@media print", combined_css, "Compiled CSS missing @media print rules")
        self.assertRegex(
            combined_css,
            re.compile(r"@page[^}]*landscape", re.IGNORECASE | re.DOTALL),
            "Compiled CSS missing @page landscape rule for Qualiopi syllabi",
        )

        zip_errors = inspect_netflix_zip(pub / "resources" / "db" / "netflix-report.zip")
        self.assertEqual(zip_errors, [], "\n".join(zip_errors))

    def test_public_html_hygiene_and_privacy_zero_leaks(self) -> None:
        pub = self._require_public()
        html_files = sorted(pub.rglob("*.html"))
        self.assertGreater(len(html_files), 0, "No HTML files in public/")

        all_violations: list[str] = []
        for html_file in html_files:
            rel = str(html_file.relative_to(pub))
            txt = html_file.read_text(encoding="utf-8", errors="ignore")
            all_violations.extend(scan_html_hygiene(txt, rel))

        self.assertEqual(
            all_violations,
            [],
            f"Found {len(all_violations)} HTML hygiene/privacy violations:\n" + "\n".join(all_violations[:40]),
        )

    def test_public_slide_gate_20_decks_vs_90_non_slides(self) -> None:
        pub = self._require_public()
        missing_slides: list[str] = []
        unexpected_slides: list[str] = []

        for route in manifest.SLIDE_DECK_ROUTES:
            html_path, _ = manifest.resolve_route_in_public(pub, route)
            if html_path is None:
                missing_slides.append(f"{route} (missing file)")
                continue
            txt = html_path.read_text(encoding="utf-8", errors="ignore")
            if not SLIDE_TRIGGER_RE.search(txt) or not PRESENTATION_CLASS_RE.search(txt):
                missing_slides.append(route)

        for route in manifest.NON_SLIDE_ROUTES:
            html_path, _ = manifest.resolve_route_in_public(pub, route)
            if html_path is None:
                continue
            txt = html_path.read_text(encoding="utf-8", errors="ignore")
            if SLIDE_TRIGGER_RE.search(txt):
                unexpected_slides.append(route)

        self.assertEqual(missing_slides, [], f"Slide decks missing Slides trigger/DOM: {missing_slides}")
        self.assertEqual(unexpected_slides, [], f"Non-slide pages unexpectedly have Slides trigger: {unexpected_slides}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
