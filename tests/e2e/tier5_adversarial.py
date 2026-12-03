"""Tier 5: Adversarial Full-Site Audit, All-Slide Fit, Scaling, Edge Interactions, Search & Mermaid Reactivity."""

from __future__ import annotations

import html.parser
import json
import os
import pathlib
import posixpath
import shutil
import subprocess
import sys
import tempfile
import unittest
import urllib.parse
import xml.etree.ElementTree as ET

THIS_DIR = pathlib.Path(__file__).resolve().parent
if str(THIS_DIR) not in sys.path:
    sys.path.insert(0, str(THIS_DIR))

import manifest  # noqa: E402
from cdp_client import CDPProbeClient  # noqa: E402
from tier1_build_audit import SCRIPT_STYLE_RE  # noqa: E402
from tier2_html_routes import http_get  # noqa: E402


# Documented obscura 0.2.4 table-layout: auto solver hang routes (B10).
# Real browsers render these cleanly; we keep table-layout: auto for Qualiopi
# uneven columns and isolate timeouts cleanly when crawling in obscura.
OBSCURA_HANG_ALLOWLIST: frozenset[str] = frozenset({
    "/courses/fr-php/5-operations/",
    "/courses/fr-symfony/4-http-foundation/",
    "/courses/fr-databases/exercices/5_tp_neo4j/",
    "/courses/fr-databases/polycopie-bases-de-donnees/",
})


class _Tier5HtmlInspector(html.parser.HTMLParser):
    """Collects IDs, duplicate IDs, img alt presence, <p><figure> nesting, h1 placement, and local refs."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: set[str] = set()
        self.duplicate_ids: list[str] = []
        self.missing_alt_imgs: list[str] = []
        self.p_figure_count: int = 0
        self.h1_in_main: bool = False
        self.h1_in_header: bool = False
        self.hrefs: list[str] = []
        self.asset_srcs: list[str] = []
        self._p_depth = 0
        self._main_depth = 0
        self._header_depth = 0
        self._skip_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        attr_map = {k.lower(): (v if v is not None else "") for k, v in attrs}

        if t in {"script", "style"}:
            self._skip_depth += 1

        el_id = attr_map.get("id", "")
        if el_id:
            if el_id in self.ids:
                self.duplicate_ids.append(el_id)
            self.ids.add(el_id)

        if t == "p":
            self._p_depth += 1
        elif t == "main":
            self._main_depth += 1
        elif t == "header":
            self._header_depth += 1
        elif t == "figure" and self._p_depth > 0:
            self.p_figure_count += 1
        elif t == "h1":
            if self._main_depth > 0:
                self.h1_in_main = True
            if self._header_depth > 0:
                self.h1_in_header = True

        if self._skip_depth == 0:
            if t == "img":
                if "alt" not in attr_map:
                    self.missing_alt_imgs.append(attr_map.get("src", "<no-src>"))
                if attr_map.get("src"):
                    self.asset_srcs.append(attr_map["src"])
            elif t == "a" and "href" in attr_map:
                self.hrefs.append(attr_map["href"])
            elif t == "link":
                rel = attr_map.get("rel", "").lower()
                if attr_map.get("href") and any(r in rel for r in ("stylesheet", "icon")):
                    self.asset_srcs.append(attr_map["href"])
            elif t == "source" and attr_map.get("src"):
                self.asset_srcs.append(attr_map["src"])
        elif t == "script" and attr_map.get("src"):
            self.asset_srcs.append(attr_map["src"])

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t in {"script", "style"} and self._skip_depth > 0:
            self._skip_depth -= 1
        elif t == "p" and self._p_depth > 0:
            self._p_depth -= 1
        elif t == "main" and self._main_depth > 0:
            self._main_depth -= 1
        elif t == "header" and self._header_depth > 0:
            self._header_depth -= 1


def _route_from_html_path(public_dir: pathlib.Path, html_path: pathlib.Path) -> str:
    rel = html_path.relative_to(public_dir).as_posix()
    if rel == "index.html":
        return "/"
    if rel == "404.html":
        return "/404.html"
    if rel.endswith("/index.html"):
        return "/" + rel[: -len("index.html")]
    return "/" + rel


class Tier5AdversarialTests(unittest.TestCase):
    """Tier 5 adversarial coverage hardening (G1–G6)."""

    base_url: str
    repo_root: pathlib.Path | None
    public_dir: pathlib.Path | None
    base_url_only: bool
    timeout_ms: int
    cdp: CDPProbeClient

    @classmethod
    def setUpClass(cls) -> None:
        base = os.environ.get("E2E_BASE_URL", "").strip().rstrip("/")
        if not base:
            raise RuntimeError("E2E_BASE_URL is required for Tier 5 tests (run via tests/e2e/run.py)")
        cls.base_url = base
        repo_env = os.environ.get("E2E_REPO_ROOT")
        pub_env = os.environ.get("E2E_PUBLIC_DIR")
        cls.repo_root = pathlib.Path(repo_env).resolve() if repo_env else THIS_DIR.parents[1]
        cls.public_dir = pathlib.Path(pub_env).resolve() if pub_env else (cls.repo_root / "public")
        cls.base_url_only = os.environ.get("E2E_BASE_URL_ONLY", "0") == "1"
        cls.timeout_ms = int(float(os.environ.get("E2E_TIMEOUT", "20")) * 1000)
        cls.cdp = CDPProbeClient(timeout=float(cls.timeout_ms) / 1000.0 + 10.0).start()

    @classmethod
    def tearDownClass(cls) -> None:
        if getattr(cls, "cdp", None) is not None:
            cls.cdp.close()

    def _restart_cdp(self) -> None:
        if getattr(self, "cdp", None) is not None:
            self.cdp.close()
        type(self).cdp = CDPProbeClient(timeout=float(self.timeout_ms) / 1000.0 + 10.0).start()

    # --- G1 + G2: Full Built HTML Crawl, Sitemap, Search Index, Anchors, Alt, <p><figure>, 404 ---
    def test_t5_all_built_html_sitemap_search_index_and_fragment_anchors(self) -> None:
        # Unmonitored routes must be live & clean in both local and --base-url modes
        for route in ("/guide/", "/courses/archives/"):
            r = http_get(f"{self.base_url}{route}", timeout=10.0)
            self.assertEqual(r.status, 200, f"Unmonitored route {route} returned HTTP {r.status}")

        # Taxonomy stubs must not exist
        for tax_route in ("/categories/", "/tags/"):
            r_tax = http_get(f"{self.base_url}{tax_route}", timeout=10.0)
            self.assertEqual(r_tax.status, 404, f"Empty taxonomy stub {tax_route} should be disabled (404)")

        if self.base_url_only or self.public_dir is None or not self.public_dir.is_dir():
            # Verify sitemap.xml and index.json via HTTP in base-url-only mode
            sm = http_get(f"{self.base_url}/sitemap.xml", timeout=10.0)
            self.assertEqual(sm.status, 200, "sitemap.xml unreachable")
            root_xml = ET.fromstring(sm.body.decode("utf-8", errors="replace"))
            locs = [el.text or "" for el in root_xml.iter() if el.tag.endswith("loc")]
            self.assertGreaterEqual(len(locs), 110, f"Too few sitemap locs: {len(locs)}")
            self.assertFalse(any("/categories/" in u or "/tags/" in u for u in locs), "Taxonomy URL in sitemap.xml")

            idx = http_get(f"{self.base_url}/index.json", timeout=10.0)
            self.assertEqual(idx.status, 200, "index.json unreachable")
            items = json.loads(idx.body.decode("utf-8"))
            self.assertGreaterEqual(len(items), 80, f"Unexpectedly small index.json: {len(items)}")
            return

        pub = self.public_dir
        html_files = sorted(pub.rglob("*.html"))
        self.assertGreaterEqual(len(html_files), 113, f"Expected >= 113 built HTML files, got {len(html_files)}")
        self.assertFalse((pub / "categories" / "index.html").exists(), "categories/ stub still built")
        self.assertFalse((pub / "tags" / "index.html").exists(), "tags/ stub still built")
        self.assertTrue((pub / "guide" / "index.html").is_file(), "guide/index.html missing")
        self.assertTrue((pub / "courses" / "archives" / "index.html").is_file(), "courses/archives/index.html missing")

        # Validate sitemap.xml
        sitemap_path = pub / "sitemap.xml"
        self.assertTrue(sitemap_path.is_file(), "public/sitemap.xml missing")
        sm_root = ET.fromstring(sitemap_path.read_text(encoding="utf-8"))
        locs = [el.text or "" for el in sm_root.iter() if el.tag.endswith("loc")]
        self.assertGreaterEqual(len(locs), 110, f"Expected >= 110 sitemap <loc>, got {len(locs)}")
        for loc in locs:
            self.assertNotIn("/categories/", loc)
            self.assertNotIn("/tags/", loc)
            parsed = urllib.parse.urlsplit(loc)
            rel = parsed.path.strip("/")
            target = pub / "index.html" if not rel else pub / rel / "index.html"
            self.assertTrue(target.is_file(), f"Sitemap loc missing in public/: {loc} -> {target}")

        # Validate index.json
        index_json_path = pub / "index.json"
        self.assertTrue(index_json_path.is_file(), "public/index.json missing")
        index_items = json.loads(index_json_path.read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(index_items), 80)
        for item in index_items:
            self.assertTrue(item.get("title"), f"index.json item missing title: {item}")
            perm = item.get("permalink", "")
            self.assertTrue(perm.startswith("/"), f"index.json non-root permalink: {item}")
            rel = perm.strip("/")
            target = pub / "index.html" if not rel else pub / rel / "index.html"
            self.assertTrue(target.is_file(), f"index.json broken permalink: {perm}")

        # Parse all built HTML files
        route_ids: dict[str, set[str]] = {}
        parsed_records: list[tuple[str, _Tier5HtmlInspector]] = []
        structural_errors: list[str] = []

        for html_file in html_files:
            route = _route_from_html_path(pub, html_file)
            txt = html_file.read_text(encoding="utf-8", errors="ignore")
            parser = _Tier5HtmlInspector()
            parser.feed(txt)
            parser.close()
            route_ids[route] = parser.ids
            parsed_records.append((route, parser))

            if parser.missing_alt_imgs:
                structural_errors.append(f"{route}: {len(parser.missing_alt_imgs)} <img> missing alt: {parser.missing_alt_imgs[:3]}")
            if parser.p_figure_count > 0:
                structural_errors.append(f"{route}: {parser.p_figure_count} invalid <p><figure>...</figure></p> nesting")
            if parser.duplicate_ids:
                structural_errors.append(f"{route}: duplicate element IDs: {parser.duplicate_ids[:5]}")
            if route == "/404.html":
                if not parser.h1_in_main or parser.h1_in_header:
                    structural_errors.append(
                        f"/404.html: <h1> must be in <main> (got in_main={parser.h1_in_main}, in_header={parser.h1_in_header})"
                    )
                if "/" not in parser.hrefs:
                    structural_errors.append("/404.html: missing home '/' link")

        # Validate all local refs and #fragment anchors across all built HTML files
        anchor_errors: list[str] = []
        for src_route, parser in parsed_records:
            base_dir_route = "/" if src_route == "/404.html" else src_route
            for asset_ref in parser.asset_srcs:
                if asset_ref.startswith(("http://", "https://", "data:", "mailto:", "tel:", "javascript:")):
                    continue
                path_part = asset_ref.split("#", 1)[0].split("?", 1)[0]
                if not path_part:
                    continue
                joined = posixpath.normpath(
                    path_part if path_part.startswith("/") else posixpath.join(base_dir_route, path_part)
                )
                fs_target = pub / joined.lstrip("/")
                if not fs_target.is_file():
                    anchor_errors.append(f"{src_route}: broken local asset '{asset_ref}' -> {joined}")

            for href in parser.hrefs:
                if not href or href.startswith(("http://", "https://", "mailto:", "tel:", "javascript:", "data:")):
                    continue
                before_frag, has_frag, frag = href.partition("#")
                path_part = before_frag.split("?", 1)[0]
                if not path_part:
                    target_route = src_route
                else:
                    norm = posixpath.normpath(
                        path_part if path_part.startswith("/") else posixpath.join(base_dir_route, path_part)
                    )
                    if not norm.startswith("/"):
                        norm = "/" + norm
                    # Could be a static file (PDF/CSV/ZIP/image) or an HTML directory route
                    fs_direct = pub / norm.lstrip("/")
                    if fs_direct.is_file():
                        continue
                    target_route = norm if norm.endswith("/") else norm + "/"
                    fs_html = pub / "index.html" if target_route == "/" else pub / target_route.strip("/") / "index.html"
                    if not fs_html.is_file():
                        anchor_errors.append(f"{src_route}: broken local href '{href}' -> {target_route}")
                        continue

                if has_frag and frag:
                    frag_decoded = urllib.parse.unquote(frag)
                    target_ids = route_ids.get(target_route, set())
                    if frag_decoded not in target_ids and frag not in target_ids:
                        anchor_errors.append(f"{src_route}: broken #fragment '{href}' on {target_route}")

        self.assertEqual(structural_errors, [], "HTML structural errors:\n" + "\n".join(structural_errors[:40]))
        self.assertEqual(anchor_errors, [], "Broken local links / #fragment anchors:\n" + "\n".join(anchor_errors[:40]))

    # --- G6 + B7 + B9: Generator Idempotency, .expose, Dockerfile, hugo.toml ---
    def test_t5_generators_idempotent_and_dockerfile_hygiene(self) -> None:
        if self.base_url_only or self.repo_root is None or not self.repo_root.is_dir():
            self.skipTest("Repo-root checks skipped in base-url-only mode")
        repo = self.repo_root

        expose_txt = (repo / ".expose").read_text(encoding="utf-8")
        self.assertIn("--renderToMemory", expose_txt, ".expose hugo server must include --renderToMemory")

        df_txt = (repo / "Dockerfile").read_text(encoding="utf-8")
        self.assertIn("--cleanDestinationDir", df_txt, "Dockerfile hugo build must include --cleanDestinationDir")

        dc_txt = (repo / "docker-compose.yml").read_text(encoding="utf-8")
        self.assertIn("--cleanDestinationDir", dc_txt, "docker-compose.yml build must include --cleanDestinationDir")

        toml_txt = (repo / "hugo.toml").read_text(encoding="utf-8")
        self.assertIn("wrapStandAloneImageWithinParagraph = false", toml_txt)
        self.assertIn("disableKinds", toml_txt)
        self.assertIn("taxonomy", toml_txt)

        # Idempotency check in an isolated temp copy so repo files are never modified
        generated_rel_paths = (
            "content/formations/CCI/2/data-structures.md",
            "content/formations/CCI/2/databases.md",
            "content/courses/fr-data-struct/polycopie-structures-de-donnees.md",
            "content/courses/fr-databases/polycopie-bases-de-donnees.md",
        )
        with tempfile.TemporaryDirectory(prefix="e2e-t5-gen-") as tmp:
            troot = pathlib.Path(tmp)
            shutil.copytree(repo / "scripts", troot / "scripts")
            shutil.copytree(repo / "formations", troot / "formations")
            shutil.copytree(repo / "content" / "formations", troot / "content" / "formations")
            shutil.copytree(repo / "content" / "courses" / "fr-data-struct", troot / "content" / "courses" / "fr-data-struct")
            shutil.copytree(repo / "content" / "courses" / "fr-databases", troot / "content" / "courses" / "fr-databases")

            for script_name in ("generate_syllabi.py", "generate_polycopies.py"):
                proc = subprocess.run(
                    [sys.executable, str(troot / "scripts" / script_name)],
                    cwd=str(troot),
                    capture_output=True,
                    text=True,
                    timeout=30,
                )
                self.assertEqual(proc.returncode, 0, f"{script_name} failed in temp copy: {proc.stderr}")

            for rel in generated_rel_paths:
                expected = (repo / rel).read_text(encoding="utf-8")
                actual = (troot / rel).read_text(encoding="utf-8")
                self.assertEqual(actual, expected, f"Generator drift detected on {rel}")

    # --- G3 + B4 + B6 + B10: Full-Site Browser Crawl (Desktop, Mobile, Dark Contrast, Icons, 404) ---
    def test_t5_all_routes_browser_desktop_mobile_and_dark_contrast(self) -> None:
        if not self.base_url_only and self.public_dir and self.public_dir.is_dir():
            routes = sorted(
                _route_from_html_path(self.public_dir, p)
                for p in self.public_dir.rglob("*.html")
                if p.name != "404.html" or p.parent != self.public_dir
            )
        else:
            routes = sorted(set(manifest.ALL_EXPECTED_ROUTES) | {"/guide/", "/courses/archives/"})

        failures: list[str] = []
        checked_credits = 0
        checked_callouts = 0
        checked_badges = 0
        checked_ui_icons = 0

        for route in routes:
            url = f"{self.base_url}{route}"
            is_allowlisted = route in OBSCURA_HANG_ALLOWLIST
            orig_timeout = self.cdp.timeout
            if is_allowlisted:
                self.cdp.timeout = 10.0
            try:
                res = self.cdp.inspect_route_audit(
                    url,
                    timeoutMs=5000 if is_allowlisted else 15000,
                )
            except (TimeoutError, RuntimeError) as exc:
                self._restart_cdp()
                if is_allowlisted:
                    continue
                failures.append(f"{route}: CDP transport error/timeout: {exc}")
                continue
            finally:
                self.cdp.timeout = orig_timeout

            if not res.get("ok"):
                err_msg = str(res.get("error", ""))
                if is_allowlisted and "timeout" in err_msg.lower():
                    self._restart_cdp()
                    continue
                failures.append(f"{route}: probe error: {err_msg}")
                continue

            if res.get("consoleErrors"):
                failures.append(f"{route}: consoleErrors={res['consoleErrors']}")
            if res.get("pageErrors"):
                failures.append(f"{route}: pageErrors={res['pageErrors']}")
            if res.get("failedRequests"):
                failures.append(f"{route}: failedRequests={res['failedRequests']}")

            desk = res["desktop"]
            mob = res["mobile"]
            if desk.get("brokenImages"):
                failures.append(f"{route}: brokenImages={desk['brokenImages']}")
            if desk.get("imgMissingAlt", 0) > 0:
                failures.append(f"{route}: imgMissingAlt={desk['imgMissingAlt']}")
            if desk.get("pFigureCount", 0) > 0:
                failures.append(f"{route}: pFigureCount={desk['pFigureCount']}")
            if desk["scrollWidth"] > desk["clientWidth"] + 2:
                failures.append(f"{route}: desktop overflow {desk['scrollWidth']} > {desk['clientWidth']}")
            if mob["scrollWidth"] > mob["clientWidth"] + 2:
                failures.append(f"{route}: mobile overflow {mob['scrollWidth']} > {mob['clientWidth']}")

            for cr in desk.get("credits", []):
                checked_credits += 1
                c = cr.get("contrast")
                if c is not None and c < 4.5:
                    failures.append(f"{route}: light .credits contrast {c} < 4.5")

            for co in desk.get("callouts", []):
                checked_callouts += 1
                for label, val in (
                    ("callout", co.get("contrast")),
                    ("callout .font-bold", co.get("titleContrast")),
                    ("callout .callout-body", co.get("bodyContrast")),
                ):
                    if val is not None and val < 4.5:
                        failures.append(f"{route}: light {label} ({co.get('classes', '')}) contrast {val} < 4.5")
                for c in co.get("titleCodeContrasts", []):
                    if c is not None and c < 4.5:
                        failures.append(f"{route}: light callout .font-bold code ({co.get('classes', '')}) contrast {c} < 4.5")

            for bg in desk.get("badges", []):
                checked_badges += 1
                c = bg.get("contrast")
                if c is not None and c < 4.5:
                    failures.append(f"{route}: light badge ({bg.get('classes', '')}) contrast {c} < 4.5")

            dark = res.get("dark") or {}
            if dark.get("found"):
                for cr in dark.get("credits", []):
                    c = cr.get("contrast")
                    if c is not None and c < 4.5:
                        failures.append(f"{route}: dark .credits contrast {c} < 4.5")
                for co in dark.get("callouts", []):
                    for label, val in (
                        ("callout", co.get("contrast")),
                        ("callout .font-bold", co.get("titleContrast")),
                        ("callout .callout-body", co.get("bodyContrast")),
                    ):
                        if val is not None and val < 4.5:
                            failures.append(f"{route}: dark {label} ({co.get('classes', '')}) contrast {val} < 4.5")
                    for c in co.get("titleCodeContrasts", []):
                        if c is not None and c < 4.5:
                            failures.append(f"{route}: dark callout .font-bold code ({co.get('classes', '')}) contrast {c} < 4.5")
                for bg in dark.get("badges", []):
                    c = bg.get("contrast")
                    if c is not None and c < 4.5:
                        failures.append(f"{route}: dark badge ({bg.get('classes', '')}) contrast {c} < 4.5")
                for ic in dark.get("uiIcons", []):
                    checked_ui_icons += 1
                    c = ic.get("contrast")
                    if ic.get("tag") != "svg" or (ic.get("fill") or "").lower() != "currentcolor" or c is None or c < 4.5:
                        failures.append(f"{route}: dark UI icon low contrast/unthemed ({ic})")
                for ic in dark.get("alertIcons", []):
                    if ic.get("filter") not in (None, "", "none"):
                        failures.append(f"{route}: alert icon unexpectedly filtered ({ic})")
                for ic in dark.get("presIcons", []):
                    c = ic.get("contrast")
                    if c is not None and c < 4.5:
                        failures.append(f"{route}: presentation UI icon low contrast ({ic})")

        self.assertGreater(checked_credits, 0, "Expected to verify .credits contrast on at least 1 route")
        self.assertGreater(checked_callouts, 0, "Expected to verify .callout contrast on at least 1 route")
        self.assertGreater(checked_badges, 0, "Expected to verify semantic .badge-* contrast on at least 1 route")
        self.assertGreater(checked_ui_icons, 0, "Expected to verify dark-mode UI icons")

        # Verify 404 layout in browser (h1 inside main, not inside header)
        r404 = self.cdp.inspect_route_audit(f"{self.base_url}/non-existent-t5-404/", timeoutMs=15000)
        self.assertTrue(r404.get("ok"), f"404 probe failed: {r404.get('error')}")
        self.assertEqual(r404.get("consoleErrors", []), [], f"404 consoleErrors: {r404.get('consoleErrors')}")
        self.assertEqual(r404.get("pageErrors", []), [], f"404 pageErrors: {r404.get('pageErrors')}")
        h1_404 = r404["desktop"]["h1Info"]
        self.assertTrue(h1_404.get("exists"), "404 page missing <h1>")
        self.assertTrue(h1_404.get("inMain"), f"404 <h1> must be inside <main>: {h1_404}")
        self.assertFalse(h1_404.get("inHeader"), f"404 <h1> must NOT be inside <header>: {h1_404}")
        self.assertGreater(h1_404.get("left", 0), 0, f"404 <h1> flush at x=0: {h1_404}")

        self.assertEqual(failures, [], f"Tier 5 route crawl failures ({len(failures)}):\n" + "\n".join(failures[:40]))

    # --- G4 + B1 + B2: All 20 Decks Every-Slide Vertical Fit & Mobile/Tablet/Desktop Scale ---
    def test_t5_all_20_decks_every_slide_vertical_fit_and_scale_viewports(self) -> None:
        failures: list[str] = []
        for route in manifest.SLIDE_DECK_ROUTES:
            sv = [[375, 812], [1024, 768], [1920, 1080]] if "presentation_datastruct" in route else None
            res = self.cdp.inspect_deck_all_slides(
                f"{self.base_url}{route}",
                scaleViewports=sv,
                timeoutMs=self.timeout_ms,
            )
            if not res.get("ok"):
                failures.append(f"{route}: {res.get('error')}")
                continue
            if res.get("consoleErrors") or res.get("pageErrors") or res.get("failedRequests"):
                failures.append(
                    f"{route}: runtime errs console={res.get('consoleErrors')} page={res.get('pageErrors')} net={res.get('failedRequests')}"
                )
            for s in res.get("slides", []):
                if s.get("scaleParentVisibility") != "visible" or (s.get("scaleParentOpacity") or 0) <= 0.5:
                    failures.append(
                        f"{route} slide #{s['index']}: .bespoke-scale-parent hidden/transparent (vis={s.get('scaleParentVisibility')}, op={s.get('scaleParentOpacity')})"
                    )
                if s.get("visibility") != "visible" or (s.get("opacity") or 0) <= 0.5:
                    failures.append(
                        f"{route} slide #{s['index']} ({s['heading']!r}): slide hidden/transparent (vis={s.get('visibility')}, op={s.get('opacity')})"
                    )
                for tc in s.get("tableChecks", []):
                    if tc.get("theadWidth") is not None and tc.get("width") and tc["theadWidth"] < tc["width"] - 4:
                        failures.append(f"{route} slide #{s['index']}: slide thead shrink-wrapped {tc}")
                    if tc.get("tbodyWidth") is not None and tc.get("width") and tc["tbodyWidth"] < tc["width"] - 4:
                        failures.append(f"{route} slide #{s['index']}: slide tbody shrink-wrapped {tc}")
                    if tc.get("trWidth") is not None and tc.get("width") and tc["trWidth"] < tc["width"] - 4:
                        failures.append(f"{route} slide #{s['index']}: slide tr shrink-wrapped {tc}")
                if s["scrollHeight"] > 720 + 4:
                    failures.append(
                        f"{route} slide #{s['index']} ({s['heading']!r}): scrollHeight {s['scrollHeight']} > 724"
                    )
                if s["scrollWidth"] > 1280 + 4:
                    failures.append(
                        f"{route} slide #{s['index']} ({s['heading']!r}): scrollWidth {s['scrollWidth']} > 1284"
                    )
            if sv:
                by_w = {sc["width"]: sc for sc in res.get("scaleChecks", [])}
                self.assertGreaterEqual(by_w[375]["slideWidth"], 370.0, f"375x812 double-shrink: {by_w[375]}")
                self.assertGreaterEqual(by_w[1024]["slideWidth"], 1018.0, f"1024x768 double-shrink: {by_w[1024]}")
                self.assertGreaterEqual(by_w[1920]["slideWidth"], 1910.0, f"1920x1080 scale error: {by_w[1920]}")

        self.assertEqual(failures, [], "Slide fit/scaling failures:\n" + "\n".join(failures))

    # --- G5 + B8: Bespoke Hash Clamping, ?slides=1, Space, Escape Restore, Ctrl+K Suppression ---
    def test_t5_bespoke_boundary_hashes_keys_restore_and_ctrl_k_guard(self) -> None:
        url = f"{self.base_url}/courses/fr-data-struct/presentation_datastruct/"
        res = self.cdp.inspect_slide_edges(url, timeoutMs=self.timeout_ms)
        self.assertTrue(res.get("ok"), f"inspect_slide_edges failed: {res.get('error')}")

        for hr in res["hashResults"]:
            self.assertEqual(hr["activeIndex"], 0, f"{hr['hashInput']} did not clamp to slide 0: {hr}")
            self.assertEqual(hr["activeCount"], 1, f"{hr['hashInput']} invalid active count: {hr}")

        self.assertTrue(res["queryRes"]["entered"], "?slides=1 did not auto-open presentation mode")
        self.assertEqual(res["queryRes"]["activeIndex"], 0, f"?slides=1 wrong slide: {res['queryRes']}")
        self.assertTrue(res["queryRes"].get("headerHiddenWhilePresenting"), "Header remained visible during presentation mode")
        self.assertEqual(res["queryRes"].get("searchAfterEscape"), "", f"Escape did not strip ?slides=1: {res['queryRes']}")

        inter = res["interactRes"]
        before = inter["beforeKeys"]
        after_sp = inter["afterSpace"]
        self.assertTrue(
            after_sp["activeIndex"] > before["activeIndex"] or after_sp["activeBullets"] > before["activeBullets"],
            f"Space key did not advance slide or reveal bullet: before={before} after={after_sp}",
        )
        self.assertFalse(
            inter["searchModalOpenWhilePresenting"],
            "Ctrl+K must NOT open #search-modal while presenting",
        )
        esc = inter["afterEscape"]
        self.assertTrue(esc["hidden"], f"Escape did not hide presentation: {esc}")
        self.assertLessEqual(abs(esc["scrollY"] - before["scrollY"]), 5, f"Escape did not preserve scrollY: {before} -> {esc}")
        self.assertTrue(esc["focusRestored"], f"Escape did not restore focus to trigger button: {esc}")
        self.assertEqual(esc["bodyOverflow"], "", f"Escape left body.style.overflow set: {esc}")
        self.assertEqual(esc["hash"], "", f"Escape left hash in URL: {esc}")

    # --- G6 + B3: Search Modal Functional Flow & Mermaid Light<->Dark Reactivity ---
    def test_t5_search_modal_and_mermaid_theme_toggle_reactivity(self) -> None:
        res = self.cdp.inspect_search_and_mermaid(
            f"{self.base_url}/",
            f"{self.base_url}/courses/fr-symfony/tp/tp3/2/",
            timeoutMs=self.timeout_ms,
        )
        self.assertTrue(res.get("ok"), f"inspect_search_and_mermaid failed: {res.get('error')}")

        sr = res["searchRes"]
        self.assertEqual(sr.get("consoleErrors", []), [], f"Search consoleErrors: {sr.get('consoleErrors')}")
        self.assertEqual(sr.get("pageErrors", []), [], f"Search pageErrors: {sr.get('pageErrors')}")
        self.assertEqual(sr.get("failedRequests", []), [], f"Search failedRequests: {sr.get('failedRequests')}")
        self.assertTrue(sr.get("ready"), "Search modal DOM elements missing")
        self.assertTrue(sr.get("modalOpen"), "Clicking #search-open-btn did not open #search-modal")
        self.assertGreater(sr.get("linkCount", 0), 0, "Query 'PostgreSQL' returned 0 results")
        self.assertTrue(
            any("postgresql" in (l.get("href", "") + " " + l.get("text", "")).lower() for l in sr.get("linkInfos", [])),
            f"Search results missing PostgreSQL match: {sr.get('linkInfos')}",
        )
        self.assertEqual(sr.get("injectedImgs", -1), 0, "Search results failed XSS escaping (<img injected>)")

        mr = res["mermaidRes"]
        self.assertEqual(mr.get("consoleErrors", []), [], f"Mermaid consoleErrors: {mr.get('consoleErrors')}")
        self.assertEqual(mr.get("pageErrors", []), [], f"Mermaid pageErrors: {mr.get('pageErrors')}")
        self.assertEqual(mr.get("failedRequests", []), [], f"Mermaid failedRequests: {mr.get('failedRequests')}")
        self.assertTrue(mr.get("foundToggle"), "Theme toggle button missing on tp3/2")
        def assert_valid_viewbox(state: dict, label: str) -> None:
            vb = state.get("viewBox")
            bbox = state.get("bbox")
            self.assertIsNotNone(vb, f"{label} Mermaid SVG missing viewBox: {state}")
            parts = [float(p) for p in str(vb).replace(",", " ").split()]
            self.assertEqual(len(parts), 4, f"{label} Mermaid invalid viewBox '{vb}'")
            vx, vy, vw, vh = parts
            self.assertGreater(vw, 0, f"{label} Mermaid viewBox width <= 0: {vb}")
            self.assertGreater(vh, 0, f"{label} Mermaid viewBox height <= 0: {vb}")
            self.assertIsNotNone(bbox, f"{label} Mermaid SVG missing bbox: {state}")
            self.assertGreater(bbox.get("width", 0), 0, f"{label} Mermaid bbox width <= 0: {bbox}")
            self.assertGreater(bbox.get("height", 0), 0, f"{label} Mermaid bbox height <= 0: {bbox}")
            self.assertLessEqual(vx, bbox["x"] + 1.0, f"{label} viewBox left clips bbox: vb={vb} bbox={bbox}")
            self.assertLessEqual(vy, bbox["y"] + 1.0, f"{label} viewBox top clips bbox: vb={vb} bbox={bbox}")
            self.assertGreaterEqual(vx + vw, bbox["x"] + bbox["width"] - 1.0, f"{label} viewBox right clips bbox: vb={vb} bbox={bbox}")
            self.assertGreaterEqual(vy + vh, bbox["y"] + bbox["height"] - 1.0, f"{label} viewBox bottom clips bbox: vb={vb} bbox={bbox}")

        self.assertEqual(mr["initial"].get("theme"), "neutral", f"Initial Mermaid state unexpected: {mr['initial']}")
        self.assertTrue(mr["initial"].get("hasSvg"), f"Initial Mermaid missing SVG: {mr['initial']}")
        self.assertGreater(mr["initial"].get("height", 0), 100, f"Initial Mermaid collapsed height: {mr['initial']}")
        assert_valid_viewbox(mr["initial"], "initial")
        self.assertEqual(mr["afterDark"].get("theme"), "dark", f"Mermaid did not re-render dark theme: {mr['afterDark']}")
        self.assertTrue(mr["afterDark"].get("hasSvg"), f"Dark Mermaid missing SVG: {mr['afterDark']}")
        self.assertGreater(mr["afterDark"].get("height", 0), 100, f"Dark Mermaid collapsed height: {mr['afterDark']}")
        assert_valid_viewbox(mr["afterDark"], "afterDark")
        self.assertEqual(mr["afterLight"].get("theme"), "neutral", f"Mermaid did not re-render neutral theme: {mr['afterLight']}")
        self.assertTrue(mr["afterLight"].get("hasSvg"), f"Light Mermaid missing SVG: {mr['afterLight']}")
        self.assertGreater(mr["afterLight"].get("height", 0), 100, f"Light Mermaid collapsed height: {mr['afterLight']}")
        assert_valid_viewbox(mr["afterLight"], "afterLight")


if __name__ == "__main__":
    unittest.main(verbosity=2)
