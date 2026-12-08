# Exercise 06 · Authenticate without disclosing account details

**CORE · 9 minutes**. Use Python 3.14 in the Block 1 Codespace with fictional data. **Starting checkpoint** `before-06`. The [Codespace setup](../README.md#start-in-codespaces) explains first launch.

## 1. Introduction and objectives

Wire the registration and login paths around the same username rules. Verify credentials and return a consistent response for known and unknown account failures.

## 2. Background and security concepts

Authentication establishes an identity. Registration creates the account and its password verifier. A successful login looks up an account, verifies a submitted password and establishes a session for the account's internal ID. Returning the same failure status and message reduces information in the response. Different timing, registration conflicts and recovery workflows may still disclose existence. A dummy verification makes unknown-user failures closer to known-user failures.

## 3. Understand the existing code

`register()` and `login()` are separate Flask routes. The `find_user` local function in login closes over the request's database connection. The helper receives it as a callable and supplies the normalised username when it needs a row. Passwords go straight to the verifier unchanged.

### If you are catching up

Stop any running server with **Ctrl+C** in its terminal. From the student repository root with `.venv` active, run the commands below. They create a new ignored practice folder. Your current source, keys and database stay in place. If the folder exists, add `--name second-try` and enter the matching directory. Use the same terminal so Python remains active.

~~~bash
python scripts/checkpoint.py 6
cd .lab/checkpoints/before-06
python scripts/new-keys.py
~~~

For browser work, run `python scripts/lab.py seed` if you need the two fictional accounts. Restart with `bash scripts/run-local.sh` and open port 8000 only when its visibility is **Private**. Use the files below in this folder. Capture your individual evidence or copy reviewed source edits back into your Git working tree. Keep the practice folder and its secrets out of Git.

## 4. Identify the weakness

The early flow stops before verifying when an account is absent and does not share case normalisation across the form paths. Use one visible 401 result and bound the input before expensive verification.

## 5. CORE implementation walkthrough

### Step 1. Edit `security.py`

Immediately after _HASHER, replace the TODO.

Starting code. Keep the indentation and the surrounding Python as shown.

~~~python
# TODO 06: create a dummy Argon2id record for unknown-user checks.
~~~

Completed code for this step.

~~~python
_DUMMY_HASH = _HASHER.hash(secrets.token_urlsafe(32))
~~~

Unknown users take a comparable password verification path. Generating this once avoids hashing a new record for every miss.

### Step 2. Edit `security.py`

Replace the authenticate helper in security.py.

Starting code. Keep the indentation and the surrounding Python as shown.

~~~python
def authenticate(find_user, username, password):
    # TODO 06: validate the login input shape and use a dummy verification path.
    user = find_user(username)
    if user is not None and verify_password(user["password_hash"], password):
        return user
    return None
~~~

Completed code for this step.

~~~python
def authenticate(find_user, username, password):
    # find_user is a callable that accepts the normalised username.
    if not _USERNAME.fullmatch(username) or not 1 <= len(password) <= PASSWORD_MAX:
        return None
    user = find_user(username)
    stored = _DUMMY_HASH if user is None else user["password_hash"]
    matches = verify_password(stored, password)
    return user if matches else None
~~~

find_user is a supplied lookup function. Bounds limit malformed and excessive input. Use the stored record when present or the dummy record when absent, and accept only a matching user.

### Step 3. Edit `app.py`

Replace the complete register as shown. Keep its route decorator.

Starting code. Keep the indentation and the surrounding Python as shown.

~~~python
    def register():
        # TODO 06: normalise the username and connect the authentication flow.
        if request.method == "GET":
            return render_template("register.html")
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        error = security.validate_registration(username, password)
        if error:
            return render_template("register.html", error=error, username=username), 400
        # TODO 10: handle a duplicate username separately.
        database.insert_user(database.get_db(), username, security.hash_password(password))
        return redirect(url_for("login"), code=303)
~~~

Completed code for this step.

~~~python
    def register():
        if request.method == "GET":
            return render_template("register.html")
        username = request.form.get("username", "").strip().lower()
        password = request.form.get("password", "")
        error = security.validate_registration(username, password)
        if error:
            return render_template("register.html", error=error, username=username), 400
        # TODO 10: handle a duplicate username separately.
        database.insert_user(database.get_db(), username, security.hash_password(password))
        return redirect(url_for("login"), code=303)
~~~

Apply the same username normalisation on both paths. Registration validates before hashing, then persists the hash.

### Step 4. Edit `app.py`

Replace the complete login as shown. Keep its route decorator.

Starting code. Keep the indentation and the surrounding Python as shown.

~~~python
    def login():
        # TODO 06: normalise the username and connect the authentication flow.
        if request.method == "GET":
            return render_template("login.html")
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        db = database.get_db()

        def find_user(name):
            return database.find_user_by_name(db, name)

        user = security.authenticate(find_user, username, password)
        if user is None:
            # TODO 11: log a fixed code for a failed login.
            return render_template("login.html", error="Check your login details."), 401
        security.start_session(user["id"])
        return redirect(url_for("notes"), code=303)
~~~

Completed code for this step.

~~~python
    def login():
        if request.method == "GET":
            return render_template("login.html")
        username = request.form.get("username", "").strip().lower()
        password = request.form.get("password", "")
        db = database.get_db()

        def find_user(name):
            return database.find_user_by_name(db, name)

        user = security.authenticate(find_user, username, password)
        if user is None:
            # TODO 11: log a fixed code for a failed login.
            return render_template("login.html", error="Invalid username or password."), 401
        security.start_session(user["id"])
        return redirect(url_for("notes"), code=303)
~~~

Apply the same username normalisation on both paths. Login queries by normalised username, verifies through authenticate and uses one generic 401.

### Check the edits before restarting

Save all files. A quiet syntax check should return to the prompt.

~~~bash
python -m compileall -q app.py security.py
~~~

If there is an indentation or syntax error, compare that function with the completed code. Restart Flask before a browser check. Use the activated virtual environment for pytest.


## 6. Verify

Register using a mixed-case new fictional username such as `Taylor_Lab`. Log in using `taylor_lab`. Compare a wrong password on that account with a made-up username. Both should return 401 and the same short error. Neither should show the submitted password in the response. A correct password should produce 303 to `/notes`. Run `python -m pytest -q -k 'auth_generic or password_records'`.

## 7. REFERENCE complete relevant implementation

Follow `register()` from validation to `insert_user(..., hash_password(password))`, then `login()` through `authenticate` to `start_session`. The user row is returned only for a verified match. `_DUMMY_HASH` has no associated account and is generated once per process.

The completed snippets in step 5 are literal edits at this checkpoint. They show the exact function or section needed at this stage. To compare with the resulting files, use `python scripts/checkpoint.py 7` from the student repository root. The lecturer's separate solution archive contains the full secured application.

## 8. REFERENCE reuse in other projects

Apply one documented identifier normalisation policy, use generic errors, confirm account status if the model has one and establish a new session only after verification. Keep form field details and credential data out of logs and redirects.

## 9. REFERENCE mistakes, limitations and evaluation

The dummy verifier narrows one timing difference, and response times may still differ. A registration conflict in this lab shows a potential enumeration channel. Which throttle signals could reduce online guessing without locking out every user behind a shared address?

## 10. Implementation checklist and further reading

- Consistent normalisation, bounded login inputs, generic 401, successful login checked, no credential evidence captured.
- Save a short observation in the [worksheet](../worksheets/security-evidence.md).
- [OWASP Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)
