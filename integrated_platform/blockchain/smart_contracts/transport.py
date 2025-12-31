"""Smart contract for transport management.

This contract wraps transport operations such as creating a ride
request, assigning a vehicle/driver and marking a journey as
completed.  It delegates routing and management logic to the
``modules.transport`` package and records each state transition on
the blockchain.
"""

from __future__ import annotations

from typing import Dict

from ..transaction import Transaction
from ..blockchain import Blockchain
from ...modules.transport import management, routing


class TransportContract:
    """Contract for managing transport requests."""

    def __init__(self, blockchain: Blockchain) -> None:
        self.blockchain = blockchain
        self.manager = management.TransportManager()
        self.router = routing.Router()

    def create_request(self, origin: str, destination: str, user: str) -> str:
        """Create a transport request and record it on chain."""
        request_id = self.manager.create_request(origin, destination, user)
        route = self.router.plan_route(origin, destination)
        payload = {
            "request_id": request_id,
            "origin": origin,
            "destination": destination,
            "user": user,
            "status": "requested",
            "route": route,
        }
        tx = Transaction(tx_type="transport", payload=payload, sender=user)
        self.blockchain.add_transaction(tx)
        return request_id

    def assign_vehicle(self, request_id: str, driver: str, provider: str) -> None:
        """Assign a vehicle/driver to a request and record on chain."""
        self.manager.assign(request_id, driver)
        payload = {
            "request_id": request_id,
            "status": "assigned",
            "driver": driver,
            "provider": provider,
        }
        tx = Transaction(tx_type="transport_update", payload=payload, sender=provider)
        self.blockchain.add_transaction(tx)

    def complete_transport(self, request_id: str, provider: str) -> None:
        """Mark a transport as completed and record on chain."""
        self.manager.complete(request_id)
        payload = {
            "request_id": request_id,
            "status": "completed",
            "provider": provider,
        }
        tx = Transaction(tx_type="transport_update", payload=payload, sender=provider)
        self.blockchain.add_transaction(tx)