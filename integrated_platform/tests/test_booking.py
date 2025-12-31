"""Unit tests for the booking contract.

This test suite verifies the behaviour of the ``BookingContract`` class
implemented in ``integrated_platform.blockchain.smart_contracts.booking``.
The contract relies on the ``ReservationManager`` and ``Scheduler``
modules to enforce unique time slots and manage booking states.

The tests ensure that bookings can be created, confirmed and cancelled,
that the reservation manager records the correct status transitions,
and that invalid operations raise appropriate exceptions.
"""

from __future__ import annotations

import unittest

from integrated_platform.blockchain.blockchain import Blockchain
from integrated_platform.blockchain.smart_contracts.booking import BookingContract


class TestBookingContract(unittest.TestCase):
    """Tests for the BookingContract class."""

    def setUp(self) -> None:
        self.blockchain = Blockchain(max_transactions_per_block=10)
        self.contract = BookingContract(self.blockchain)

    def test_create_confirm_cancel(self) -> None:
        """Create a booking, confirm it, then cancel it."""
        # Create booking
        booking_id = self.contract.create_booking(
            service="haircut",
            user="alice",
            time_slot="2025-01-01 09:00",
        )
        # Booking should exist in reservation manager with status pending
        booking = self.contract.reservation_mgr.get(booking_id)
        self.assertEqual(booking["status"], "pending")
        # Confirm booking
        self.contract.confirm_booking(booking_id, provider="barber_1")
        booking = self.contract.reservation_mgr.get(booking_id)
        self.assertEqual(booking["status"], "confirmed")
        # Cancel booking
        self.contract.cancel_booking(booking_id, user="alice")
        booking = self.contract.reservation_mgr.get(booking_id)
        self.assertEqual(booking["status"], "cancelled")

    def test_double_booking_prevention(self) -> None:
        """Ensure the scheduler prevents double bookings for the same time slot."""
        # First booking reserves the slot
        booking_id1 = self.contract.create_booking(
            service="spa",
            user="bob",
            time_slot="2025-02-01 14:00",
        )
        # Attempt to book the same slot should raise ValueError
        with self.assertRaises(ValueError):
            self.contract.create_booking(
                service="spa",
                user="charlie",
                time_slot="2025-02-01 14:00",
            )
        # Free the slot by cancelling the first booking
        self.contract.cancel_booking(booking_id1, user="bob")
        # After cancellation, the scheduler should allow rebooking
        booking_id2 = self.contract.create_booking(
            service="spa",
            user="dana",
            time_slot="2025-02-01 14:00",
        )
        self.assertNotEqual(booking_id1, booking_id2)

    def test_invalid_confirm(self) -> None:
        """Attempting to confirm a non‑pending booking should raise."""
        booking_id = self.contract.create_booking(
            service="gym",
            user="ed",
            time_slot="2025-03-01 08:00",
        )
        # Confirm once
        self.contract.confirm_booking(booking_id, provider="trainer_1")
        # Second confirmation should fail because status is not pending
        with self.assertRaises(ValueError):
            self.contract.confirm_booking(booking_id, provider="trainer_2")

    def test_invalid_booking_id(self) -> None:
        """Using an unknown booking ID should raise KeyError."""
        with self.assertRaises(KeyError):
            self.contract.confirm_booking("B999999", provider="any")
        with self.assertRaises(KeyError):
            self.contract.cancel_booking("B999999", user="any")


if __name__ == "__main__":
    unittest.main()