"""Transport request management.

The ``TransportManager`` manages the lifecycle of ride requests.  It
assigns unique identifiers, tracks current status and stores
associated data such as origin, destination and assigned driver.
"""

from __future__ import annotations

from typing import Dict


class TransportManager:
    """Manage transport requests from creation to completion."""

    def __init__(self) -> None:
        self._requests: Dict[str, Dict[str, str]] = {}
        self._counter = 0

    def create_request(self, origin: str, destination: str, user: str) -> str:
        """Create a new transport request.

        Returns:
            request_id: Unique ID for the transport request.
        """
        self._counter += 1
        request_id = f"T{self._counter:06d}"
        self._requests[request_id] = {
            "origin": origin,
            "destination": destination,
            "user": user,
            "status": "requested",
        }
        return request_id

    def assign(self, request_id: str, driver: str) -> None:
        """Assign a driver to a transport request."""
        req = self._requests.get(request_id)
        if req is None:
            raise KeyError(f"Request {request_id} not found")
        if req["status"] != "requested":
            raise ValueError(f"Cannot assign driver for {request_id} in status {req['status']}")
        req["status"] = "assigned"
        req["driver"] = driver

    def complete(self, request_id: str) -> None:
        """Mark a transport request as completed."""
        req = self._requests.get(request_id)
        if req is None:
            raise KeyError(f"Request {request_id} not found")
        if req["status"] != "assigned":
            raise ValueError(f"Cannot complete {request_id} in status {req['status']}")
        req["status"] = "completed"

    @property
    def requests(self) -> Dict[str, Dict[str, str]]:
        """Get all transport requests."""
        return self._requests