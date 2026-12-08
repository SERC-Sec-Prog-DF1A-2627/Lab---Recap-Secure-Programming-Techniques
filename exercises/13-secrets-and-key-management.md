# Exercise 13 · Validate and preserve separate runtime keys

**CORE · 7 minutes**. Use Python 3.14 in the Block 1 Codespace with fictional data. **Starting checkpoint** `before-13`. The [Codespace setup](../README.md#start-in-codespaces) explains first launch.

## 1. Introduction and objectives

Require well-formed independent session and Fernet keys, and demonstrate stable restarts using one local configuration.

## 2. Background and security concepts

A secret is configuration that grants access or enables a sensitive action. The session key signs cookies and Flask-WTF tokens. The data key lets a process encrypt and decrypt note bodies. Independent random keys reduce the blast radius of disclosure or rotation. Replacing the session key ends existing sessions unless a deliberate transition policy is set. Losing the only data key makes existing ciphertext unreadable.

## 3. Understand the existing code

`scripts/new-keys.py` creates `.lab/keys.env` with exclusive creation and mode 0600 on Linux, then reuses it. The run script loads it into the current process's environment. `config.runtime_config` passes checked values to Flask. Tests inject fresh keys and temporary data instead.

### If you are catching up

Stop any running server with **Ctrl+C** in its terminal. From the student repository root with `.venv` active, run the commands below. They create a new ignored practice folder. Your current source, keys and database stay in place. If the folder exists, add `--name second-try` and enter the matching directory. Use the same terminal so Python remains active.

~~~bash
python scripts/checkpoint.py 13
cd .lab/checkpoints/before-13
python scripts/new-keys.py
~~~

For browser work, run `python scripts/lab.py seed` if you need the two fictional accounts. Restart with `bash scripts/run-local.sh` and open port 8000 only when its visibility is **Private**. Use the files below in this folder. Capture your individual evidence or copy reviewed source edits back into your Git working tree. Keep the practice folder and its secrets out of Git.

## 4. Identify the weakness

The earlier helper checks for presence only. Incorrect strings may fail later, or the same random material could be configured in two roles. Reject errors before serving requests. Avoid a random fallback generated inside each app process.

## 5. CORE implementation walkthrough

### Step 1. Edit `config.py`

Replace the complete load_keys function.

Starting code. Keep the indentation and the surrounding Python as shown.

~~~python
def load_keys():
    # TODO 13: validate both environment values and verify separation.
    signing_key = os.environ.get("SECURENOTES_SESSION_KEY", "")
    data_key = os.environ.get("SECURENOTES_FERNET_KEY", "")
    if not signing_key or not data_key:
        raise RuntimeError("Set SECURENOTES_SESSION_KEY and SECURENOTES_FERNET_KEY.")
    return signing_key, data_key
~~~

Completed code for this step.

~~~python
def load_keys():
    signing_key = os.environ.get("SECURENOTES_SESSION_KEY", "")
    data_key = os.environ.get("SECURENOTES_FERNET_KEY", "")
    if re.fullmatch(r"[0-9a-f]{64}", signing_key) is None:
        raise RuntimeError("Set SECURENOTES_SESSION_KEY to 32 random bytes in hex.")
    if re.fullmatch(r"[A-Za-z0-9_-]{43}=", data_key) is None:
        raise RuntimeError("Set SECURENOTES_FERNET_KEY to a generated Fernet key.")
    try:
        decoded = base64.b64decode(data_key, altchars=b"-_", validate=True)
        Fernet(data_key)
    except (ValueError, binascii.Error):
        raise RuntimeError("Set SECURENOTES_FERNET_KEY to a generated Fernet key.") from None
    if base64.urlsafe_b64encode(decoded).decode("ascii") != data_key:
        raise RuntimeError("Use the canonical generated Fernet key.")
    if decoded == bytes.fromhex(signing_key):
        raise RuntimeError("Generate independent session and data keys.")
    return signing_key, data_key
~~~

Read configuration once at start-up. The fixed patterns check format and size. Strict base64 decoding and re-encoding validate the canonical Fernet form. Comparing decoded bytes guards against using one key in both roles. Randomness is supplied by the generator.

### Check the edits before restarting

Save all files. A quiet syntax check should return to the prompt.

~~~bash
python -m compileall -q config.py
~~~

If there is an indentation or syntax error, compare that function with the completed code. Restart Flask before a browser check. Use the activated virtual environment for pytest.


## 6. Verify

With the virtual environment active, keep your local key file and run the following.

~~~bash
env -u SECURENOTES_SESSION_KEY -u SECURENOTES_FERNET_KEY python -m flask --app app:create_app routes
python -m pytest -q -k secrets_are_required
git check-ignore .lab/keys.env
~~~

The first command bypasses the lab launcher and fails at start-up with a message naming the missing setting. The suite checks invalid data and shared key material using test-only values. `git check-ignore` should identify the key path if you are inside the student repository. Sign in, create a fictional note, stop Flask and start it with the same launcher. Without signing out and within the session lifetime, refresh the note. It remains readable. If a new key was accidentally generated, restore the same local key file from your own protected backup or use a separate new fictional database.

## 7. REFERENCE complete relevant implementation

Run `python examples/key_loading.py` for missing, invalid and valid settings without printing keys. `SECURENOTES_DB` selects the data file and is independent of key loading. A container supplies secrets as runtime environment variables, and the teaching env file is ignored by both Git and the image builder.

The completed snippets in step 5 are literal edits at this checkpoint. They show the exact function or section needed at this stage. To compare with the resulting files, use `python scripts/checkpoint.py 14` from the student repository root. The lecturer's separate solution archive contains the full secured application.

## 8. REFERENCE reuse in other projects

Use key generation from an appropriate cryptographic library. Plan injection, versioning, rotation, incident response, backups and recovery. In production prefer a managed secret store or controlled secret mount with audited workload access. Environment variables can be exposed to process administrators and tooling.

## 9. REFERENCE mistakes, limitations and evaluation

Format validation cannot measure entropy. A maliciously chosen hex sequence may pass. What evidence would demonstrate secure generation and rotation, beyond a passing format test?

## 10. Implementation checklist and further reading

- Keys distinct and eligible, startup refuses invalid config, stable restart verified, no values in Git or evidence.
- Save a short observation in the [worksheet](../worksheets/security-evidence.md).
- [Flask secret key configuration](https://flask.palletsprojects.com/en/stable/config/#SECRET_KEY) · [OWASP Secrets Management](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)
