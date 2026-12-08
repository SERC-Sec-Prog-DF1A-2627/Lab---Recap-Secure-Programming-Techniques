# Exercise 11 · Log useful security events safely

**CORE · 5 minutes**. Use Python 3.14 in the Block 1 Codespace with fictional data. **Starting checkpoint** `before-11`. The [Codespace setup](../README.md#start-in-codespaces) explains first launch.

## 1. Introduction and objectives

Record fixed event names for failed login, denied or missing notes and unexpected errors.

## 2. Background and security concepts

Logs are operational evidence. An event record should explain what happened at the right level of detail. A stable event code makes repeated failures countable. Request data can include secrets and line breaks, so avoid using untrusted values as complete log messages. Python logging separates a message template and arguments. This lab sends only constant codes from the route's decision branches.

## 3. Understand the existing code

`security.audit` is a small stub. The app already handles a failure in `unexpected_error`. Login and note denial branches identify where events belong. Flask's logger usually sends messages to the running process's standard error.

### If you are catching up

Stop any running server with **Ctrl+C** in its terminal. From the student repository root with `.venv` active, run the commands below. They create a new ignored practice folder. Your current source, keys and database stay in place. If the folder exists, add `--name second-try` and enter the matching directory. Use the same terminal so Python remains active.

~~~bash
python scripts/checkpoint.py 11
cd .lab/checkpoints/before-11
python scripts/new-keys.py
~~~

For browser work, run `python scripts/lab.py seed` if you need the two fictional accounts. Restart with `bash scripts/run-local.sh` and open port 8000 only when its visibility is **Private**. Use the files below in this folder. Capture your individual evidence or copy reviewed source edits back into your Git working tree. Keep the practice folder and its secrets out of Git.

## 4. Identify the weakness

The app currently gives users a response but leaves no consistent event records for authentication and access decisions. A generic 500 entry is difficult to match with other security events.

## 5. CORE implementation walkthrough

### Step 1. Edit `security.py`

Replace the audit helper at the end of the file.

Starting code. Keep the indentation and the surrounding Python as shown.

~~~python
def audit(event):
    # TODO 11: send fixed security events to the Flask logger.
    return None
~~~

Completed code for this step.

~~~python
def audit(event):
    # Call this with fixed values from the application, never request text.
    current_app.logger.warning("security_event=%s", event)
~~~

The logger binds the event as a value. The callers pass constant labels and avoid untrusted text.

### Step 2. Edit `app.py`

Inside login, in the if user is None branch.

Starting code. Keep the indentation and the surrounding Python as shown.

~~~python
            # TODO 11: log a fixed code for a failed login.
~~~

Completed code for this step.

~~~python
            security.audit("login_failed")
~~~

Emit one fixed warning for unsuccessful validly formed attempts reaching the route.

### Step 3. Edit `app.py`

In owned_note_or_404, replace the TODO immediately before abort(404).

Starting code. Use the named function above to locate the right occurrence.

~~~python
            # TODO 11: log a fixed code for denied or missing notes.
~~~

Completed code for this step.

~~~python
            security.audit("note_access_denied_or_missing")
~~~

Covers both read paths and the edit pre-check. Emit security.audit("note_access_denied_or_missing") at the same indentation as abort(404).

### Step 4. Edit `app.py`

In edit_note, replace the TODO immediately before abort(404).

Starting code. Use the named function above to locate the right occurrence.

~~~python
            # TODO 11: log a fixed code for denied or missing notes.
~~~

Completed code for this step.

~~~python
            security.audit("note_access_denied_or_missing")
~~~

Covers a write result that affected zero owned rows. Emit security.audit("note_access_denied_or_missing") at the same indentation as abort(404).

### Step 5. Edit `app.py`

In delete_note, replace the TODO immediately before abort(404).

Starting code. Use the named function above to locate the right occurrence.

~~~python
            # TODO 11: log a fixed code for denied or missing notes.
~~~

Completed code for this step.

~~~python
            security.audit("note_access_denied_or_missing")
~~~

Covers the atomic delete predicate. Emit security.audit("note_access_denied_or_missing") at the same indentation as abort(404).

### Step 6. Edit `app.py`

In unexpected_error.

Starting code. Keep the indentation and the surrounding Python as shown.

~~~python
        # TODO 11: use an event code for unexpected errors.
        app.logger.error("Unexpected application error")
~~~

Completed code for this step.

~~~python
        app.logger.error("security_event=unexpected_error")
~~~

Use the same event key as the warnings at ERROR level. Keep exception details outside this lab log.

### Check the edits before restarting

Save all files. A quiet syntax check should return to the prompt.

~~~bash
python -m compileall -q app.py security.py
~~~

If there is an indentation or syntax error, compare that function with the completed code. Restart Flask before a browser check. Use the activated virtual environment for pytest.


## 6. Verify

Use the browser to attempt one wrong fictional password. In the server terminal expect `security_event=login_failed`. Check a missing or non-owned note as a signed-in user and expect `security_event=note_access_denied_or_missing`. Run `python -m pytest -q -k logging` for the simulated failure and sensitivity assertions. Use event labels only in your evidence.

## 7. REFERENCE complete relevant implementation

Run `python examples/errors_logging.py`. Compare the INFO/WARNING/ERROR roles. The example demonstrates a fixed error label using Flask's logger. In the main app the fixed warning helper serves repeatable authentication and ownership events.

The completed snippets in step 5 are literal edits at this checkpoint. They show the exact function or section needed at this stage. To compare with the resulting files, use `python scripts/checkpoint.py 12` from the student repository root. The lecturer's separate solution archive contains the full secured application.

## 8. REFERENCE reuse in other projects

Agree event types, trusted metadata, access controls, timestamps, retention and who is alerted. A production correlation ID should come from a trusted generator or be validated. Use structured logs and prevent splitting text into extra entries.

## 9. REFERENCE mistakes, limitations and evaluation

The note event intentionally combines unavailable and unauthorised cases. Log retention, central aggregation and incident response still need ownership. Which details could help establish a timeline without recording the contents of a note?

## 10. Implementation checklist and further reading

- Three event names observable, no request bodies or secrets, unexpected failure test passes.
- Save a short observation in the [worksheet](../worksheets/security-evidence.md).
- [Python logging](https://docs.python.org/3.14/library/logging.html) · [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)
