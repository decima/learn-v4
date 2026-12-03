"""Transforme les cellules d'un notebook en fichiers `exercices/exN.js` du squelette."""

from __future__ import annotations

import re
from dataclasses import dataclass

MARKER = re.compile(r"^[ \t]*//[ \t]*exercice[ \t]*:[ \t]*([\w-]+)[ \t]*$", re.MULTILINE | re.ASCII | re.IGNORECASE)
MISSING_MARKER = (
    "Ajoutez une ligne `// exercice:N` (N : lettres, chiffres, - ou _) : "
    "au-dessus, les déclarations partagées ; en dessous, le code à exécuter."
)
COMPLETE_MODULE = re.compile(r"^\s*module\.exports\s*=", re.MULTILINE)


@dataclass(frozen=True)
class Cell:
    """Cellule découpée autour du marqueur `// exercice:N`."""

    name: str
    declarations: str
    body: str
    is_complete_module: bool

    @classmethod
    def parse(cls, code: str) -> Cell:
        marker = MARKER.search(code)
        name = f"ex{marker.group(1)}" if marker else "cell"
        if COMPLETE_MODULE.search(code):
            return cls(name, "", code, True)
        if marker is None:
            raise ValueError(MISSING_MARKER)
        return cls(name, code[: marker.start()], code[marker.end():], False)


@dataclass(frozen=True)
class ExerciseFile:
    """Fichier JS généré ; `line_offset` = lignes injectées avant celles de la cellule."""

    source: str
    line_offset: int


class SharedDeclarations:
    """Déclarations des cellules réussies, dans l'ordre de leur première exécution."""

    def __init__(self) -> None:
        self._by_cell: dict[str, str] = {}

    def remember(self, cell_id: str, cell: Cell) -> None:
        if cell.declarations.strip():
            self._by_cell[cell_id] = cell.declarations
            return
        self._by_cell.pop(cell_id, None)

    def before(self, cell_id: str) -> list[str]:
        known = list(self._by_cell)
        position = known.index(cell_id) if cell_id in known else len(known)
        return [self._by_cell[key] for key in known[:position]]

    def render(self, cell_id: str, cell: Cell, client_name: str) -> ExerciseFile:
        if cell.is_complete_module:
            return ExerciseFile(cell.body, 0)
        # Un bloc imbriqué par cellule : redéclarer un nom masque l'ancien sans erreur.
        outer = [f"{{\n{declarations.rstrip()}\n" for declarations in self.before(cell_id)]
        prefix = "".join(outer)
        wrapper = f"module.exports = async function ({client_name}) {{"
        closing = "\n}\n" + "}\n" * len(outer)
        return ExerciseFile(
            f"{prefix}{{ {cell.declarations}{wrapper}{cell.body}{closing}}}\n",
            prefix.count("\n"),
        )
