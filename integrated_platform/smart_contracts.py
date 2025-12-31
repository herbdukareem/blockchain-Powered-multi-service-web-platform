"""Domain‑specific smart contract simulations.

This module defines high‑level contract classes that use the
Blockchain from `blockchain.py` to record operations for
file sharing, service booking and transport management.  The
contracts encapsulate simple business logic such as access
control or state transitions while delegating integrity and
auditability to the underlying blockchain.

In a real implementation these contracts would be deployed
to a permissioned blockchain network and executed by all
nodes.  Here we emulate the behaviour in Python for
demonstration purposes.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Set
import hashlib
import os
import time

from .blockchain import Blockchain, Transaction


def compute_file_hash(path: str) -> str:
    """Compute the SHA‑256 hash of a file located at `path`.

    Raises FileNotFoundError if the file does not exist.
    """
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(8192), b''):
            h.update(chunk)
    return h.hexdigest()


@dataclass
class FileSharingContract:
    """Simulates a file sharing smart contract on top of a blockchain."""
    blockchain: Blockchain
    # Store file metadata keyed by transaction ID
    files: Dict[str, Dict[str, Any]] = field(default_factory=dict)

    def upload_file(self, file_path: str, owner: str, permitted_users: List[str] | None = None) -> str:
        """Register a file upload.

        The file's SHA‑256 hash is computed and included in the
        transaction payload along with the file name, owner and
        initial access control list.  The file itself is not
        stored on chain; storing large binary data off‑chain is
        consistent with best practices (e.g. using IPFS).

        Args:
            file_path: Path to the file on the local filesystem.
            owner: Identifier of the user uploading the file.
            permitted_users: Optional list of other user IDs
                permitted to access the file.  These permissions
                can later be modified via `grant_access`.

        Returns:
            The transaction ID representing the file upload.
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(file_path)
        file_hash = compute_file_hash(file_path)
        if permitted_users is None:
            permitted_users = []
        payload = {
            'file_name': os.path.basename(file_path),
            'file_hash': file_hash,
            'owner': owner,
            'permitted_users': permitted_users,
        }
        tx = Transaction(tx_type='file', payload=payload, sender=owner)
        self.blockchain.add_transaction(tx)
        # Record metadata for easy retrieval
        self.files[tx.tx_id] = {
            'file_name': payload['file_name'],
            'owner': owner,
            'file_hash': file_hash,
            'permitted_users': set(permitted_users),
            'timestamp': tx.timestamp,
        }
        return tx.tx_id

    def grant_access(self, tx_id: str, user: str, granter: str) -> None:
        """Grant a user access to a previously uploaded file.

        A new transaction is recorded with the updated access control
        information.  The caller `granter` must be the owner of
        the file to authorise the change.
        """
        if tx_id not in self.files:
            raise KeyError(f"File with ID {tx_id} not found")
        metadata = self.files[tx_id]
        if granter != metadata['owner']:
            raise PermissionError("Only the owner can grant access")
        if user in metadata['permitted_users']:
            return
        # Update metadata off‑chain
        metadata['permitted_users'].add(user)
        # Record change on chain
        payload = {
            'file_id': tx_id,
            'granted_to': user,
        }
        tx = Transaction(tx_type='file_access', payload=payload, sender=granter)
        self.blockchain.add_transaction(tx)

    def has_access(self, tx_id: str, user: str) -> bool:
        """Check if a user has access to a file."""
        if tx_id not in self.files:
            return False
        metadata = self.files[tx_id]
        return user == metadata['owner'] or user in metadata['permitted_users']


@dataclass
class BookingContract:
    """Simulates a smart booking and scheduling contract."""
    blockchain: Blockchain
    bookings: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    booking_counter: int = 0

    def create_booking(self, service: str, user: str, time_slot: str) -> str:
        """Create a new booking request.

        Args:
            service: Name of the service (e.g. 'haircut').
            user: Identifier for the user making the booking.
            time_slot: A string representing the desired time slot.

        Returns:
            booking_id: A unique identifier for the booking.
        """
        self.booking_counter += 1
        booking_id = f"B{self.booking_counter:05d}"
        payload = {
            'booking_id': booking_id,
            'service': service,
            'user': user,
            'time_slot': time_slot,
            'status': 'pending',
        }
        tx = Transaction(tx_type='booking', payload=payload, sender=user)
        self.blockchain.add_transaction(tx)
        self.bookings[booking_id] = {
            'service': service,
            'user': user,
            'time_slot': time_slot,
            'status': 'pending',
            'timestamp': tx.timestamp,
        }
        return booking_id

    def confirm_booking(self, booking_id: str, provider: str) -> None:
        """Confirm a pending booking.

        The booking status is updated both off‑chain and on the
        blockchain.  Only bookings in 'pending' status can be
        confirmed.
        """
        if booking_id not in self.bookings:
            raise KeyError("Invalid booking ID")
        booking = self.bookings[booking_id]
        if booking['status'] != 'pending':
            raise ValueError("Booking must be pending to confirm")
        booking['status'] = 'confirmed'
        payload = {
            'booking_id': booking_id,
            'status': 'confirmed',
            'provider': provider,
        }
        tx = Transaction(tx_type='booking_update', payload=payload, sender=provider)
        self.blockchain.add_transaction(tx)

    def cancel_booking(self, booking_id: str, user: str) -> None:
        """Cancel an existing booking.

        Either the user or the provider could cancel; no strict
        enforcement is implemented here.  The state change is
        recorded on the blockchain.
        """
        if booking_id not in self.bookings:
            raise KeyError("Invalid booking ID")
        booking = self.bookings[booking_id]
        if booking['status'] == 'cancelled':
            return
        booking['status'] = 'cancelled'
        payload = {
            'booking_id': booking_id,
            'status': 'cancelled',
            'user': user,
        }
        tx = Transaction(tx_type='booking_update', payload=payload, sender=user)
        self.blockchain.add_transaction(tx)


@dataclass
class TransportContract:
    """Simulates a transport management smart contract."""
    blockchain: Blockchain
    transport_requests: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    request_counter: int = 0

    def create_request(self, origin: str, destination: str, user: str) -> str:
        """Create a new transport request.

        Args:
            origin: Pickup location.
            destination: Destination location.
            user: Identifier of the user making the request.

        Returns:
            request_id: Unique identifier for the transport request.
        """
        self.request_counter += 1
        request_id = f"T{self.request_counter:05d}"
        payload = {
            'request_id': request_id,
            'origin': origin,
            'destination': destination,
            'user': user,
            'status': 'requested',
        }
        tx = Transaction(tx_type='transport', payload=payload, sender=user)
        self.blockchain.add_transaction(tx)
        self.transport_requests[request_id] = {
            'origin': origin,
            'destination': destination,
            'user': user,
            'status': 'requested',
            'timestamp': tx.timestamp,
        }
        return request_id

    def assign_vehicle(self, request_id: str, driver: str, provider: str) -> None:
        """Assign a driver/vehicle to a transport request."""
        if request_id not in self.transport_requests:
            raise KeyError("Invalid request ID")
        request = self.transport_requests[request_id]
        if request['status'] != 'requested':
            raise ValueError("Request is not in a state that allows assignment")
        request['status'] = 'assigned'
        request['driver'] = driver
        payload = {
            'request_id': request_id,
            'status': 'assigned',
            'driver': driver,
            'provider': provider,
        }
        tx = Transaction(tx_type='transport_update', payload=payload, sender=provider)
        self.blockchain.add_transaction(tx)

    def complete_transport(self, request_id: str, provider: str) -> None:
        """Mark a transport request as completed."""
        if request_id not in self.transport_requests:
            raise KeyError("Invalid request ID")
        request = self.transport_requests[request_id]
        if request['status'] != 'assigned':
            raise ValueError("Transport must be assigned before completion")
        request['status'] = 'completed'
        payload = {
            'request_id': request_id,
            'status': 'completed',
            'provider': provider,
        }
        tx = Transaction(tx_type='transport_update', payload=payload, sender=provider)
        self.blockchain.add_transaction(tx)
