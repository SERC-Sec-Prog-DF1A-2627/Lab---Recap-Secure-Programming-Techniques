"""Show a fixed log event and generic error using only a Flask test client."""

from flask import Flask

app = Flask(__name__)


@app.get("/available")
def available():
    return "ok"


@app.get("/unavailable")
def unavailable():
    raise RuntimeError("Synthetic private diagnostic")


@app.errorhandler(RuntimeError)
def failure(_error):
    app.logger.error("security_event=example_failure")
    return "The request could not be completed.", 500


with app.test_client() as client:
    assert client.get("/available").status_code == 200
    result = client.get("/unavailable")
    assert result.status_code == 500
    assert b"Synthetic private diagnostic" not in result.data
    print("200 and generic 500 observed.")
