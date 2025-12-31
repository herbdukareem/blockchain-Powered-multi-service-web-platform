"""Consensus mechanisms for the blockchain.

In a distributed blockchain network, consensus algorithms ensure that
all nodes agree on the state of the ledger.  This module defines a
basic ``Consensus`` class that can be extended to implement
different strategies (Proof of Work, Proof of Authority, etc.).

The default implementation accepts any new block as soon as it
appears; no validation beyond the internal chain integrity checks
performed by ``Blockchain.is_chain_valid`` is applied.  For a real
deployment one should implement voting or cryptographic consensus
protocols here.
"""

from __future__ import annotations

from typing import Any


class Consensus:
    """A trivial consensus algorithm.

    The default consensus simply approves any new block.  It can be
    replaced by more sophisticated algorithms depending on the
    deployment context.
    """

    def validate_block(self, block: Any) -> bool:
        """Validate a new block.

        Always returns ``True`` in the default implementation.  Override
        this method to introduce custom block validation logic.
        """
        return True