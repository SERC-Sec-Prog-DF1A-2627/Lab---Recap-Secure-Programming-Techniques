"""Argon2id verifies a fictional password without displaying any hash."""

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

hasher = PasswordHasher()
password = "Fictional practice phrase."
left = hasher.hash(password)
right = hasher.hash(password)
assert left.startswith("$argon2id$") and left != right
assert hasher.verify(left, password)
try:
    hasher.verify(left, "Different fictional phrase.")
except VerifyMismatchError:
    print("Different salts, successful match, wrong password rejected.")
else:
    raise AssertionError("A wrong password was accepted")
