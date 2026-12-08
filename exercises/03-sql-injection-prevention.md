# Exercise 03 · Bind SQLite query values

**CORE · 8 minutes**. Use Python 3.14 in the Block 1 Codespace with fictional data. **Starting checkpoint** `before-03`. The [Codespace setup](../README.md#start-in-codespaces) explains first launch.

## 1. Introduction and objectives

Use SQLite placeholders in all app queries that accept variable values. Create, find, edit and delete ordinary notes.

## 2. Background and security concepts

SQL injection happens when untrusted data is interpreted as part of a database command. SQLite accepts a statement and its values separately. A question mark marks a position for a value. The driver binds Python strings and integers without treating them as SQL syntax. A tuple such as `(username,)` contains one item. Without its comma, `(username)` is just a string in parentheses.

## 3. Understand the existing code

`database.py` keeps connection setup and schema initialisation above the query functions. Its training adapter calls SQLite's `quote(?)` to keep the starter's interpolated examples controlled. It assembles SQL strings from the returned literals. Section 08 later moves authorisation into the database predicates.

### If you are catching up

Stop any running server with **Ctrl+C** in its terminal. From the student repository root with `.venv` active, run the commands below. They create a new ignored practice folder. Your current source, keys and database stay in place. If the folder exists, add `--name second-try` and enter the matching directory. Use the same terminal so Python remains active.

~~~bash
python scripts/checkpoint.py 3
cd .lab/checkpoints/before-03
python scripts/new-keys.py
~~~

For browser work, run `python scripts/lab.py seed` if you need the two fictional accounts. Restart with `bash scripts/run-local.sh` and open port 8000 only when its visibility is **Private**. Use the files below in this folder. Capture your individual evidence or copy reviewed source edits back into your Git working tree. Keep the practice folder and its secrets out of Git.

## 4. Identify the weakness

The adapter mixes statement construction and value representation and depends on calling the right quoting function on every value. SQLite's quote function has a text representation limitation for embedded NUL. Inspect the query construction rather than attempting injection.

## 5. CORE implementation walkthrough

### Step 1. Edit `database.py`

Replace the entire query section from TODO 03 to the end of database.py.

Starting code. The excerpt locates the section. Replace everything from the marker through the end of this file.

~~~python
# TODO 03: bind query values directly with placeholders.
def legacy_literal(db, value):
    """Temporary scaffold uses SQLite to quote individual values before interpolation."""
    if isinstance(value, str) and "\x00" in value:
        raise ValueError("A null byte cannot be represented by the legacy text adapter.")
    return db.execute("SELECT quote(?)", (value,)).fetchone()[0]


def find_user_by_name(db, username):
    name = legacy_literal(db, username)
    return db.execute(f"SELECT id, username, password_hash FROM users WHERE username = {name}").fetchone()

~~~

Completed code for this step.

~~~python
def find_user_by_name(db, username):
    return db.execute(
        "SELECT id, username, password_hash FROM users WHERE username = ?", (username,)
    ).fetchone()


def insert_user(db, username, password_hash):
    with db:
        db.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (username, password_hash),
        )


# TODO 08: move ownership into every read and write predicate.
def list_notes(db, owner_id):
    rows = db.execute("SELECT id, title, owner_id FROM notes ORDER BY id").fetchall()
    return [row for row in rows if row["owner_id"] == owner_id]


def find_note(db, note_id, owner_id):
    row = db.execute(
        "SELECT id, title, content, owner_id FROM notes WHERE id = ?", (note_id,)
    ).fetchone()
    if row is None or row["owner_id"] != owner_id:
        return None
    return row


def insert_note(db, owner_id, title, content):
    with db:
        cursor = db.execute(
            "INSERT INTO notes (owner_id, title, content) VALUES (?, ?, ?)",
            (owner_id, title, content),
        )
        return cursor.lastrowid


def update_note(db, note_id, owner_id, title, content):
    with db:
        cursor = db.execute(
            "UPDATE notes SET title = ?, content = ? WHERE id = ?", (title, content, note_id)
        )
        return cursor.rowcount


def delete_note(db, note_id, owner_id):
    with db:
        cursor = db.execute("DELETE FROM notes WHERE id = ?", (note_id,))
        return cursor.rowcount
~~~

Read the SELECT pair first. A question mark denotes a value. The tuple after SQL supplies values in placeholder order. The comma creates a one-element tuple. Apply the same binding to INSERT, UPDATE and DELETE. The ownership predicate is addressed in Exercise 08.

### Check the edits before restarting

Save all files. A quiet syntax check should return to the prompt.

~~~bash
python -m compileall -q database.py
~~~

If there is an indentation or syntax error, compare that function with the completed code. Restart Flask before a browser check. Use the activated virtual environment for pytest.


## 6. Verify

Restart and use a title such as `Ruth's notes` with body `The words SELECT, INSERT and DELETE describe commands.`. Open and edit the note, then delete it. Its punctuation and text should round-trip and other notes should remain. Run `python -m pytest -q -k 'sql_value_binding or smoke_crud'`. Expect both to pass. If SQLite reports an incorrect number of bindings, count placeholders and compare them with the tuple length.

## 7. REFERENCE complete relevant implementation

Run `python examples/sqlite_binding.py` for a temporary in-memory database and a single bound value. In the completed checkpoint before Exercise 04, check that every variable statement uses bound values. Static DDL and SQL with no external values can use a constant string.

The completed snippets in step 5 are literal edits at this checkpoint. They show the exact function or section needed at this stage. To compare with the resulting files, use `python scripts/checkpoint.py 4` from the student repository root. The lecturer's separate solution archive contains the full secured application.

## 8. REFERENCE reuse in other projects

Placeholders bind values only. A table name, column name or keyword needs a constant or a strict mapping from an allowed choice to a known identifier. Check the placeholder convention for your driver. Review SQL across reads, writes, login queries, imports and background jobs.

## 9. REFERENCE mistakes, limitations and evaluation

Bound parameters do not establish who can see a record. How would you constrain a note-search query to the logged-in user while still binding the search term?

## 10. Implementation checklist and further reading

- No legacy_literal helper remains, all four statement types checked, one-value tuples retain the comma, CRUD smoke test passes.
- Save a short observation in the [worksheet](../worksheets/security-evidence.md).
- [Python 3.14 sqlite3 binding](https://docs.python.org/3.14/library/sqlite3.html#how-to-use-placeholders-to-bind-values-in-sql-queries) · [OWASP SQL Injection Prevention](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html)
