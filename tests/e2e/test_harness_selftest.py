"""Offline self-tests verifying server.py, manifest.py, cdp_probe.mjs, and Tiers 1–4 detectors."""

from __future__ import annotations

import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import urllib.request
import zipfile

THIS_DIR = pathlib.Path(__file__).resolve().parent
if str(THIS_DIR) not in sys.path:
    sys.path.insert(0, str(THIS_DIR))

import manifest  # noqa: E402
from cdp_client import CDPProbeClient  # noqa: E402
from server import StaticSiteServer  # noqa: E402
from tier1_build_audit import (  # noqa: E402
    PRESENTATION_CLASS_RE,
    SLIDE_TRIGGER_RE,
    check_tp_infra_dir,
    inspect_netflix_zip,
    scan_html_hygiene,
    scan_ui_jargon_and_filler,
)
from tier2_html_routes import PageHTMLParser, http_get  # noqa: E402


GOOD_SVG = '<svg xmlns="http://www.w3.org/2000/svg" width="40" height="40"><rect width="40" height="40" fill="#2563eb"/></svg>'

MOCK_THEME_HEAD_JS = """<script>
(function(){try{var t=localStorage.getItem('h91-theme')||'h91-light';document.documentElement.setAttribute('data-theme',t);}catch(e){document.documentElement.setAttribute('data-theme','h91-light');}})();
</script>"""

MOCK_THEME_TOGGLE_JS = """
document.addEventListener('DOMContentLoaded', function() {
  var btn = document.querySelector('[data-theme-toggle]');
  if (!btn) return;
  btn.addEventListener('click', function() {
    var cur = document.documentElement.getAttribute('data-theme') || 'h91-light';
    var next = cur === 'h91-dark' ? 'h91-light' : 'h91-dark';
    document.documentElement.setAttribute('data-theme', next);
    try { localStorage.setItem('h91-theme', next); } catch (_) {}
  });
});
"""

MOCK_PRINT_AND_SLIDE_CSS = """
body { font-family: Inter, sans-serif; color: #1e293b; background: #ffffff; margin: 0; }
[data-theme="h91-dark"] body { color: #cbd5e1; background: #111827; }
.alert-important { color: rgb(124, 58, 237); background-color: rgba(124, 58, 237, 0.051); padding: 8px; }
[data-theme="h91-dark"] .alert-important { color: rgb(167, 139, 250); background-color: rgba(167, 139, 250, 0.051); }
.hidden { display: none; }
.columns { display: flex; flex-direction: row; gap: 16px; }
@media (max-width: 640px) { .columns { flex-direction: column; } }
.presentation-container { position: fixed; inset: 0; background: #ffffff; z-index: 9999; }
.presentation-container:has(.presentation:not(.bespoke-parent)) { display: none; }
.bespoke-slide { display: none; padding: 24px; }
.bespoke-slide.bespoke-active { display: block; }
.bespoke-bullet-inactive { opacity: 0; }
.bespoke-bullet-active { opacity: 1; }
.bespoke-progress-parent { width: 100%; height: 4px; background: #e5e7eb; }
.bespoke-progress-bar { height: 4px; background: #2563eb; width: 33%; }
.hide-on-slides { display: block; }
.presentation .hide-on-slides { display: none; }
@page { size: A4 portrait; margin: 15mm; }
@page landscape { size: A4 landscape; margin: 12mm; }
@media print {
  header, footer, aside, #TableOfContents, .action-bar, .presentation-container { display: none !important; }
  main, article { display: block !important; color: #000000 !important; background: #ffffff !important; }
  pre { white-space: pre-wrap !important; word-break: break-word !important; }
  .pagebreak { break-before: page; page-break-before: always; }
  .callout, table, figure { break-inside: avoid; page-break-inside: avoid; }
}
"""

MOCK_SLIDE_JS = """
window.startPresentation = function(sel) {
  var pres = document.querySelector(sel);
  var container = pres.parentElement;
  container.classList.remove('hidden');
  pres.classList.add('bespoke-parent');
  var slides = Array.from(pres.querySelectorAll('section'));
  var idx = 0;
  function render() {
    slides.forEach(function(s, i) {
      s.classList.add('bespoke-slide');
      s.classList.toggle('bespoke-active', i === idx);
      s.classList.toggle('bespoke-inactive', i !== idx);
    });
    var bar = document.querySelector('.bespoke-progress-bar');
    if (bar) bar.style.width = (((idx + 1) / slides.length) * 100) + '%';
    /*SYNC_HASH*/location.hash = '#' + (idx + 1);
  }
  if (location.hash && /^#\\d+$/.test(location.hash)) {
    var h = parseInt(location.hash.slice(1), 10) - 1;
    idx = Math.max(0, Math.min(slides.length - 1, h));
  }
  render();
  window.__e2eKeyHandler = function(e) {
    if (e.key === 'ArrowRight' || e.key === ' ') {
      var inactive = slides[idx].querySelector('.bespoke-bullet-inactive');
      if (inactive) {
        inactive.classList.remove('bespoke-bullet-inactive');
        inactive.classList.add('bespoke-bullet-active');
        return;
      }
      if (idx < slides.length - 1) { idx++; render(); }
    } else if (e.key === 'ArrowLeft') {
      if (idx > 0) { idx--; render(); }
    } else if (e.key === 'Escape') {
      container.classList.add('hidden');
      pres.classList.remove('bespoke-parent');
    }
  };
  document.addEventListener('keydown', window.__e2eKeyHandler);
};
"""


def build_mock_site(
    root: pathlib.Path,
    *,
    bad_header_print: bool = False,
    bad_drawer_header_print: bool = False,
    bad_escape_overlay: bool = False,
    bad_hash_sync: bool = False,
    bad_slide_columns_stack: bool = False,
) -> None:
    (root / "css").mkdir(parents=True, exist_ok=True)
    (root / "js").mkdir(parents=True, exist_ok=True)
    (root / "assets").mkdir(parents=True, exist_ok=True)
    (root / "slides").mkdir(parents=True, exist_ok=True)
    (root / "sub").mkdir(parents=True, exist_ok=True)
    (root / "landscape").mkdir(parents=True, exist_ok=True)
    (root / "broken").mkdir(parents=True, exist_ok=True)
    (root / "overflow").mkdir(parents=True, exist_ok=True)

    css_txt = MOCK_PRINT_AND_SLIDE_CSS
    if bad_header_print or bad_drawer_header_print:
        css_txt = css_txt.replace("header, ", "")
    if bad_slide_columns_stack:
        css_txt += "\n.presentation .columns { flex-direction: column !important; }\n"
    (root / "css" / "site.css").write_text(css_txt, encoding="utf-8")

    slide_js = MOCK_SLIDE_JS
    if bad_hash_sync:
        slide_js = slide_js.replace("/*SYNC_HASH*/location.hash = '#' + (idx + 1);", "")
    (root / "js" / "slides.js").write_text(slide_js, encoding="utf-8")
    (root / "js" / "theme.js").write_text(MOCK_THEME_TOGGLE_JS, encoding="utf-8")
    (root / "assets" / "ok.svg").write_text(GOOD_SVG, encoding="utf-8")

    # Minified unquoted 404.html (matches hugo --gc --minify)
    (root / "404.html").write_text(
        '<!doctype html><html lang=fr-FR><head><title>404</title></head>'
        '<body><h1>404</h1><a href=/ class=btn>Accueil</a></body></html>',
        encoding="utf-8",
    )
    (root / "sub" / "index.html").write_text(
        f'<!doctype html><html lang="fr-FR"><head><title>Sub</title>{MOCK_THEME_HEAD_JS}'
        '<link rel="stylesheet" href="/css/site.css"><script src="/js/theme.js"></script></head>'
        '<body><header><nav>Nav</nav><button data-theme-toggle>Theme</button></header>'
        '<main><article><p>Sub</p></article></main></body></html>',
        encoding="utf-8",
    )
    (root / "landscape" / "index.html").write_text(
        '<!doctype html><html lang=fr-FR><head><title>Syllabus</title>'
        '<link rel="stylesheet" href="/css/site.css"></head>'
        '<body data-print-layout=landscape><header>H</header>'
        '<main><article><h1>Syllabus</h1><table><tr><td>J1</td></tr></table></article></main>'
        '<footer>F</footer></body></html>',
        encoding="utf-8",
    )

    header_markup = (
        '<div class="drawer"><header class="site-header"><nav>Accueil</nav></header></div>'
        if bad_drawer_header_print
        else '<header><nav>Accueil</nav><button data-theme-toggle>Theme</button></header>'
    )
    (root / "index.html").write_text(
        f'<!doctype html><html lang="fr-FR"><head><meta charset="utf-8"><title>Mock Home</title>{MOCK_THEME_HEAD_JS}'
        '<link rel="stylesheet" href="/css/site.css"><script src="/js/theme.js"></script></head>'
        f'<body>{header_markup}<aside>Sidebar</aside>'
        '<main><article><h1>Bienvenue</h1>'
        '<div class="action-bar"><button data-print-trigger onclick="window.print()">Print</button></div>'
        '<div class="columns"><div>Col 1</div><div>Col 2</div></div>'
        '<img src="/assets/ok.svg" alt="ok">'
        '<div class="callout alert alert-important">Note importante</div>'
        '<pre><code>line 1\nline 2</code></pre>'
        '<div class="pagebreak"></div>'
        '</article></main><aside>TOC</aside><footer>2026 decima — Henri Larget</footer></body></html>',
        encoding="utf-8",
    )

    container_style = ' style="display:flex"' if bad_escape_overlay else ""
    (root / "slides" / "index.html").write_text(
        '<!doctype html><html lang="fr-FR"><head><meta charset="utf-8"><title>Mock Slides</title>'
        '<link rel="stylesheet" href="/css/site.css"><script src="/js/slides.js"></script></head>'
        '<body><header>Header</header><main><article>'
        '<div class="action-bar"><button data-slides-trigger onclick="startPresentation(\'#presentation\')">Slides</button></div>'
        '<p>Article body</p>'
        f'<div class="presentation-container hidden"{container_style}><article class="presentation" id="presentation">'
        '<section style="background-image:url(\'/assets/ok.svg\')"><h1>Titre Couverture</h1></section>'
        '<section><h2>Slide 2</h2><ul><li class="bespoke-bullet bespoke-bullet-inactive">Point A</li></ul>'
        '<div class="columns"><div>Col L</div><div>Col R</div></div>'
        '<div class="hide-on-slides">Hidden</div></section>'
        '<section><h2>YAML</h2><pre><code>---\ntitle: Test\n---</code></pre></section>'
        '</article><div class="bespoke-progress-parent"><div class="bespoke-progress-bar"></div></div></div>'
        '</article></main><footer>Footer</footer></body></html>',
        encoding="utf-8",
    )
    (root / "broken" / "index.html").write_text(
        '<!doctype html><html lang="fr-FR"><head><title>Broken</title></head>'
        '<body><img src="/assets/missing.png" alt="missing">'
        '<script>console.error("synthetic-console-error");</script></body></html>',
        encoding="utf-8",
    )
    (root / "overflow" / "index.html").write_text(
        '<!doctype html><html lang="fr-FR"><head><title>Overflow</title>'
        '<link rel="stylesheet" href="/css/site.css"></head>'
        '<body><header>H</header><main><article>'
        '<div style="width:2500px;height:20px;">wide</div>'
        '</article></main></body></html>',
        encoding="utf-8",
    )


class HarnessSelfTest(unittest.TestCase):
    """Self-tests verifying the E2E suite accurately passes clean fixtures and catches injected bugs."""

    def test_manifest_counts_and_invariants(self) -> None:
        self.assertEqual(len(manifest.ALL_EXPECTED_ROUTES), 110)
        self.assertEqual(len(manifest.SLIDE_DECK_ROUTES), 20)
        self.assertEqual(len(manifest.NON_SLIDE_ROUTES), 90)
        self.assertEqual(
            len(set(manifest.SLIDE_DECK_ROUTES) | set(manifest.NON_SLIDE_ROUTES)),
            110,
        )
        self.assertTrue(set(manifest.SLIDE_DECK_ROUTES).isdisjoint(set(manifest.NON_SLIDE_ROUTES)))
        self.assertEqual(len(manifest.ALL_RESOURCES_FILES), 16)
        self.assertEqual(len(manifest.ASSETS_FILES), 7)

    def test_server_serves_mime_types_and_custom_404(self) -> None:
        with tempfile.TemporaryDirectory(prefix="e2e-selftest-srv-") as tmp:
            pub = pathlib.Path(tmp)
            build_mock_site(pub)
            with StaticSiteServer(pub) as srv:
                r_home = http_get(f"{srv.base_url}/")
                self.assertEqual(r_home.status, 200)
                self.assertIn("text/html", r_home.content_type)

                r_svg = http_get(f"{srv.base_url}/assets/ok.svg")
                self.assertEqual(r_svg.status, 200)
                self.assertEqual(r_svg.content_type, "image/svg+xml")

                r_css = http_get(f"{srv.base_url}/css/site.css")
                self.assertEqual(r_css.status, 200)
                self.assertIn("text/css", r_css.content_type)

                r_redir = http_get(f"{srv.base_url}/sub", follow_redirects=False)
                self.assertEqual(r_redir.status, 301)

                r_404 = http_get(f"{srv.base_url}/does-not-exist/")
                self.assertEqual(r_404.status, 404)
                p404 = PageHTMLParser()
                p404.feed(r_404.body.decode("utf-8"))
                p404.close()
                self.assertTrue(any(h == "/" for h, _, _ in p404.anchors))

    def test_trailing_slash_redirect_relative_and_cross_host(self) -> None:
        import http.server
        import threading
        from tier2_html_routes import Tier2HtmlRoutesTests

        class _RedirectHandler(http.server.BaseHTTPRequestHandler):
            location_value = "contact/"

            def do_GET(self) -> None:  # noqa: N802
                self.send_response(301)
                self.send_header("Location", self.location_value)
                self.end_headers()

            def log_message(self, format: str, *args: object) -> None:
                return

        class _LiveRedirectCase(Tier2HtmlRoutesTests):
            @classmethod
            def setUpClass(cls) -> None:
                pass

            @classmethod
            def tearDownClass(cls) -> None:
                pass

        srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _RedirectHandler)
        t = threading.Thread(target=srv.serve_forever, daemon=True)
        t.start()
        try:
            host, port = srv.server_address
            case = _LiveRedirectCase("test_f06_trailing_slash_redirect_preserves_host")
            case.base_url = f"http://{host}:{port}"
            case.timeout = 5.0

            _RedirectHandler.location_value = "contact/"
            case.test_f06_trailing_slash_redirect_preserves_host()

            _RedirectHandler.location_value = "/about/contact/"
            case.test_f06_trailing_slash_redirect_preserves_host()

            _RedirectHandler.location_value = "https://evil.example/about/contact/"
            with self.assertRaises(AssertionError):
                case.test_f06_trailing_slash_redirect_preserves_host()
        finally:
            srv.shutdown()
            srv.server_close()
            t.join(timeout=2)

    def test_tier1_hygiene_zip_and_tp_infra_detectors(self) -> None:
        # Clean HTML with legitimate <aside>...</aside> sidebar & TOC, <pre><code>:::</code></pre>, and unquoted attrs passes
        clean_html = (
            '<html lang=fr-FR><body>'
            '<aside>Sidebar</aside>'
            '<article><div class=prose><p>2<sup>7</sup> = 128</p>'
            '<pre><code>::: {.callout-note}\nexample\n:::</code></pre>'
            '<a href=/courses/fr-git/images/github-git-cheat-sheet.pdf>PDF</a></div></article>'
            '<aside>TOC</aside></body></html>'
        )
        self.assertEqual(scan_html_hygiene(clean_html, "clean.html"), [])

        # Clean nested <article class="presentation"> inside outer <article> with balanced sidebars passes
        clean_slide_html = (
            '<html lang=fr-FR><body>'
            '<aside>Sidebar</aside>'
            '<main><article>'
            '<div class="action-bar"><button data-slides-trigger onclick="startPresentation(\'#presentation\')">Mode Slides</button></div>'
            '<div class="presentation-container hidden"><article class="presentation" id="presentation">'
            '<section><h1>Slide 1</h1></section></article></div>'
            '<div class="prose"><p>Contenu propre</p></div>'
            '</article></main>'
            '<aside>TOC</aside></body></html>'
        )
        self.assertEqual(scan_html_hygiene(clean_slide_html, "courses/fr-databases/postgresql/index.html"), [])

        # Chroma syntax-highlighted Twig/code inside <pre> and external third-party PDF references must pass
        clean_chroma_and_ext_pdf = (
            '<html lang=fr-FR><body>'
            '<article><div class=prose>'
            '<pre class="chroma"><code><span class="cp">{{</span> <span class="nv">title</span> <span class="cp">}}</span></code></pre>'
            '<p><a href="https://www.gnu.org/software/emacs/refcards/pdf/refcard.pdf">Emacs</a></p>'
            '</div></article></body></html>'
        )
        self.assertEqual(scan_html_hygiene(clean_chroma_and_ext_pdf, "courses/fr-symfony/7-twig/index.html"), [])

        # Injected regressions must be caught (including Goldmark <p>:::</p> 8c, unquoted dead PDF,
        # stray </aside> with sidebars, and nested <article class="presentation"> masking stray </aside> with unclosed sidebar)
        bad_samples = [
            ('<html lang=en-US><body>ok</body></html>', "fr-FR"),
            ('<html lang="fr-FR"><body>ZgotmplZ</body></html>', "ZgotmplZ"),
            ('<html lang="fr-FR"><body>%!s(MISSING)</body></html>', "%!s(MISSING)"),
            ('<html lang="fr-FR"><body>\n::: {.callout-note}\nhi\n:::\n</body></html>', ":::"),
            ('<html lang="fr-FR"><body><article><p>::: columns</p><p>:::</p></article></body></html>', "Goldmark <p>:::</p> (8c)"),
            ('<html lang="fr-FR"><body>{{< reveal >}}</body></html>', "{{<"),
            ('<html lang="fr-FR"><body><pre><code><span class="cp">{{</span></code></pre><p>{{% note %}}</p></body></html>', "Unrendered Hugo shortcode outside <pre>"),
            ('<html lang="fr-FR"><body>when-format="html"</body></html>', "when-format"),
            ('<html lang="fr-FR"><body>{width="220px"}</body></html>', "{width="),
            ('<html lang="fr-FR"><body></aside></body></html>', "standalone </aside>"),
            ('<html lang="fr-FR"><body><aside>Sidebar</aside><article><p>tp3</p></aside></article><aside>TOC</aside></body></html>', "stray </aside> with sidebars"),
            (
                '<html lang=fr-FR><body><aside>UnclosedSidebar<main><article>'
                '<div class="presentation-container"><article class="presentation"><section>Slide</section></article></div>'
                '<div class="prose"><p>stray</p></aside></div>'
                '</article></main></body></html>',
                "nested <article class='presentation'> + stray </aside> with unclosed sidebar",
            ),
            ('<html lang="fr-FR"><body>$2^7 = 128$</body></html>', "$2^7 = 128$"),
            ('<html lang="fr-FR"><body>h.larget@gmail.com</body></html>', "h.larget@gmail.com"),
            ('<html lang="fr-FR"><body>06.81.79.05.20</body></html>', "06.81.79.05.20"),
            ('<html lang="fr-FR"><body>pw: ****2K</body></html>', "****2K"),
            ('<html lang="fr-FR"><body>https://course.larget.fr/x.png</body></html>', "course.larget.fr"),
            ('<html lang="fr-FR"><body><a href="1_data_types.pdf">PDF</a></body></html>', "Typst PDF quoted"),
            ('<html lang="fr-FR"><body><a href=1_data_types.pdf>PDF</a></body></html>', "Typst PDF unquoted"),
            ('<html lang="fr-FR"><body><a href="https://v4.h91.co/foo.pdf">PDF</a></body></html>', "Internal host Typst PDF"),
            ('<html lang="fr-FR"><body><a href="/courses/fr-databases/foo.pdf">PDF</a></body></html>', "Root-relative Typst PDF"),
        ]
        for html_str, marker in bad_samples:
            errs = scan_html_hygiene(html_str, "bad.html")
            self.assertGreater(len(errs), 0, f"Detector failed to catch injected regression: {marker}")

        # Minified slide trigger & presentation class matching (F7)
        self.assertTrue(SLIDE_TRIGGER_RE.search('<button data-action=slides>Go</button>'))
        self.assertTrue(PRESENTATION_CLASS_RE.search('<article class=presentation id=presentation>'))
        self.assertIsNone(PRESENTATION_CLASS_RE.search('<div class="presentation-container">'))

        # ZIP detector
        with tempfile.TemporaryDirectory(prefix="e2e-selftest-zip-") as tmp:
            tdir = pathlib.Path(tmp)
            good_zip = tdir / "good.zip"
            with zipfile.ZipFile(good_zip, "w") as zf:
                zf.writestr("CONTENT_INTERACTION/ViewingActivity.csv", "Profile,Title\na,b\n")
            self.assertEqual(inspect_netflix_zip(good_zip), [])

            bad_zip = tdir / "bad.zip"
            with zipfile.ZipFile(bad_zip, "w") as zf:
                zf.writestr("CONTENT_INTERACTION/ViewingActivity.csv", "Profile,Title\na,b\n")
                zf.writestr("PAYMENT_AND_BILLING/BillingHistory.csv", "secret")
            self.assertGreater(len(inspect_netflix_zip(bad_zip)), 0)

            # Mock tp-infra detector (164 files valid vs 18085 / SyntaxError)
            tp = tdir / "tp-infra"
            tp.mkdir()
            (tp / "docker-compose.yml").write_text("services:\n  embedder:\n    ports: ['8085:8085']\n", encoding="utf-8")
            for i in range(manifest.TP_INFRA_PY_COUNT):
                (tp / f"m{i}.py").write_text("PORT = 8085\n", encoding="utf-8")
            for i in range(manifest.TP_INFRA_FILE_COUNT - 14):
                (tp / f"f{i}.txt").write_text("ok\n", encoding="utf-8")
            self.assertEqual(check_tp_infra_dir(tp), [])

            (tp / "m0.py").write_text("PORT = 18085\n", encoding="utf-8")
            self.assertTrue(any("18085" in e for e in check_tp_infra_dir(tp)))

            (tp / "m0.py").write_text("def broken(:\n", encoding="utf-8")
            self.assertTrue(any("syntax error" in e.lower() for e in check_tp_infra_dir(tp)))

            # Real repository tp-infra/ (excluding __pycache__) must pass with 164 files
            real_tp = THIS_DIR.parents[1] / "tp-infra"
            if real_tp.is_dir():
                self.assertEqual(check_tp_infra_dir(real_tp), [])
                copied_tp = tdir / "tp-infra-real-copy"
                shutil.copytree(real_tp, copied_tp, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
                self.assertEqual(check_tp_infra_dir(copied_tp), [])

    def test_ui_jargon_and_decorative_filler_label_detector(self) -> None:
        # Clean student-facing pages & legitimate course technical content must pass
        clean_home = (
            '<!doctype html><html lang=fr-FR><head>'
            '<meta name="generator" content="Hugo 0.147.3">'
            '<meta name="description" content="Plateforme de cours — Données, Web, Systèmes">'
            '<title>h91.co — Plateforme de cours</title></head>'
            '<body><header><nav><a href="/">Accueil</a></nav></header>'
            '<main><article><div class="hero-banner"><h1>Tous mes cours</h1></div>'
            '<div class="module-cards"><div class="module-card"><div class="module-meta">2 JOURS (14H)</div></div></div>'
            '</article></main><footer>© 2026 decima — Henri Larget</footer></body></html>'
        )
        self.assertEqual(scan_ui_jargon_and_filler(clean_home, "index.html"), [])
        self.assertEqual(scan_html_hygiene(clean_home, "/"), [])

        # Course teaching prose & slides mentioning hugo.toml or @tailwindcss inside <pre><code> must pass
        # (including when <article class="presentation"> is nested inside .action-bar like Hugo actionBar.html)
        clean_2_formats = (
            '<!doctype html><html lang=fr-FR><head>'
            '<meta name="generator" content="Hugo 0.147.3">'
            '<meta name="description" content="Formats d\'échange">'
            '<title>Formats de fichiers | h91.co</title></head>'
            '<body><header><nav>Accueil</nav></header>'
            '<main><article><div class="action-bar">'
            '<button type="button" onclick="window.print()">Imprimer / PDF</button>'
            '<button type="button" onclick="startPresentation(\'#presentation\')">Mode Slides</button>'
            '<div class="presentation-container hidden"><div class="presentation-controls"><button>Quitter</button></div>'
            '<article class="presentation" id="presentation"><section><p><strong>Hugo</strong> (<code>hugo.toml</code>)</p></section></article></div>'
            '</div><div class="prose">'
            '<p>Standard de configuration : <strong>Hugo</strong> (<code>hugo.toml</code>).</p>'
            '<pre><code>&lt;script src="https://unpkg.com/@tailwindcss/browser@4"&gt;&lt;/script&gt;</code></pre>'
            '</div></article></main><aside>Sur cette page</aside><footer>2026 Henri Larget</footer></body></html>'
        )
        self.assertEqual(scan_html_hygiene(clean_2_formats, "courses/fr-data-struct/2_formats/index.html"), [])

        # Injected UI jargon & decorative filler labels must fail loudly
        bad_ui_cases = [
            ("index.html", '<html lang=fr-FR><head><title>Cours</title></head><body><div class="hero-banner"><p>Web · PDF · Slides</p></div></body></html>', "Web · PDF · Slides in hero"),
            ("index.html", '<html lang=fr-FR><head><title>Cours</title></head><body><div class="module-cards"><div class="module-meta">Web · PDF (@media print) · Slides Bespoke.js</div></div></body></html>', "Web · PDF (@media print) · Slides Bespoke.js"),
            ("courses/index.html", '<html lang=fr-FR><head><title>Cours</title></head><body><p>Export PDF (@media print) disponible</p></body></html>', "@media print on catalog"),
            ("courses/fr-databases/postgresql/index.html", '<html lang=fr-FR><head><title>PG</title></head><body><div class="action-bar"><button>Slides Bespoke.js</button></div></body></html>', "Bespoke.js in action-bar button"),
            ("about/index.html", '<html lang=fr-FR><head><title>À propos</title></head><body><footer>Design avec DaisyUI et Tailwind CSS</footer></body></html>', "DaisyUI/Tailwind CSS in footer"),
            ("formations/index.html", '<html lang=fr-FR><head><title>Formations</title></head><body><main><article><p>Site généré avec Hugo et Tailwind.</p></article></main></body></html>', "Hugo/Tailwind on formations"),
            ("courses/fr-databases/index.html", '<html lang=fr-FR><head><meta name="description" content="Cours Hugo + Tailwind"><title>BDD</title></head><body><p>ok</p></body></html>', "Hugo/Tailwind in meta description"),
            ("courses/fr-databases/index.html", '<html lang=fr-FR><head><title>BDD — Hugo</title></head><body><header><nav>Hugo</nav></header></body></html>', "Hugo in title/navbar"),
            ("courses/fr-databases/index.html", '<html lang=fr-FR><head><title>BDD</title></head><body><aside>Propulsé par Tailwind</aside></body></html>', "Tailwind in aside"),
            ("index.html", '<html lang=fr-FR><head><title>T</title></head><body><div class=module-card><span class=badge>Hugo</span><a href=/x/>Cours</a></div></body></html>', "minified <span class=badge>Hugo</span><a ...>"),
            ("index.html", '<html lang=fr-FR><head><title>T</title></head><body><div class=module-card><span class=module-meta>Web &middot; PDF &middot; Slides</span><a href=/x/>Cours</a></div></body></html>', "minified <span class=module-meta>Web · PDF · Slides</span><a ...>"),
            ("courses/fr-databases/postgresql/index.html", '<html lang=fr-FR><head><title>T</title></head><body><div class=action-bar><button>Hugo</button><button>Imprimer</button></div></body></html>', "minified <button>Hugo</button><button>Imprimer</button>"),
            ("courses/fr-databases/postgresql/index.html", '<html lang=fr-FR><head><title>T</title></head><body><div class=action-bar><span class=badge>Tailwind</span><button>Imprimer</button></div></body></html>', "minified <span class=badge>Tailwind</span><button>Imprimer</button>"),
        ]
        for rel, html_str, desc in bad_ui_cases:
            jargon_errs = scan_ui_jargon_and_filler(html_str, rel)
            self.assertGreater(len(jargon_errs), 0, f"scan_ui_jargon_and_filler failed to catch: {desc}")
            errs = scan_html_hygiene(html_str, rel)
            self.assertGreater(len(errs), 0, f"UI jargon detector failed to catch: {desc}")

    def test_tier2_html_parser_extracts_structure_and_triggers(self) -> None:
        html_doc = (
            '<!doctype html><html lang=fr-FR><head><title>Test</title></head>'
            '<body><header>Accueil</header><aside>Sidebar</aside>'
            '<main data-print-layout=landscape><article>'
            '<button onclick="startPresentation(\'#presentation\')">Slides</button>'
            '<button onclick="window.print()">Print</button>'
            '<div class=presentation id=presentation></div>'
            '<details><pre><code>echo 1;</code></pre></details>'
            '<table><tr><td>A</td></tr></table>'
            '<a href=https://discord.gg/8uqQup6ZZ6 target=_blank><img src=/assets/discord_join.svg alt=Join></a>'
            '</article></main><footer>2026 decima</footer></body></html>'
        )
        p = PageHTMLParser()
        p.feed(html_doc)
        p.close()
        self.assertEqual(p.html_lang, "fr-FR")
        self.assertTrue(p.has_slide_trigger)
        self.assertTrue(p.has_print_trigger)
        self.assertTrue(p.has_presentation)
        self.assertTrue(p.has_landscape_attr)
        self.assertTrue(p.has_details and p.has_pre_code and p.has_table)
        self.assertTrue(
            any(h == manifest.DISCORD_INVITE_URL and "discord_join.svg" in s for h, s in p.anchor_images),
            f"Minified Discord anchor_images failed: {p.anchor_images}",
        )

        # Challenger 1b: non-slide button text 'Slides' without data-slides-trigger/startPresentation
        p_1b = PageHTMLParser()
        p_1b.feed('<html lang=fr-FR><body><button class="btn" onclick="openDeck()">Slides</button></body></html>')
        p_1b.close()
        self.assertTrue(p_1b.has_slide_trigger, "1b sneaky <button>Slides</button> must be flagged")

        # Course index cross-link to another deck's ?slides=1 is NOT a local slide trigger
        p_idx = PageHTMLParser()
        p_idx.feed('<html lang=fr-FR><body><a href="../1_data_types/?slides=1">Slides</a></body></html>')
        p_idx.close()
        self.assertFalse(p_idx.has_slide_trigger)

        # Minified block boundary spacing: $_COOKIE</p></article></main><aside><h2>Sur cette page</h2>
        # must NOT concatenate into $_COOKIESur cette page, while inline tags keep words intact
        minified_html = (
            '<!doctype html><html lang=fr-FR><body><main><article>'
            '<p>$_COOKIE</p></article></main><aside><h2>Sur cette page</h2></aside>'
            '<p>2<sup>7</sup> = 128</p><p><strong>A</strong>SCII</p></body></html>'
        )
        p_min = PageHTMLParser()
        p_min.feed(minified_html)
        p_min.close()
        self.assertIn("$_COOKIE Sur cette page", p_min.visible_text)
        self.assertNotIn("$_COOKIES", p_min.visible_text)
        self.assertIn("27 = 128", p_min.visible_text)
        self.assertIn("ASCII", p_min.visible_text)
        self.assertIsNone(re.search(r"(?<![A-Za-z0-9_])\$_COOKIES(?![A-Za-z0-9_])", minified_html + "\n" + p_min.visible_text))
        self.assertIsNotNone(re.search(r"(?<![A-Za-z0-9_])\$_COOKIES(?![A-Za-z0-9_])", "<p>$_COOKIES['x']</p>"))

    def test_cdp_probe_catches_passing_and_failing_browser_and_print_cases(self) -> None:
        if not shutil.which("obscura") or not shutil.which("node"):
            self.skipTest("obscura or node not available")

        with tempfile.TemporaryDirectory(prefix="e2e-selftest-cdp-") as tmp:
            pub = pathlib.Path(tmp) / "pub"
            build_mock_site(pub, bad_header_print=False)
            self.assertEqual(scan_html_hygiene((pub / "index.html").read_text(encoding="utf-8"), "index.html"), [])

            with StaticSiteServer(pub) as srv, CDPProbeClient(timeout=20.0, tmp_dir=tmp) as cdp:
                # 1. Passing page + theme toggle + localStorage + translucent rgba(..., 0.051) contrast
                ok_res = cdp.inspect_page(
                    f"{srv.base_url}/",
                    checkColumns=True,
                    checkThemeToggle=True,
                    themeNextUrl=f"{srv.base_url}/sub/",
                )
                self.assertTrue(ok_res["ok"])
                self.assertEqual(ok_res["consoleErrors"], [])
                self.assertEqual(ok_res["desktop"]["images"]["brokenCount"], 0)
                self.assertLessEqual(ok_res["desktop"]["scrollWidth"], ok_res["desktop"]["clientWidth"])
                self.assertGreaterEqual(min(ok_res["desktop"]["calloutContrasts"]), 4.0)
                theme = ok_res["theme"]
                self.assertTrue(theme["found"])
                self.assertTrue(theme["changed"])
                self.assertTrue(theme["storedMatch"], f"localStorage h91-theme mismatch: {theme}")
                self.assertTrue(theme["persistedMatch"], f"Cross-nav theme restore failed: {theme}")
                self.assertGreaterEqual(min(theme["darkCalloutContrasts"]), 4.0)

                # 2. Broken image & console.error detection
                bad_res = cdp.inspect_page(f"{srv.base_url}/broken/")
                self.assertTrue(bad_res["ok"])
                self.assertEqual(bad_res["desktop"]["images"]["brokenCount"], 1)
                self.assertTrue(
                    any("synthetic-console-error" in e for e in bad_res["consoleErrors"]),
                    f"Missed console.error: {bad_res['consoleErrors']}",
                )
                self.assertTrue(
                    any(r.get("status") == 404 for r in bad_res["failedRequests"]),
                    f"Missed 404 request: {bad_res['failedRequests']}",
                )

                # 3. Horizontal overflow detection
                ov_res = cdp.inspect_page(f"{srv.base_url}/overflow/")
                self.assertGreater(ov_res["desktop"]["scrollWidth"], ov_res["desktop"]["clientWidth"])

                # 4. Slides interaction + multi-slide .columns scan + code fence + hash sync + Escape exit
                sl_res = cdp.inspect_slides(
                    f"{srv.base_url}/slides/",
                    checkCodeFences=True,
                    scanSlides=True,
                )
                self.assertTrue(sl_res["ok"])
                self.assertTrue(sl_res["hasTrigger"])
                self.assertEqual(sl_res["enterInfo"]["slideCount"], 3)
                self.assertTrue(sl_res["sawBulletActivate"])
                self.assertTrue(sl_res["enterInfo"]["allHideOnSlidesHidden"])
                self.assertEqual(sl_res["enterInfo"]["codeFencesWithHr"], 1)
                self.assertGreater(sl_res["viewportFits"][0]["slideColumnsChecked"], 0)
                self.assertTrue(sl_res["viewportFits"][0]["columnsHorizontalOk"])
                self.assertTrue(
                    any(s.get("activeIndex", 0) > 0 and s.get("hash") == f"#{s['activeIndex'] + 1}" for s in sl_res["stepResults"]),
                    f"ArrowRight hash sync failed: {sl_res['stepResults']}",
                )
                self.assertTrue(sl_res["exitState"]["exitedCleanly"])
                self.assertTrue(sl_res["exitState"]["noForcedReload"])

                # 5. Print CSSOM unwrapping + PDF export + landscape attr distinction (F6)
                pr_res = cdp.inspect_print(f"{srv.base_url}/", printPdf=True)
                self.assertTrue(pr_res["ok"])
                self.assertFalse(pr_res["printDom"]["hasLandscapeAttr"])
                self.assertTrue(pr_res["printDom"]["header"]["allHidden"])
                self.assertTrue(pr_res["printDom"]["footer"]["allHidden"])
                self.assertTrue(pr_res["printDom"]["aside"]["allHidden"])
                self.assertTrue(pr_res["printDom"]["nav"]["allHidden"])
                self.assertTrue(pr_res["printDom"]["actionBar"]["allHidden"])
                self.assertTrue(pr_res["printDom"]["pagebreaksOk"])
                self.assertEqual(pr_res["printDom"]["breakInsideAvoidRatio"], 1)
                self.assertTrue(pr_res["pdfInfo"]["validHeader"])
                self.assertGreater(pr_res["pdfInfo"]["byteLength"], 1000)

                pr_land = cdp.inspect_print(f"{srv.base_url}/landscape/", landscape=True)
                self.assertTrue(pr_land["printDom"]["hasLandscapeAttr"])

                # 6. Print failure detection (overflow in print)
                pr_ov = cdp.inspect_print(f"{srv.base_url}/overflow/")
                self.assertGreater(pr_ov["printDom"]["scrollWidth"], pr_ov["printDom"]["clientWidth"])

                # 7b. Negative theme persistence check when localStorage is NOT written
                (pub / "js" / "theme.js").write_text(
                    "document.addEventListener('DOMContentLoaded',function(){var b=document.querySelector('[data-theme-toggle]');if(b)b.addEventListener('click',function(){document.documentElement.setAttribute('data-theme','h91-dark');});});",
                    encoding="utf-8",
                )
                bad_theme = cdp.inspect_page(
                    f"{srv.base_url}/",
                    checkThemeToggle=True,
                    themeNextUrl=f"{srv.base_url}/sub/",
                )
                self.assertTrue(bad_theme["theme"]["changed"])
                self.assertFalse(bad_theme["theme"]["storedMatch"])
                self.assertFalse(bad_theme["theme"]["persistedMatch"])

                # 7c. inspect_route_audit callout contrast in light & dark
                ra_ok = cdp.inspect_route_audit(f"{srv.base_url}/")
                self.assertTrue(ra_ok["ok"])
                self.assertGreater(len(ra_ok["desktop"]["callouts"]), 0)
                self.assertGreaterEqual(ra_ok["desktop"]["callouts"][0]["contrast"], 4.5)
                self.assertGreaterEqual(ra_ok["dark"]["callouts"][0]["contrast"], 4.5)

            # 8. Challenger mutations: 3c (visible Escape overlay), 4b (no hash sync), 5d (nested drawer header), stacked slide cols, 2c (<3 fences)
            pub_mut = pathlib.Path(tmp) / "pub_mut"
            build_mock_site(
                pub_mut,
                bad_drawer_header_print=True,
                bad_escape_overlay=True,
                bad_hash_sync=True,
                bad_slide_columns_stack=True,
            )
            with StaticSiteServer(pub_mut) as srv2, CDPProbeClient(timeout=20.0, tmp_dir=tmp) as cdp2:
                pr_bad_hdr = cdp2.inspect_print(f"{srv2.base_url}/")
                self.assertFalse(pr_bad_hdr["printDom"]["header"]["allHidden"], "5d drawer header bypass missed")

                sl_mut = cdp2.inspect_slides(f"{srv2.base_url}/slides/", checkCodeFences=True, scanSlides=True)
                self.assertFalse(sl_mut["exitState"]["exitedCleanly"], "3c Escape visible overlay missed")
                self.assertFalse(sl_mut["viewportFits"][0]["columnsHorizontalOk"], "Stacked slide columns missed")
                self.assertLess(sl_mut["enterInfo"]["codeFencesWithHr"], 3, "2c partial fence count check")
                self.assertFalse(
                    any(s.get("activeIndex", 0) > 0 and s.get("hash") == f"#{s['activeIndex'] + 1}" for s in sl_mut["stepResults"]),
                    "4b missing hash sync was expected to be caught",
                )

                # Low-contrast callout detection (B11 regression)
                (pub_mut / "css" / "site.css").write_text(
                    MOCK_PRINT_AND_SLIDE_CSS + "\n.alert-important { color: rgb(217, 119, 6); background: #fff; }\n",
                    encoding="utf-8",
                )
                ra_bad = cdp2.inspect_route_audit(f"{srv2.base_url}/")
                self.assertTrue(ra_bad["ok"])
                self.assertLess(ra_bad["desktop"]["callouts"][0]["contrast"], 4.5, "B11 low-contrast callout missed")

    def test_run_base_url_isolation_skips_local_public(self) -> None:
        with tempfile.TemporaryDirectory(prefix="e2e-selftest-baseurl-") as tmp:
            fake_repo = pathlib.Path(tmp)
            # Create broken public/ & missing hugo.toml to verify --base-url alone sets E2E_BASE_URL_ONLY=1
            (fake_repo / "public").mkdir()
            (fake_repo / "public" / "index.html").write_text("<html lang=en><body>ZgotmplZ</body></html>", encoding="utf-8")
            proc = subprocess.run(
                [
                    sys.executable,
                    str(THIS_DIR / "run.py"),
                    "--tier",
                    "1",
                    "--base-url",
                    "http://127.0.0.1:9",
                    "--repo-root",
                    str(fake_repo),
                ],
                capture_output=True,
                text=True,
                timeout=20,
            )
            self.assertEqual(proc.returncode, 0, f"--base-url isolation failed:\n{proc.stdout}\n{proc.stderr}")

    def test_run_cli_help_exits_zero(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(THIS_DIR / "run.py"), "--help"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertEqual(proc.returncode, 0)
        self.assertIn("--tier", proc.stdout)
        self.assertIn("--base-url", proc.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
