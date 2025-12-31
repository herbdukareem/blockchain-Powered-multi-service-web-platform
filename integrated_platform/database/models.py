"""Data models for the integrated platform.

These dataclasses represent the structures that could be persisted
to a database.  The current implementation uses only in‑memory
dictionaries, but these classes serve as a blueprint for future
persistence layers.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class FileMeta:
    file_id: str
    file_name: str
    file_hash: str
    owner: str
    permitted_users: List[str]
    timestamp: float


@dataclass
class BookingRecord:
    booking_id: str
    service: str
    user: str
    time_slot: str
    status: str
    provider: Optional[str] = None
    timestamp: float = field(default=0.0)


@dataclass
class TransportRecord:
    request_id: str
    origin: str
    destination: str
    user: str
    status: str
    driver: Optional[str] = None
    provider: Optional[str] = None
    timestamp: float = field(default=0.0)