# Exercise 10 · Return useful errors without internal details

**CORE · 5 minutes**. Use Python 3.14 in the Block 1 Codespace with fictional data. **Starting checkpoint** `before-10`. The [Codespace setup](../README.md#start-in-codespaces) explains first launch.

## 1. Introduction and objectives

Handle expected registration conflicts separately and return generic HTML with deliberate status codes for failures.

## 2. Background and security concepts

HTTP status codes are part of the application contract. An expected business conflict such as a duplicate identifier can be returned as 409. A missing or non-owned note gets 404. A method error keeps 405 and its Allow header. Internal failures return 500 with a stable public message. Operational staff need a safe record of failure while the browser needs a recoverable response.

## 3. Understand the existing code

Flask already handles framework exceptions. In `database.insert_user` the transaction rolls back if SQLite raises an integrity error. `app.py` has explicit marker positions and `templates/error.html` is supplied. Flask may reject an invalid Host before it can build link URLs, so that case needs a plain response.

### If you are catching up

Stop any running server with **Ctrl+C** in its terminal. From the student repository root with `.venv` active, run the commands below. They create a new ignored practice folder. Your current source, keys and database stay in place. If the folder exists, add `--name second-try` and enter the matching directory. Use the same terminal so Python remains active.

~~~bash
python scripts/checkpoint.py 10
cd .lab/checkpoints/before-10
python scripts/new-keys.py
~~~

For browser work, run `python scripts/lab.py seed` if you need the two fictional accounts. Restart with `bash scripts/run-local.sh` and open port 8000 only when its visibility is **Private**. Use the files below in this folder. Capture your individual evidence or copy reviewed source edits back into your Git working tree. Keep the practice folder and its secrets out of Git.

## 4. Identify the weakness

A duplicate username reaches the default 500 path with no useful recovery information. Default error responses vary. Avoid a blanket catch that returns 200 or replaces 404/405 with 500.

## 5. CORE implementation walkthrough

### Step 1. Edit `app.py`

In register, replace the TODO and its insert line. Leave the redirect below.

Starting code. Keep the indentation and the surrounding Python as shown.

~~~python
        # TODO 10: handle a duplicate username separately.
        database.insert_user(database.get_db(), username, security.hash_password(password))
~~~

Completed code for this step.

~~~python
        try:
            database.insert_user(database.get_db(), username, security.hash_password(password))
        except sqlite3.IntegrityError as error:
            if error.sqlite_errorcode != sqlite3.SQLITE_CONSTRAINT_UNIQUE:
                raise
            return render_template(
                "register.html", error="Registration could not be completed.", username=username
            ), 409
~~~

A UNIQUE violation on the username produces 409. Other integrity errors are re-raised because the request failed for a different reason. The database context manager rolls back on error.

### Step 2. Edit `app.py`

Replace the TODO immediately before the protected decorator helper.

Starting code. Keep the indentation and the surrounding Python as shown.

~~~python
    # TODO 10: handle HTTP exceptions and unexpected errors here.
~~~

Completed code for this step.

~~~python
    @app.errorhandler(HTTPException)
    def http_error(error):
        messages = {
            400: "The request could not be accepted. Reload the form and try again.",
            403: "This action is unavailable.",
            404: "That page or note is unavailable.",
            405: "This HTTP method is unavailable.",
            413: "The submitted form is too large.",
        }
        response = error.get_response()
        if isinstance(error, SecurityError):
            # Host validation can leave Flask without a URL adapter for Jinja.
            response.set_data("The request could not be accepted.")
            response.mimetype = "text/plain"
            return response
        response.set_data(render_template("error.html", message=messages.get(
            error.code, "The request could not be completed."
        )))
        return response

    @app.errorhandler(Exception)
    def unexpected_error(_error):
        # TODO 11: use an event code for unexpected errors.
        app.logger.error("Unexpected application error")
        return render_template("error.html", message="The request could not be completed."), 500
~~~

HTTPException represents a deliberate framework response. Keep the header and status from get_response(), including Allow for a 405. Host validation can leave no URL adapter, so its response uses plain text. The fallback handles unexpected exceptions with status 500 and a fixed log message.

### Check the edits before restarting

Save all files. A quiet syntax check should return to the prompt.

~~~bash
python -m compileall -q app.py
~~~

If there is an indentation or syntax error, compare that function with the completed code. Restart Flask before a browser check. Use the activated virtual environment for pytest.


## 6. Verify

Run `python -m pytest -q -k error_responses`. Expect 404 for a missing page, 405 with Allow for GET logout, 413 for an oversized form, 409 for duplicate registration and a generic 500 for a simulated error. The simulation only changes a function inside the temporary test app. In the browser, open `/missing-page` and confirm the app gives a short generic message. Check the server runs with the debugger off.

## 7. REFERENCE complete relevant implementation

Run `python examples/errors_logging.py`. It tests a normal route and a deliberately unavailable function using an isolated Flask client. For the application handler, `error.get_response()` keeps framework status and headers. The route's `except sqlite3.IntegrityError` handles the expected unique constraint and re-raises unrelated integrity errors.

The completed snippets in step 5 are literal edits at this checkpoint. They show the exact function or section needed at this stage. To compare with the resulting files, use `python scripts/checkpoint.py 11` from the student repository root. The lecturer's separate solution archive contains the full secured application.

## 8. REFERENCE reuse in other projects

Define expected errors at the point where you know how to recover. Use a safe central fallback for unexpected failures. Monitor rates with request correlation so that a generic end-user message remains diagnosable.

## 9. REFERENCE mistakes, limitations and evaluation

The lab warns about a duplicate without showing backend details, but 409 can still signal account existence. Where would you put more detailed diagnostics for an organisation, and how would you keep sensitive data out of those diagnostics?

## 10. Implementation checklist and further reading

- Expected conflict handled, status and Allow preserved, unexpected failure returns 500, generic response inspected.
- Save a short observation in the [worksheet](../worksheets/security-evidence.md).
- [Flask application errors](https://flask.palletsprojects.com/en/stable/errorhandling/)
