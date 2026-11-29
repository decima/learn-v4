"""HTTP clients for Elasticsearch and the local FastEmbed service."""

from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request


class UpstreamError(RuntimeError):
    """Raised when an upstream HTTP call fails at transport level."""


class EmbedderClient:
    def __init__(self, base_url: str) -> None:
        self._base_url = base_url.rstrip("/")

    def embed(self, text: str, mode: str = "query") -> list[float]:
        payload = json.dumps({"text": text, "mode": mode}).encode("utf-8")
        req = urllib.request.Request(
            f"{self._base_url}/embed",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return data["vector"]
        except Exception as err:
            raise UpstreamError(f"Erreur service d'embeddings ({self._base_url}) : {err}") from err

    def health(self) -> dict:
        try:
            with urllib.request.urlopen(f"{self._base_url}/health", timeout=5) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception as err:
            return {"status": "down", "error": str(err)}


class ElasticsearchClient:
    ALLOWED_METHODS = {"GET", "POST"}
    ALLOWED_PATHS = {"_search", "_count", "_mapping", "_settings"}

    def __init__(self, base_url: str) -> None:
        self._base_url = base_url.rstrip("/")

    def list_indices(self) -> list[dict]:
        url = f"{self._base_url}/_cat/indices?format=json&bytes=mb"
        try:
            with urllib.request.urlopen(url, timeout=10) as resp:
                rows = json.loads(resp.read().decode("utf-8"))
        except Exception as err:
            raise UpstreamError(f"Impossible de lister les indices ES : {err}") from err

        return sorted(
            [
                {
                    "index": row["index"],
                    "docs_count": int(row.get("docs.count") or 0),
                    "store_size": row.get("store.size") or "0mb",
                    "health": row.get("health") or "unknown",
                }
                for row in rows
                if not str(row.get("index", "")).startswith(".")
            ],
            key=lambda item: item["index"],
        )

    def get_mapping(self, index_name: str) -> dict:
        safe_index = urllib.parse.quote(index_name.strip(), safe="")
        status, body = self.request("GET", f"/{safe_index}/_mapping", None)
        if status >= 400:
            raise UpstreamError(f"Mapping introuvable pour '{index_name}' (HTTP {status})")
        return body

    def execute_query(self, index_name: str, method: str, endpoint: str, body: dict | None) -> tuple[int, dict]:
        normalized_method = method.upper().strip()
        if normalized_method not in self.ALLOWED_METHODS:
            raise ValueError(f"Méthode non autorisée : {normalized_method} (GET/POST uniquement)")

        clean_endpoint = endpoint.strip().lstrip("/")
        if clean_endpoint not in self.ALLOWED_PATHS:
            raise ValueError(f"Endpoint non autorisé : /{clean_endpoint} (autorisés : {sorted(self.ALLOWED_PATHS)})")

        safe_index = urllib.parse.quote(index_name.strip(), safe="")
        path = f"/{safe_index}/{clean_endpoint}" if safe_index else f"/{clean_endpoint}"
        payload = body if (body and normalized_method == "POST") else None
        return self.request(normalized_method, path, payload)

    def request(self, method: str, path: str, body: dict | None) -> tuple[int, dict]:
        url = f"{self._base_url}{path}"
        data = json.dumps(body).encode("utf-8") if body is not None else None
        headers = {"Content-Type": "application/json"} if data is not None else {}
        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                raw = resp.read().decode("utf-8")
                return resp.status, json.loads(raw) if raw else {}
        except urllib.error.HTTPError as err:
            raw = err.read().decode("utf-8", errors="replace")
            try:
                parsed = json.loads(raw)
            except json.JSONDecodeError:
                parsed = {"error": raw}
            return err.code, parsed
        except Exception as err:
            raise UpstreamError(f"Erreur réseau Elasticsearch : {err}") from err
