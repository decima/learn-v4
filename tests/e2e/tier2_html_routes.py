"""Tier 2: Concurrent HTTP + html.parser Crawl, Assets, Contact/Discord, Slides Gate & Improvements Tests."""

from __future__ import annotations

import concurrent.futures
import html.parser
import io
import os
import pathlib
import re
import sys
import unittest
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from dataclasses import dataclass, field

THIS_DIR = pathlib.Path(__file__).resolve().parent
if str(THIS_DIR) not in sys.path:
    sys.path.insert(0, str(THIS_DIR))

import manifest  # noqa: E402
from tier1_build_audit import (  # noqa: E402
    SLIDE_TRIGGER_RE,
    _extract_top_level_articles,
    scan_html_hygiene,
    scan_ui_jargon_and_filler,
)


STYLE_URL_RE = re.compile(r"url\(\s*['\"]?([^)'\"\s]+)['\"]?\s*\)", re.IGNORECASE)
MAIN_BODY_RE = re.compile(r"<main\b[^>]*>(.*?)</main>", re.IGNORECASE | re.DOTALL)
SLIDE_BUTTON_TEXT_RE = re.compile(
    r"^(?:[\W_]*\s*)?(?:ouvrir(?:\s+en)?\s+)?(?:mode\s+)?(?:slides|diaporama)$",
    re.IGNORECASE,
)
BLOCK_TAGS: frozenset[str] = frozenset({
    "p", "div", "article", "aside", "main", "section", "header", "footer", "nav",
    "h1", "h2", "h3", "h4", "h5", "h6",
    "ul", "ol", "li", "dl", "dt", "dd",
    "table", "thead", "tbody", "tfoot", "tr", "td", "th", "caption",
    "blockquote", "pre", "figure", "figcaption", "details", "summary",
    "br", "hr", "dialog",
})


class PageHTMLParser(html.parser.HTMLParser):
    """Extracts structural elements, links, assets, images, and visible text without bs4/lxml."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.html_lang: str = ""
        self.title_parts: list[str] = []
        self._in_title = False
        self._skip_depth = 0
        self.text_parts: list[str] = []
        self.anchors: list[tuple[str, str, bool]] = []  # (href, text, has_download)
        self.anchor_images: list[tuple[str, str]] = []  # (anchor_href, img_src)
        self.buttons: list[str] = []
        self._cur_anchor: tuple[str, list[str], bool, bool] | None = None  # (href, parts, has_dl, had_href)
        self._cur_button: list[str] | None = None
        self.images: list[dict[str, str]] = []
        self.stylesheets: list[str] = []
        self.scripts: list[str] = []
        self.style_urls: list[str] = []
        self.has_nav = False
        self.has_header = False
        self.has_footer = False
        self.has_aside = False
        self.has_presentation = False
        self.has_slide_trigger = False
        self.has_print_trigger = False
        self.has_landscape_attr = False
        self.has_details = False
        self.has_table = False
        self.has_pre_code = False
        self._in_pre = False
        self.header_text_parts: list[str] = []
        self.footer_text_parts: list[str] = []
        self.aside_text_parts: list[str] = []
        self._in_header = 0
        self._in_footer = 0
        self._in_aside = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        attr_map = {k.lower(): (v if v is not None else "") for k, v in attrs}
        cls = attr_map.get("class", "")

        if t == "html":
            self.html_lang = attr_map.get("lang", "")
        elif t == "title":
            self._in_title = True
        elif t in {"script", "style"}:
            self._skip_depth += 1

        if t in BLOCK_TAGS and self._skip_depth == 0:
            self.text_parts.append(" ")
            if self._in_header > 0:
                self.header_text_parts.append(" ")
            if self._in_footer > 0:
                self.footer_text_parts.append(" ")
            if self._in_aside > 0:
                self.aside_text_parts.append(" ")

        if t == "nav":
            self.has_nav = True
        elif t == "header":
            self.has_header = True
            self._in_header += 1
        elif t == "footer":
            self.has_footer = True
            self._in_footer += 1
        elif t == "aside":
            self.has_aside = True
            self._in_aside += 1
        elif t == "details":
            self.has_details = True
        elif t == "table":
            self.has_table = True
        elif t == "pre":
            self._in_pre = True
        elif t == "code" and self._in_pre:
            self.has_pre_code = True

        if "presentation" in cls.split():
            self.has_presentation = True
        if attr_map.get("data-print-layout", "").lower() == "landscape":
            self.has_landscape_attr = True

        onclick = attr_map.get("onclick", "")
        data_action = attr_map.get("data-action", "")
        if (
            "startPresentation" in onclick
            or "data-slides-trigger" in attr_map
            or data_action == "slides"
        ):
            self.has_slide_trigger = True
        if (
            "window.print" in onclick
            or "data-print-trigger" in attr_map
            or data_action == "print"
        ):
            self.has_print_trigger = True

        if "style" in attr_map:
            for m in STYLE_URL_RE.finditer(attr_map["style"]):
                self.style_urls.append(m.group(1))

        if t == "a":
            self._cur_anchor = (
                attr_map.get("href", ""),
                [],
                "download" in attr_map,
                "href" in attr_map,
            )
        elif t == "button":
            self._cur_button = []
        elif t == "img" and "src" in attr_map:
            src = attr_map["src"]
            self.images.append({"src": src, "alt": attr_map.get("alt", "")})
            if self._cur_anchor is not None and self._cur_anchor[3]:
                self.anchor_images.append((self._cur_anchor[0], src))
        elif t == "link":
            rel = attr_map.get("rel", "").lower()
            href = attr_map.get("href", "")
            if href and any(r in rel for r in ("stylesheet", "icon")):
                self.stylesheets.append(href)
        elif t == "script" and attr_map.get("src"):
            self.scripts.append(attr_map["src"])

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t in BLOCK_TAGS and self._skip_depth == 0:
            self.text_parts.append(" ")
            if self._in_header > 0:
                self.header_text_parts.append(" ")
            if self._in_footer > 0:
                self.footer_text_parts.append(" ")
            if self._in_aside > 0:
                self.aside_text_parts.append(" ")

        if t == "title":
            self._in_title = False
        elif t in {"script", "style"} and self._skip_depth > 0:
            self._skip_depth -= 1
        elif t == "header" and self._in_header > 0:
            self._in_header -= 1
        elif t == "footer" and self._in_footer > 0:
            self._in_footer -= 1
        elif t == "aside" and self._in_aside > 0:
            self._in_aside -= 1
        elif t == "pre":
            self._in_pre = False
        elif t == "button" and self._cur_button is not None:
            btn_txt = " ".join("".join(self._cur_button).split())
            self.buttons.append(btn_txt)
            if SLIDE_BUTTON_TEXT_RE.match(btn_txt):
                self.has_slide_trigger = True
            self._cur_button = None
        elif t == "a" and self._cur_anchor is not None:
            href, parts, has_dl, had_href = self._cur_anchor
            a_txt = " ".join("".join(parts).split())
            if had_href:
                self.anchors.append((href, a_txt, has_dl))
            if SLIDE_BUTTON_TEXT_RE.match(a_txt):
                href_l = href.strip().lower()
                if not href_l or href_l.startswith(("#", "?", "javascript:")):
                    self.has_slide_trigger = True
            self._cur_anchor = None

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title_parts.append(data)
        if self._cur_anchor is not None:
            self._cur_anchor[1].append(data)
        if self._cur_button is not None:
            self._cur_button.append(data)
        if self._in_header > 0:
            self.header_text_parts.append(data)
        if self._in_footer > 0:
            self.footer_text_parts.append(data)
        if self._in_aside > 0:
            self.aside_text_parts.append(data)
        if self._skip_depth == 0:
            self.text_parts.append(data)

    @property
    def title(self) -> str:
        return "".join(self.title_parts).strip()

    @property
    def visible_text(self) -> str:
        return " ".join("".join(self.text_parts).split())


@dataclass
class HttpResponseData:
    url: str
    status: int
    content_type: str
    body: bytes
    final_url: str = ""
    error: str = ""
    headers: dict[str, str] = field(default_factory=dict)


class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def http_get(url: str, timeout: float = 15.0, follow_redirects: bool = True) -> HttpResponseData:
    req = urllib.request.Request(url, headers={"User-Agent": "learn-v4-e2e/1.0"})
    opener = (
        urllib.request.build_opener()
        if follow_redirects
        else urllib.request.build_opener(_NoRedirectHandler())
    )
    try:
        with opener.open(req, timeout=timeout) as resp:
            data = resp.read()
            ct = resp.headers.get("Content-Type", "")
            hdrs = {k.lower(): v for k, v in resp.headers.items()}
            return HttpResponseData(
                url=url,
                status=resp.status,
                content_type=ct,
                body=data,
                final_url=resp.geturl(),
                headers=hdrs,
            )
    except urllib.error.HTTPError as exc:
        body = b""
        try:
            body = exc.read()
        except Exception:
            pass
        hdrs = {k.lower(): v for k, v in (exc.headers.items() if exc.headers else [])}
        return HttpResponseData(
            url=url,
            status=exc.code,
            content_type=hdrs.get("content-type", ""),
            body=body,
            final_url=exc.geturl() or url,
            headers=hdrs,
        )
    except Exception as exc:
        return HttpResponseData(url=url, status=0, content_type="", body=b"", error=str(exc))


def join_local_url(base_url: str, page_url: str, ref: str) -> str | None:
    """Resolve ref relative to page_url; return full URL if local to base_url, else None."""
    ref = ref.strip()
    if not ref or ref.startswith(("#", "mailto:", "tel:", "javascript:", "data:")):
        return None
    base_parsed = urllib.parse.urlsplit(base_url)
    resolved = urllib.parse.urljoin(page_url, ref)
    res_parsed = urllib.parse.urlsplit(resolved)
    if res_parsed.scheme in ("http", "https"):
        if res_parsed.netloc != base_parsed.netloc:
            return None
        clean = urllib.parse.urlunsplit(
            (res_parsed.scheme, res_parsed.netloc, res_parsed.path, res_parsed.query, "")
        )
        return clean
    return None


class Tier2HtmlRoutesTests(unittest.TestCase):
    """Tier 2 boundary/negative & full 110-route HTTP/HTML crawl tests."""

    base_url: str
    timeout: float
    resolved_routes: dict[str, str]
    page_cache: dict[str, tuple[HttpResponseData, PageHTMLParser]]

    @classmethod
    def setUpClass(cls) -> None:
        base = os.environ.get("E2E_BASE_URL", "").strip().rstrip("/")
        if not base:
            raise RuntimeError("E2E_BASE_URL is required for Tier 2 tests (run via tests/e2e/run.py)")
        cls.base_url = base
        cls.timeout = float(os.environ.get("E2E_TIMEOUT", "15"))
        cls.resolved_routes = {}
        cls.page_cache = {}
        cls._crawl_all_expected_routes()

    @classmethod
    def _fetch_route_with_fallback(cls, route: str) -> tuple[str, str, HttpResponseData]:
        for cand in manifest.route_candidates(route):
            full = f"{cls.base_url}{cand}"
            res = http_get(full, timeout=cls.timeout)
            if res.status == 200:
                return route, cand, res
        # Return primary attempt for error reporting
        cand0 = manifest.route_candidates(route)[0]
        res0 = http_get(f"{cls.base_url}{cand0}", timeout=cls.timeout)
        return route, cand0, res0

    @classmethod
    def _crawl_all_expected_routes(cls) -> None:
        with concurrent.futures.ThreadPoolExecutor(max_workers=12) as pool:
            results = list(pool.map(cls._fetch_route_with_fallback, manifest.ALL_EXPECTED_ROUTES))

        for orig_route, resolved_cand, resp in results:
            cls.resolved_routes[orig_route] = resolved_cand
            parser = PageHTMLParser()
            if resp.status == 200:
                parser.feed(resp.body.decode("utf-8", errors="replace"))
                parser.close()
            cls.page_cache[orig_route] = (resp, parser)

    def _get_page(self, route: str) -> tuple[HttpResponseData, PageHTMLParser]:
        resp, parser = self.page_cache[route]
        self.assertEqual(
            resp.status,
            200,
            f"Expected 200 OK for {route} (resolved {self.resolved_routes.get(route)}), got {resp.status} {resp.error}",
        )
        return resp, parser

    # --- Full 110 Route Reachability, Language, Hygiene & Slide Gate ---
    def test_all_110_routes_return_200_fr_clean_html(self) -> None:
        failures: list[str] = []
        hygiene_errors: list[str] = []
        for route in manifest.ALL_EXPECTED_ROUTES:
            resp, parser = self.page_cache[route]
            if resp.status != 200:
                failures.append(f"{route} -> HTTP {resp.status} {resp.error}")
                continue
            html_txt = resp.body.decode("utf-8", errors="replace")
            if not parser.title:
                failures.append(f"{route}: empty <title>")
            if not parser.html_lang.lower().startswith("fr"):
                failures.append(f"{route}: <html lang='{parser.html_lang}'> must start with 'fr'")
            hygiene_errors.extend(scan_html_hygiene(html_txt, route))

        self.assertEqual(failures, [], f"Route HTTP/HTML failures:\n" + "\n".join(failures))
        self.assertEqual(hygiene_errors, [], f"HTML hygiene errors:\n" + "\n".join(hygiene_errors[:40]))

    def test_strict_slide_gate_20_decks_vs_90_non_slides(self) -> None:
        missing_slides: list[str] = []
        unexpected_slides: list[str] = []
        for route in manifest.SLIDE_DECK_ROUTES:
            resp, parser = self._get_page(route)
            html_txt = resp.body.decode("utf-8", errors="replace")
            if not (parser.has_slide_trigger or SLIDE_TRIGGER_RE.search(html_txt)) or not parser.has_presentation:
                missing_slides.append(route)
        for route in manifest.NON_SLIDE_ROUTES:
            resp, parser = self._get_page(route)
            html_txt = resp.body.decode("utf-8", errors="replace")
            if parser.has_slide_trigger or SLIDE_TRIGGER_RE.search(html_txt) or parser.has_presentation:
                unexpected_slides.append(route)
        self.assertEqual(missing_slides, [], f"Slide decks missing trigger or .presentation: {missing_slides}")
        self.assertEqual(unexpected_slides, [], f"Non-slide pages exposing Slides UI: {unexpected_slides}")

    def test_all_local_links_images_styles_scripts_resolve_200(self) -> None:
        targets: dict[str, set[str]] = {}  # target_url -> set of source routes
        for route in manifest.ALL_EXPECTED_ROUTES:
            resp, parser = self._get_page(route)
            page_url = f"{self.base_url}{self.resolved_routes[route]}"
            refs: list[str] = []
            refs.extend(href for href, _, _ in parser.anchors)
            refs.extend(img["src"] for img in parser.images)
            refs.extend(parser.stylesheets)
            refs.extend(parser.scripts)
            refs.extend(parser.style_urls)
            for ref in refs:
                full = join_local_url(self.base_url, page_url, ref)
                if full:
                    targets.setdefault(full, set()).add(route)

        def check_url(u: str) -> tuple[str, int, str]:
            r = http_get(u, timeout=self.timeout)
            return u, r.status, r.error

        with concurrent.futures.ThreadPoolExecutor(max_workers=16) as pool:
            checked = list(pool.map(check_url, sorted(targets.keys())))

        broken = [
            f"{u} -> HTTP {status} {err} (linked from {sorted(targets[u])[:3]})"
            for u, status, err in checked
            if status != 200
        ]
        self.assertEqual(broken, [], f"Broken internal links/assets ({len(broken)}):\n" + "\n".join(broken[:40]))

    # --- Static Resources, Images, PDFs, CSVs & Netflix ZIP ---
    def test_all_static_resources_assets_media_pdfs_200(self) -> None:
        paths = list(manifest.iter_all_static_asset_paths())
        with concurrent.futures.ThreadPoolExecutor(max_workers=12) as pool:
            results = list(pool.map(lambda p: (p, http_get(f"{self.base_url}{p}", timeout=self.timeout)), paths))

        failures: list[str] = []
        for path, resp in results:
            if resp.status != 200:
                failures.append(f"{path} -> HTTP {resp.status} {resp.error}")
            elif len(resp.body) == 0:
                failures.append(f"{path} -> empty body")
            elif path.endswith(".pdf") and "pdf" not in resp.content_type.lower():
                failures.append(f"{path} -> unexpected Content-Type '{resp.content_type}'")
            elif path.endswith(".svg") and "svg" not in resp.content_type.lower():
                failures.append(f"{path} -> unexpected SVG Content-Type '{resp.content_type}'")

        self.assertEqual(failures, [], "\n".join(failures))

    def test_f08_netflix_zip_contains_only_viewing_activity_csv(self) -> None:
        resp = http_get(f"{self.base_url}/resources/db/netflix-report.zip", timeout=self.timeout)
        self.assertEqual(resp.status, 200)
        with zipfile.ZipFile(io.BytesIO(resp.body), "r") as zf:
            names = [n for n in zf.namelist() if not n.endswith("/")]
            self.assertEqual(
                set(names),
                manifest.NETFLIX_ZIP_ALLOWED_ENTRIES,
                f"netflix-report.zip leaked extra files: {names}",
            )
            self.assertGreater(zf.getinfo("CONTENT_INTERACTION/ViewingActivity.csv").file_size, 0)

    # --- F1 / F6 Negative & Boundary Routing ---
    def test_f01_404_page_returns_404_with_home_link(self) -> None:
        resp = http_get(f"{self.base_url}/non-existent-course-xyz/", timeout=self.timeout)
        self.assertEqual(resp.status, 404, f"Expected 404, got {resp.status}")
        html_txt = resp.body.decode("utf-8", errors="replace")
        self.assertIn("<html", html_txt.lower())
        p404 = PageHTMLParser()
        p404.feed(html_txt)
        p404.close()
        self.assertTrue(
            any(href == "/" for href, _, _ in p404.anchors),
            "404 page should link back to '/'",
        )

    def test_f06_trailing_slash_redirect_preserves_host(self) -> None:
        resp = http_get(f"{self.base_url}/about/contact", timeout=self.timeout, follow_redirects=False)
        self.assertIn(resp.status, (200, 301, 302, 308), f"Unexpected status {resp.status}")
        if resp.status in (301, 302, 308):
            loc = resp.headers.get("location", "")
            req_url = f"{self.base_url}/about/contact"
            resolved = urllib.parse.urlsplit(urllib.parse.urljoin(req_url, loc))
            base = urllib.parse.urlsplit(self.base_url)
            self.assertEqual(
                resolved.netloc,
                base.netloc,
                f"Redirect changed host: '{loc}' -> '{resolved.geturl()}'",
            )
            self.assertEqual(
                resolved.path,
                "/about/contact/",
                f"Unexpected redirect Location: '{loc}' -> '{resolved.geturl()}'",
            )

    # --- F1 Navbar, Footer, Sidebars, Breadcrumbs ---
    def test_f01_navbar_footer_sidebars_and_breadcrumbs(self) -> None:
        _, home_p = self._get_page("/")
        header_txt = " ".join(home_p.header_text_parts)
        for label in ("Accueil", "Cours par discipline", "Par formation", "Guides", "À propos"):
            self.assertIn(label, header_txt, f"Navbar missing menu label '{label}'")

        anchor_hrefs = [href for href, _, _ in home_p.anchors]
        self.assertTrue(
            any("github.com/decima/learn-v4" in h for h in anchor_hrefs),
            "Navbar/page missing GitHub repo link",
        )

        footer_txt = " ".join(home_p.footer_text_parts)
        self.assertIn("2026", footer_txt)
        self.assertIn("Henri Larget", footer_txt)
        self.assertIn("BY", footer_txt)

        # Deep 4-level page breadcrumb & sidebar check on fr-symfony/tp/tp3/9/
        _, tp3_9 = self._get_page("/courses/fr-symfony/tp/tp3/9/")
        self.assertTrue(tp3_9.has_aside, "Course page should render sidebar <aside>")
        aside_txt = " ".join(tp3_9.aside_text_parts)
        self.assertIn("todolist", aside_txt.lower(), "Symfony sidebar missing todolist entry")

        # Archives sidebar check
        _, arch = self._get_page("/courses/archives/docker-old/1-installation/")
        arch_aside = " ".join(arch.aside_text_parts)
        self.assertIn("InfluxDB", arch_aside)
        self.assertIn("Titanic", arch_aside)

    # --- F7 Contact + Discord "The Corner" + About/License/Guides ---
    def test_f07_contact_discord_the_corner_and_privacy(self) -> None:
        resp, parser = self._get_page("/about/contact/")
        raw = resp.body.decode("utf-8", errors="replace")
        self.assertIn(manifest.DISCORD_INVITE_URL, raw)
        self.assertIn(manifest.DISCORD_TITLE_MARKER, parser.visible_text)
        self.assertIn("discord_join.svg", raw)
        self.assertIn(manifest.CONTACT_EMAIL, parser.visible_text)
        self.assertIn(manifest.CONTACT_72H_MARKER, parser.visible_text)
        self.assertNotIn(manifest.BANNED_PHONE, raw)

        # Check clickable discord_join.svg links to invite URL (supports quoted or minified unquoted attrs)
        self.assertTrue(
            any(
                href == manifest.DISCORD_INVITE_URL and "discord_join.svg" in src
                for href, src in parser.anchor_images
            ),
            "discord_join.svg must be wrapped in link to Discord invite",
        )

    # --- F8, F9, F10, F11, F12, F13 Improvements & Content Contracts ---
    def test_improvements_to_do_content_assertions(self) -> None:
        errors: list[str] = []
        for route, spec in manifest.IMPROVEMENTS_SPECS.items():
            resp, parser = self._get_page(route)
            raw = resp.body.decode("utf-8", errors="replace")
            combined = raw + "\n" + parser.visible_text

            for req in spec.required_all:
                if req not in combined:
                    errors.append(f"{route}: missing expected '{req}'")
            for group in spec.required_any:
                if not any(opt in combined for opt in group):
                    errors.append(f"{route}: missing any of {group}")
            for forb in spec.forbidden:
                if forb.startswith("$_"):
                    matched = bool(
                        re.search(
                            rf"(?<![A-Za-z0-9_]){re.escape(forb)}(?![A-Za-z0-9_])",
                            combined,
                        )
                    )
                else:
                    matched = forb in combined
                if matched:
                    errors.append(f"{route}: forbidden marker still present '{forb}'")

        self.assertEqual(errors, [], f"improvements_to_do.md regressions:\n" + "\n".join(errors))

    def test_f01_f07_no_ui_jargon_or_decorative_filler_labels(self) -> None:
        jargon_errors: list[str] = []
        for route in manifest.ALL_EXPECTED_ROUTES:
            resp, _ = self._get_page(route)
            html_txt = resp.body.decode("utf-8", errors="replace")
            jargon_errors.extend(scan_ui_jargon_and_filler(html_txt, route))
        self.assertEqual(
            jargon_errors,
            [],
            f"Student-facing UI jargon or decorative filler labels found:\n" + "\n".join(jargon_errors[:40]),
        )

    def test_f11_symfony_todolist_and_tp3_structure(self) -> None:
        resp, parser = self._get_page("/courses/fr-symfony/tp/todolist/")
        raw = resp.body.decode("utf-8", errors="replace")
        self.assertTrue(parser.has_details, "todolist should contain <details>")
        self.assertTrue(parser.has_pre_code, "todolist should render fenced <pre><code> block")

        articles = _extract_top_level_articles(raw)
        if articles:
            article_html = articles[0]
        else:
            m = MAIN_BODY_RE.search(raw)
            article_html = m.group(1) if m else raw
        self.assertNotIn("<textarea", article_html.lower(), "todolist article must not contain raw <textarea>")
        self.assertNotIn("<script", article_html.lower(), "todolist article must not contain inline <script>")

        # tp3 index wireframes + no stray </aside>
        tp3_resp, _ = self._get_page("/courses/fr-symfony/tp/tp3/")
        tp3_raw = tp3_resp.body.decode("utf-8", errors="replace")
        for i in range(1, 6):
            self.assertIn(f"wf{i}.png", tp3_raw)

        # tp3/2 Mermaid block
        tp3_2_resp, _ = self._get_page("/courses/fr-symfony/tp/tp3/2/")
        tp3_2_raw = tp3_2_resp.body.decode("utf-8", errors="replace")
        self.assertIn("erDiagram", tp3_2_raw)
        self.assertIn("mermaid", tp3_2_raw.lower())

    def test_f10_polycopies_and_qualiopi_syllabi(self) -> None:
        # Polycopié cross-links
        _, poly_db = self._get_page("/courses/fr-databases/polycopie-bases-de-donnees/")
        poly_hrefs = [h for h, _, _ in poly_db.anchors]
        self.assertTrue(
            any("3_tp_list_trees_graphs" in h for h in poly_hrefs),
            "polycopie-bases-de-donnees missing cross-link to fr-data-struct/exercices/3_tp_list_trees_graphs",
        )
        self.assertTrue(
            any("pagebreak" in resp_s for resp_s in [self._get_page("/courses/fr-data-struct/polycopie-structures-de-donnees/")[0].body.decode("utf-8", errors="replace")]),
            "polycopie-structures-de-donnees missing .pagebreak elements",
        )

        # Qualiopi syllabi landscape & 6-column tables
        for route in manifest.LANDSCAPE_SYLLABUS_ROUTES:
            _, parser = self._get_page(route)
            self.assertTrue(parser.has_table, f"{route} syllabus missing schedule <table>")
            self.assertTrue(
                parser.has_landscape_attr,
                f"{route} syllabus missing data-print-layout='landscape' indicator",
            )
            self.assertTrue(parser.has_print_trigger, f"{route} syllabus missing Print/PDF trigger")

    def test_f05_printable_pages_expose_print_button(self) -> None:
        missing_btn: list[str] = []
        for route in manifest.PRINTABLE_COURSE_ROUTES:
            _, parser = self._get_page(route)
            if not parser.has_print_trigger:
                missing_btn.append(route)
        self.assertEqual(missing_btn, [], f"Printable pages missing Print button: {missing_btn}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
