#!/usr/bin/env python3
"""Search Lab HTTP server: ES query templating + live embeddings playground."""

from __future__ import annotations

import json
import mimetypes
import os
import pathlib
import time
import urllib.parse
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from clients import ElasticsearchClient, EmbedderClient, UpstreamError
from template_engine import TemplateError, extract_variables, render_template

BASE_DIR = pathlib.Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

PORT = int(os.environ.get("PORT", "8090"))
ES_URL = os.environ.get("ES_URL", "http://localhost:9200")
EMBEDDER_URL = os.environ.get("EMBEDDER_URL", "http://localhost:8085")

es_client = ElasticsearchClient(ES_URL)
embed_client = EmbedderClient(EMBEDDER_URL)


class SearchLabHandler(BaseHTTPRequestHandler):
    def _send_json(self, payload: dict, status: int = HTTPStatus.OK) -> None:
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _send_file(self, file_path: pathlib.Path) -> None:
        if not file_path.is_file() or STATIC_DIR not in file_path.resolve().parents:
            self._send_json({"error": "Not found"}, HTTPStatus.NOT_FOUND)
            return
        mime, _ = mimetypes.guess_type(str(file_path))
        content = file_path.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", f"{mime or 'application/octet-stream'}; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_GET(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path in ("/", "/index.html"):
            self._send_file(STATIC_DIR / "index.html")
            return

        if path.startswith("/static/"):
            rel = path.removeprefix("/static/")
            self._send_file(STATIC_DIR / rel)
            return

        if path == "/api/health":
            self._send_json({"status": "ok", "embedder": embed_client.health()})
            return

        if path == "/api/indices":
            try:
                self._send_json({"indices": es_client.list_indices()})
            except UpstreamError as err:
                self._send_json({"error": str(err)}, HTTPStatus.BAD_GATEWAY)
            return

        if path == "/api/mapping":
            params = urllib.parse.parse_qs(parsed.query)
            index_name = (params.get("index") or [""])[0].strip()
            if not index_name:
                self._send_json({"error": "Paramètre 'index' requis"}, HTTPStatus.BAD_REQUEST)
                return
            try:
                self._send_json({"mapping": es_client.get_mapping(index_name)})
            except UpstreamError as err:
                self._send_json({"error": str(err)}, HTTPStatus.BAD_GATEWAY)
            return

        self._send_json({"error": "Not found"}, HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        length = int(self.headers.get("Content-Length", "0"))
        try:
            body = json.loads(self.rfile.read(length).decode("utf-8")) if length > 0 else {}
        except json.JSONDecodeError as err:
            self._send_json({"error": f"JSON invalide : {err}"}, HTTPStatus.BAD_REQUEST)
            return

        if parsed.path == "/api/inspect-template":
            template = str(body.get("template", ""))
            self._send_json({"variables": extract_variables(template)})
            return

        if parsed.path == "/api/execute":
            self._handle_execute(body)
            return

        self._send_json({"error": "Not found"}, HTTPStatus.NOT_FOUND)

    def _handle_execute(self, body: dict) -> None:
        index_name = str(body.get("index", "boardgames")).strip()
        method = str(body.get("method", "POST")).strip().upper()
        endpoint = str(body.get("endpoint", "_search")).strip()
        template = str(body.get("template", ""))
        variables = body.get("variables") or {}
        dry_run = bool(body.get("dry_run", False))

        if not isinstance(variables, dict):
            self._send_json({"error": "'variables' doit être un objet JSON"}, HTTPStatus.BAD_REQUEST)
            return

        t_embed_start = time.perf_counter()
        try:
            compiled, preview, embed_calls = render_template(template, variables, embed_client.embed)
        except TemplateError as err:
            self._send_json({"error": str(err), "stage": "template"}, HTTPStatus.BAD_REQUEST)
            return
        except UpstreamError as err:
            self._send_json({"error": str(err), "stage": "embedder"}, HTTPStatus.BAD_GATEWAY)
            return
        embed_ms = round((time.perf_counter() - t_embed_start) * 1000, 1)

        if dry_run:
            self._send_json(
                {
                    "dry_run": True,
                    "embed_calls": embed_calls,
                    "embed_ms": embed_ms,
                    "compiled_preview": preview,
                    "compiled_raw": compiled,
                }
            )
            return

        t_es_start = time.perf_counter()
        try:
            es_status, es_response = es_client.execute_query(index_name, method, endpoint, compiled)
        except ValueError as err:
            self._send_json({"error": str(err), "stage": "validation"}, HTTPStatus.BAD_REQUEST)
            return
        except UpstreamError as err:
            self._send_json({"error": str(err), "stage": "elasticsearch"}, HTTPStatus.BAD_GATEWAY)
            return
        es_ms = round((time.perf_counter() - t_es_start) * 1000, 1)

        self._send_json(
            {
                "dry_run": False,
                "index": index_name,
                "method": method,
                "endpoint": endpoint,
                "embed_calls": embed_calls,
                "embed_ms": embed_ms,
                "es_ms": es_ms,
                "es_status": es_status,
                "compiled_preview": preview,
                "compiled_raw": compiled,
                "es_response": es_response,
            }
        )

    def log_message(self, format: str, *args) -> None:
        return


def main() -> None:
    print(f"[search-lab] Listening on :{PORT} (ES={ES_URL}, EMBEDDER={EMBEDDER_URL})")
    server = ThreadingHTTPServer(("0.0.0.0", PORT), SearchLabHandler)
    server.serve_forever()


if __name__ == "__main__":
    main()
