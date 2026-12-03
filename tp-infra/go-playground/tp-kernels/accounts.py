"""Compte (dossier personnel) depuis lequel un notebook est ouvert."""

from __future__ import annotations

import os
from pathlib import Path

NOTEBOOKS_ROOT = Path(os.environ.get("NOTEBOOKS_ROOT", "/notebooks"))


def current_account() -> str:
    try:
        return Path.cwd().relative_to(NOTEBOOKS_ROOT).parts[0]
    except (ValueError, IndexError):
        raise ValueError("Ouvrez le notebook depuis votre dossier personnel (etuN).") from None
