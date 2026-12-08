# SecureNotes implementation checklist

| Exercise | Check before moving on | Evidence you can keep |
|---|---|---|
| 01 | Own Codespace, private port, debugger off, fictional note | Method, path and status |
| 02 | Registration/create/edit check blank, shape and length | One accepted input and one 400 |
| 03 | Placeholders and tuples in all variable CRUD queries | Ordinary apostrophe round-trip and test |
| 04 | Jinja HTML autoescaping restored | Literal brackets and HTML test |
| 05 | Argon2id verifier and fresh labelled data format | Hash prefix count only |
| 06 | Same username rules and generic failed login | Known/unknown both 401, allowed 303 |
| 07 | Cleared state, timed cookie, POST logout | Attribute names and redirect |
| 08 | Session-derived owner predicates guard reads and writes | Owner allowed and second user denied |
| 09 | Global CSRF and all six POST forms | Missing and invalid token statuses, owner check with valid token |
| 10 | Generic errors, explicit status and preserved Allow | Test status without response details |
| 11 | Fixed authentication, denial and unexpected event names | Event codes only |
| 12 | Fernet and distinct encrypted data format | No seeded phrase at rest and owner read/edit |
| 13 | Startup validates distinct keys, restart with stable keys | Missing-key result and readable note across restart |
| 14 | Optional compatible headers | Header names and policy |
| 15 | Review scoped evidence and limitations | Test summary and individual worksheet |
