# Exercise 12 · Encrypt note content at rest

**CORE · 8 minutes**. Use Python 3.14 in the Block 1 Codespace with fictional data. **Starting checkpoint** `before-12`. The [Codespace setup](../README.md#start-in-codespaces) explains first launch.

## 1. Introduction and objectives

Integrate the supplied Fernet helper into note storage and reading. Preserve the old fictional database and start a separate ciphertext database.

## 2. Background and security concepts

Hashing makes password checks possible without recovering the password. Encryption lets the application recover note content when an authorised user opens it. Fernet is a symmetric authenticated-encryption recipe. Its token carries ciphertext and authentication information. The library rejects changes to protected tokens, and an authorised process needs the data key to decrypt. A token also exposes a timestamp, so its metadata is observable.

~~~mermaid
flowchart TD
  A["Validated write"] --> B["Encrypt note body"]
  B --> C["SQLite ciphertext"]
  C --> D["Owner-scoped lookup"]
  D --> E["Decrypt permitted row"]
  E --> F["Jinja escapes readable text"]
~~~

Titles, ownership, database metadata and the live application are outside the field-encryption boundary.

## 3. Understand the existing code

`encrypt_content(content, key)` takes a string and a Fernet key. It encodes UTF-8, encrypts and returns an ASCII token. `decrypt_content(stored, key)` reverses the representation and verifies authenticity. Adapters wrap those helpers and are invoked by create, edit, view and the seeder.

### If you are catching up

Stop any running server with **Ctrl+C** in its terminal. From the student repository root with `.venv` active, run the commands below. They create a new ignored practice folder. Your current source, keys and database stay in place. If the folder exists, add `--name second-try` and enter the matching directory. Use the same terminal so Python remains active.

~~~bash
python scripts/checkpoint.py 12
cd .lab/checkpoints/before-12
python scripts/new-keys.py
~~~

For browser work, run `python scripts/lab.py seed` if you need the two fictional accounts. Restart with `bash scripts/run-local.sh` and open port 8000 only when its visibility is **Private**. Use the files below in this folder. Capture your individual evidence or copy reviewed source edits back into your Git working tree. Keep the practice folder and its secrets out of Git.

## 4. Identify the weakness

The lab stores the note body as readable SQLite text until the adapters are changed. Mixing new encrypted records into the same plaintext format would break old notes or tempt the app to silently accept plaintext.

## 5. CORE implementation walkthrough

### Step 1. Edit `security.py`

Find NOTE_STORAGE near the top after PASSWORD_STORAGE.

Starting code. Keep the indentation and the surrounding Python as shown.

~~~python
# TODO 12: select the ciphertext database format.
NOTE_STORAGE = "plain"
~~~

Completed code for this step.

~~~python
NOTE_STORAGE = "fernet"
~~~

The format label selects a new default database file. An explicitly selected existing file with a different format is refused. Keep the earlier file as a local backup.

### Step 2. Edit `security.py`

Replace both content adapters below decrypt_content.

Starting code. Keep the indentation and the surrounding Python as shown.

~~~python
def content_to_store(content):
    # TODO 12: encrypt with the supplied helper and configured key.
    return content


def content_for_display(stored):
    # TODO 12: decrypt after the route checks ownership.
    return stored
~~~

Completed code for this step.

~~~python
def content_to_store(content):
    return encrypt_content(content, current_app.config["FERNET_KEY"])


def content_for_display(stored):
    return decrypt_content(stored, current_app.config["FERNET_KEY"])
~~~

The store adapter is already called on create and edit. The display adapter is called only after owned_note_or_404 in the view and edit form. SQLite receives a token encoded as ASCII.

### Check the edits before restarting

Save all files. A quiet syntax check should return to the prompt.

~~~bash
python -m compileall -q security.py
~~~

If there is an indentation or syntax error, compare that function with the completed code. Restart Flask before a browser check. Use the activated virtual environment for pytest.


## 6. Verify

Stop Flask. Sign in again after the database switch. The new dataset has a different session signing scope. Run these from your checkpoint folder.

~~~bash
python scripts/lab.py seed
python scripts/lab.py summary
python -m pytest -q -k 'encryption_at_rest or storage_format'
bash scripts/run-local.sh
~~~

Expect `notes-argon2id-fernet.sqlite3` and **0** rows containing the seeded plaintext phrase in a fresh database. Log in as the owner, open and edit a seeded note and confirm the new text is readable. The test inspects storage without printing tokens and confirms decryption after an update. The old database remains in `.lab`. If you overrode the database path, choose a fresh file or unset the override. In recovery folders, generate keys before seeding.

## 7. REFERENCE complete relevant implementation

Run `python examples/encryption.py` for a round-trip with Unicode. The main application performs the owner check before calling `content_for_display` and does not log or reveal a failing token. A production migration needs a backed-up, versioned job and a controlled cutover. The teaching switch creates a fresh fictional dataset.

The completed snippets in step 5 are literal edits at this checkpoint. They show the exact function or section needed at this stage. To compare with the resulting files, use `python scripts/checkpoint.py 13` from the student repository root. The lecturer's separate solution archive contains the full secured application.

## 8. REFERENCE reuse in other projects

Classify sensitive fields and decide who should decrypt them. Use a reviewed encryption library, identify the key version, encrypt all writes, decrypt only authorised reads and plan backup restoration with the right keys.

## 9. REFERENCE mistakes, limitations and evaluation

A process with the key can read note bodies. A stolen key and database defeat the at-rest protection. Titles remain visible to database readers. What change would let the application distinguish old and new key versions during a planned rotation?

## 10. Implementation checklist and further reading

- Format label changed, old data retained, database evidence redacted, correct user reads and edits content.
- Save a short observation in the [worksheet](../worksheets/security-evidence.md).
- [Cryptography Fernet](https://cryptography.io/en/latest/fernet/) · [OWASP Cryptographic Storage](https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html)
