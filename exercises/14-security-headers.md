# Exercise 14 · Add browser security response headers

**EXTENSION · 8 minutes**. Use Python 3.14 in the Block 1 Codespace with fictional data. This is outside the 120-minute schedule. **Starting checkpoint** `before-14`. The [Codespace setup](../README.md#start-in-codespaces) explains first launch.

## 1. Introduction and objectives

Add a small Flask response header policy consistent with the supplied HTML templates. This optional exercise sits outside the timed core.

## 2. Background and security concepts

Headers tell the browser how to handle a response. Content Security Policy (CSP) restricts resource loading, form submission and framing. `nosniff` asks browsers to use declared media types for relevant resources. `X-Frame-Options: DENY` is a compatible framing safeguard for older clients. `Referrer-Policy: same-origin` limits the referrer to same-origin requests and supports the lab's same-origin form checks. HSTS is a policy for an HTTPS host. Configure it at the service edge when you control the domain and HTTP-to-HTTPS behaviour.

## 3. Understand the existing code

`prevent_browser_caching()` already sets `Cache-Control: no-store` for dynamic responses. The CSS lives in `static/style.css`. The templates use no inline script. The new hook belongs alongside the cache hook in `create_app`.

### If you are catching up

Stop any running server with **Ctrl+C** in its terminal. From the student repository root with `.venv` active, run the commands below. They create a new ignored practice folder. Your current source, keys and database stay in place. If the folder exists, add `--name second-try` and enter the matching directory. Use the same terminal so Python remains active.

~~~bash
python scripts/checkpoint.py 14
cd .lab/checkpoints/before-14
python scripts/new-keys.py
~~~

For browser work, run `python scripts/lab.py seed` if you need the two fictional accounts. Restart with `bash scripts/run-local.sh` and open port 8000 only when its visibility is **Private**. Use the files below in this folder. Capture your individual evidence or copy reviewed source edits back into your Git working tree. Keep the practice folder and its secrets out of Git.

## 4. Identify the weakness

Without this header policy the browser has fewer constraints on framing and resource loads. Browser defaults and application escaping still matter.

## 5. EXTENSION implementation walkthrough

### Step 1. Edit `app.py`

Replace the TODO below prevent_browser_caching inside create_app.

Starting code. Keep the indentation and the surrounding Python as shown.

~~~python
    # TODO 14: add response security headers here.
~~~

Completed code for this step.

~~~python
    @app.after_request
    def add_security_headers(response):
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; object-src 'none'; base-uri 'none'; "
            "frame-ancestors 'none'; form-action 'self'"
        )
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "same-origin"
        return response
~~~

The after-request hook adds response headers on normal and handled error responses. The policy allows the supplied same-origin stylesheet and forms, blocks framing, and limits referrers to the same origin. The edge operator decides HSTS for its HTTPS domain.

### Check the edits before restarting

Save all files. A quiet syntax check should return to the prompt.

~~~bash
python -m compileall -q app.py
~~~

If there is an indentation or syntax error, compare that function with the completed code. Restart Flask before a browser check. Use the activated virtual environment for pytest.


## 6. Verify

Restart Flask and inspect the response on the loopback port.

~~~bash
curl -sSI http://127.0.0.1:8000/login | awk 'BEGIN {IGNORECASE=1} /content-security-policy|x-content-type-options|x-frame-options|referrer-policy|cache-control/ {print}'
python -m pytest -q -k headers
~~~

Expect CSP with `frame-ancestors 'none'`, `nosniff`, `DENY`, `same-origin` and `no-store`. Load the page in a browser so you can confirm CSS and same-origin forms still work. Review **Console** if a CSP blocks an expected resource.

## 7. REFERENCE complete relevant implementation

See the complete response hook in this exercise. The policy allows same-origin defaults and adds explicit directives for embedded objects, base URLs, frames and form actions. The app leaves HSTS to the edge provider in this lab. See the completed tutor reference to compare headers on allowed and handled error responses.

The completed snippets in step 5 are literal edits at this checkpoint. They show the exact function or section needed at this stage. The lecturer's separate solution archive contains the full secured application.

## 8. REFERENCE reuse in other projects

Inventory source origins and form destinations first. Prefer restrictive defaults and narrow additions. Test actual user pages with deployed headers. Use report-only rollout and monitoring where an existing site might have hidden dependencies.

## 9. REFERENCE mistakes, limitations and evaluation

CSP is a secondary layer. It does not enforce ownership or guarantee that each content sink is safe. What evidence would justify adding one trusted third-party asset origin to the policy?

## 10. Implementation checklist and further reading

- CSP matches templates, framing and sniffing headers present, referrer policy checked, HSTS decision documented.
- Save a short observation in the [worksheet](../worksheets/security-evidence.md).
- [Flask security headers](https://flask.palletsprojects.com/en/stable/web-security/#security-headers) · [OWASP HTTP Headers](https://cheatsheetseries.owasp.org/cheatsheets/HTTP_Headers_Cheat_Sheet.html)
