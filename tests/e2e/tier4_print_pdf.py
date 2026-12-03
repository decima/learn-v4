"""Tier 4: @media print CSSOM Layout, Page.printToPDF, and 8 Realistic End-to-End User Journeys."""

from __future__ import annotations

import html
import io
import os
import pathlib
import subprocess
import sys
import unittest
import zipfile

THIS_DIR = pathlib.Path(__file__).resolve().parent
if str(THIS_DIR) not in sys.path:
    sys.path.insert(0, str(THIS_DIR))

import manifest  # noqa: E402
from cdp_client import CDPProbeClient  # noqa: E402
from tier1_build_audit import check_tp_infra_dir, scan_html_hygiene  # noqa: E402
from tier2_html_routes import PageHTMLParser, http_get  # noqa: E402
from tier3_browser_slides import resolve_live_route  # noqa: E402


class Tier4PrintAndJourneysTests(unittest.TestCase):
    """Tier 4 @media print portrait/landscape, Page.printToPDF, and J1–J8 end-user journeys."""

    base_url: str
    repo_root: pathlib.Path | None
    timeout_ms: int
    cdp: CDPProbeClient

    @classmethod
    def setUpClass(cls) -> None:
        base = os.environ.get("E2E_BASE_URL", "").strip().rstrip("/")
        if not base:
            raise RuntimeError("E2E_BASE_URL is required for Tier 4 tests (run via tests/e2e/run.py)")
        cls.base_url = base
        repo_env = os.environ.get("E2E_REPO_ROOT")
        cls.repo_root = pathlib.Path(repo_env).resolve() if repo_env else THIS_DIR.parents[1]
        cls.base_url_only = os.environ.get("E2E_BASE_URL_ONLY", "0") == "1"
        cls.timeout_ms = int(float(os.environ.get("E2E_TIMEOUT", "25")) * 1000)
        cls.cdp = CDPProbeClient(timeout=float(cls.timeout_ms) / 1000.0 + 10.0).start()

    @classmethod
    def tearDownClass(cls) -> None:
        if getattr(cls, "cdp", None) is not None:
            cls.cdp.close()

    def _assert_print_clean(
        self,
        url: str,
        *,
        landscape: bool = False,
        print_pdf: bool = False,
        min_pdf_bytes: int = 5000,
        expect_pagebreaks: bool = False,
        test_dark_first: bool = False,
        check_mermaid: bool = False,
        paper_width: float = 8.27,
        paper_height: float = 11.69,
        scale: float = 1.0,
        pdf_margins: dict[str, float] | None = None,
    ) -> dict:
        extra: dict[str, object] = {}
        if pdf_margins:
            extra.update(pdf_margins)
        res = self.cdp.inspect_print(
            url,
            landscape=landscape,
            printPdf=print_pdf,
            testDarkModeFirst=test_dark_first,
            checkMermaid=check_mermaid,
            paperWidth=paper_width,
            paperHeight=paper_height,
            scale=scale,
            timeoutMs=self.timeout_ms,
            **extra,
        )
        self.assertTrue(res.get("ok"), f"inspectPrint failed for {url}: {res.get('error')}")
        self.assertEqual(res.get("consoleErrors", []), [], f"{url}: consoleErrors={res.get('consoleErrors')}")
        self.assertEqual(res.get("pageErrors", []), [], f"{url}: pageErrors={res.get('pageErrors')}")
        self.assertEqual(res.get("failedRequests", []), [], f"{url}: failedRequests={res.get('failedRequests')}")

        pd = res["printDom"]
        self.assertGreater(pd.get("unwrappedRuleCount", 0), 0, f"{url}: no @media print CSS rules found")
        self.assertTrue(pd.get("articleVisible"), f"{url}: article hidden in @media print")
        for chrome in ("header", "footer", "aside", "nav", "toc", "actionBar", "presentation"):
            info = pd.get(chrome, {})
            if info.get("present"):
                self.assertTrue(info.get("allHidden"), f"{url}: {chrome} remains visible in @media print: {info}")

        self.assertLessEqual(
            pd["scrollWidth"],
            pd["clientWidth"] + 2,
            f"{url}: @media print horizontal overflow ({pd['scrollWidth']} > {pd['clientWidth']})",
        )
        self.assertEqual(pd.get("preOverflow", 0), 0, f"{url}: <pre> overflow in @media print")
        self.assertTrue(pd.get("preWrapped"), f"{url}: <pre> does not wrap in @media print")

        if landscape:
            self.assertTrue(
                pd.get("hasLandscapeAttr"),
                f"{url}: data-print-layout='landscape' missing",
            )
        if expect_pagebreaks:
            self.assertGreater(pd.get("pagebreakCount", 0), 0, f"{url}: missing .pagebreak elements")
            self.assertTrue(pd.get("pagebreaksOk"), f"{url}: .pagebreak missing break-before: page")

        contrast = pd.get("articleContrast")
        if contrast is not None:
            self.assertGreaterEqual(contrast, 3.0, f"{url}: low @media print contrast {contrast}")

        if print_pdf:
            pdf = res.get("pdfInfo") or {}
            self.assertTrue(pdf.get("validHeader"), f"{url}: Page.printToPDF did not emit %PDF- header")
            self.assertGreater(
                pdf.get("byteLength", 0),
                min_pdf_bytes,
                f"{url}: generated PDF too small ({pdf.get('byteLength')} bytes)",
            )
        return res

    # --- F5 @media print Portrait, Landscape, Dark-mode & PDF ---
    def test_f05_print_chapters_tps_evals_and_archives_portrait(self) -> None:
        targets = (
            "/courses/fr-databases/postgresql/",
            "/courses/fr-databases/exercices/1_tp_postgresql/",
            "/courses/fr-databases/exercices/3_tp_mongodb/",
            "/courses/fr-databases/exercices/4_tp_elasticsearch/",
            "/courses/fr-databases/evaluation/",
            "/courses/fr-data-struct/2_formats/",
            "/courses/fr-data-struct/exercices/eval_fr_data_struct/",
            "/courses/fr-docker/3-dockerfile/",
            "/courses/archives/eval-titanic/",
        )
        for route in targets:
            res = self._assert_print_clean(f"{self.base_url}{route}", landscape=False, print_pdf=False)
            top_lefts = res["printDom"].get("topLeftContents") or []
            self.assertGreater(len(top_lefts), 0, f"{route}: missing <style media='print'> @top-left rule")
            for item in top_lefts:
                self.assertNotIn("\\u00", item.get("raw", ""), f"{route}: JSON \\u00 escape in @top-left: {item}")
                self.assertNotIn("u0026", item.get("evaluated", ""), f"{route}: broken u0026 in @top-left: {item}")
            if route == "/courses/fr-databases/exercices/4_tp_elasticsearch/":
                self.assertTrue(
                    any("Facettes & Vectoriel" in item.get("evaluated", "") for item in top_lefts),
                    f"{route}: expected 'Facettes & Vectoriel' in V8 evaluated @top-left, got {top_lefts}",
                )

    def test_f05_print_dark_mode_reset_keeps_print_legible(self) -> None:
        self._assert_print_clean(
            f"{self.base_url}/courses/fr-databases/postgresql/",
            landscape=False,
            print_pdf=True,
            test_dark_first=True,
        )

    def test_f05_f10_polycopies_portrait_pdf_and_syllabi_landscape_pdf(self) -> None:
        if not self.base_url_only and self.repo_root and self.repo_root.is_dir():
            css_files = list((self.repo_root / "public" / "css").glob("main.*.css"))
            self.assertGreater(len(css_files), 0, "Built public/css/main.*.css not found")
            css_txt = css_files[0].read_text(encoding="utf-8", errors="ignore")
            for marker in (
                "@top-right",
                "h91.co",
                "@bottom-left",
                "Henri Larget",
                "@bottom-right",
                "counter(page)",
                "counter(pages)",
                "polycopie-page",
                "landscape-page",
            ):
                self.assertIn(marker, css_txt, f"Compiled CSS missing @page print rule marker {marker!r}")

        for route in manifest.POLYCOPIE_ROUTES:
            res = self._assert_print_clean(
                f"{self.base_url}{route}",
                landscape=False,
                print_pdf=True,
                min_pdf_bytes=20000,
                expect_pagebreaks=True,
            )
            pd = res["printDom"]
            self.assertTrue(pd.get("hasPrintCoverPage"), f"{route}: missing .print-cover-page")
            self.assertTrue(pd.get("printCoverVisible"), f"{route}: .print-cover-page hidden in @media print")
            cover_txt = pd.get("printCoverText", "")
            for expected in ("Henri Larget", "h91.co", "CC BY-NC-SA 4.0"):
                self.assertIn(expected, cover_txt, f"{route}: .print-cover-page missing {expected!r}")
            self.assertGreaterEqual(
                pd.get("sommaireAnchorCount", 0),
                7,
                f"{route}: expected >= 7 clickable Sommaire anchor links",
            )
            self.assertTrue(
                pd.get("rawCssRunningBoxes"),
                f"{route}: compiled CSS missing @page running header/footer rules",
            )
            top_lefts = pd.get("topLeftContents") or []
            self.assertGreater(len(top_lefts), 0, f"{route}: missing <style media='print'> @top-left rule")
            for item in top_lefts:
                self.assertNotIn("\\u00", item.get("raw", ""), f"{route}: JSON \\u00 escape in @top-left: {item}")
                self.assertNotIn("u0026", item.get("evaluated", ""), f"{route}: broken u0026 in @top-left: {item}")
            if route == "/courses/fr-databases/polycopie-bases-de-donnees/":
                self.assertTrue(
                    any("SQL & NoSQL" in item.get("evaluated", "") for item in top_lefts),
                    f"{route}: expected 'SQL & NoSQL' in V8 evaluated @top-left, got {top_lefts}",
                )

        margin_variants = (
            ("0.4in", None),
            (
                "8mm 10mm",
                {
                    "marginTop": 8.0 / 25.4,
                    "marginBottom": 8.0 / 25.4,
                    "marginLeft": 10.0 / 25.4,
                    "marginRight": 10.0 / 25.4,
                },
            ),
        )
        for route in manifest.LANDSCAPE_SYLLABUS_ROUTES:
            url = resolve_live_route(self.base_url, route)
            for label, margins in margin_variants:
                res = self._assert_print_clean(
                    url,
                    landscape=True,
                    print_pdf=True,
                    min_pdf_bytes=5000,
                    paper_width=8.27,
                    paper_height=11.69,
                    scale=1.0,
                    pdf_margins=margins,
                )
                self.assertEqual(
                    res["pdfInfo"].get("pageCount"),
                    1,
                    f"{route} Qualiopi landscape A4 PDF (scale=1.0, margins={label}) spilled beyond 1 page: {res['pdfInfo']}",
                )

        ds_html = html.unescape(
            http_get(resolve_live_route(self.base_url, "/formations/CCI/2/data-structures/")).body.decode("utf-8", errors="replace")
        )
        self.assertIn("TP3 : Listes, piles, files, HashMap, arbres & parcours de graphes", ds_html)
        self.assertIn("Rétrospective du module", ds_html)
        self.assertIn("henri.run/r/FZU", ds_html)
        self.assertNotIn("TP3 (Partie 1)", ds_html)
        self.assertNotIn("Démarrage accompagné du projet", ds_html)
        self.assertNotIn("PDF éditorial", ds_html)

    def test_f05_mermaid_er_print_fits_without_splitting(self) -> None:
        res = self._assert_print_clean(
            f"{self.base_url}/courses/fr-symfony/tp/tp3/2/",
            landscape=False,
            print_pdf=True,
            min_pdf_bytes=5000,
            check_mermaid=True,
            paper_width=8.27,
            paper_height=11.69,
            scale=1.0,
        )
        rects = res["printDom"].get("mermaidPrintRects") or []
        self.assertGreater(len(rects), 0, "Expected Mermaid SVG on tp3/2")
        self.assertLessEqual(
            rects[0]["height"],
            620,
            f"Mermaid ER diagram too tall in print ({rects[0]}), risks slicing Reaction across pages",
        )

    # --- Tier 4 Realistic End-to-End User Journeys (J1–J8) ---
    def test_j1_cci_year2_data_struct_day1_journey(self) -> None:
        # Land on / -> fr-data-struct -> presentation slides -> 2_formats -> TP2 downloads -> Print
        home = http_get(f"{self.base_url}/")
        self.assertEqual(home.status, 200)
        self.assertIn("fr-data-struct", home.body.decode("utf-8", errors="replace"))

        idx = http_get(f"{self.base_url}/courses/fr-data-struct/")
        self.assertEqual(idx.status, 200)

        pres_slides = self.cdp.inspect_slides(
            f"{self.base_url}/courses/fr-data-struct/presentation_datastruct/",
            timeoutMs=self.timeout_ms,
        )
        self.assertTrue(pres_slides.get("ok") and pres_slides["enterInfo"].get("entered"))
        self.assertTrue(pres_slides["exitState"].get("exitedCleanly"))

        fmt_resp = http_get(f"{self.base_url}/courses/fr-data-struct/2_formats/")
        self.assertEqual(fmt_resp.status, 200)
        fmt_html = fmt_resp.body.decode("utf-8", errors="replace")
        self.assertNotIn("$2^7 = 128$", fmt_html)
        self.assertIn("128", fmt_html)

        for dl in ("/resources/datastruct/scp101.txt", "/resources/datastruct/cake.jpeg", "/resources/datastruct/night.svg"):
            r = http_get(f"{self.base_url}{dl}")
            self.assertEqual(r.status, 200, f"J1 download failed: {dl}")
            self.assertGreater(len(r.body), 0)

        self._assert_print_clean(f"{self.base_url}/courses/fr-data-struct/exercices/2_tp_formats/")

    def test_j2_cci_year2_databases_tps_and_netflix_eval_journey(self) -> None:
        for route in (
            "/courses/fr-databases/",
            "/courses/fr-databases/mongodb/",
            "/courses/fr-databases/exercices/3_tp_mongodb/",
            "/courses/fr-databases/exercices/4_tp_elasticsearch/",
            "/courses/fr-databases/exercices/5_tp_neo4j/",
            "/courses/fr-databases/evaluation/",
        ):
            r = http_get(f"{self.base_url}{route}")
            self.assertEqual(r.status, 200, f"J2 route {route} failed")

        solar = http_get(f"{self.base_url}/resources/db/solarsystem.csv")
        self.assertEqual(solar.status, 200)
        nzip = http_get(f"{self.base_url}/resources/db/netflix-report.zip")
        self.assertEqual(nzip.status, 200)
        with zipfile.ZipFile(io.BytesIO(nzip.body), "r") as zf:
            entries = [n for n in zf.namelist() if not n.endswith("/")]
            self.assertEqual(set(entries), manifest.NETFLIX_ZIP_ALLOWED_ENTRIES)

        team = http_get(f"{self.base_url}/about/teamwork/")
        self.assertEqual(team.status, 200)
        contact = http_get(f"{self.base_url}/about/contact/")
        self.assertEqual(contact.status, 200)
        self.assertIn(manifest.DISCORD_INVITE_URL, contact.body.decode("utf-8", errors="replace"))

    def test_j3_student_seeking_help_on_discord_the_corner_journey(self) -> None:
        for route in ("/about/contact/", "/about/", "/about/teamwork/"):
            res = self.cdp.inspect_page(f"{self.base_url}{route}", timeoutMs=self.timeout_ms)
            self.assertTrue(res.get("ok"), f"J3 {route}: {res.get('error')}")
            self.assertEqual(res["desktop"]["images"]["brokenCount"], 0, f"J3 {route} broken image")

        contact_html = http_get(f"{self.base_url}/about/contact/").body.decode("utf-8", errors="replace")
        self.assertIn(manifest.DISCORD_INVITE_URL, contact_html)
        self.assertIn("discord_join.svg", contact_html)
        self.assertIn(manifest.CONTACT_EMAIL, contact_html)
        self.assertNotIn(manifest.BANNED_PHONE, contact_html)

    def test_j4_instructor_classroom_bespoke_projection_journey(self) -> None:
        # Toggle dark mode, enter slides on postgresql, step, check #5 hash, check 2_formats fences, exit clean
        res_pg = self.cdp.inspect_slides(
            f"{self.base_url}/courses/fr-databases/postgresql/",
            testDarkMode=True,
            directHash="#5",
            timeoutMs=self.timeout_ms,
        )
        self.assertTrue(res_pg.get("ok") and res_pg["enterInfo"].get("entered"))
        self.assertGreaterEqual(res_pg["enterInfo"].get("activeIndex", 0), 2)
        self.assertTrue(res_pg["exitState"].get("exitedCleanly"))
        self.assertTrue(res_pg["exitState"].get("noForcedReload"))

        res_fmt = self.cdp.inspect_slides(
            f"{self.base_url}/courses/fr-data-struct/2_formats/",
            checkCodeFences=True,
            timeoutMs=self.timeout_ms,
        )
        self.assertTrue(res_fmt.get("ok") and res_fmt["enterInfo"].get("entered"))
        self.assertGreaterEqual(res_fmt["enterInfo"].get("codeFencesWithHr", 0), 3)
        self.assertTrue(res_fmt["exitState"].get("exitedCleanly"))

    def test_j5_training_admin_qualiopi_syllabi_and_polycopies_pdf_journey(self) -> None:
        form_resp = http_get(f"{self.base_url}/formations/")
        self.assertEqual(form_resp.status, 200)
        for syl, poly in zip(manifest.LANDSCAPE_SYLLABUS_ROUTES, manifest.POLYCOPIE_ROUTES):
            syl_url = resolve_live_route(self.base_url, syl)
            self._assert_print_clean(syl_url, landscape=True, print_pdf=True, min_pdf_bytes=5000)
            self._assert_print_clean(
                f"{self.base_url}{poly}",
                landscape=False,
                print_pdf=True,
                min_pdf_bytes=20000,
                expect_pagebreaks=True,
            )

    def test_j6_cci_year3_symfony_todolist_and_mermaid_journey(self) -> None:
        cci3_url = resolve_live_route(self.base_url, "/formations/CCI/3/")
        self.assertEqual(http_get(cci3_url).status, 200)
        self.assertEqual(http_get(f"{self.base_url}/courses/fr-symfony/").status, 200)

        slide_res = self.cdp.inspect_slides(f"{self.base_url}/courses/fr-symfony/1-php/", timeoutMs=self.timeout_ms)
        self.assertTrue(slide_res.get("ok") and slide_res["enterInfo"].get("entered"))

        todo_resp = http_get(f"{self.base_url}/courses/fr-symfony/tp/todolist/")
        self.assertEqual(todo_resp.status, 200)
        todo_p = PageHTMLParser()
        todo_p.feed(todo_resp.body.decode("utf-8", errors="replace"))
        self.assertTrue(todo_p.has_details and todo_p.has_pre_code)

        tp3_res = self.cdp.inspect_page(f"{self.base_url}/courses/fr-symfony/tp/tp3/", timeoutMs=self.timeout_ms)
        self.assertEqual(tp3_res["desktop"]["images"]["brokenCount"], 0)

        mermaid_res = self.cdp.inspect_page(
            f"{self.base_url}/courses/fr-symfony/tp/tp3/2/",
            checkMermaid=True,
            timeoutMs=self.timeout_ms,
        )
        self.assertGreater(mermaid_res["desktop"]["mermaid"]["svgCount"], 0)

    def test_j7_student_dev_setup_and_ops_modules_journey(self) -> None:
        for route in (
            "/guide/welcome_fr/",
            "/guide/install_php_fr/",
            "/guide/ssh_fr/",
            "/guide/traefik_fr/",
            "/courses/fr-docker/",
            "/courses/fr-linux/",
            "/courses/fr-git/",
            "/courses/fr-architecture/",
            "/courses/archives/influxdb/tp-influxdb/",
        ):
            r = http_get(f"{self.base_url}{route}")
            self.assertEqual(r.status, 200, f"J7 route {route} failed")
            errs = scan_html_hygiene(r.body.decode("utf-8", errors="replace"), route)
            self.assertEqual(errs, [], f"J7 hygiene errs on {route}: {errs}")

        for asset in (
            "/courses/fr-git/images/github-git-cheat-sheet.pdf",
            "/courses/archives/influxdb/avocado-2020.csv",
            "/guide/php-reaction.gif",
        ):
            r = http_get(f"{self.base_url}{asset}")
            self.assertEqual(r.status, 200, f"J7 asset {asset} failed")
            self.assertGreater(len(r.body), 0)

    def test_j8_maintainer_ci_audit_decommission_and_optional_live_preview(self) -> None:
        if not self.base_url_only and self.repo_root and self.repo_root.is_dir():
            audit_py = self.repo_root / "scripts" / "audit_site.py"
            if audit_py.is_file():
                proc = subprocess.run(
                    [sys.executable, str(audit_py)],
                    cwd=str(self.repo_root),
                    capture_output=True,
                    text=True,
                    timeout=60,
                )
                self.assertEqual(proc.returncode, 0, f"J8 audit_site.py failed:\n{proc.stdout}\n{proc.stderr}")
            tp_errs = check_tp_infra_dir(self.repo_root / "tp-infra")
            self.assertEqual(tp_errs, [], f"J8 tp-infra check failed: {tp_errs}")

        if os.environ.get("E2E_LIVE_CHECK", "0") == "1":
            live_local = http_get("http://127.0.0.1:4200/", timeout=5.0)
            self.assertEqual(live_local.status, 200, "Live Hugo preview on 127.0.0.1:4200 unreachable")
            body = live_local.body.decode("utf-8", errors="replace")
            self.assertNotIn("quarto-content", body)
            self.assertIn("h91.co", body)


if __name__ == "__main__":
    unittest.main(verbosity=2)
