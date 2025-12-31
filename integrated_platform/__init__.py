"""Top-level package for the integrated blockchain platform.

This package exposes the primary classes and functions needed to use the
integrated platform.  It aggregates the blockchain core, domain‑specific
smart contracts and web API under a single namespace so that users can
import them conveniently.  For example::

    from integrated_platform import Blockchain, FileSharingContract

    chain = Blockchain()
    file_contract = FileSharingContract(chain)

The package also defines the version number for distribution metadata.

Note:
    A proper ``__init__.py`` file is required to treat ``integrated_platform``
    as a Python package.  Without this file, commands like
    ``python -m integrated_platform.main`` will fail with
    ``ModuleNotFoundError``.  Ensure that this file is present at the root
    of the package before distributing or running the project.
"""

from __future__ import annotations

__all__ = [
    "Blockchain",
    "Transaction",
    "FileSharingContract",
    "BookingContract",
    "TransportContract",
]

# Re‑export core classes for convenience
from .blockchain.blockchain import Blockchain  # noqa: F401,E402
from .blockchain.transaction import Transaction  # noqa: F401,E402
from .blockchain.smart_contracts.file_sharing import (  # noqa: F401,E402
    FileSharingContract,
)
from .blockchain.smart_contracts.booking import BookingContract  # noqa: F401,E402
from .blockchain.smart_contracts.transport import (  # noqa: F401,E402
    TransportContract,
)

# Define a version for packaging; update as appropriate.
__version__ = "0.1.0"