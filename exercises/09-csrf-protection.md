# Exercise 09 · Verify a CSRF token on every POST form

**CORE · 8 minutes**. Use Python 3.14 in the Block 1 Codespace with fictional data. **Starting checkpoint** `before-09`. The [Codespace setup](../README.md#start-in-codespaces) explains first launch.

## 1. Introduction and objectives

Enable Flask-WTF globally and render the shared CSRF input in all six POST forms.

## 2. Background and security concepts

A browser can attach cookies automatically to requests under its cookie rules. A cross-site request forgery (CSRF) is an unwanted state-changing request sent through the victim's browser. The app issues an unpredictable form token linked to the current session and rejects absent, invalid or expired tokens on protected methods.

~~~mermaid
flowchart TD
  A["Browser POST with session cookie"] --> B{"Flask-WTF token valid?"}
  B -->|"No"| C["Reject request with 400"]
  B -->|"Yes"| D["View and its permission checks"]
  D --> E["Allowed write or denial"]
~~~

Flask-WTF's before-request hook can reject a request before authentication or ownership logic in the view. A valid token says something about the form submission. It does not grant access to Alice's note.

## 3. Understand the existing code

`CSRFProtect` is imported and the protected methods are already POST. The shared `templates/_csrf.html` is included inside register, login, logout, create, edit and delete forms. `SECURENOTES_ORIGIN` in the deployed profile drives a separate exact-origin check, and Flask-WTF's SSL strict setting remains on.

### If you are catching up

Stop any running server with **Ctrl+C** in its terminal. From the student repository root with `.venv` active, run the commands below. They create a new ignored practice folder. Your current source, keys and database stay in place. If the folder exists, add `--name second-try` and enter the matching directory. Use the same terminal so Python remains active.

~~~bash
python scripts/checkpoint.py 9
cd .lab/checkpoints/before-09
python scripts/new-keys.py
~~~

For browser work, run `python scripts/lab.py seed` if you need the two fictional accounts. Restart with `bash scripts/run-local.sh` and open port 8000 only when its visibility is **Private**. Use the files below in this folder. Capture your individual evidence or copy reviewed source edits back into your Git working tree. Keep the practice folder and its secrets out of Git.

## 4. Identify the weakness

The shared slot renders nothing and the extension is inactive. Activate both sides together. Adding only server validation makes current forms fail, and adding only the field provides no enforcement.

## 5. CORE implementation walkthrough

### Step 1. Edit `app.py`

Below app.teardown_appcontext inside create_app, replace the TODO.

Starting code. Keep the indentation and the surrounding Python as shown.

~~~python
    # TODO 09: initialise CSRFProtect for all state-changing forms.
~~~

Completed code for this step.

~~~python
    CSRFProtect(app)
~~~

The import is already in app.py. The extension checks unsafe methods before the view body.

### Step 2. Edit `templates/_csrf.html`

Replace the single line in the supplied shared include.

Starting code. Keep the indentation and the surrounding HTML as shown.

~~~html
{# TODO 09: include one hidden CSRF token per POST form. #}
~~~

Completed code for this step.

~~~html
<input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
~~~

Each of the six POST forms includes this fragment. The browser submits the hidden field with the form.

### Check the edits before restarting

Save all files. A quiet syntax check should return to the prompt.

~~~bash
python -m compileall -q app.py
~~~

If there is an indentation or syntax error, compare that function with the completed code. Restart Flask before a browser check. Use the activated virtual environment for pytest.


## 6. Verify

Restart and reload all open forms. Create an owned note and edit it successfully. Run `python -m pytest -q -k csrf`. Expect all seven parametrised and two-user checks to pass. In the negative checks missing and invalid tokens return 400, and Bob's valid token still gives 404 for Alice's note. Use test names and status as evidence. If normal forms fail, reload after login or server restart and check your origin and stable keys. Keep token values out of evidence.

## 7. REFERENCE complete relevant implementation

Every form includes the same hidden field and Flask-WTF verifies it before the view handles unsafe methods. `WTF_CSRF_TIME_LIMIT=1200` limits token lifetime. Reload a form after the timeout. Run `python examples/csrf_session.py` for a minimal isolated verification of the missing-token and valid-token paths.

The completed snippets in step 5 are literal edits at this checkpoint. They show the exact function or section needed at this stage. To compare with the resulting files, use `python scripts/checkpoint.py 10` from the student repository root. The lecturer's separate solution archive contains the full secured application.

## 8. REFERENCE reuse in other projects

Apply the framework middleware or extension across state-changing endpoints, document how HTML and API clients submit tokens and test coverage for login and logout. For cross-origin clients, review browser credentials, CORS and your intended CSRF mechanism together.

## 9. REFERENCE mistakes, limitations and evaluation

SameSite is a complementary browser control. XSS within the application origin can undermine CSRF defences. Why does a server still need ownership checks after accepting a token?

## 10. Implementation checklist and further reading

- Extension active, token inside all six forms, no state changes via GET, 400 for missing or invalid token, 404 for valid token from non-owner.
- Save a short observation in the [worksheet](../worksheets/security-evidence.md).
- [Flask-WTF CSRF protection](https://flask-wtf.readthedocs.io/en/1.2.x/csrf/) · [OWASP CSRF Prevention](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)
