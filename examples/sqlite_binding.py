"""An in-memory database demonstrates SQLite binding without using lab data."""

from contextlib import closing
import sqlite3

with closing(sqlite3.connect(":memory:")) as db:
    db.execute("CREATE TABLE example (title TEXT)")
    title = "A colleague's note"
    db.execute("INSERT INTO example (title) VALUES (?)", (title,))
    row = db.execute("SELECT title FROM example WHERE title = ?", (title,)).fetchone()
    assert row == (title,)
    print(row[0])
