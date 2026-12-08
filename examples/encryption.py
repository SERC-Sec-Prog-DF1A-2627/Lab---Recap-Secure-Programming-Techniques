"""Fernet encrypts Unicode text and verifies token integrity on read."""

from cryptography.fernet import Fernet, InvalidToken

fernet = Fernet(Fernet.generate_key())
message = "Fictional café note."
token = fernet.encrypt(message.encode("utf-8"))
assert message.encode("utf-8") not in token
assert fernet.decrypt(token).decode("utf-8") == message
try:
    Fernet(Fernet.generate_key()).decrypt(token)
except InvalidToken:
    print("Round-trip passed. A different key was rejected.")
else:
    raise AssertionError("An unrelated key decrypted the token")
