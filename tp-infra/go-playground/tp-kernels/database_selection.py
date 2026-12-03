"""Base visée par une cellule : `\\c imdb` ou `:use lego` (durable), `base:imdb` (une cellule)."""

from __future__ import annotations

import re
from dataclasses import dataclass

from accounts import current_account

MARKER = re.compile(r"^[ \t]*(?:--|//|#)[ \t]*exercice[ \t]*:[ \t]*[\w-]+(?:[ \t]+base[ \t]*:[ \t]*([\w.-]+))?[ \t]*$", re.MULTILINE | re.IGNORECASE)
COMMENT_PREFIXES = ("--", "//", "#")
PSQL_CONNECT = re.compile(r"\\c(?:onnect)?(?:\s+([\w.-]+))?\s*;?")
NEO4J_USE = re.compile(r":use(?:\s+([\w.-]+))?\s*;?", re.IGNORECASE)


def is_statement(line: str) -> bool:
    return bool(line.strip()) and not line.strip().startswith(COMMENT_PREFIXES)


@dataclass(frozen=True)
class CellTarget:
    database: str
    query: str
    has_command: bool


class DatabaseSelection:
    """Retient la base choisie jusqu'au prochain changement ou redémarrage du kernel."""

    def __init__(self, command: re.Pattern[str]) -> None:
        self._command = command
        self._selected: str | None = None

    def current(self) -> str:
        return self._selected or current_account()

    def keep(self, database: str) -> None:
        self._selected = database

    def target(self, code: str) -> CellTarget:
        lines = code.splitlines()
        first = next((index for index, line in enumerate(lines) if is_statement(line)), None)
        command = self._command.fullmatch(lines[first].strip()) if first is not None else None
        if command:
            # La ligne est vidée, pas supprimée, pour conserver les numéros de ligne des erreurs.
            query = "\n".join([*lines[:first], "", *lines[first + 1:]])
            return CellTarget(command.group(1) or self.current(), query, True)
        marker = MARKER.search(code)
        return CellTarget((marker and marker.group(1)) or self.current(), code, False)


def has_statement(query: str) -> bool:
    return any(is_statement(line) for line in query.splitlines())
