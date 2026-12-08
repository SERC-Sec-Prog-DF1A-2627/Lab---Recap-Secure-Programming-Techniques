# Exercise 15 · Verify the controls and explain the evidence

**CORE · 10 minutes**. Use Python 3.14 in the Block 1 Codespace with fictional data. **Starting checkpoint** `before-15`. The [Codespace setup](../README.md#start-in-codespaces) explains first launch.

## 1. Introduction and objectives

Run the existing verification suite, cross-check two controls manually and record one limitation for each evidence claim.

## 2. Background and security concepts

A test result supports a bounded claim about an input, setup and observation. A positive case checks legitimate behaviour. A negative case checks a denied request or rejected state. An automated test in an isolated SQLite database is repeatable, while a browser check exercises deployed browser behaviour. Both have coverage limits.

## 3. Understand the existing code

`tests/conftest.py` uses temporary databases, independently generated keys and a fresh Flask test client. It fetches and submits real CSRF tokens when the app exposes them. `tests/test_security.py` contains verification cases. No test should use your lab SQLite file.

### If you are catching up

Stop any running server with **Ctrl+C** in its terminal. From the student repository root with `.venv` active, run the commands below. They create a new ignored practice folder. Your current source, keys and database stay in place. If the folder exists, add `--name second-try` and enter the matching directory. Use the same terminal so Python remains active.

~~~bash
python scripts/checkpoint.py 15
cd .lab/checkpoints/before-15
python scripts/new-keys.py
~~~

For browser work, run `python scripts/lab.py seed` if you need the two fictional accounts. Restart with `bash scripts/run-local.sh` and open port 8000 only when its visibility is **Private**. Use the files below in this folder. Capture your individual evidence or copy reviewed source edits back into your Git working tree. Keep the practice folder and its secrets out of Git.

## 4. Identify the weakness

A working interface alone cannot show whether the controls are applied across every path. One passing test can be overinterpreted if you omit its setup and limits.

## 5. CORE implementation walkthrough

1. From the repository root with the activated environment, run the timed-core command.

   ~~~bash
   python -m pytest -q -k 'not headers'
   ~~~

   `python -m pytest` uses the active interpreter. `-q` shows a compact summary and `-k` selects test names. Expect 24 passes and one deselected header test after the core.

2. Choose two checks from earlier exercises. Reproduce one normal behaviour and one denied case using fictional data or a named test. For instance, verify an owned edit works and that both a missing form token and a non-owner with their own valid token are denied. For a focused rerun use:

   ~~~bash
   python -m pytest -q -k 'smoke_crud or csrf_valid_token_still_checks_owner'
   ~~~

3. Fill in the [security evidence worksheet](../worksheets/security-evidence.md). Record status, test or route, why it supports the claim, and one residual limit. Mark work from a recovery checkpoint accordingly.

4. If you implemented Exercise 14, run `python -m pytest -q` for 25 tests. **EXTENSION** Add one test for a clearly stated regression, for example a nonexistent user ID in a protected route, if it covers a different case from the supplied tests.

## 6. Verify

Read the first failing assertion and compare the actual with the expected. Check that you are in the intended checkpoint and have applied the full edit, then rerun a small `-k` selection. A scaffold failure is expected for controls that have not been completed. The catch-up checkpoint includes the timed core. Every tested database is under pytest's temporary directory.

## 7. REFERENCE complete relevant implementation

For a standalone repeatable check the command can target `tests/test_security.py::test_csrf_valid_token_still_checks_owner`. Its fixture registers and logs in Alice and Bob, issues Bob a real token, sends a state-change request and verifies Alice still has her note.

## 8. REFERENCE reuse in other projects

Write a small evidence table containing the claim, scenario, observation and gaps. Repeat the meaningful checks after changing key, dependency, identity or deployment settings.

## 9. REFERENCE mistakes, limitations and evaluation

Test coverage is always a sample. A test client does not establish TLS, proxy privacy or container controls. Which confidence claim would you downgrade if only happy-path CRUD passed?

## 10. Implementation checklist and further reading

- Core test summary recorded, manual checks named, limitation and one next verification identified.
- Save a short observation in the [worksheet](../worksheets/security-evidence.md).
- [pytest temporary test directories](https://docs.pytest.org/en/stable/how-to/tmp_path.html)
