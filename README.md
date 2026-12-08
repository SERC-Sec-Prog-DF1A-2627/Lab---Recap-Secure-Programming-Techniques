# Lab - Recap Secure Programming Techniques

In SecureNotes, a fictional employee registers, logs in and manages private notes. Work individually in your own Classroom50 repository or catch up independently. All required explanations and edits live in the exercises. Read **CORE** during the block and keep **REFERENCE** for later. Exercise 14 is an **EXTENSION**. Use fictional accounts and data throughout. Keep port 8000 private and the debugger off.

## Start in Codespaces

1. Open this assignment's GitHub repository. Select **Code → Codespaces → Create codespace** on the default branch. Wait for the setup command to finish. For a newly extracted repository create the GitHub repository first, or use Python 3.14 installed locally and run `bash scripts/setup.sh`.
2. In a Bash terminal at the repository root, run:

   ~~~bash
   source .venv/bin/activate
   python --version
   python scripts/new-keys.py
   python scripts/lab.py init
   bash scripts/run-local.sh
   ~~~

   Expect Python 3.14.x. If `.venv` was not created, run `bash scripts/setup.sh` and reactivate. The launcher binds to loopback, sets debug off and loads the ignored lab key file. Use the **Ports** tab to confirm port 8000 is **Private**, then open the forwarded URL. Outside Codespaces visit `http://127.0.0.1:8000`.

3. Stop the launcher with **Ctrl+C** in its terminal when changing code or finishing. The server needs a restart after saved changes. Keep the same files and working directory for the next exercise.

## Exercises

| Time | Exercise and core duration |
|---|---|
| 00–05 | Welcome, scenario and layers |
| 05–15 | [01 Get started](exercises/01-getting-started.md), 10 min |
| 15–35 | [02 Validation](exercises/02-input-validation.md), 7 min · [03 SQL parameters](exercises/03-sql-injection-prevention.md), 8 min · [04 Output encoding](exercises/04-cross-site-scripting-prevention.md), 5 min |
| 35–60 | [05 Password hashing](exercises/05-password-hashing.md), 8 min · [06 Authentication](exercises/06-authentication.md), 9 min · [07 Sessions](exercises/07-session-management.md), 8 min |
| 60–80 | [08 Authorisation](exercises/08-authorisation.md), 12 min · [09 CSRF](exercises/09-csrf-protection.md), 8 min |
| 80–105 | [10 Errors](exercises/10-error-handling.md), 5 min · [11 Logging](exercises/11-security-logging.md), 5 min · [12 Encryption](exercises/12-data-encryption.md), 8 min · [13 Keys](exercises/13-secrets-and-key-management.md), 7 min |
| 105–115 | [15 Security verification](exercises/15-security-verification.md), 10 min |
| 115–120 | Save individual evidence and name one remaining limitation |
| Extension | [14 Response headers](exercises/14-security-headers.md), about 8 min outside the core |

## Catch up safely

Each exercise names a checkpoint. From the repository root with Python active, use `python scripts/checkpoint.py 08` for example. Then `cd .lab/checkpoints/before-08`, generate keys with `python scripts/new-keys.py` and seed if required with `python scripts/lab.py seed`. This creates a separate folder. A repeat attempt can use `--name second-try`. Stop any server on port 8000 first. Preserve your edits and only copy reviewed source files back to your repository. Commit your individual source and optionally your redacted evidence. Check `git status --short` before staging files.

The default database file changes safely with the password and content format. The shortcut `python scripts/lab.py seed` adds Alice and Bob where absent. It asks for a disposable password if new seed users are needed. To start another data set without deleting the existing file, stop Flask and run `export SECURENOTES_DB="$PWD/.lab/new-practice.sqlite3"`, using a new filename, then initialise and seed. `unset SECURENOTES_DB` selects the exercise default again. Session signing is scoped to the database, so a new dataset requires a new login. Keep the existing key file for access to old encrypted notes. The lab files are ignored by Git.

## Find the code and evidence

- [Quick reference](QUICK-REFERENCE.md) · [implementation checklist](IMPLEMENTATION-CHECKLIST.md) · [standalone examples](examples/README.md)
- [Individual security evidence worksheet](worksheets/security-evidence.md)
- `app.py` provides routes and safe response plumbing. `database.py`, `schema.sql`, and `security.py` supply the request-to-storage pieces. `templates/` renders HTML and `static/` holds CSS.
- `tests/` uses temporary databases and real CSRF checks when the control is active. At the starter some security tests fail as expected. Use the named test in the current exercise. At the end run `python -m pytest -q -k 'not headers'` for the core and `python -m pytest -q` if you completed the extension.
- [Dependency and tooling versions](DEPENDENCIES.md)
