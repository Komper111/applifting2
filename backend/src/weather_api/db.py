import datetime
import sqlite3
from collections.abc import Iterator
from contextlib import closing
from typing import Annotated

from fastapi import Depends, Request

SEED_CITIES = ("Prague,CZ", "Barcelona,ES", "Banff,CA", "Dubai,AE")

SCHEMA = """
CREATE TABLE IF NOT EXISTS cities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    created TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS searches (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    city TEXT NOT NULL,
    searched_at TEXT NOT NULL
);
"""


def connect(path: str) -> sqlite3.Connection:
    # One connection per request; it may cross threads inside that request, never between requests.
    connection = sqlite3.connect(path, check_same_thread=False)
    connection.row_factory = sqlite3.Row
    return connection


def now() -> str:
    return datetime.datetime.now(datetime.UTC).isoformat()


def init_db(path: str) -> None:
    with closing(connect(path)) as connection, connection:
        connection.executescript(SCHEMA)
        if connection.execute("SELECT COUNT(*) FROM cities").fetchone()[0] == 0:
            connection.executemany(
                "INSERT INTO cities (name, created) VALUES (?, ?)", [(name, now()) for name in SEED_CITIES]
            )


def get_db(request: Request) -> Iterator[sqlite3.Connection]:
    with closing(connect(request.app.state.settings.database_path)) as connection:
        yield connection


Db = Annotated[sqlite3.Connection, Depends(get_db)]
