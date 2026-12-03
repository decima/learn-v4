#!/usr/bin/env python3
"""Unified CLI entrypoint for the opaque-box 4-tier E2E test suite."""

from __future__ import annotations

import argparse
import io
import json
import os
import pathlib
import sys
import time
import unittest
from typing import Any

THIS_DIR = pathlib.Path(__file__).resolve().parent
if str(THIS_DIR) not in sys.path:
    sys.path.insert(0, str(THIS_DIR))

from server import StaticSiteServer  # noqa: E402


TIER_MODULES: dict[str, str] = {
    "1": "tier1_build_audit",
    "2": "tier2_html_routes",
    "3": "tier3_browser_slides",
    "4": "tier4_print_pdf",
    "5": "tier5_adversarial",
}


def parse_tiers(spec: str) -> list[str]:
    spec = spec.strip().lower()
    if spec == "all":
        return ["1", "2", "3", "4", "5"]
    parts = [p.strip() for p in spec.split(",") if p.strip()]
    if not parts:
        raise ValueError("Empty --tier specification")
    invalid = [p for p in parts if p not in TIER_MODULES]
    if invalid:
        raise ValueError(f"Invalid tier(s): {invalid}. Expected 1, 2, 3, 4, 5, or all.")
    ordered: list[str] = []
    for t in ("1", "2", "3", "4", "5"):
        if t in parts:
            ordered.append(t)
    return ordered


def run_tier_module(tier_id: str, verbosity: int) -> dict[str, Any]:
    mod_name = TIER_MODULES[tier_id]
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromName(mod_name)
    stream = sys.stdout if verbosity >= 2 else io.StringIO()
    runner = unittest.TextTestRunner(stream=stream, verbosity=verbosity)
    t0 = time.monotonic()
    result = runner.run(suite)
    elapsed = round(time.monotonic() - t0, 3)

    if verbosity < 2 and not result.wasSuccessful():
        buf = stream.getvalue()
        if buf:
            sys.stdout.write(buf)

    failures = [
        {"test": str(test), "traceback": tb}
        for test, tb in result.failures
    ]
    errors = [
        {"test": str(test), "traceback": tb}
        for test, tb in result.errors
    ]
    skipped = [
        {"test": str(test), "reason": reason}
        for test, reason in result.skipped
    ]

    return {
        "tier": tier_id,
        "module": mod_name,
        "testsRun": result.testsRun,
        "passed": result.wasSuccessful(),
        "failuresCount": len(failures),
        "errorsCount": len(errors),
        "skippedCount": len(skipped),
        "elapsedSec": elapsed,
        "failures": failures,
        "errors": errors,
        "skipped": skipped,
    }


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Opaque-box 5-tier E2E test suite for /workspace/learn-v4 Hugo migration."
    )
    parser.add_argument(
        "--tier",
        default="all",
        help="Tiers to execute: 1, 2, 3, 4, 5, comma-separated (e.g. 1,2), or 'all' (default: all).",
    )
    parser.add_argument(
        "--base-url",
        default="",
        help="Target base URL (e.g. http://127.0.0.1:4200 or https://v4.h91.co). If omitted, serves --public-dir via ephemeral HTTP server.",
    )
    parser.add_argument(
        "--public-dir",
        default="",
        help="Built Hugo public/ directory (default: <repo-root>/public).",
    )
    parser.add_argument(
        "--repo-root",
        default=str(THIS_DIR.parents[1]),
        help="Repository root path (default: auto-detected /workspace/learn-v4).",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=20.0,
        help="Per-page HTTP/CDP timeout in seconds (default: 20).",
    )
    parser.add_argument(
        "--json-report",
        default="",
        help="Optional path to write structured JSON test summary.",
    )
    parser.add_argument(
        "--live-check",
        action="store_true",
        help="Enable Tier 4 live preview check against http://127.0.0.1:4200/.",
    )
    parser.add_argument(
        "--skip-build",
        action="store_true",
        help="Skip running scratch `hugo --gc --minify` inside Tier 1.",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose unittest output and server logs.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    try:
        tiers = parse_tiers(args.tier)
    except ValueError as exc:
        parser.error(str(exc))
        return 2

    repo_root = pathlib.Path(args.repo_root).resolve()
    public_dir = (
        pathlib.Path(args.public_dir).resolve()
        if args.public_dir
        else (repo_root / "public")
    )

    os.environ["E2E_REPO_ROOT"] = str(repo_root)
    os.environ["E2E_PUBLIC_DIR"] = str(public_dir)
    os.environ["E2E_TIMEOUT"] = str(args.timeout)
    os.environ["E2E_LIVE_CHECK"] = "1" if args.live_check else "0"
    os.environ["E2E_SKIP_BUILD"] = "1" if args.skip_build else "0"

    needs_http = any(t in ("2", "3", "4", "5") for t in tiers)
    verbosity = 2 if args.verbose else 1

    server: StaticSiteServer | None = None
    try:
        if args.base_url:
            base_url = args.base_url.rstrip("/")
            os.environ["E2E_BASE_URL"] = base_url
            os.environ["E2E_BASE_URL_ONLY"] = (
                "0" if (args.public_dir and public_dir.is_dir()) else "1"
            )
        else:
            os.environ["E2E_BASE_URL_ONLY"] = "0"
            if needs_http:
                if not public_dir.is_dir():
                    print(
                        f"ERROR: --public-dir does not exist ({public_dir}) and --base-url was not provided.",
                        file=sys.stderr,
                    )
                    return 1
                server = StaticSiteServer(public_dir, verbose=args.verbose)
                base_url = server.start()
                os.environ["E2E_BASE_URL"] = base_url
                print(f"[e2e] Serving {public_dir} on {base_url}")

        tier_reports: list[dict[str, Any]] = []
        overall_ok = True
        for t in tiers:
            print(f"[e2e] Running Tier {t} ({TIER_MODULES[t]})...")
            rep = run_tier_module(t, verbosity=verbosity)
            tier_reports.append(rep)
            status_lbl = "PASS" if rep["passed"] else "FAIL"
            print(
                f"[e2e] Tier {t} {status_lbl}: ran={rep['testsRun']} "
                f"failures={rep['failuresCount']} errors={rep['errorsCount']} "
                f"skipped={rep['skippedCount']} ({rep['elapsedSec']}s)"
            )
            if not rep["passed"]:
                overall_ok = False

        summary = {
            "overallPassed": overall_ok,
            "tiersRequested": tiers,
            "baseUrl": os.environ.get("E2E_BASE_URL", ""),
            "publicDir": str(public_dir),
            "repoRoot": str(repo_root),
            "tiers": tier_reports,
        }

        if args.json_report:
            report_path = pathlib.Path(args.json_report)
            report_path.parent.mkdir(parents=True, exist_ok=True)
            report_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

        return 0 if overall_ok else 1
    finally:
        if server is not None:
            server.stop()


if __name__ == "__main__":
    sys.exit(main())
