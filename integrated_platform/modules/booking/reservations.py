"""Reservation management for the booking service.

This module provides a ``ReservationManager`` class that creates
unique booking identifiers, stores booking data and updates booking
statuses.  It works together with the scheduler to avoid double
bookings.
"""

from __future__ import annotations

from typing import Dict


class ReservationManager:
    """Manage reservations for services."""

    def __init__(self) -> None:
        self._bookings: Dict[str, Dict[str, str]] = {}
        self._counter = 0

    def create(self, service: str, user: str, time_slot: str) -> str:
        """Create a new reservation and return its ID."""
        self._counter += 1
        booking_id = f"B{self._counter:06d}"
        self._bookings[booking_id] = {
            "service": service,
            "user": user,
            "time_slot": time_slot,
            "status": "pending",
        }
        return booking_id

    def update_status(self, booking_id: str, status: str) -> None:
        """Update the status of a booking."""
        booking = self._bookings.get(booking_id)
        if booking is None:
            raise KeyError(f"Booking {booking_id} not found")
        booking["status"] = status

    def get(self, booking_id: str) -> Dict[str, str]:
        """Retrieve a booking record."""
        booking = self._bookings.get(booking_id)
        if booking is None:
            raise KeyError(f"Booking {booking_id} not found")
        return booking

    @property
    def bookings(self) -> Dict[str, Dict[str, str]]:
        """Get all bookings."""
        return self._bookings