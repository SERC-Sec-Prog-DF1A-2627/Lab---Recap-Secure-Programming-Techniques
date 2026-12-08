"""The local and private HTTPS profiles use the same externally supplied keys."""

import base64
import binascii
import os
import re

from cryptography.fernet import Fernet


def load_keys():
    # TODO 13: validate both environment values and verify separation.
    signing_key = os.environ.get("SECURENOTES_SESSION_KEY", "")
    data_key = os.environ.get("SECURENOTES_FERNET_KEY", "")
    if not signing_key or not data_key:
        raise RuntimeError("Set SECURENOTES_SESSION_KEY and SECURENOTES_FERNET_KEY.")
    return signing_key, data_key


def runtime_config(default_database):
    signing_key, data_key = load_keys()
    origin = os.environ.get("SECURENOTES_ORIGIN", "")
    hosts = ["localhost", "127.0.0.1"]
    if origin:
        if not re.fullmatch(r"https://[a-z0-9][a-z0-9.-]*[a-z0-9]", origin):
            raise RuntimeError("Set SECURENOTES_ORIGIN to the exact HTTPS origin.")
        hosts.append(origin.removeprefix("https://"))
    return {
        "SECRET_KEY": signing_key,
        "FERNET_KEY": data_key,
        "DATABASE": os.environ.get("SECURENOTES_DB", str(default_database)),
        "PUBLIC_ORIGIN": origin,
        "TRUSTED_HOSTS": hosts,
    }
