# Exercise 07 · Establish and clear a signed session

**CORE · 8 minutes**. Use Python 3.14 in the Block 1 Codespace with fictional data. **Starting checkpoint** `before-07`. The [Codespace setup](../README.md#start-in-codespaces) explains first launch.

## 1. Introduction and objectives

Clear old state at login, set cookie attributes and expiry, and change logout to POST.

## 2. Background and security concepts

HTTP requests are separate. A session lets Flask recognise the user between requests. Flask signs its default cookie using the application's secret key. A signature detects changed content, and the cookie remains readable by its holder. Store a user ID as the only application value. Flask adds an internal permanence flag and Exercise 09 adds CSRF state.

| Setting | Purpose in this project |
|---|---|
| `HttpOnly` | Limits script access to the cookie through browser APIs. |
| `Secure` | Restricts the cookie to HTTPS in the deployed profile. Local HTTP exercises use the local profile. |
| `SameSite=Lax` | Limits cookie attachment in many cross-site requests. The CSRF token still matters. |
| `permanent` plus 20 minutes | Sets the expiry. Disabling refresh keeps the timed exercise's lifetime anchored to login after transient state is created. CSRF initialisation can reissue a signed cookie once. |

A cookie stolen earlier can remain usable until expiry or key change. Clearing the browser's current cookie is local logout. A revocation requirement often needs server-side session state.

## 3. Understand the existing code

`start_session()` writes the authenticated user ID. Routes read `session['user_id']`. `base.html` defines the navigation including logout. `config.runtime_config` supplies the public HTTPS origin if Codespaces is detected.

### If you are catching up

Stop any running server with **Ctrl+C** in its terminal. From the student repository root with `.venv` active, run the commands below. They create a new ignored practice folder. Your current source, keys and database stay in place. If the folder exists, add `--name second-try` and enter the matching directory. Use the same terminal so Python remains active.

~~~bash
python scripts/checkpoint.py 7
cd .lab/checkpoints/before-07
python scripts/new-keys.py
~~~

For browser work, run `python scripts/lab.py seed` if you need the two fictional accounts. Restart with `bash scripts/run-local.sh` and open port 8000 only when its visibility is **Private**. Use the files below in this folder. Capture your individual evidence or copy reviewed source edits back into your Git working tree. Keep the practice folder and its secrets out of Git.

## 4. Identify the weakness

Old application values can survive login in the starter, and logout is a state-changing GET. A later exercise wires the POST to a verified token.

## 5. CORE implementation walkthrough

### Step 1. Edit `security.py`

Replace start_session in security.py.

Starting code. Keep the indentation and the surrounding Python as shown.

~~~python
def start_session(user_id):
    # TODO 07: replace any previous session state and configure expiry.
    session["user_id"] = user_id
~~~

Completed code for this step.

~~~python
def start_session(user_id):
    session.clear()
    session["user_id"] = user_id
    session.permanent = True
~~~

Clear old state before storing the authenticated user ID. Permanent marks a timed cookie in Flask.

### Step 2. Edit `app.py`

Replace this part of app.config.from_mapping near the start of create_app.

Starting code. Keep the indentation and the surrounding Python as shown.

~~~python
        SESSION_COOKIE_NAME="securenotes_session",
        # TODO 07: set cookie attributes and lifetime.
~~~

Completed code for this step.

~~~python
        SESSION_COOKIE_NAME="securenotes_session",
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_REFRESH_EACH_REQUEST=False,
        PERMANENT_SESSION_LIFETIME=timedelta(minutes=20),
~~~

HttpOnly restricts script reads, Lax limits eligible cross-site sends, and the absolute lab lifetime is 20 minutes. Disable refresh on ordinary requests to keep the original expiry.

### Step 3. Edit `app.py`

Immediately before database.init_database, replace the TODO.

Starting code. Keep the indentation and the surrounding Python as shown.

~~~python
    # TODO 07: require Secure cookies in the external HTTPS profile.
~~~

Completed code for this step.

~~~python
    app.config["SESSION_COOKIE_SECURE"] = bool(app.config.get("PUBLIC_ORIGIN"))
~~~

The origin setting describes the external HTTPS profile, even if the internal hop uses HTTP.

### Step 4. Edit `app.py`

Replace the decorator above the protected logout function.

Starting code. Keep the indentation and the surrounding Python as shown.

~~~python
    @app.get("/logout")  # TODO 07: change logout to POST.
~~~

Completed code for this step.

~~~python
    @app.post("/logout")
~~~

Logout changes state. POST lets the CSRF extension protect it in Exercise 09.

### Step 5. Edit `templates/base.html`

In the signed-in branch of the header, replace the logout link and TODO.

Starting code. Keep the indentation and the surrounding HTML as shown.

~~~html
      {# TODO 07: submit logout with a form. #}
      <a href="{{ url_for('logout') }}">Log out</a>
~~~

Completed code for this step.

~~~html
      <form action="{{ url_for('logout') }}" method="post">
        {% include '_csrf.html' %}
        <button type="submit">Log out</button>
      </form>
~~~

An anchor sends GET. The form sends POST and has a slot for the Exercise 09 token.

### Check the edits before restarting

Save all files. A quiet syntax check should return to the prompt.

~~~bash
python -m compileall -q security.py app.py
~~~

If there is an indentation or syntax error, compare that function with the completed code. Restart Flask before a browser check. Use the activated virtual environment for pytest.


## 6. Verify

Restart. Open `/notes` in a fresh browser profile. Expect a redirect to login. Sign in, inspect only cookie attribute names in DevTools **Application → Cookies**, then log out and confirm `/notes` redirects to login. Expect `HttpOnly` and `SameSite=Lax`, a finite expiry and `Secure` when on the private forwarded HTTPS profile. On local HTTP its absence is expected. Run `python -m pytest -q -k session_login_and_logout`. A direct GET to `/logout` returns 405.

## 7. REFERENCE complete relevant implementation

Run `python examples/csrf_session.py` after installing requirements. It uses a local test client to demonstrate a cookie-backed form and a verified token without launching a network service. Exercise 09 explains the token. The application's accepted HTTPS origin comes from runtime configuration.

The completed snippets in step 5 are literal edits at this checkpoint. They show the exact function or section needed at this stage. To compare with the resulting files, use `python scripts/checkpoint.py 8` from the student repository root. The lecturer's separate solution archive contains the full secured application.

## 8. REFERENCE reuse in other projects

Specify session data, rotation at authentication, lifetime, cookie scope, logout and revocation before choosing a storage model. Keep the cookie host-only by omitting Domain when no cross-host sharing is needed.

## 9. REFERENCE mistakes, limitations and evaluation

Session signing protects integrity. A user agent can read the content and a stolen valid cookie may replay. What extra server-side state would enable one compromised session to be revoked without signing every user out?

## 10. Implementation checklist and further reading

- Pre-login state cleared, only user ID as application data, cookie flags checked in the right profile, POST logout, no cookie values saved.
- Save a short observation in the [worksheet](../worksheets/security-evidence.md).
- [Flask session configuration](https://flask.palletsprojects.com/en/stable/config/#builtin-configuration-values) · [OWASP Session Management](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)
