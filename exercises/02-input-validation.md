# Exercise 02 · Validate inputs on the server

**CORE · 7 minutes**. Use Python 3.14 in the Block 1 Codespace with fictional data. **Starting checkpoint** `before-02`. The [Codespace setup](../README.md#start-in-codespaces) explains first launch.

## 1. Introduction and objectives

Implement one registration validator and one note validator. Registration, creation and editing already call them.

## 2. Background and security concepts

Validation asks whether an input meets a business rule. The lab username is a 3–32 character identifier with letters, numbers or underscores, normalised before checking in the final app. A password is a free-text secret with a minimum and maximum length and no stripping or case change. The note body can include apostrophes, HTML-like text and Unicode. Its rules are meaningful content and a length cap. A browser check improves feedback and the server must enforce the rule on every request. Field limits and a request size limit address different resource costs.

## 3. Understand the existing code

`request.form.get(name, "")` returns a field value or an empty string. `register()`, `notes()` and `edit_note()` already check the string returned by the validation helpers and respond with 400. `_USERNAME` is a compiled regular expression. `[a-z0-9_]` is the allowed character class and `{3,32}` sets its length range. Before Exercise 06, enter lower-case usernames.

### If you are catching up

Stop any running server with **Ctrl+C** in its terminal. From the student repository root with `.venv` active, run the commands below. They create a new ignored practice folder. Your current source, keys and database stay in place. If the folder exists, add `--name second-try` and enter the matching directory. Use the same terminal so Python remains active.

~~~bash
python scripts/checkpoint.py 2
cd .lab/checkpoints/before-02
python scripts/new-keys.py
~~~

For browser work, run `python scripts/lab.py seed` if you need the two fictional accounts. Restart with `bash scripts/run-local.sh` and open port 8000 only when its visibility is **Private**. Use the files below in this folder. Capture your individual evidence or copy reviewed source edits back into your Git working tree. Keep the practice folder and its secrets out of Git.

## 4. Identify the weakness

In the scaffold both helpers return `None` whatever they receive, so blank note fields can reach SQLite. You can observe a blank title once with your own lab account, then delete the fictional record.

## 5. CORE implementation walkthrough

### Step 1. Edit `security.py`

Replace both validation functions below the supplied limits in security.py.

Starting code. Keep the indentation and the surrounding Python as shown.

~~~python
def validate_registration(username, password):
    # TODO 02: validate the username and password on the server.
    return None


def validate_note(title, content):
    # TODO 02: require meaningful text and cap field lengths.
    return None
~~~

Completed code for this step.

~~~python
def validate_registration(username, password):
    if not isinstance(username, str) or not _USERNAME.fullmatch(username):
        return "Use 3–32 letters, digits or underscores for the username."
    if not isinstance(password, str) or not PASSWORD_MIN <= len(password) <= PASSWORD_MAX:
        return "Choose a password of 15–128 characters."
    return None


def validate_note(title, content):
    if not isinstance(title, str) or not title.strip() or len(title) > TITLE_MAX:
        return "Enter a title of 1–100 characters."
    if not isinstance(content, str) or not content.strip() or len(content) > CONTENT_MAX:
        return "Enter note content of 1–3000 characters."
    return None
~~~

These helpers return a friendly message when a value fails and None when it passes. The routes already treat a message as HTTP 400. Username fullmatch checks the whole string. Use strip() for the blank-text decision without mutating the saved body.

### Check the edits before restarting

Save all files. A quiet syntax check should return to the prompt.

~~~bash
python -m compileall -q security.py
~~~

If there is an indentation or syntax error, compare that function with the completed code. Restart Flask before a browser check. Use the activated virtual environment for pytest.


## 6. Verify

Restart. Try a blank title, body of spaces and a title of 101 characters on both create and edit. Each shows a field message and HTTP 400. Try `A colleague's note` and `Planning for Zürich.` and expect the note to save. Register with an invalid username and a short password, then with a valid fictional account. Run `python -m pytest -q -k validation`. Expect both tests to pass.

## 7. REFERENCE complete relevant implementation

Run `python examples/validation.py` to see direct helper calls without Flask or a database. Read the returned message in the route before rendering it. Identify which fields are trimmed at the route and why the stored body keeps its original whitespace.

The completed snippets in step 5 are literal edits at this checkpoint. They show the exact function or section needed at this stage. To compare with the resulting files, use `python scripts/checkpoint.py 3` from the student repository root. The lecturer's separate solution archive contains the full secured application.

## 8. REFERENCE reuse in other projects

List type, shape, length, normalisation and semantic rules per field. Treat submitted number strings as strings until a safe parse succeeds. Use a positive rule for finite choices, such as allowed role names, and simple text rules for free text.

## 9. REFERENCE mistakes, limitations and evaluation

Validation leaves text free to contain punctuation. Parameterisation handles the SQL boundary and escaping handles the HTML boundary. Which normalisation rule would you change for an international user identifier and how would you handle collisions?

## 10. Implementation checklist and further reading

- Both helpers replaced, all three routes checked, legitimate punctuation accepted, length and blank inputs refused.
- Save a short observation in the [worksheet](../worksheets/security-evidence.md).
- [OWASP Input Validation Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html)
