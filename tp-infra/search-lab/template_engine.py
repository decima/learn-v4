"""Template rendering engine for Elasticsearch queries with typed filters & embeddings."""

from __future__ import annotations

import json
import re
from typing import Callable

EmbedFn = Callable[[str, str], list[float]]

# Matches either quoted "{{var|filter}}" or unquoted {{var|filter}}
QUOTED_TOKEN_RE = re.compile(r'"\{\{\s*([a-zA-Z0-9_]+)(?:\s*\|\s*([a-zA-Z0-9_]+))?\s*\}\}"')
RAW_TOKEN_RE = re.compile(r"\{\{\s*([a-zA-Z0-9_]+)(?:\s*\|\s*([a-zA-Z0-9_]+))?\s*\}\}")

SUPPORTED_FILTERS = {"str", "int", "float", "bool", "embed", "embed_passage", "json", "raw"}


class TemplateError(ValueError):
    """Raised when a template variable, filter, or resulting JSON is invalid."""


def extract_variables(template: str) -> list[dict]:
    """Return ordered unique variable descriptors found in template."""
    found: dict[str, set[str]] = {}
    for match in RAW_TOKEN_RE.finditer(template):
        name = match.group(1)
        flt = match.group(2) or "str"
        found.setdefault(name, set()).add(flt)
    return [{"name": name, "filters": sorted(filters)} for name, filters in found.items()]


def _parse_bool(raw: object) -> bool:
    if isinstance(raw, bool):
        return raw
    normalized = str(raw).strip().lower()
    if normalized in ("true", "1", "yes", "oui"):
        return True
    if normalized in ("false", "0", "no", "non"):
        return False
    raise TemplateError(f"Impossible de convertir '{raw}' en booléen")


def _convert_value(
    name: str,
    flt: str,
    raw_value: object,
    embed_fn: EmbedFn,
    embed_cache: dict[tuple[str, str], list[float]],
) -> object:
    if flt not in SUPPORTED_FILTERS:
        raise TemplateError(f"Filtre inconnu '|{flt}' sur la variable '{name}'. Autorisés: {sorted(SUPPORTED_FILTERS)}")

    if flt == "str":
        return str(raw_value)
    if flt == "int":
        try:
            return int(str(raw_value).strip())
        except ValueError as err:
            raise TemplateError(f"Variable '{name}' invalide pour |int : '{raw_value}'") from err
    if flt == "float":
        try:
            return float(str(raw_value).strip())
        except ValueError as err:
            raise TemplateError(f"Variable '{name}' invalide pour |float : '{raw_value}'") from err
    if flt == "bool":
        return _parse_bool(raw_value)
    if flt in ("json", "raw"):
        try:
            return json.loads(str(raw_value))
        except json.JSONDecodeError as err:
            raise TemplateError(f"Variable '{name}' invalide pour |{flt} : {err}") from err

    mode = "passage" if flt == "embed_passage" else "query"
    text = str(raw_value).strip()
    if not text:
        raise TemplateError(f"Variable '{name}' vide : impossible de calculer un vecteur.")
    cache_key = (text, mode)
    if cache_key not in embed_cache:
        embed_cache[cache_key] = embed_fn(text, mode)
    return embed_cache[cache_key]


def _condense_vectors(obj: object) -> object:
    """Replace long float arrays with a compact readable placeholder for UI preview."""
    if isinstance(obj, list):
        if len(obj) > 12 and all(isinstance(x, (int, float)) for x in obj[:12]):
            sample = ", ".join(str(round(x, 4)) for x in obj[:4])
            return f"[{sample}, ... ({len(obj)} dims)]"
        return [_condense_vectors(item) for item in obj]
    if isinstance(obj, dict):
        return {k: _condense_vectors(v) for k, v in obj.items()}
    return obj


def render_template(
    template: str,
    variables: dict[str, object],
    embed_fn: EmbedFn,
) -> tuple[dict, dict, int]:
    """Render template into (compiled_dict, preview_dict, embed_calls_count)."""
    if not template or not template.strip():
        return {}, {}, 0

    embed_cache: dict[tuple[str, str], list[float]] = {}

    def replace_quoted(match: re.Match) -> str:
        name = match.group(1)
        flt = match.group(2) or "str"
        if name not in variables:
            raise TemplateError(f"Variable manquante : '{name}'")
        val = _convert_value(name, flt, variables[name], embed_fn, embed_cache)
        return json.dumps(val, ensure_ascii=False)

    def replace_raw(match: re.Match) -> str:
        name = match.group(1)
        flt = match.group(2) or "str"
        if name not in variables:
            raise TemplateError(f"Variable manquante : '{name}'")
        val = _convert_value(name, flt, variables[name], embed_fn, embed_cache)
        return json.dumps(val, ensure_ascii=False)

    rendered = QUOTED_TOKEN_RE.sub(replace_quoted, template)
    rendered = RAW_TOKEN_RE.sub(replace_raw, rendered)

    try:
        compiled = json.loads(rendered)
    except json.JSONDecodeError as err:
        raise TemplateError(f"JSON invalide après compilation du template : {err}") from err

    preview = _condense_vectors(compiled)
    return compiled, preview, len(embed_cache)
