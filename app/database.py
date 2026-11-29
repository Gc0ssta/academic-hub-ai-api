"""Persistência SQLite com SQL explícito e uma conexão por operação."""

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from app.schemas import ActivityCreate, ActivityRead

SCHEMA_FILE = Path(__file__).with_name("schema.sql")


class PositionConflict(ValueError):
    """A posição solicitada já pertence a outra atividade."""


@contextmanager
def connect(database_path: Path) -> Iterator[sqlite3.Connection]:
    connection = sqlite3.connect(database_path, timeout=5)
    try:
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        # Confirma a transação ao terminar; desfaz alterações se houver exceção.
        with connection:
            yield connection
    finally:
        # O contexto da conexão controla a transação, mas não fecha a conexão.
        connection.close()


def initialize_database(database_path: Path) -> None:
    with connect(database_path) as connection:
        connection.executescript(SCHEMA_FILE.read_text(encoding="utf-8"))


def create_activity(database_path: Path, activity: ActivityCreate) -> ActivityRead:
    try:
        with connect(database_path) as connection:
            cursor = connection.execute(
                """INSERT INTO activities (title, subject, kind, duration_minutes, position)
                   VALUES (?, ?, ?, ?, ?)""",
                (activity.title, activity.subject, activity.kind,
                 activity.duration_minutes, activity.position),
            )
            row = connection.execute(
                "SELECT * FROM activities WHERE id = ?", (cursor.lastrowid,),
            ).fetchone()
            return ActivityRead(**dict(row))
    except sqlite3.IntegrityError as exc:
        if exc.sqlite_errorcode == sqlite3.SQLITE_CONSTRAINT_UNIQUE:
            raise PositionConflict("Já existe uma atividade nessa posição.") from None
        raise


def list_activities(database_path: Path) -> list[ActivityRead]:
    with connect(database_path) as connection:
        rows = connection.execute("SELECT * FROM activities ORDER BY position").fetchall()
        return [ActivityRead(**dict(row)) for row in rows]


def update_completion(
    database_path: Path, activity_id: int, completed: bool,
) -> ActivityRead | None:
    with connect(database_path) as connection:
        cursor = connection.execute(
            "UPDATE activities SET completed = ? WHERE id = ?",
            (int(completed), activity_id),
        )
        if cursor.rowcount == 0:
            return None
        row = connection.execute(
            "SELECT * FROM activities WHERE id = ?", (activity_id,),
        ).fetchone()
        return ActivityRead(**dict(row))
