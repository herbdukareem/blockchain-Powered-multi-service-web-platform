"""Input validation helpers.

Provides simple validation functions for user inputs.  These helpers
raise informative exceptions if data is malformed.
"""

from __future__ import annotations

import re
from datetime import datetime


_TIME_SLOT_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}$")


def validate_time_slot(time_slot: str) -> None:
    """Validate a time slot string.

    Accepts strings in the format ``YYYY-MM-DD HH:MM``.  Raises
    ``ValueError`` if the format is incorrect.
    """
    if not _TIME_SLOT_PATTERN.match(time_slot):
        raise ValueError(
            f"Invalid time slot format: {time_slot}. Expected YYYY-MM-DD HH:MM"
        )
    try:
        datetime.strptime(time_slot, "%Y-%m-%d %H:%M")
    except Exception:
        raise ValueError(
            f"Time slot '{time_slot}' could not be parsed as a valid datetime"
        )