"""Domain‑specific smart contracts.

This subpackage contains simple Python implementations of smart
contracts for the integrated platform.  Each contract encapsulates
business logic for a particular service domain and uses the
underlying blockchain to record immutable transactions.
"""

from .file_sharing import FileSharingContract  # noqa: F401
from .booking import BookingContract          # noqa: F401
from .transport import TransportContract      # noqa: F401