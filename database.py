"""Open SQLite and keep query text separate from the values bound to it."""

import secrets
import sqlite3
from contextlib import closing
from pathlib import Path

from flask import current_app, g

SCHEMA = Path(__file__).with_name("schema.sql")


def connect(path):
    connection = sqlite3.connect(path, timeout=5)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_database(path, password_format, note_format):
    """Initialise compatible storage and return its persistent random dataset ID."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with closing(connect(path)) as connection:
        connection.executescript(SCHEMA.read_text(encoding="utf-8"))
        with connection:
            connection.execute(
                "INSERT OR IGNORE INTO storage_format VALUES (1, ?, ?, ?)",
                (password_format, note_format, secrets.token_hex(16)),
            )
            row = connection.execute(
                "SELECT passwords, notes, dataset_id FROM storage_format WHERE singleton = 1"
            ).fetchone()
            if (row["passwords"], row["notes"]) != (password_format, note_format):
                raise RuntimeError("Database format mismatch. Select a fresh lab database.")
            return row["dataset_id"]


def get_db():
    if "db" not in g:
        g.db = connect(current_app.config["DATABASE"])
    return g.db


def close_db(_error=None):
    connection = g.pop("db", None)
    if connection is not None:
        connection.close()


# TODO 03: bind query values directly with placeholders.
def legacy_literal(db, value):
    """Temporary scaffold uses SQLite to quote individual values before interpolation."""
    if isinstance(value, str) and "\x00" in value:
        raise ValueError("A null byte cannot be represented by the legacy text adapter.")
    return db.execute("SELECT quote(?)", (value,)).fetchone()[0]


def find_user_by_name(db, username):
    name = legacy_literal(db, username)
    return db.execute(f"SELECT id, username, password_hash FROM users WHERE username = {name}").fetchone()


def insert_user(db, username, password_hash):
    name = legacy_literal(db, username)
    stored = legacy_literal(db, password_hash)
    with db:
        db.execute(f"INSERT INTO users (username, password_hash) VALUES ({name}, {stored})")


# TODO 08: move ownership into every read and write predicate.
def list_notes(db, owner_id):
    rows = db.execute("SELECT id, title, owner_id FROM notes ORDER BY id").fetchall()
    return [row for row in rows if row["owner_id"] == owner_id]


def find_note(db, note_id, owner_id):
    number = legacy_literal(db, note_id)
    row = db.execute(f"SELECT id, title, content, owner_id FROM notes WHERE id = {number}").fetchone()
    if row is None or row["owner_id"] != owner_id:
        return None
    return row


def insert_note(db, owner_id, title, content):
    owner = legacy_literal(db, owner_id)
    heading = legacy_literal(db, title)
    body = legacy_literal(db, content)
    with db:
        cursor = db.execute(f"INSERT INTO notes (owner_id, title, content) VALUES ({owner}, {heading}, {body})")
        return cursor.lastrowid


def update_note(db, note_id, owner_id, title, content):
    number = legacy_literal(db, note_id)
    heading = legacy_literal(db, title)
    body = legacy_literal(db, content)
    with db:
        cursor = db.execute(f"UPDATE notes SET title = {heading}, content = {body} WHERE id = {number}")
        return cursor.rowcount


def delete_note(db, note_id, owner_id):
    number = legacy_literal(db, note_id)
    with db:
        cursor = db.execute(f"DELETE FROM notes WHERE id = {number}")
        return cursor.rowcount
