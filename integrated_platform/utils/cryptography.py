"""Cryptographic helpers.

Currently this module provides thin wrappers around Python's hashlib
to compute SHA‑256 hashes of strings and files.  Additional
cryptographic utilities can be added as needed.
"""

from __future__ import annotations

import hashlib
from typing import Any


def sha256_hex(data: str | bytes) -> str:
    """Compute the SHA‑256 hash of the given data and return a hex string."""
    h = hashlib.sha256()
    if isinstance(data, str):
        data = data.encode("utf‑8")
    h.update(data)
    return h.hexdigest()