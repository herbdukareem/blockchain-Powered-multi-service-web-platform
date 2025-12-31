"""Smart contract for service booking.

This contract encapsulates booking creation, confirmation and
cancellation.  It relies on scheduling and reservation helpers in
``modules.booking.scheduler`` and ``modules.booking.reservations`` to
manage time slots and booking states.  Each change to a booking is
recorded as a transaction on the blockchain.
"""

from __future__ import annotations

from typing import Dict

from ..transaction import Transaction
from ..blockchain import Blockchain
from ...modules.booking import scheduler, reservations


class BookingContract:
    """Contract for creating and managing bookings."""

    def __init__(self, blockchain: Blockchain) -> None:
        self.blockchain = blockchain
        # Use reservation manager from modules.booking
        self.reservation_mgr = reservations.ReservationManager()
        self.scheduler = scheduler.Scheduler()

    def create_booking(self, service: str, user: str, time_slot: str) -> str:
        """Create a new booking request.

        Args:
            service: Service name (e.g. haircut).
            user: User identifier.
            time_slot: Desired time slot string.

        Returns:
            booking_id: Unique identifier for the booking.
        """
        # Validate and reserve the time slot
        # Use the scheduler to ensure no two bookings occupy the same slot
        if not self.scheduler.is_available(service, time_slot):
            raise ValueError(
                f"Time slot {time_slot} is unavailable for {service}"
            )
        # Reserve the slot before creating the booking so that subsequent
        # calls will detect the conflict.  If an exception occurs after
        # reservation but before creation, the slot may remain reserved; for
        # this simple demo we assume success after this point.
        self.scheduler.reserve(service, time_slot)
        booking_id = self.reservation_mgr.create(service, user, time_slot)
        payload = {
            "booking_id": booking_id,
            "service": service,
            "user": user,
            "time_slot": time_slot,
            "status": "pending",
        }
        tx = Transaction(tx_type="booking", payload=payload, sender=user)
        self.blockchain.add_transaction(tx)
        return booking_id

    def confirm_booking(self, booking_id: str, provider: str) -> None:
        """Confirm a pending booking and record on chain."""
        booking = self.reservation_mgr.get(booking_id)
        if booking["status"] != "pending":
            raise ValueError("Only pending bookings can be confirmed")
        self.reservation_mgr.update_status(booking_id, "confirmed")
        payload = {"booking_id": booking_id, "status": "confirmed", "provider": provider}
        tx = Transaction(tx_type="booking_update", payload=payload, sender=provider)
        self.blockchain.add_transaction(tx)

    def cancel_booking(self, booking_id: str, user: str) -> None:
        """Cancel an existing booking and record on chain."""
        booking = self.reservation_mgr.get(booking_id)
        # Free the reserved time slot so it can be booked again
        service = booking["service"]
        time_slot = booking["time_slot"]
        try:
            # It is safe to free even if the slot wasn't reserved; scheduler
            # will ignore unknown slots.
            self.scheduler.free(service, time_slot)
        except Exception:
            pass
        # Mark as cancelled
        self.reservation_mgr.update_status(booking_id, "cancelled")
        payload = {
            "booking_id": booking_id,
            "status": "cancelled",
            "user": user,
        }
        tx = Transaction(tx_type="booking_update", payload=payload, sender=user)
        self.blockchain.add_transaction(tx)