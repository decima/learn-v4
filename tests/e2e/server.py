"""Ephemeral static HTTP server for built Hugo public/ directories."""

from __future__ import annotations

import functools
import http.server
import mimetypes
import pathlib
import socketserver
import threading
import urllib.parse


EXTRA_MIME_TYPES: dict[str, str] = {
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".mjs": "application/javascript; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".gif": "image/gif",
    ".webp": "image/webp",
    ".woff2": "font/woff2",
    ".woff": "font/woff",
    ".ttf": "font/ttf",
    ".pdf": "application/pdf",
    ".zip": "application/zip",
    ".csv": "text/csv; charset=utf-8",
    ".txt": "text/plain; charset=utf-8",
    ".html": "text/html; charset=utf-8",
    ".xml": "application/xml; charset=utf-8",
}


class QuietStaticHandler(http.server.SimpleHTTPRequestHandler):
    """Static file handler supporting directory index, clean 404.html, and quiet logging."""

    protocol_version = "HTTP/1.1"
    verbose_logs: bool = False

    def __init__(self, *args, directory: str | None = None, verbose: bool = False, **kwargs):
        self.verbose_logs = verbose
        mimetypes.init()
        self.extensions_map = {**mimetypes.types_map, **EXTRA_MIME_TYPES}
        super().__init__(*args, directory=directory, **kwargs)

    def guess_type(self, path: str) -> str:
        ext = pathlib.Path(path).suffix.lower()
        if ext in EXTRA_MIME_TYPES:
            return EXTRA_MIME_TYPES[ext]
        return super().guess_type(path)

    def log_message(self, format: str, *args) -> None:  # noqa: A002
        if self.verbose_logs:
            super().log_message(format, *args)

    def send_error(self, code: int, message: str | None = None, explain: str | None = None) -> None:
        if code == 404 and self.directory:
            custom_404 = pathlib.Path(self.directory) / "404.html"
            if custom_404.is_file():
                body = custom_404.read_bytes()
                self.send_response(404, "Not Found")
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Connection", "close")
                self.end_headers()
                if self.command != "HEAD":
                    self.wfile.write(body)
                return
        super().send_error(code, message, explain)

    def end_headers(self) -> None:
        # Ensure clean connection handling in HTTP/1.1
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def translate_path(self, path: str) -> str:
        # Strip query/fragment safely before delegating
        parsed = urllib.parse.urlsplit(path)
        return super().translate_path(parsed.path)


class _ReusableThreadingHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


class StaticSiteServer:
    """Context manager running an ephemeral ThreadingHTTPServer on 127.0.0.1:0."""

    def __init__(self, public_dir: str | pathlib.Path, verbose: bool = False) -> None:
        self.public_dir = pathlib.Path(public_dir).resolve()
        if not self.public_dir.is_dir():
            raise FileNotFoundError(f"public directory does not exist: {self.public_dir}")
        self.verbose = verbose
        self._httpd: _ReusableThreadingHTTPServer | None = None
        self._thread: threading.Thread | None = None
        self.base_url: str = ""

    def start(self) -> str:
        handler_cls = functools.partial(
            QuietStaticHandler,
            directory=str(self.public_dir),
            verbose=self.verbose,
        )
        self._httpd = _ReusableThreadingHTTPServer(("127.0.0.1", 0), handler_cls)
        host, port = self._httpd.server_address[:2]
        self.base_url = f"http://{host}:{port}"
        self._thread = threading.Thread(
            target=self._httpd.serve_forever,
            name="e2e-static-server",
            daemon=True,
        )
        self._thread.start()
        return self.base_url

    def stop(self) -> None:
        if self._httpd is not None:
            self._httpd.shutdown()
            self._httpd.server_close()
            self._httpd = None
        if self._thread is not None:
            self._thread.join(timeout=3.0)
            self._thread = None

    def __enter__(self) -> "StaticSiteServer":
        self.start()
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.stop()
