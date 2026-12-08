# Runnable reference examples

Activate the Python 3.14 environment from the repository root, then run each example using `python examples/FILE.py`. Each uses fictional data, an in-memory database or Flask's test client. None reaches the lab database or prints keys, password hashes or session values.

| File | Observation |
|---|---|
| [validation.py](validation.py) | One identifier is accepted. Empty, out-of-pattern and wrong-type input fail. |
| [sqlite_binding.py](sqlite_binding.py) | An apostrophe round-trips as data. |
| [hashing.py](hashing.py) | Two salts lead to different records, and the verifier distinguishes the right and wrong password. |
| [csrf_session.py](csrf_session.py) | A genuine session-bound token changes the response from 400 to 200 for the simulated save. |
| [errors_logging.py](errors_logging.py) | The browser-facing 500 remains generic and a fixed event is logged. |
| [encryption.py](encryption.py) | An authorised round-trip succeeds and another key is refused. |
| [key_loading.py](key_loading.py) | Missing and malformed settings fail early and two separate values are generated for distinct roles. |
