"""Scheduling logic for service bookings.

The scheduler ensures that time slots for a given service are not
double booked.  It maintains a set of reserved time slots for
each service and provides methods to check availability and to
reserve or free time slots.
"""

from __future__ import annotations

from typing import Dict, Set


class Scheduler:
    """Simple scheduler for booking time slots."""

    def __init__(self) -> None:
        # Map service -> set of reserved time slots
        self._reserved: Dict[str, Set[str]] = {}

    def is_available(self, service: str, time_slot: str) -> bool:
        """Return True if the time slot is free for the given service."""
        return time_slot not in self._reserved.get(service, set())

    def reserve(self, service: str, time_slot: str) -> None:
        """Reserve a time slot for the service."""
        slots = self._reserved.setdefault(service, set())
        if time_slot in slots:
            raise ValueError(f"Time slot {time_slot} already reserved for {service}")
        slots.add(time_slot)

    def free(self, service: str, time_slot: str) -> None:
        """Free a reserved time slot."""
        slots = self._reserved.get(service)
        if slots and time_slot in slots:
            slots.remove(time_slot)