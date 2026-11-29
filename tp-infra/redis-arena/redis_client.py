"""Client Redis RESP2 minimaliste en Python standard (sans dépendance externe)."""

from __future__ import annotations

import socket
from typing import Any


class RedisError(RuntimeError):
    """Erreur retournée par le serveur Redis ou de protocole RESP."""


class RedisClient:
    """Connexion synchrone RESP2 vers Redis avec support AUTH, SELECT et pipeline."""

    def __init__(self, host: str = "127.0.0.1", port: int = 6379, password: str | None = None, db: int = 0, timeout: float = 5.0) -> None:
        self._host = host
        self._port = port
        self._password = password
        self._db = db
        self._timeout = timeout
        self._sock: socket.socket | None = None
        self._reader: Any = None

    def connect(self) -> None:
        if self._sock is not None:
            return
        self._sock = socket.create_connection((self._host, self._port), timeout=self._timeout)
        self._reader = self._sock.makefile("rb")
        if self._password:
            self.command("AUTH", self._password)
        if self._db:
            self.command("SELECT", str(self._db))

    def close(self) -> None:
        if self._reader is not None:
            self._reader.close()
            self._reader = None
        if self._sock is not None:
            self._sock.close()
            self._sock = None

    def __enter__(self) -> RedisClient:
        self.connect()
        return self

    def __exit__(self, *_: Any) -> None:
        self.close()

    def command(self, *args: Any) -> Any:
        self.connect()
        assert self._sock is not None
        self._sock.sendall(self._encode_command(args))
        return self._read_response()

    def pipeline(self, commands: list[tuple[Any, ...]]) -> list[Any]:
        if not commands:
            return []
        self.connect()
        assert self._sock is not None
        payload = b"".join(self._encode_command(cmd) for cmd in commands)
        self._sock.sendall(payload)
        return [self._read_response() for _ in commands]

    def hgetall(self, key: str) -> dict[str, str]:
        raw = self.command("HGETALL", key)
        if not isinstance(raw, list):
            return {}
        return {raw[i]: raw[i + 1] for i in range(0, len(raw), 2)}

    def _encode_command(self, args: tuple[Any, ...]) -> bytes:
        parts = [f"*{len(args)}\r\n".encode("utf-8")]
        for arg in args:
            encoded = str(arg).encode("utf-8")
            parts.append(f"${len(encoded)}\r\n".encode("utf-8"))
            parts.append(encoded + b"\r\n")
        return b"".join(parts)

    def _read_response(self) -> Any:
        line = self._reader.readline()
        if not line:
            raise RedisError("Connexion Redis fermée de manière inattendue.")
        prefix = line[:1]
        payload = line[1:-2]
        if prefix == b"+":
            return payload.decode("utf-8", errors="replace")
        if prefix == b"-":
            raise RedisError(payload.decode("utf-8", errors="replace"))
        if prefix == b":":
            return int(payload)
        if prefix == b"$":
            return self._read_bulk(int(payload))
        if prefix == b"*":
            return self._read_array(int(payload))
        raise RedisError(f"Préfixe RESP inconnu : {prefix!r}")

    def _read_bulk(self, length: int) -> str | None:
        if length < 0:
            return None
        data = self._reader.read(length + 2)
        return data[:-2].decode("utf-8", errors="replace")

    def _read_array(self, count: int) -> list[Any] | None:
        if count < 0:
            return None
        return [self._read_response() for _ in range(count)]
