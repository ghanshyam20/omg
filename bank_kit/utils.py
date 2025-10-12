from __future__ import annotations
import hashlib
import os

def hash_password(password: str, salt: bytes | None = None) -> tuple[str, str]:
    """Return (salt_hex, hash_hex) using sha256. ( I  use this only for learning but din prouductuin there is different scene; production ko lagi hoina.)"""
    if salt is None:
        salt = os.urandom(16)
    if isinstance(salt, str):
        salt = bytes.fromhex(salt)
    h = hashlib.sha256(salt + password.encode('utf-8')).hexdigest()
    return salt.hex(), h

def check_password(password: str, salt_hex: str, hash_hex: str) -> bool:
    _, h = hash_password(password, salt_hex)
    return h == hash_hex
