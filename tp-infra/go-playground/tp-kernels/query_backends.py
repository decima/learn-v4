"""Exécution directe de SQL, de Cypher et de requêtes HTTP Elasticsearch."""

from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request
from dataclasses import dataclass
from itertools import islice
from typing import Iterator

import neo4j
import psycopg
import sqlparse

from database_selection import NEO4J_USE, PSQL_CONNECT, DatabaseSelection, has_statement
from http_requests import HttpRequest, condense_vectors, parse_requests, preview_vector

MAX_ROWS = 100
MAX_TEXT_LENGTH = 30_000
TIMEOUT_SECONDS = int(os.environ.get("QUERY_TIMEOUT", "60"))


@dataclass(frozen=True)
class Table:
    columns: list[str]
    rows: list[tuple]
    truncated: bool


Result = Table | str


def limited_table(columns: list[str], rows: Iterator[tuple]) -> Table:
    fetched = list(islice(rows, MAX_ROWS + 1))
    return Table(columns, fetched[:MAX_ROWS], len(fetched) > MAX_ROWS)


class PostgresBackend:
    syntax = "sql"

    def __init__(self) -> None:
        self._selection = DatabaseSelection(PSQL_CONNECT)
        self.database = ""

    def run(self, code: str) -> Iterator[Result]:
        if re.search(r"^\s*USE\s+[\w.-]+\s*;?\s*$", code, re.MULTILINE | re.IGNORECASE):
            raise ValueError("`USE` n'existe pas en PostgreSQL : utilisez `\\c nom_de_la_base`.")
        target = self._selection.target(code)
        with self._connect(target.database) as connection:
            self.database = target.database
            if target.has_command:
                self._selection.keep(target.database)
                yield "connecté"
            for statement in sqlparse.parse(target.query):
                if statement.token_first(skip_cm=True) is not None:
                    yield self._execute(connection, statement)

    @staticmethod
    def _connect(database: str) -> psycopg.Connection:
        try:
            return psycopg.connect(
                host=os.environ["PG_HOST"],
                user="students",
                password=os.environ["PG_STUDENT_PASSWORD"],
                dbname=database,
                autocommit=True,
                connect_timeout=5,
                options=f"-c statement_timeout={TIMEOUT_SECONDS}s",
            )
        except psycopg.OperationalError as error:
            if f'database "{database}" does not exist' not in str(error):
                raise
            raise ValueError(
                f"La base « {database} » n'existe pas encore. Créez-la dans une cellule à part :\n"
                f"-- exercice:1 base:postgres\nCREATE DATABASE {database};"
            ) from error

    def _execute(self, connection: psycopg.Connection, statement: sqlparse.sql.Statement) -> Result:
        if statement.get_type() == "SELECT":
            return self._select(connection, str(statement).strip().rstrip(";"))
        try:
            cursor = connection.execute(str(statement))
        except psycopg.errors.DuplicateDatabase:
            return "la base existe déjà, rien à créer (PostgreSQL n'a pas de CREATE DATABASE IF NOT EXISTS)"
        if cursor.description is None:
            return cursor.statusmessage or "OK"
        return limited_table(column_names(cursor), iter(cursor))

    @staticmethod
    def _select(connection: psycopg.Connection, query: str) -> Table:
        # stream() lit ligne à ligne : un SELECT * sur 100 M de lignes ne remplit pas la mémoire.
        cursor = connection.cursor()
        stream = cursor.stream(query)
        rows = list(islice(stream, MAX_ROWS + 1))
        if not rows:
            return Table(column_names(connection.execute(f"SELECT * FROM ({query}\n) AS q LIMIT 0")), [], False)
        columns = column_names(cursor)
        stream.close()
        return limited_table(columns, iter(rows))


def column_names(cursor: psycopg.Cursor) -> list[str]:
    return [column.name for column in cursor.description or []]


class Neo4jBackend:
    syntax = "cypher"

    def __init__(self) -> None:
        self._selection = DatabaseSelection(NEO4J_USE)
        self.database = ""

    def run(self, code: str) -> Iterator[Result]:
        target = self._selection.target(code)
        authentication = ("students", os.environ["NEO4J_STUDENT_PASSWORD"])
        with neo4j.GraphDatabase.driver(os.environ["NEO4J_URL"], auth=authentication) as driver:
            with driver.session(database=target.database) as session:
                if target.has_command:
                    session.run("RETURN 1").consume()
                    self._selection.keep(target.database)
                self.database = target.database
                if target.has_command:
                    yield "connecté"
                if target.has_command and not has_statement(target.query):
                    return
                result = session.run(neo4j.Query(target.query.strip().rstrip(";"), timeout=TIMEOUT_SECONDS))
                columns = list(result.keys())
                table = limited_table(columns, (tuple(map(self._readable, record)) for record in result))
                counters = result.consume().counters
        if columns:
            yield table
        if counters.contains_updates or counters.contains_system_updates:
            yield ", ".join(f"{name} : {count}" for name, count in vars(counters).items() if type(count) is int and count)
        if not columns and not counters.contains_updates and not counters.contains_system_updates:
            yield "OK"

    def _readable(self, value: object) -> object:
        if isinstance(value, neo4j.graph.Node):
            return f"(:{':'.join(value.labels)} {dict(value)})"
        if isinstance(value, neo4j.graph.Relationship):
            return f"[:{value.type} {dict(value)}]"
        if isinstance(value, list):
            return [self._readable(item) for item in value]
        return value


class ElasticsearchBackend:
    syntax = "json"
    database = ""

    def run(self, code: str) -> Iterator[Result]:
        for request in parse_requests(code):
            notes: list[str] = []
            payload = request.payload(lambda text: self._embed(text, notes))
            yield from notes
            yield f"{request.method} {request.path}\n{self._send(request, payload)}"

    def _embed(self, text: str, notes: list[str]) -> list[float]:
        body = json.dumps({"text": text}).encode("utf-8")
        vector = json.loads(self._call("POST", f"{os.environ['EMBEDDER_URL']}/embed", body, "application/json"))["vector"]
        notes.append(f"EMBED({text}) → POST /embed → {preview_vector(vector)}")
        return vector

    def _send(self, request: HttpRequest, payload: bytes | None) -> str:
        text = self._call(request.method, os.environ["ES_URL"] + request.path, payload, request.content_type())
        try:
            text = json.dumps(condense_vectors(json.loads(text)), indent=2, ensure_ascii=False)
        except json.JSONDecodeError:
            pass  # Les API `_cat` répondent en texte brut.
        if len(text) > MAX_TEXT_LENGTH:
            return f"{text[:MAX_TEXT_LENGTH]}\n… réponse tronquée : limitez avec `size` ou `_source`."
        return text

    @staticmethod
    def _call(method: str, url: str, body: bytes | None, content_type: str) -> str:
        request = urllib.request.Request(url, data=body, method=method, headers={"Content-Type": content_type})
        try:
            with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
                return response.read().decode("utf-8")
        except urllib.error.HTTPError as error:
            detail = error.read().decode("utf-8", errors="replace")
            raise ValueError(f"HTTP {error.code}\n{detail}") from error


BACKENDS = {
    "postgresql": PostgresBackend,
    "neo4j": Neo4jBackend,
    "elasticsearch": ElasticsearchBackend,
}
