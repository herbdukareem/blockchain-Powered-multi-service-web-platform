"""Off‑chain file storage functions.

These functions provide a minimal abstraction layer for storing
uploaded files outside the blockchain.  Files are saved into a
designated storage directory within the package and referenced by
their SHA‑256 hash.  Only the hash and metadata are recorded on
chain.
"""

from __future__ import annotations

import hashlib
import os
import shutil
from typing import Optional

from ...utils import cryptography

# Directory for storing files.  It is created relative to this module's
# location to keep the storage local to the package.  In a real
# deployment this might point to an external file system or an IPFS
# gateway.
_STORAGE_DIR = os.path.join(os.path.dirname(__file__), "_storage")
os.makedirs(_STORAGE_DIR, exist_ok=True)


def save_file(file_path: str) -> str:
    """Copy a file into the storage directory and return its hash.

    If a file with the same hash already exists, the copy is
    skipped.  The file name in the storage directory is the hash
    itself, ensuring uniqueness.

    Args:
        file_path: Path to an existing file to store.

    Returns:
        file_hash: The SHA‑256 hex digest of the file contents.
    """
    if not os.path.isfile(file_path):
        raise FileNotFoundError(file_path)
    # Compute hash
    file_hash = compute_hash(file_path)
    dest_path = os.path.join(_STORAGE_DIR, file_hash)
    if not os.path.exists(dest_path):
        shutil.copy2(file_path, dest_path)
    return file_hash


def compute_hash(file_path: str) -> str:
    """Return the SHA‑256 hex digest of a file."""
    h = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def basename(file_path: str) -> str:
    """Return the base name of a file path."""
    return os.path.basename(file_path)