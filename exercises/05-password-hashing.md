# Exercise 05 · Store Argon2id password records

**CORE · 8 minutes**. Use Python 3.14 in the Block 1 Codespace with fictional data. **Starting checkpoint** `before-05`. The [Codespace setup](../README.md#start-in-codespaces) explains first launch.

## 1. Introduction and objectives

Replace the fictional plaintext password adapters with Argon2id. Use a fresh stage database and verify a wrong password is rejected.

## 2. Background and security concepts

A password hash is a deliberately expensive, one-way derivation. A random salt makes identical passwords produce different stored records and prevents one precomputed table from applying across accounts. Salt and work parameters can be stored with the hash. Argon2id uses memory and CPU to make guesses costly. Its default profile in the pinned library uses 64 MiB, three iterations and four lanes. Benchmark under representative concurrency before choosing production settings.

## 3. Understand the existing code

`register()` and the fictional data seeder call `security.hash_password`. Login calls `security.verify_password` through the authentication helper. `users.password_hash` stores the current format even in the disposable starter. `PasswordHasher` and exceptions are imported in `security.py`.

### If you are catching up

Stop any running server with **Ctrl+C** in its terminal. From the student repository root with `.venv` active, run the commands below. They create a new ignored practice folder. Your current source, keys and database stay in place. If the folder exists, add `--name second-try` and enter the matching directory. Use the same terminal so Python remains active.

~~~bash
python scripts/checkpoint.py 5
cd .lab/checkpoints/before-05
python scripts/new-keys.py
~~~

For browser work, run `python scripts/lab.py seed` if you need the two fictional accounts. Restart with `bash scripts/run-local.sh` and open port 8000 only when its visibility is **Private**. Use the files below in this folder. Capture your individual evidence or copy reviewed source edits back into your Git working tree. Keep the practice folder and its secrets out of Git.

## 4. Identify the weakness

The starter writes the fictional password directly. A database read would reveal it. Equality on the stored text teaches neither salting nor verification. Work only with disposable accounts.

## 5. CORE implementation walkthrough

### Step 1. Edit `security.py`

Select the Argon2id format label near the top of security.py.

Starting code. Keep the indentation and the surrounding Python as shown.

~~~python
# TODO 05: use the Argon2id storage format.
PASSWORD_STORAGE = "plain"
~~~

Completed code for this step.

~~~python
PASSWORD_STORAGE = "argon2id"
~~~

The app selects a fresh database for the new format. Earlier lab accounts stay in their old file.

### Step 2. Edit `security.py`

Replace both password helpers in security.py.

Starting code. Keep the indentation and the surrounding Python as shown.

~~~python
def hash_password(password):
    # TODO 05: derive an Argon2id record.
    return password


def verify_password(stored, password):
    # TODO 05: verify the Argon2id record and handle mismatch.
    return stored == password
~~~

Completed code for this step.

~~~python
def hash_password(password):
    return _HASHER.hash(password)


def verify_password(stored, password):
    try:
        return _HASHER.verify(stored, password)
    except (VerificationError, InvalidHashError):
        return False
~~~

The PasswordHasher object and exception imports are supplied. hash() generates a new salt for each record. verify() raises on mismatch or invalid data. Failed checks return False.

### Check the edits before restarting

Save all files. A quiet syntax check should return to the prompt.

~~~bash
python -m compileall -q security.py
~~~

If there is an indentation or syntax error, compare that function with the completed code. Restart Flask before a browser check. Use the activated virtual environment for pytest.


## 6. Verify

Stop the running server. After both edits, from the root run the following in the activated environment. Pick a disposable password at the hidden prompt.

~~~bash
python scripts/lab.py seed
python scripts/lab.py summary
python -m pytest -q -k password_records_are_argon2id
bash scripts/run-local.sh
~~~

Expect `notes-argon2id-plain.sqlite3`, two seeded users and two Argon2id records in a fresh work folder. The summary recognises the `$argon2id$` prefix without exposing hashes. A wrong password for `alice_lab` should return 401, and the correct one should lead to **My notes**. The app binds the session signature to each database, so the previous cookie cannot open this fresh dataset. Sign in again after switching. If you supplied `SECURENOTES_DB` yourself, run `unset SECURENOTES_DB` in this terminal or select a new path. The earlier file is kept.

## 7. REFERENCE complete relevant implementation

Run `python examples/hashing.py`. It compares two hash records without printing them. For a live system, check `PasswordHasher.check_needs_rehash(record)` after successful verification when parameters change. Use a conditional database update and never try to rehash the stored hash. A real plaintext-to-hash migration needs a planned password reset or a controlled credential migration and backup review.

The completed snippets in step 5 are literal edits at this checkpoint. They show the exact function or section needed at this stage. To compare with the resulting files, use `python scripts/checkpoint.py 6` from the student repository root. The lecturer's separate solution archive contains the full secured application.

## 8. REFERENCE reuse in other projects

Generate a fresh salt inside the approved password library, store the full encoded record and call verify with the stored record and submitted password. Put cost testing and authentication throttling into the application's capacity and abuse planning.

## 9. REFERENCE mistakes, limitations and evaluation

Argon2id slows offline guessing if the database is exposed. The project still needs online throttling and account recovery policy. How would concurrent sign-ins affect memory and latency on a 384 MiB container?

## 10. Implementation checklist and further reading

- Use the new database, observe the Argon2id prefix safely, verify correct, wrong and malformed records.
- Save a short observation in the [worksheet](../worksheets/security-evidence.md).
- [argon2-cffi hashing](https://argon2-cffi.readthedocs.io/en/25.1.0/howto.html) · [OWASP Password Storage](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)
