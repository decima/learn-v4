# Opaque-Box E2E Test Suite (`tests/e2e/`)

Zero-external-install, requirement-driven 4-tier E2E test suite for `/workspace/learn-v4` Hugo migration.

## Runtime Prerequisites

- **Python 3.12+** stdlib (`unittest`, `http.server`, `html.parser`, `urllib`, `zipfile`, `py_compile`) + `PyYAML`
- **Node.js 22+** (native `WebSocket`)
- **`obscura` 0.2.4+** (`obscura serve` CDP headless engine)
- **Hugo** (`hugo` extended, for Tier 1 scratch build checks)

## Usage

Run all 4 tiers against the built `public/` directory (served automatically via ephemeral `127.0.0.1:0` HTTP server):

```bash
python3 tests/e2e/run.py --tier all
```

Run specific tiers or point at a running preview server (`127.0.0.1:4200` or `https://v4.h91.co`):

```bash
python3 tests/e2e/run.py --tier 1
python3 tests/e2e/run.py --tier 1,2 --verbose
python3 tests/e2e/run.py --tier 2,3,4 --base-url http://127.0.0.1:4200
python3 tests/e2e/run.py --tier all --json-report e2e-report.json --live-check
```

Run the offline harness self-tests (creates temporary synthetic passing/failing mock sites):

```bash
python3 -m unittest discover -s tests/e2e -p "test_*.py" -v
```

## Architecture

- `run.py` — Unified CLI entrypoint (`--tier 1|2|3|4|5|all`, `--base-url`, `--public-dir`, `--repo-root`, `--timeout`, `--json-report`, `--live-check`, `--skip-build`, `--verbose`).
- `server.py` — Ephemeral `ThreadingHTTPServer` (`127.0.0.1:0`) with MIME overrides, directory index, trailing-slash redirect, and `404.html`.
- `manifest.py` — Authoritative 110-route inventory, 20 slide decks vs 90 non-slide gate, `/resources/*`, `/assets/*`, course media, Contact + Discord "The Corner", `improvements_to_do.md` checks, privacy/Quarto ban regexes, and `tp-infra/` invariants.
- `cdp_probe.mjs` & `cdp_client.py` — Single shared `obscura serve` CDP driver over Node 22 native WebSocket (`/devtools/browser` -> `Target.createTarget` -> `Target.attachToTarget` with `flatten: true`). Handles `inspectPage`, `inspectSlides`, and `inspectPrint` (unwrapping `@media print` CSSOM rules + `Page.printToPDF`).
- `tier1_build_audit.py` — Scratch `hugo --gc --minify`, `scripts/audit_site.py`, `.expose`, `Makefile`/`Dockerfile`/`docker-compose.yml`/CI checks, Quarto/Typst decommission, `tp-infra/` (164 files, 13 `.py`, port `8085`), `netflix-report.zip`, and `public/` HTML hygiene/privacy scan.
- `tier2_html_routes.py` — Concurrent HTTP + `html.parser` crawl of all 110 routes, local links/images/CSS/JS/PDF/CSV checks, 404 & trailing-slash checks, navbar/footer/sidebars, Contact + Discord "The Corner", all `improvements_to_do.md` assertions, `todolist`/`tp3` checks, Qualiopi syllabi, and strict 20-vs-90 Slides gate.
- `tier3_browser_slides.py` — Headless browser runtime health (`console.error`, `pageerror`, HTTP `>=400`, broken images, desktop/mobile overflow), typography fonts, theme toggle persistence & dark contrast, conditional Mermaid `<svg>`, `columns`, and Bespoke.js classroom slide projection parity.
- `tier4_print_pdf.py` — `@media print` A4 portrait/landscape layout verification, dark-mode print contrast, `Page.printToPDF` checks, and 8 end-to-end realistic user journeys (`J1`–`J8`).
- `tier5_adversarial.py` — Adversarial full-site HTML/anchor/sitemap/search-index audit, all-20-deck every-slide vertical fit & responsive scaling, Bespoke boundary/restore/`Ctrl+K` guards, search modal, Mermaid theme-toggle reactivity, and generator idempotency.
- `test_harness_selftest.py` — Synthetic mock-site unit & integration tests verifying detector accuracy.
