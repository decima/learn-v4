"""Requêtes HTTP au format console Kibana, avec le raccourci "EMBED(texte)"."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Callable

REQUEST_LINE = re.compile(r"^(GET|POST|PUT|DELETE|HEAD)[ \t]+(\S+)[ \t]*$", re.MULTILINE)
EMBED_CALL = re.compile(r"EMBED\((.*)\)", re.DOTALL)
COMMENT_LINE = re.compile(r"^[ \t]*(#|//).*$", re.MULTILINE)
NDJSON_ENDPOINTS = ("_bulk", "_msearch")
VECTOR_PREVIEW_THRESHOLD = 12

Embed = Callable[[str], list[float]]


@dataclass(frozen=True)
class HttpRequest:
    method: str
    path: str
    body: str

    def payload(self, embed: Embed) -> bytes | None:
        if not self.body:
            return None
        documents = self.body.splitlines() if self._is_ndjson() else [self.body]
        resolved = [resolve_embeddings(self._parse(document), embed) for document in documents if document.strip()]
        text = "\n".join(json.dumps(document, ensure_ascii=False) for document in resolved)
        return (text + "\n").encode("utf-8")

    def content_type(self) -> str:
        return "application/x-ndjson" if self._is_ndjson() else "application/json"

    def _is_ndjson(self) -> bool:
        return self.path.split("?")[0].endswith(NDJSON_ENDPOINTS)

    def _parse(self, document: str) -> object:
        try:
            return json.loads(document)
        except json.JSONDecodeError as error:
            raise ValueError(f"JSON invalide dans {self.method} {self.path} : {error}") from error


def parse_requests(code: str) -> list[HttpRequest]:
    source = COMMENT_LINE.sub("", code)
    lines = list(REQUEST_LINE.finditer(source))
    if not lines or source[: lines[0].start()].strip():
        raise ValueError("Commencez par une ligne du type `GET /boardgames/_count`.")
    ends = [line.start() for line in lines[1:]] + [len(source)]
    return [
        HttpRequest(line.group(1), "/" + line.group(2).lstrip("/"), source[line.end():end].strip())
        for line, end in zip(lines, ends)
    ]


def resolve_embeddings(value: object, embed: Embed) -> object:
    if isinstance(value, dict):
        return {key: resolve_embeddings(item, embed) for key, item in value.items()}
    if isinstance(value, list):
        return [resolve_embeddings(item, embed) for item in value]
    call = EMBED_CALL.fullmatch(value) if isinstance(value, str) else None
    return embed(call.group(1).strip()) if call else value


def condense_vectors(value: object) -> object:
    if isinstance(value, dict):
        return {key: condense_vectors(item) for key, item in value.items()}
    if not isinstance(value, list):
        return value
    if len(value) > VECTOR_PREVIEW_THRESHOLD and all(isinstance(item, (int, float)) for item in value):
        return preview_vector(value)
    return [condense_vectors(item) for item in value]


def preview_vector(vector: list[float]) -> str:
    sample = ", ".join(f"{number:.3f}" for number in vector[:3])
    return f"[{sample}, …] ({len(vector)} dims)"
