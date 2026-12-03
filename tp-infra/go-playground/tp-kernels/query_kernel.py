#!/opt/jupyter/bin/python3
"""Kernel Jupyter qui envoie la cellule telle quelle à PostgreSQL, Neo4j ou Elasticsearch."""

from __future__ import annotations

import sys
from html import escape

import neo4j.exceptions
import psycopg
from ipykernel.kernelbase import Kernel

from query_backends import BACKENDS, MAX_ROWS, Result, Table

QUERY_ERRORS = (ValueError, OSError, psycopg.Error, neo4j.exceptions.Neo4jError, neo4j.exceptions.DriverError)


def cell_text(value: object) -> str:
    return "NULL" if value is None else str(value)


def with_database(database: str, text: str) -> str:
    return f"{database} · {text}" if database else text


def table_footer(table: Table, database: str) -> str:
    if table.truncated:
        return with_database(database, f"{MAX_ROWS} premières lignes affichées, résultat tronqué (ajoutez LIMIT)")
    return with_database(database, f"{len(table.rows)} ligne(s)")


def table_html(table: Table, database: str) -> str:
    header = "".join(f"<th>{escape(column)}</th>" for column in table.columns)
    rows = "".join(
        "<tr>" + "".join(f"<td>{escape(cell_text(value))}</td>" for value in row) + "</tr>" for row in table.rows
    )
    return f"<table><thead><tr>{header}</tr></thead><tbody>{rows}</tbody></table><small>{escape(table_footer(table, database))}</small>"


def table_plain(table: Table, database: str) -> str:
    lines = [" | ".join(table.columns), *(" | ".join(map(cell_text, row)) for row in table.rows)]
    return "\n".join([*lines, f"({table_footer(table, database)})"])


class QueryKernel(Kernel):
    implementation = "query_kernel"
    implementation_version = "1.0.0"
    banner = "Requêtes directes SQL / Cypher / HTTP"
    language_info = {"name": "sql", "mimetype": "text/x-sql", "file_extension": ".sql"}
    backend = None

    def _show(self, result: Result) -> None:
        if isinstance(result, Table):
            data = {
                "text/html": table_html(result, self.backend.database),
                "text/plain": table_plain(result, self.backend.database),
            }
            self.send_response(self.iopub_socket, "display_data", {"data": data, "metadata": {}})
            return
        self.send_response(self.iopub_socket, "stream", {"name": "stdout", "text": with_database(self.backend.database, result) + "\n"})

    def do_execute(self, code, silent, store_history=True, user_expressions=None, allow_stdin=False):
        success = {"status": "ok", "execution_count": self.execution_count, "payload": [], "user_expressions": {}}
        if not code.strip():
            return success
        try:
            for result in self.backend.run(code):
                self._show(result)
        except QUERY_ERRORS as error:
            content = {"ename": type(error).__name__, "evalue": str(error), "traceback": [str(error)]}
            self.send_response(self.iopub_socket, "error", content)
            return {"status": "error", "execution_count": self.execution_count, **content}
        return success


if __name__ == "__main__":
    from ipykernel.kernelapp import IPKernelApp

    QueryKernel.backend = BACKENDS[sys.argv.pop(1)]()
    syntax = QueryKernel.backend.syntax
    QueryKernel.language_info = {"name": syntax, "mimetype": f"text/x-{syntax}", "file_extension": f".{syntax}"}
    IPKernelApp.launch_instance(kernel_class=QueryKernel)
