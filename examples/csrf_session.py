"""Demonstrate a session-bound CSRF token using a local Flask test client."""

import re
import secrets

from flask import Flask, render_template_string, request, session
from flask_wtf.csrf import CSRFProtect

app = Flask(__name__)
app.secret_key = secrets.token_hex(32)
CSRFProtect(app)


@app.route("/bookmark", methods=["GET", "POST"])
def bookmark():
    if request.method == "POST":
        session["saved"] = True
        return "Saved", 200
    return render_template_string(
        '<form method="post"><input type="hidden" name="csrf_token" value="{{ csrf_token() }}">'
        '<button>Save</button></form>'
    )


with app.test_client() as client:
    page = client.get("/bookmark").data
    token = re.search(rb'name="csrf_token" value="([^"]+)"', page).group(1).decode("ascii")
    assert client.post("/bookmark").status_code == 400
    assert client.post("/bookmark", data={"csrf_token": token}).status_code == 200
    with client.session_transaction() as state:
        assert state["saved"] is True
    print("Missing token: 400. Issued token with matching session: 200.")
