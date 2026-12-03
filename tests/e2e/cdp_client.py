"""Reusable Python client for tests/e2e/cdp_probe.mjs (obscura 0.2.4 CDP)."""

from __future__ import annotations

import json
import os
import pathlib
import select
import subprocess
import tempfile
import time
from typing import Any


PROBE_SCRIPT = pathlib.Path(__file__).resolve().parent / "cdp_probe.mjs"


class CDPProbeClient:
    """Manages a single long-lived cdp_probe.mjs subprocess over JSON stdin/stdout."""

    def __init__(self, timeout: float = 30.0, tmp_dir: str | None = None) -> None:
        self.timeout = timeout
        self.tmp_dir = tmp_dir
        self._own_tmp: tempfile.TemporaryDirectory[str] | None = None
        self._proc: subprocess.Popen[str] | None = None

    def start(self) -> "CDPProbeClient":
        env = os.environ.copy()
        if self.tmp_dir:
            env["E2E_TMPDIR"] = self.tmp_dir
        elif "E2E_TMPDIR" not in env:
            self._own_tmp = tempfile.TemporaryDirectory(prefix="learn-v4-cdp-")
            env["E2E_TMPDIR"] = self._own_tmp.name

        self._proc = subprocess.Popen(
            ["node", str(PROBE_SCRIPT)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
            env=env,
        )
        res = self.request({"op": "ping"})
        if not res.get("ok"):
            raise RuntimeError(f"cdp_probe ping failed: {res}")
        return self

    def request(self, payload: dict[str, Any]) -> dict[str, Any]:
        if self._proc is None or self._proc.stdin is None or self._proc.stdout is None:
            raise RuntimeError("CDPProbeClient is not started")
        if self._proc.poll() is not None:
            stderr = self._proc.stderr.read() if self._proc.stderr else ""
            raise RuntimeError(f"cdp_probe exited ({self._proc.returncode}): {stderr}")

        line = json.dumps(payload) + "\n"
        self._proc.stdin.write(line)
        self._proc.stdin.flush()

        deadline = time.monotonic() + self.timeout
        fd = self._proc.stdout.fileno()
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError(f"CDPProbeClient timed out after {self.timeout}s waiting for {payload.get('op')} {payload.get('url', '')}")
            ready, _, _ = select.select([fd], [], [], remaining)
            if not ready:
                raise TimeoutError(f"CDPProbeClient timed out after {self.timeout}s waiting for {payload.get('op')} {payload.get('url', '')}")
            resp_line = self._proc.stdout.readline()
            if not resp_line:
                stderr = self._proc.stderr.read() if self._proc.stderr else ""
                raise RuntimeError(f"cdp_probe closed stdout unexpectedly: {stderr}")
            return json.loads(resp_line)

    def inspect_page(self, url: str, **kwargs: Any) -> dict[str, Any]:
        return self.request({"op": "inspectPage", "url": url, **kwargs})

    def inspect_slides(self, url: str, **kwargs: Any) -> dict[str, Any]:
        return self.request({"op": "inspectSlides", "url": url, **kwargs})

    def inspect_print(self, url: str, **kwargs: Any) -> dict[str, Any]:
        return self.request({"op": "inspectPrint", "url": url, **kwargs})

    def inspect_deck_all_slides(self, url: str, **kwargs: Any) -> dict[str, Any]:
        return self.request({"op": "inspectDeckAllSlides", "url": url, **kwargs})

    def inspect_route_audit(self, url: str, **kwargs: Any) -> dict[str, Any]:
        return self.request({"op": "inspectRouteAudit", "url": url, **kwargs})

    def inspect_slide_edges(self, url: str, **kwargs: Any) -> dict[str, Any]:
        return self.request({"op": "inspectSlideEdges", "url": url, **kwargs})

    def inspect_search_and_mermaid(self, search_url: str, mermaid_url: str, **kwargs: Any) -> dict[str, Any]:
        return self.request({"op": "inspectSearchAndMermaid", "searchUrl": search_url, "mermaidUrl": mermaid_url, **kwargs})

    def close(self) -> None:
        if self._proc is not None:
            for pipe in (self._proc.stdin, self._proc.stdout, self._proc.stderr):
                try:
                    if pipe and not pipe.closed:
                        pipe.close()
                except OSError:
                    pass
            try:
                self._proc.wait(timeout=5.0)
            except subprocess.TimeoutExpired:
                self._proc.terminate()
                try:
                    self._proc.wait(timeout=2.0)
                except subprocess.TimeoutExpired:
                    self._proc.kill()
                try:
                    self._proc.wait(timeout=2.0)
                except subprocess.TimeoutExpired:
                    pass
            self._proc = None
        if self._own_tmp is not None:
            self._own_tmp.cleanup()
            self._own_tmp = None

    def __enter__(self) -> "CDPProbeClient":
        return self.start()

    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()
