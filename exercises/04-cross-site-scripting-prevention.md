# Exercise 04 · Render note text with Jinja escaping

**CORE · 5 minutes**. Use Python 3.14 in the Block 1 Codespace with fictional data. **Starting checkpoint** `before-04`. The [Codespace setup](../README.md#start-in-codespaces) explains first launch.

## 1. Introduction and objectives

Remove an unnecessary Jinja trust override. Confirm that angle brackets in a note remain visible text.

## 2. Background and security concepts

A browser parses HTML response text into elements. Encoding characters such as `<` to `&lt;` in an HTML text node makes them display as text. Flask enables Jinja's autoescaping for `.html` templates. The `safe` filter tells Jinja the value is trusted markup, so the location where that value is sourced now matters to browser safety.

## 3. Understand the existing code

`view_note()` obtains an owned row and passes its body into `view.html` as `content`. The training scaffold pre-escapes this value in the route and overrides autoescaping in the template. The edit form uses a normal Jinja substitution inside a textarea.

### If you are catching up

Stop any running server with **Ctrl+C** in its terminal. From the student repository root with `.venv` active, run the commands below. They create a new ignored practice folder. Your current source, keys and database stay in place. If the folder exists, add `--name second-try` and enter the matching directory. Use the same terminal so Python remains active.

~~~bash
python scripts/checkpoint.py 4
cd .lab/checkpoints/before-04
python scripts/new-keys.py
~~~

For browser work, run `python scripts/lab.py seed` if you need the two fictional accounts. Restart with `bash scripts/run-local.sh` and open port 8000 only when its visibility is **Private**. Use the files below in this folder. Capture your individual evidence or copy reviewed source edits back into your Git working tree. Keep the practice folder and its secrets out of Git.

## 4. Identify the weakness

The scaffold's browser output is deliberately inert, but the pre-escape and trust override are fragile. Another view could pass an ordinary string into the same template. Make the template responsible for HTML text encoding.

## 5. CORE implementation walkthrough

### Step 1. Edit `templates/view.html`

Replace the paragraph that displays the note body in view.html.

Starting code. Keep the indentation and the surrounding HTML as shown.

~~~html
<p class="note-content">{{ content | safe }}</p> {# TODO 04 #}
~~~

Completed code for this step.

~~~html
<p class="note-content">{{ content }}</p>
~~~

A .html template autoescapes ordinary strings in HTML text. The safe filter bypasses that protection.

### Step 2. Edit `app.py`

In view_note, replace the two lines and TODO after owned_note_or_404.

Starting code. Keep the indentation and the surrounding Python as shown.

~~~python
        # TODO 04: hand Jinja an ordinary string rather than pre-escaped markup.
        content = escape(security.content_for_display(note["content"]))
        return render_template("view.html", note=note, content=content)
~~~

Completed code for this step.

~~~python
        content = security.content_for_display(note["content"])
        return render_template("view.html", note=note, content=content)
~~~

The scaffold pre-escaped this one value to keep the starting example inert. Apply the template and route changes together so Jinja owns the normal output encoding.

### Step 3. Edit `app.py`

Remove the import of escape. Keep the Flask-WTF import.

Starting code. Keep the indentation and the surrounding Python as shown.

~~~python
from flask_wtf.csrf import CSRFProtect
from markupsafe import escape  # TODO 04: remove after restoring Jinja escaping.
~~~

Completed code for this step.

~~~python
from flask_wtf.csrf import CSRFProtect
~~~

The view no longer converts the text into pre-escaped Markup.

### Check the edits before restarting

Save all files. A quiet syntax check should return to the prompt.

~~~bash
python -m compileall -q app.py
~~~

If there is an indentation or syntax error, compare that function with the completed code. Restart Flask before a browser check. Use the activated virtual environment for pytest.


## 6. Verify

Make all three edits before restarting. Enter exactly `<em>Draft</em>` as the note body. The page should show the angle brackets as text without italic formatting. Use DevTools **Elements** to check there is no `em` element inside the paragraph. Run `python -m pytest -q -k html_literals`. Expect one pass.

## 7. REFERENCE complete relevant implementation

In `templates/view.html` the full note element is `<p class="note-content">{{ content }}</p>`. Elsewhere put attribute values in quotes. In `_fields.html` the rendered text previews round-trip without storing escaped entities in the database.

The completed snippets in step 5 are literal edits at this checkpoint. They show the exact function or section needed at this stage. To compare with the resulting files, use `python scripts/checkpoint.py 5` from the student repository root. The lecturer's separate solution archive contains the full secured application.

## 8. REFERENCE reuse in other projects

Choose encoding for the sink. HTML text, quoted HTML attributes, URL schemes, JSON embedded in HTML and JavaScript each have different rules. Prefer data attributes or a dedicated JSON serializer where appropriate. For links, allow intended schemes and hosts in addition to HTML escaping.

## 9. REFERENCE mistakes, limitations and evaluation

Autoescaping does not make an arbitrary URL safe. Why could an HTML-escaped value still be an inappropriate `href`? If rich text is a business requirement, consider a vetted HTML allowlist sanitiser and test the permitted elements.

## 10. Implementation checklist and further reading

- Safe override and pre-escape removed together, inert text visible, DOM and test agree.
- Save a short observation in the [worksheet](../worksheets/security-evidence.md).
- [Flask security considerations](https://flask.palletsprojects.com/en/stable/web-security/#cross-site-scripting-xss) · [Jinja HTML escaping](https://jinja.palletsprojects.com/en/stable/templates/#html-escaping)
