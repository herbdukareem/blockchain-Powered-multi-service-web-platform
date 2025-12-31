"""Simple route planning for transport requests.

This module provides a ``Router`` class that can plan a route
between an origin and destination.  In a real implementation this
would integrate with a mapping service; here it returns a simple
string representation for demonstration purposes.
"""

from __future__ import annotations

class Router:
    """Plan routes between locations."""

    def plan_route(self, origin: str, destination: str) -> str:
        """Return a representation of the route.

        Args:
            origin: Starting point.
            destination: End point.

        Returns:
            A string describing the route.  For example, "A -> B".
        """
        return f"{origin} -> {destination}"