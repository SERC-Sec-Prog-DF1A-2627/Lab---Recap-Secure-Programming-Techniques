# Secure programming quick reference

| Requirement | Implementation pattern | Exercise |
|---|---|---|
| Understand the request path | Trace route, template and bound values | [01 Get to know SecureNotes](exercises/01-getting-started.md) |
| Validate field semantics | Return a field error from shared server helpers | [02 Validate inputs on the server](exercises/02-input-validation.md) |
| Keep values separate from SQL syntax | Bind SQLite parameters on every variable query | [03 Bind SQLite query values](exercises/03-sql-injection-prevention.md) |
| Keep text inert in HTML | Use contextual escaping and remove trust overrides | [04 Render note text with Jinja escaping](exercises/04-cross-site-scripting-prevention.md) |
| Store password verification material | Use salted Argon2id records and library verification | [05 Store Argon2id password records](exercises/05-password-hashing.md) |
| Establish the account identity | Normalise the identifier and verify with a generic failure | [06 Authenticate without disclosing account details](exercises/06-authentication.md) |
| Recognise later requests | Clear pre-login state, set profile-specific cookie flags and expire | [07 Establish and clear a signed session](exercises/07-session-management.md) |
| Restrict access per note | Scope data operations by authenticated owner ID | [08 Enforce note ownership on each route](exercises/08-authorisation.md) |
| Confirm form request origin | Require session-bound form token for unsafe methods | [09 Verify a CSRF token on every POST form](exercises/09-csrf-protection.md) |
| Keep failure responses safe | Return deliberate HTTP status and stable text | [10 Return useful errors without internal details](exercises/10-error-handling.md) |
| Collect operational evidence | Emit fixed event labels without sensitive values | [11 Log useful security events safely](exercises/11-security-logging.md) |
| Protect note contents at rest | Encrypt on write and decrypt after owner check | [12 Encrypt note content at rest](exercises/12-data-encryption.md) |
| Validate configuration | Load independent keys and plan for rotation and loss | [13 Validate and preserve separate runtime keys](exercises/13-secrets-and-key-management.md) |
| Constrain browser behaviour | Apply response headers consistent with content and form wiring | [14 Add browser security response headers](exercises/14-security-headers.md) |
| Verify behaviour | Run targeted tests and describe remaining limits | [15 Verify the controls and explain the evidence](exercises/15-security-verification.md) |

[Small runnable examples](examples/README.md) contain isolated versions of several techniques. The exercise walkthroughs show integration in the main app.
