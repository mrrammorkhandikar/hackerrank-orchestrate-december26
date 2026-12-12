"""Read-only SQLite access for the eight challenge databases."""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterator, Mapping, Sequence

from .paths import DatasetPaths

RowDict = dict[str, Any]

DB_TABLES: Mapping[str, str] = {
    "ads.sqlite": "ads",
    "case_scopes.sqlite": "case_scopes",
    "delivery_report.sqlite": "delivery_report",
    "outcome_reports.sqlite": "outcome_reports",
    "secondary_reports.sqlite": "secondary_reports",
    "ad_limits.sqlite": "ad_limits",
    "ab_tests.sqlite": "ab_tests",
    "video_segment_metrics.sqlite": "video_segment_metrics",
}


def open_readonly(path: Path) -> sqlite3.Connection:
    """Open a SQLite database in read-only URI mode."""
    resolved = path.resolve()
    if not resolved.is_file():
        raise FileNotFoundError(resolved)
    uri = f"file:{resolved.as_posix()}?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only = ON")
    return conn


def row_to_dict(row: sqlite3.Row | None) -> RowDict | None:
    if row is None:
        return None
    return {key: row[key] for key in row.keys()}


def rows_to_dicts(rows: Sequence[sqlite3.Row]) -> list[RowDict]:
    return [{key: row[key] for key in row.keys()} for row in rows]


@dataclass
class DatabaseBundle:
    """Lazy bundle of read-only connections to all eight SQLite sources."""

    paths: DatasetPaths
    _connections: dict[str, sqlite3.Connection]

    @classmethod
    def open(cls, paths: DatasetPaths | None = None) -> DatabaseBundle:
        return cls(paths=paths or DatasetPaths.from_repo_root(), _connections={})

    def connection(self, filename: str) -> sqlite3.Connection:
        if filename not in self._connections:
            self._connections[filename] = open_readonly(self.paths.sqlite_path(filename))
        return self._connections[filename]

    def table_name(self, filename: str) -> str:
        try:
            return DB_TABLES[filename]
        except KeyError as exc:
            raise ValueError(f"Unknown database: {filename}") from exc

    def query(
        self,
        filename: str,
        sql: str,
        params: Sequence[Any] | Mapping[str, Any] = (),
    ) -> list[RowDict]:
        conn = self.connection(filename)
        cur = conn.execute(sql, params)
        return rows_to_dicts(cur.fetchall())

    def query_one(
        self,
        filename: str,
        sql: str,
        params: Sequence[Any] | Mapping[str, Any] = (),
    ) -> RowDict | None:
        conn = self.connection(filename)
        return row_to_dict(conn.execute(sql, params).fetchone())

    def close(self) -> None:
        for conn in self._connections.values():
            conn.close()
        self._connections.clear()

    def __enter__(self) -> DatabaseBundle:
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()


@contextmanager
def readonly_connection(path: Path) -> Iterator[sqlite3.Connection]:
    conn = open_readonly(path)
    try:
        yield conn
    finally:
        conn.close()
