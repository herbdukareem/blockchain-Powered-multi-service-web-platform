"""Blockchain core package.

This package defines the building blocks for the in‑memory blockchain
used by the integrated platform.  It provides classes for
transactions and blocks as well as a simple blockchain container.  A
trivial consensus mechanism is also defined for demonstration
purposes.
"""

from .transaction import Transaction  # noqa: F401
from .blockchain import Blockchain   # noqa: F401
from .consensus import Consensus     # noqa: F401