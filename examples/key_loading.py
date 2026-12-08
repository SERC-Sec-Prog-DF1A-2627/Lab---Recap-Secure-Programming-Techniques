"""Validate injected values in a temporary environment without printing values."""

import os
import secrets
from unittest.mock import patch

from cryptography.fernet import Fernet


def load_session_key():
    key = os.environ.get("EXAMPLE_SESSION_KEY", "")
    try:
        if len(key) != 64 or len(bytes.fromhex(key)) != 32:
            raise ValueError
    except ValueError:
        raise RuntimeError("Set EXAMPLE_SESSION_KEY to 32 random bytes in hex.") from None
    return key


with patch.dict(os.environ, {}, clear=True):
    for setting in (None, "invalid", secrets.token_hex(32)):
        if setting is not None:
            os.environ["EXAMPLE_SESSION_KEY"] = setting
        try:
            load_session_key()
        except RuntimeError as error:
            print(error)
        else:
            Fernet(Fernet.generate_key())
            print("Session key accepted. A different Fernet key was generated.")
