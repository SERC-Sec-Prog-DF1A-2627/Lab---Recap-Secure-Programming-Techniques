"""Shape and length checks can be tested without an HTTP request."""

import re

NAME = re.compile(r"[a-z0-9_]{3,32}")


def valid_identifier(value):
    return isinstance(value, str) and NAME.fullmatch(value) is not None


for candidate in ("jo_lab", "", "jo's username", None):
    print(repr(candidate), valid_identifier(candidate))
