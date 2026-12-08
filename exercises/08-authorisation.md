# Exercise 08 · Enforce note ownership on each route

**CORE · 12 minutes**. Use Python 3.14 in the Block 1 Codespace with fictional data. **Starting checkpoint** `before-08`. The [Codespace setup](../README.md#start-in-codespaces) explains first launch.

## 1. Introduction and objectives

Require a current signed-in user and scope list, view, edit and delete to that account. Verify legitimate access and denial with two fictional users.

## 2. Background and security concepts

Authorisation asks whether the identified user can perform this action on this record. A note URL names a record, and a user's session provides the identity. IDOR, or insecure direct object reference, describes an access failure where changing an object identifier could cross a permission boundary. IDs can be guessable, and every server-side read and write still needs a permission decision.

~~~mermaid
flowchart TD
  A["Protected view"] --> B{"Current user in session?"}
  B -->|"No"| C["Redirect to login"]
  B -->|"Yes"| D["Query by note and owner"]
  D --> E{"Permitted row found?"}
  E -->|"Yes"| F["Render or confirm change"]
  E -->|"No"| G["Generic 404"]
~~~

## 3. Understand the existing code

The Flask decorators register routes and wrap protected views. The inner wrapper gets route arguments via `*args` (positional values) and `**kwargs` (named values). It passes them to the actual view. `@wraps(view)` preserves the original view name so Flask can register its endpoint. `owned_note_or_404()` already handles missing rows for view and edit.

### If you are catching up

Stop any running server with **Ctrl+C** in its terminal. From the student repository root with `.venv` active, run the commands below. They create a new ignored practice folder. Your current source, keys and database stay in place. If the folder exists, add `--name second-try` and enter the matching directory. Use the same terminal so Python remains active.

~~~bash
python scripts/checkpoint.py 8
cd .lab/checkpoints/before-08
python scripts/new-keys.py
~~~

For browser work, run `python scripts/lab.py seed` if you need the two fictional accounts. Restart with `bash scripts/run-local.sh` and open port 8000 only when its visibility is **Private**. Use the files below in this folder. Capture your individual evidence or copy reviewed source edits back into your Git working tree. Keep the practice folder and its secrets out of Git.

## 4. Identify the weakness

The early scaffold checks ownership on the server, but it fetches rows before filtering and separates ownership checking from writes. That means future changes can omit the separate check or use inconsistent data. Make the owner constraint part of each operation. The database must receive a user ID from the session, never from the form.

## 5. CORE implementation walkthrough

### Step 1. Edit `database.py`

Replace the section from TODO 08 to the end of database.py.

Starting code. The excerpt locates the section. Replace everything from the marker through the end of this file.

~~~python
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
~~~

Completed code for this step.

~~~python
def list_notes(db, owner_id):
    return db.execute(
        "SELECT id, title FROM notes WHERE owner_id = ? ORDER BY id",
        (owner_id,),
    ).fetchall()


def find_note(db, note_id, owner_id):
    return db.execute(
        "SELECT id, title, content FROM notes WHERE id = ? AND owner_id = ?",
        (note_id, owner_id),
    ).fetchone()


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
            "UPDATE notes SET title = ?, content = ? WHERE id = ? AND owner_id = ?",
            (title, content, note_id, owner_id),
        )
        return cursor.rowcount


def delete_note(db, note_id, owner_id):
    with db:
        cursor = db.execute(
            "DELETE FROM notes WHERE id = ? AND owner_id = ?", (note_id, owner_id)
        )
        return cursor.rowcount


def user_exists(db, user_id):
    return db.execute("SELECT 1 FROM users WHERE id = ?", (user_id,)).fetchone() is not None
~~~

Scope list and read at the database boundary. Scope both writes in the same statement as the mutation. The user ID is passed from the signed session, and rowcount lets the route fail closed when no permitted row is found.

### Step 2. Edit `app.py`

Replace protected inside create_app.

Starting code. Keep the indentation and the surrounding Python as shown.

~~~python
    def protected(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            # TODO 08: confirm the session user still exists.
            if "user_id" not in session:
                return redirect(url_for("login"))
            return view(*args, **kwargs)
        return wrapped
~~~

Completed code for this step.

~~~python
    def protected(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            user_id = session.get("user_id")
            if type(user_id) is not int or not database.user_exists(database.get_db(), user_id):
                session.clear()
                return redirect(url_for("login"))
            return view(*args, **kwargs)
        return wrapped
~~~

Confirm the session value identifies a current account. Clear obsolete state. The wrapper forwards positional and named arguments to the original route.

### Step 3. Edit `app.py`

In the delete_note route, remove the TODO and the separate ownership lookup. Keep the status check.

Starting code. Keep the indentation and the surrounding Python as shown.

~~~python
    def delete_note(note_id):
        # TODO 08: let the owner-scoped DELETE decide access atomically.
        owned_note_or_404(note_id)
        changed = database.delete_note(database.get_db(), note_id, session["user_id"])
~~~

Completed code for this step.

~~~python
    def delete_note(note_id):
        changed = database.delete_note(database.get_db(), note_id, session["user_id"])
~~~

An owner-scoped DELETE is atomic with the permission predicate. The unchanged zero-row check returns the same 404 for missing and non-owned notes.

### Check the edits before restarting

Save all files. A quiet syntax check should return to the prompt.

~~~bash
python -m compileall -q database.py app.py
~~~

If there is an indentation or syntax error, compare that function with the completed code. Restart Flask before a browser check. Use the activated virtual environment for pytest.


## 6. Verify

Restart. Use one regular browser window for `alice_lab` and a separate private window for `bob_lab`. Create a note as Alice, then open its own-lab URL as Bob. Bob's list lacks it, and view and edit give 404. Alice can edit and delete her own note. Run `python -m pytest -q -k 'owner_scoped or auth_guard'` to verify denied and allowed routes plus atomic write predicates, including a session pointing at a removed account.

## 7. REFERENCE complete relevant implementation

Compare `SELECT ... WHERE id = ? AND owner_id = ?` with the analogous UPDATE and DELETE. A return of `None` means no visible row. `rowcount == 1` means a matching row was changed. The list query binds only `owner_id`. See [the schema](../schema.sql) for the ownership relationship.

The completed snippets in step 5 are literal edits at this checkpoint. They show the exact function or section needed at this stage. To compare with the resulting files, use `python scripts/checkpoint.py 9` from the student repository root. The lecturer's separate solution archive contains the full secured application.

## 8. REFERENCE reuse in other projects

Make permissions explicit in each data-access operation, particularly APIs and background tasks that skip UI flows. For shared objects or organisations, replace the single owner rule with a membership or permission relation and test all roles and mutation paths.

## 9. REFERENCE mistakes, limitations and evaluation

Using 404 for absent and non-owned records reduces a visible existence signal. It does not establish that no other service discloses the record. How would you client-test a design that lets an owner grant one colleague read-only access?

## 10. Implementation checklist and further reading

- Guard confirms account exists, owner comes from session, reads and writes scoped, two-user negative evidence recorded.
- Save a short observation in the [worksheet](../worksheets/security-evidence.md).
- [OWASP Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)
