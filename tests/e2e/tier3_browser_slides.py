"""Tier 3: Headless Browser Runtime Health, Theme, Mermaid, Columns & Bespoke.js Slide Projection Tests."""

from __future__ import annotations

import os
import pathlib
import sys
import unittest

THIS_DIR = pathlib.Path(__file__).resolve().parent
if str(THIS_DIR) not in sys.path:
    sys.path.insert(0, str(THIS_DIR))

import manifest  # noqa: E402
from cdp_client import CDPProbeClient  # noqa: E402
from tier2_html_routes import http_get  # noqa: E402


def resolve_live_route(base_url: str, route: str, timeout: float = 10.0) -> str:
    cands = manifest.route_candidates(route)
    if len(cands) == 1:
        return f"{base_url}{cands[0]}"
    for cand in cands:
        res = http_get(f"{base_url}{cand}", timeout=timeout)
        if res.status == 200:
            return f"{base_url}{cand}"
    return f"{base_url}{cands[0]}"


REPRESENTATIVE_WEB_PAGES: tuple[str, ...] = (
    "/",
    "/about/",
    "/about/contact/",
    "/guide/install_php_fr/",
    "/formations/CCI/2/databases/",
    "/courses/",
    "/courses/fr-databases/postgresql/",
    "/courses/fr-databases/conclusion/",
    "/courses/fr-databases/exercices/3_tp_mongodb/",
    "/courses/fr-data-struct/1_data_types/",
    "/courses/fr-data-struct/2_formats/",
    "/courses/fr-data-struct/exercices/2_tp_formats/",
    "/courses/fr-symfony/tp/todolist/",
    "/courses/fr-symfony/tp/tp3/",
    "/courses/fr-docker/3-dockerfile/",
    "/courses/fr-architecture/1-materiel/",
    "/courses/archives/eval-titanic/",
)


class Tier3BrowserSlidesTests(unittest.TestCase):
    """Tier 3 browser DOM/runtime, dark/light, Mermaid, & Bespoke.js slide parity tests."""

    base_url: str
    timeout_ms: int
    cdp: CDPProbeClient

    @classmethod
    def setUpClass(cls) -> None:
        base = os.environ.get("E2E_BASE_URL", "").strip().rstrip("/")
        if not base:
            raise RuntimeError("E2E_BASE_URL is required for Tier 3 tests (run via tests/e2e/run.py)")
        cls.base_url = base
        cls.timeout_ms = int(float(os.environ.get("E2E_TIMEOUT", "20")) * 1000)
        cls.cdp = CDPProbeClient(timeout=float(cls.timeout_ms) / 1000.0 + 10.0).start()

    @classmethod
    def tearDownClass(cls) -> None:
        if getattr(cls, "cdp", None) is not None:
            cls.cdp.close()

    def _assert_clean_runtime(self, res: dict, label: str) -> None:
        self.assertTrue(res.get("ok"), f"{label}: probe error: {res.get('error')}")
        self.assertEqual(res.get("consoleErrors", []), [], f"{label}: console.error: {res.get('consoleErrors')}")
        self.assertEqual(res.get("pageErrors", []), [], f"{label}: pageerror: {res.get('pageErrors')}")
        self.assertEqual(res.get("failedRequests", []), [], f"{label}: failed HTTP requests: {res.get('failedRequests')}")

    def test_representative_pages_runtime_images_fonts_and_responsive_overflow(self) -> None:
        failures: list[str] = []
        for route in REPRESENTATIVE_WEB_PAGES:
            url = resolve_live_route(self.base_url, route)
            res = self.cdp.inspect_page(url, timeoutMs=self.timeout_ms)
            if not res.get("ok"):
                failures.append(f"{route}: probe error {res.get('error')}")
                continue
            if res.get("consoleErrors"):
                failures.append(f"{route}: consoleErrors={res['consoleErrors']}")
            if res.get("pageErrors"):
                failures.append(f"{route}: pageErrors={res['pageErrors']}")
            if res.get("failedRequests"):
                failures.append(f"{route}: failedRequests={res['failedRequests']}")
            desk = res["desktop"]
            mob = res["mobile"]
            if desk["images"]["brokenCount"] > 0:
                failures.append(f"{route}: broken images={desk['images']['broken']}")
            if desk["scrollWidth"] > desk["clientWidth"] + 2:
                failures.append(f"{route}: desktop overflow {desk['scrollWidth']} > {desk['clientWidth']}")
            if mob["scrollWidth"] > mob["clientWidth"] + 2:
                failures.append(f"{route}: mobile overflow {mob['scrollWidth']} > {mob['clientWidth']}")

        self.assertEqual(failures, [], "Browser runtime/layout failures:\n" + "\n".join(failures))

    def test_f02_typography_fonts_declared(self) -> None:
        url = f"{self.base_url}/courses/fr-data-struct/1_data_types/"
        res = self.cdp.inspect_page(url, timeoutMs=self.timeout_ms)
        self._assert_clean_runtime(res, "fonts")
        fonts = res["desktop"]["fonts"]
        body_font = (fonts.get("body") or "").lower()
        code_font = (fonts.get("code") or "").lower()
        self.assertTrue(
            "inter" in body_font or "jakarta" in body_font or "sans" in body_font,
            f"Unexpected body font-family: {fonts.get('body')}",
        )
        self.assertTrue(
            "jetbrains" in code_font or "mono" in code_font,
            f"Unexpected code font-family: {fonts.get('code')}",
        )

    def test_f01_f03_theme_toggle_persistence_and_dark_contrast(self) -> None:
        url1 = f"{self.base_url}/courses/fr-databases/postgresql/"
        url2 = f"{self.base_url}/courses/fr-data-struct/2_formats/"
        res = self.cdp.inspect_page(
            url1,
            checkThemeToggle=True,
            themeNextUrl=url2,
            timeoutMs=self.timeout_ms,
        )
        self._assert_clean_runtime(res, "theme_toggle")
        theme = res.get("theme") or {}
        self.assertTrue(theme.get("found"), "Theme toggle control not found on page")
        self.assertTrue(theme.get("changed"), f"Theme did not change on toggle click: {theme}")
        self.assertTrue(theme.get("storedMatch"), f"Theme did not persist to localStorage('h91-theme'): {theme}")
        self.assertTrue(theme.get("persistedMatch"), f"Theme did not persist across navigation: {theme}")
        dark_body_c = theme.get("darkBodyContrast")
        if dark_body_c is not None:
            self.assertGreaterEqual(dark_body_c, 3.0, f"Low dark-mode body contrast: {dark_body_c}")
        for c in theme.get("darkCalloutContrasts", []):
            self.assertGreaterEqual(c, 2.5, f"Low dark-mode callout contrast: {c}")

    def test_f03_columns_desktop_horizontal_and_mobile_stack(self) -> None:
        url = f"{self.base_url}/about/"
        res = self.cdp.inspect_page(url, checkColumns=True, timeoutMs=self.timeout_ms)
        self._assert_clean_runtime(res, "columns_about")
        desk_cols = res["desktop"].get("desktopColumns", [])
        mob_cols = res["mobile"].get("mobileColumns", [])
        self.assertGreater(len(desk_cols), 0, "/about/ should render .columns layout")
        first_group = desk_cols[0]
        if len(first_group) >= 2:
            self.assertLess(
                first_group[0]["left"],
                first_group[1]["left"],
                f"Desktop columns should be side-by-side: {first_group}",
            )
        if mob_cols and len(mob_cols[0]) >= 2:
            self.assertLess(
                mob_cols[0][0]["top"],
                mob_cols[0][1]["top"],
                f"Mobile columns should stack vertically: {mob_cols[0]}",
            )

    def test_f02_f11_conditional_mermaid_svg_vs_non_mermaid_sibling(self) -> None:
        # Mermaid page: fr-symfony/tp/tp3/2/
        m_url = f"{self.base_url}/courses/fr-symfony/tp/tp3/2/"
        res_m = self.cdp.inspect_page(m_url, checkMermaid=True, timeoutMs=self.timeout_ms)
        self._assert_clean_runtime(res_m, "mermaid_tp3_2")
        mermaid = res_m["desktop"]["mermaid"]
        self.assertGreater(mermaid["svgCount"], 0, "tp/tp3/2 must render Mermaid <svg>")
        for entity in ("User", "Link", "Reaction"):
            self.assertIn(entity, mermaid["combinedText"], f"Mermaid SVG missing '{entity}'")

        # Non-Mermaid sibling: fr-symfony/tp/tp3/3/
        sib_url = f"{self.base_url}/courses/fr-symfony/tp/tp3/3/"
        res_s = self.cdp.inspect_page(sib_url, checkMermaid=False, timeoutMs=self.timeout_ms)
        self._assert_clean_runtime(res_s, "non_mermaid_tp3_3")
        self.assertFalse(
            res_s["desktop"]["mermaid"]["hasMermaidScript"],
            "Non-Mermaid page tp3/3 should not load Mermaid script unnecessarily",
        )

    def test_f04_all_20_slide_decks_launch_navigate_and_exit_cleanly(self) -> None:
        failures: list[str] = []
        for route in manifest.SLIDE_DECK_ROUTES:
            url = f"{self.base_url}{route}"
            res = self.cdp.inspect_slides(url, timeoutMs=self.timeout_ms)
            if not res.get("ok"):
                failures.append(f"{route}: {res.get('error')}")
                continue
            if res.get("consoleErrors") or res.get("pageErrors") or res.get("failedRequests"):
                failures.append(
                    f"{route}: runtime errs console={res.get('consoleErrors')} page={res.get('pageErrors')} net={res.get('failedRequests')}"
                )
            if not res.get("hasTrigger"):
                failures.append(f"{route}: missing Slides trigger")
                continue
            ei = res["enterInfo"]
            if not ei.get("entered"):
                failures.append(f"{route}: failed to enter .bespoke-parent")
                continue
            min_slides = 3 if route in manifest.PRIORITY_SLIDE_DECKS else 2
            if ei.get("slideCount", 0) < min_slides:
                failures.append(f"{route}: slideCount={ei.get('slideCount')} < {min_slides}")
            if ei.get("activeSlideCount", 0) != 1:
                failures.append(f"{route}: expected 1 active slide, got {ei.get('activeSlideCount')}")
            if route.startswith("/courses/fr-symfony/") and not ei.get("coverHideTitle"):
                failures.append(f"{route}: expected data-hide-title='true' on fr-symfony cover slide")
            if ei.get("coverHideTitle"):
                if not ei.get("coverBg") or ei.get("coverBg") == "none":
                    failures.append(f"{route}: hideTitle slide missing cover backgroundImage")
                if ei.get("coverTitle", "") != "":
                    failures.append(f"{route}: hideTitle slide unexpectedly rendered cover title {ei.get('coverTitle')!r}")
            elif not ei.get("coverTitleVisible"):
                failures.append(f"{route}: cover title not visible in viewport")
            if ei.get("coverSubtitleCount", 0) != 0 or ei.get("coverCardParaCount", 0) != 0:
                failures.append(
                    f"{route}: slide cover must not render subtitle/description (subtitleCount={ei.get('coverSubtitleCount')}, cardP={ei.get('coverCardParaCount')})"
                )
            if ei.get("scaleParentVisibility") != "visible" or (ei.get("scaleParentOpacity") or 0) <= 0.5:
                failures.append(
                    f"{route}: .bespoke-scale-parent hidden/transparent: vis={ei.get('scaleParentVisibility')} op={ei.get('scaleParentOpacity')}"
                )
            if ei.get("activeSlideVisibility") != "visible" or (ei.get("activeSlideOpacity") or 0) <= 0.5:
                failures.append(
                    f"{route}: .bespoke-active hidden/transparent: vis={ei.get('activeSlideVisibility')} op={ei.get('activeSlideOpacity')}"
                )
            steps = res.get("stepResults", [])
            if not any(s.get("activeIndex", 0) > 0 for s in steps):
                failures.append(f"{route}: ArrowRight did not advance slide index: {steps}")
            bad_hashes = [
                s for s in steps
                if s.get("activeIndex", 0) > 0 and s.get("hash") != f"#{s['activeIndex'] + 1}"
            ]
            if bad_hashes:
                failures.append(f"{route}: ArrowRight did not sync location.hash: {bad_hashes}")
            if not res["exitState"].get("exitedCleanly"):
                failures.append(f"{route}: Escape did not hide presentation cleanly")
            if not res["exitState"].get("noForcedReload"):
                failures.append(f"{route}: Escape triggered a forced page reload")

        self.assertEqual(failures, [], "Slide deck failures:\n" + "\n".join(failures))

    def test_f04_bespoke_parity_reveal_hash_fences_scale_columns_dark(self) -> None:
        # 1. Incremental {{< reveal >}} bullets + cover + hide-on-slides + double enter/exit
        res_pres = self.cdp.inspect_slides(
            f"{self.base_url}/courses/fr-data-struct/presentation_datastruct/",
            testDoubleEnterExit=True,
            timeoutMs=self.timeout_ms,
        )
        self._assert_clean_runtime(res_pres, "presentation_datastruct")
        self.assertTrue(res_pres.get("webRevealVisible"), "reveal items must be visible in web view")
        if res_pres.get("bulletCount", 0) > 0:
            self.assertTrue(
                res_pres.get("sawBulletActivate"),
                "reveal bullets should transition to .bespoke-bullet-active on ArrowRight",
            )
        self.assertTrue(
            res_pres["enterInfo"].get("allHideOnSlidesHidden"),
            "hide-on-slides / action-bar must be hidden inside .presentation",
        )
        self.assertTrue(res_pres.get("doubleEnterExitOk"), "Double enter/exit slide mode failed")

        # 2. Code-fence `---` trap + multi-slide columns + viewport scaling on 2_formats and 1_data_types
        res_fmt = self.cdp.inspect_slides(
            f"{self.base_url}/courses/fr-data-struct/2_formats/",
            viewports=[[1280, 720], [1440, 810]],
            checkCodeFences=True,
            scanSlides=True,
            timeoutMs=self.timeout_ms,
        )
        self._assert_clean_runtime(res_fmt, "2_formats_slides")
        self.assertGreaterEqual(
            res_fmt["enterInfo"].get("codeFencesWithHr", 0),
            3,
            "2_formats YAML/Markdown code fences containing '---' (>= 3 blocks) must remain intact inside <pre><code>",
        )
        self.assertLessEqual(
            res_fmt["enterInfo"].get("slideCount", 999),
            35,
            "2_formats slideCount unexpectedly high (--- inside code fences may have split slides)",
        )
        for vf in res_fmt.get("viewportFits", []):
            self.assertFalse(vf.get("parentOverflowX"), f"2_formats parent overflowX at {vf['width']}x{vf['height']}")
            self.assertGreater(
                vf.get("slideColumnsChecked", 0),
                0,
                f"2_formats multi-slide scan checked 0 .columns groups at {vf['width']}",
            )
            self.assertTrue(vf.get("columnsHorizontalOk"), f"2_formats columns not horizontal in slides at {vf['width']}")

        res_dt = self.cdp.inspect_slides(
            f"{self.base_url}/courses/fr-data-struct/1_data_types/",
            viewports=[[1280, 720]],
            scanSlides=True,
            timeoutMs=self.timeout_ms,
        )
        self._assert_clean_runtime(res_dt, "1_data_types_slides")
        for vf in res_dt.get("viewportFits", []):
            self.assertFalse(vf.get("parentOverflowX"), f"1_data_types parent overflowX at {vf['width']}x{vf['height']}")
            self.assertGreater(
                vf.get("slideColumnsChecked", 0),
                0,
                f"1_data_types multi-slide scan checked 0 .columns groups at {vf['width']}",
            )
            self.assertTrue(vf.get("columnsHorizontalOk"), f"1_data_types columns not horizontal in slides at {vf['width']}")

        # 3. Direct #4 hash navigation (bespoke-hash) & #9999 out-of-bounds clamp + ArrowRight hash sync
        res_hash = self.cdp.inspect_slides(
            f"{self.base_url}/courses/fr-databases/postgresql/",
            directHash="#4",
            timeoutMs=self.timeout_ms,
        )
        self._assert_clean_runtime(res_hash, "postgresql_hash_4")
        self.assertGreaterEqual(
            res_hash["enterInfo"].get("activeIndex", 0),
            2,
            f"Direct #4 hash did not jump into deck: {res_hash['enterInfo']}",
        )
        for s in res_hash.get("stepResults", []):
            if s.get("activeIndex", 0) > 0:
                self.assertEqual(
                    s.get("hash"),
                    f"#{s['activeIndex'] + 1}",
                    f"ArrowRight from #4 did not sync location.hash: {s}",
                )

        res_oob = self.cdp.inspect_slides(
            f"{self.base_url}/courses/fr-databases/postgresql/",
            directHash="#9999",
            timeoutMs=self.timeout_ms,
        )
        self._assert_clean_runtime(res_oob, "postgresql_hash_9999")
        oob_ei = res_oob["enterInfo"]
        self.assertEqual(oob_ei.get("activeSlideCount"), 1, f"#9999 left invalid active slide count: {oob_ei}")
        self.assertGreaterEqual(oob_ei.get("activeIndex", -1), 0)
        self.assertLess(oob_ei.get("activeIndex", 9999), oob_ei.get("slideCount", 0))
        self.assertTrue(
            any(
                s.get("activeIndex", 0) > 0 and s.get("hash") == f"#{s['activeIndex'] + 1}"
                for s in res_oob.get("stepResults", [])
            ),
            f"#9999 deck did not remain interactive or sync location.hash on ArrowRight: {res_oob.get('stepResults')}",
        )

        # 4. Dark mode + slide projection contrast + dense table/column fit on conclusion
        res_dark = self.cdp.inspect_slides(
            f"{self.base_url}/courses/fr-databases/conclusion/",
            testDarkMode=True,
            scanSlides=True,
            viewports=[[1280, 720], [1440, 810]],
            timeoutMs=self.timeout_ms,
        )
        self._assert_clean_runtime(res_dark, "conclusion_dark_slides")
        for vf in res_dark.get("viewportFits", []):
            contrast = vf.get("activeContrast")
            if contrast is not None:
                self.assertGreaterEqual(contrast, 3.0, f"Low contrast in dark slide mode: {contrast}")
            self.assertGreater(
                vf.get("slideColumnsChecked", 0),
                0,
                f"conclusion multi-slide scan checked 0 .columns groups at {vf['width']}",
            )
            self.assertTrue(vf.get("columnsHorizontalOk"), f"conclusion columns not horizontal in slides at {vf['width']}")
            self.assertFalse(vf.get("activeOverflowY"), f"conclusion slide clipped vertically at {vf['width']}x{vf['height']}")

    def test_f04_negative_non_slide_pages_have_no_trigger(self) -> None:
        sample_non_slides = (
            "/courses/fr-databases/exercices/1_tp_postgresql/",
            "/courses/fr-data-struct/exercices/2_tp_formats/",
            "/courses/fr-docker/3-dockerfile/",
            "/about/contact/",
            "/formations/CCI/2/databases/",
        )
        for route in sample_non_slides:
            url = resolve_live_route(self.base_url, route)
            res = self.cdp.inspect_slides(url, timeoutMs=self.timeout_ms)
            self._assert_clean_runtime(res, f"non_slide_{route}")
            self.assertFalse(res.get("hasTrigger"), f"Non-slide page {route} unexpectedly has Slides trigger")
            self.assertFalse(res.get("hasPresentationDom"), f"Non-slide page {route} unexpectedly has .presentation DOM")

    def test_f04_slide_table_full_width_and_sticky_header_aside_clearance(self) -> None:
        # Regression: slide tables must compute to display:table at full slide width (not shrink-wrapped 480px)
        res_tbl = self.cdp.inspect_slides(
            f"{self.base_url}/courses/fr-data-struct/3_list_trees_graphs/",
            directHash="#17",
            viewports=[[1280, 720]],
            timeoutMs=self.timeout_ms,
        )
        self._assert_clean_runtime(res_tbl, "3_list_trees_graphs_table")
        ei = res_tbl["enterInfo"]
        self.assertEqual(ei.get("scaleParentVisibility"), "visible")
        self.assertGreater(ei.get("scaleParentOpacity") or 0, 0.5)
        self.assertEqual(ei.get("activeSlideVisibility"), "visible")
        self.assertGreater(ei.get("activeSlideOpacity") or 0, 0.5)

        tchecks = res_tbl["viewportFits"][0].get("tableChecks", [])
        self.assertGreater(len(tchecks), 0, "Expected Big O table on 3_list_trees_graphs #17")
        tc = tchecks[0]
        self.assertGreaterEqual(tc.get("width") or 0, 1000, f"Slide table width too narrow: {tc}")
        self.assertGreaterEqual(tc.get("theadWidth") or 0, 1000, f"Slide thead shrink-wrapped: {tc}")
        self.assertGreaterEqual(tc.get("tbodyWidth") or 0, 1000, f"Slide tbody shrink-wrapped: {tc}")
        self.assertGreaterEqual(tc.get("trWidth") or 0, 1000, f"Slide tr shrink-wrapped: {tc}")

        # Regression: sticky <aside> must clear sticky <header> when scrolled
        res_pg = self.cdp.inspect_page(
            f"{self.base_url}/courses/fr-databases/postgresql/",
            checkStickyAside=True,
            timeoutMs=self.timeout_ms,
        )
        self._assert_clean_runtime(res_pg, "sticky_header_aside")
        sticky = res_pg["desktop"].get("stickyAsideCheck")
        self.assertIsNotNone(sticky, "Expected sticky <aside> elements on /courses/fr-databases/postgresql/")
        self.assertGreater(len(sticky["asideTops"]), 0)
        for top in sticky["asideTops"]:
            self.assertGreater(
                top,
                sticky["headerBottom"],
                f"Sticky aside overlapped by sticky header: asideTop={top} <= headerBottom={sticky['headerBottom']}",
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
