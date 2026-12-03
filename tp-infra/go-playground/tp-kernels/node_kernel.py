#!/opt/jupyter/bin/python3
"""Kernel Jupyter qui exécute chaque cellule via le connecteur Node (`index.js`) du TP."""

from __future__ import annotations

import os
import re
import signal
import subprocess
import sys
import threading
from dataclasses import dataclass
from pathlib import Path

from ipykernel.kernelbase import Kernel

from accounts import NOTEBOOKS_ROOT, current_account
from cells import Cell, SharedDeclarations

CONNECTORS_ROOT = Path(os.environ.get("CONNECTORS_ROOT", "/opt/connectors"))
TEACHER_ACCOUNT = os.environ.get("TEACHER_ACCOUNT", "decima")
TEACHER_REDIS_DB = os.environ.get("TEACHER_REDIS_DB", "31")
TIMEOUT_SECONDS = int(os.environ.get("NODE_CELL_TIMEOUT", "120"))


def redis_database(account: str) -> str:
    if account == TEACHER_ACCOUNT:
        return TEACHER_REDIS_DB
    student = re.fullmatch(r"etu(\d+)", account)
    if student is None:
        raise ValueError(f"Aucune base Redis associée au dossier « {account} ».")
    return student.group(1)


@dataclass(frozen=True)
class Connector:
    name: str
    client_name: str

    def environment(self, account: str) -> dict[str, str]:
        database = {"REDIS_DB": redis_database(account)} if self.name == "redis" else {"MONGO_DB": f"{account}_tpmongo"}
        return {
            **os.environ,
            **database,
            "NODE_PATH": str(CONNECTORS_ROOT / self.name / "node_modules"),
            "FORCE_COLOR": "1",
        }


CONNECTORS = {
    "redis": Connector("redis", "redisClient"),
    "mongodb": Connector("mongodb", "database"),
}


class NodeKernel(Kernel):
    implementation = "node_kernel"
    implementation_version = "1.0.0"
    language_info = {"name": "javascript", "mimetype": "text/javascript", "file_extension": ".js"}
    connector = CONNECTORS["redis"]

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._shared = SharedDeclarations()

    @property
    def banner(self) -> str:
        return f"Node.js — connecteur {self.connector.name}"

    def _print(self, text: str, stream: str = "stdout") -> None:
        self.send_response(self.iopub_socket, "stream", {"name": stream, "text": text})

    def _cell_id(self, code: str) -> str:
        return self.get_parent().get("metadata", {}).get("cellId") or code

    def _run(self, cell: Cell, cell_id: str) -> int:
        account = current_account()
        project = NOTEBOOKS_ROOT / account / self.connector.name
        exercise = self._shared.render(cell_id, cell, self.connector.client_name)
        (project / "exercices" / f"{cell.name}.js").write_text(exercise.source, encoding="utf-8")

        process = subprocess.Popen(
            ["node", "index.js", cell.name],
            cwd=project,
            env=self.connector.environment(account),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            errors="replace",
            start_new_session=True,
        )
        return self._stream(process, cell, exercise.line_offset)

    def _stream(self, process: subprocess.Popen, cell: Cell, line_offset: int) -> int:
        location = re.compile(rf"[^\s(]*exercices/{re.escape(cell.name)}\.js:(\d+)")

        def to_cell_line(match: re.Match) -> str:
            return f"cellule:{int(match.group(1)) - line_offset}"

        timed_out = threading.Event()

        def stop() -> None:
            timed_out.set()
            os.killpg(process.pid, signal.SIGKILL)

        timer = threading.Timer(TIMEOUT_SECONDS, stop)
        timer.start()
        try:
            for line in process.stdout:
                self._print(location.sub(to_cell_line, line))
            exit_code = process.wait()
        except KeyboardInterrupt:
            os.killpg(process.pid, signal.SIGKILL)
            process.wait()
            self._print("Exécution interrompue.\n", "stderr")
            return 130
        finally:
            timer.cancel()
        if timed_out.is_set():
            self._print(f"Timeout ({TIMEOUT_SECONDS}s) dépassé — boucle infinie ?\n", "stderr")
        return exit_code

    def _failure(self, message: str) -> dict:
        error = {"ename": "NodeError", "evalue": message, "traceback": [message]}
        self.send_response(self.iopub_socket, "error", error)
        return {"status": "error", "execution_count": self.execution_count, **error}

    def do_execute(self, code, silent, store_history=True, user_expressions=None, allow_stdin=False):
        success = {"status": "ok", "execution_count": self.execution_count, "payload": [], "user_expressions": {}}
        if not code.strip():
            return success
        cell_id = self._cell_id(code)
        try:
            cell = Cell.parse(code)
            exit_code = self._run(cell, cell_id)
        except (ValueError, OSError) as error:
            return self._failure(str(error))
        if exit_code != 0:
            return self._failure(f"{cell.name} a échoué (code {exit_code})")
        self._shared.remember(cell_id, cell)
        return success


if __name__ == "__main__":
    from ipykernel.kernelapp import IPKernelApp

    NodeKernel.connector = CONNECTORS[sys.argv.pop(1)]
    IPKernelApp.launch_instance(kernel_class=NodeKernel)
