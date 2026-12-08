# Exercise 01 · Get to know SecureNotes

**CORE · 10 minutes**. Use Python 3.14 in the Block 1 Codespace with fictional data. **Starting checkpoint** `before-01`. The [Codespace setup](../README.md#start-in-codespaces) explains first launch.

## 1. Introduction and objectives

Launch the application, create fictional data, and follow one line of form data from the browser to SQLite and back.

## 2. Background and security concepts

An HTTP request has a method and a URL. A browser generally sends a GET to retrieve a form and a POST to submit it. Flask matches the method and URL to a Python function called a route or view. A route can read the submitted fields, call a helper, and choose a response. SQLite is a file-based database. Jinja combines an HTML template with the values supplied by Flask.

~~~mermaid
flowchart LR
  A["Browser form"] -->|"POST /notes"| B["Flask route"]
  B --> C["Security checks"]
  C --> D["SQLite functions"]
  B --> E["Jinja HTML"]
  E -->|"GET response"| A
~~~

A successful create writes a row and returns a 303 redirect. The browser follows it with a GET, so refreshing the note page retrieves it without resubmitting the creation. A session links the browser's requests to its signed-in user.

## 3. Understand the existing code

| File | What to find |
|---|---|
| `app.py` | `create_app()` configures Flask. `notes()` handles GET and POST at `/notes`. `view_note(note_id)` receives the integer route parameter from a URL such as `/notes/1`. |
| `templates/notes.html` and `templates/_fields.html` | `name="title"` and `name="content"` identify form fields for `request.form`. `{{ ... }}` inserts values and `{% ... %}` controls template logic. |
| `database.py` and `schema.sql` | A `users` row has its own ID, or primary key. A `notes` row has both its note ID and `owner_id` referring to a user. `get_db()` reuses one connection per request and teardown closes it. |
| `security.py` and `config.py` | Helpers sit between the route and storage or the browser. Several helpers start with numbered TODOs. |

### If you are catching up

Stop any running server with **Ctrl+C** in its terminal. From the student repository root with `.venv` active, run the commands below. They create a new ignored practice folder. Your current source, keys and database stay in place. If the folder exists, add `--name second-try` and enter the matching directory. Use the same terminal so Python remains active.

~~~bash
python scripts/checkpoint.py 1
cd .lab/checkpoints/before-01
python scripts/new-keys.py
~~~

For browser work, run `python scripts/lab.py seed` if you need the two fictional accounts. Restart with `bash scripts/run-local.sh` and open port 8000 only when its visibility is **Private**. Use the files below in this folder. Capture your individual evidence or copy reviewed source edits back into your Git working tree. Keep the practice folder and its secrets out of Git.

## 4. Identify the weakness

The scaffold has working note features and unfinished security controls. Run it only in your own private lab. Trace ordinary fictional input and record where a control will eventually be applied.

## 5. CORE implementation walkthrough

1. Open your repository's Codespace and wait for the setup task. From the repository root run the following. If `source` reports that the environment is absent, run `bash scripts/setup.sh` and try again.

   ~~~bash
   source .venv/bin/activate
   python --version
   python scripts/new-keys.py
   python scripts/lab.py init
   python scripts/lab.py seed
   bash scripts/run-local.sh
   ~~~

   `source` activates the repository's virtual environment. The key script creates and reuses two local values. `init` prepares the correct SQLite schema. `seed` adds two imaginary users and their notes if the users are absent. At the seed prompt choose a new fictional password of 15–128 characters. Input is hidden. The last command occupies the terminal while the Flask server runs. Wait for the URL announcement and keep the debugger off.

2. Open the **Ports** tab in Codespaces. Confirm port **8000** is **Private**, then open its forwarded browser address. In a local shell outside Codespaces, use `http://127.0.0.1:8000`. Port forwarding lets the browser reach a process inside the Codespace. The Flask process itself binds to the Codespace loopback.

3. Register a new fictional username such as `student_lab`. Log in and create a note with title `Meeting` and body `Fictional project notes.`. Open it, edit the title and save. Use the note you just created for the request trace.

4. In `app.py`, find `notes()`. Follow `request.form.get("title", "").strip()` to the validation helper and then `database.insert_note`. Open the matching template and find its title field. In `schema.sql` find `owner_id` and explain how the row connects a note to its owner.

5. Keep the same folder and keys as you move through the exercises. Stop the server with **Ctrl+C** before changing code, then run `bash scripts/run-local.sh` again. The lab uses no auto-reloader.

## 6. Verify

- Python should report `3.14.x`. `init` prints the selected database filename and **Tables ready**.
- In a second terminal, `curl -fsS http://127.0.0.1:8000/healthz` prints `ok`. This checks process reachability. Use the browser workflow to check registration, login and persistence.
- The browser sends POST to `/notes`, then GET to the note URL. In DevTools **Network**, record only method, path and status. Keep form bodies, cookies and keys out of your worksheet.
- If there is a 400 after clicking through the Codespaces port, check the browser origin matches the **Ports** URL and your run script's automatically configured origin. If the port is busy, stop the old process in its terminal. Find more startup help in the [README](../README.md#start-in-codespaces).

## 7. REFERENCE complete relevant implementation

`notes()` calls `validate_note(title, content)` before `insert_note(db, owner_id, title, stored_content)`. A submitted value is a Python string at the route, then text stored in a database column. Open the exact [current route](../app.py) and [fields](../templates/_fields.html). The scaffold and later checkpoints keep the same form and route names.

## 8. REFERENCE reuse in other projects

Map an unfamiliar application from one form field. Trace the route, storage function and template substitution. Write down where data enters a trust boundary and which component decides its shape, visibility and lifetime.

## 9. REFERENCE mistakes, limitations and evaluation

A successful note submission establishes functional behaviour. Try to name two security decisions the same happy path cannot establish.

## 10. Implementation checklist and further reading

- Private port, fictional user, note created and edited, request traced to a named route and column.
- Save a short observation in the [worksheet](../worksheets/security-evidence.md).
- [Flask quickstart](https://flask.palletsprojects.com/en/stable/quickstart/) · [Codespaces forwarding](https://docs.github.com/en/codespaces/developing-in-a-codespace/forwarding-ports-in-your-codespace)
