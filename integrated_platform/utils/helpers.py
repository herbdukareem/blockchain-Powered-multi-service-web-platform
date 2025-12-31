"""Miscellaneous helper functions."""

from __future__ import annotations

import time


def generate_timestamp() -> float:
    """Return the current UNIX timestamp."""
    return time.time()