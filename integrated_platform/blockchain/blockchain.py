"""A simple blockchain implementation for the integrated platform.

The ``Blockchain`` class manages an ordered list of ``Block``
instances.  Each block contains one or more transactions and a hash
link to the previous block, ensuring tamper evidence.  For
demonstration purposes, the consensus mechanism is trivial and
immediate: as soon as a block is created it is appended to the chain
without proof‑of‑work or distributed agreement.  The ``Consensus``
class defined in ``consensus.py`` can be extended to implement
alternative consensus strategies.
"""

from __future__ import annotations

import json
import time
from dataclasses import dataclass, field
from typing import Any, List

from ..utils import cryptography
from .transaction import Transaction


@dataclass
class Block:
    """A block in the blockchain.

    Attributes:
        index: Zero‑based position of the block in the chain.  The genesis
            block has index 0.
        transactions: List of transactions included in this block.
        previous_hash: Hash of the previous block.  The genesis block uses
            '0' as the previous hash.
        timestamp: UNIX timestamp when the block was created.
        nonce: A number that can be adjusted to vary the block hash.  Not
            used in the default consensus but reserved for future work.
        block_hash: The computed hash of this block, set during
            initialisation.
    """

    index: int
    transactions: List[Transaction]
    previous_hash: str
    timestamp: float = field(default_factory=lambda: time.time())
    nonce: int = 0
    block_hash: str = field(init=False)

    def __post_init__(self) -> None:
        self.block_hash = self.compute_hash()

    def compute_hash(self) -> str:
        """Compute the SHA‑256 hash of the block's contents."""
        block_data = {
            "index": self.index,
            "transactions": [tx.tx_id for tx in self.transactions],
            "previous_hash": self.previous_hash,
            "timestamp": self.timestamp,
            "nonce": self.nonce,
        }
        return cryptography.sha256_hex(json.dumps(block_data, sort_keys=True))


class Blockchain:
    """A simple blockchain container.

    ``Blockchain`` collects pending transactions and writes them to
    blocks.  A new block is created when the number of pending
    transactions reaches ``max_transactions_per_block``.  The genesis
    block is created automatically on instantiation.
    """

    def __init__(self, max_transactions_per_block: int = 5) -> None:
        self.chain: List[Block] = []
        self.pending_transactions: List[Transaction] = []
        self.max_transactions_per_block = max_transactions_per_block
        self._create_genesis_block()

    def _create_genesis_block(self) -> None:
        """Create the first block in the chain."""
        genesis = Block(index=0, transactions=[], previous_hash="0")
        self.chain.append(genesis)

    @property
    def last_block(self) -> Block:
        return self.chain[-1]

    def add_transaction(self, tx: Transaction) -> None:
        """Add a transaction to the pending queue.

        When the pending queue reaches the maximum size, a new block
        is mined immediately.
        """
        self.pending_transactions.append(tx)
        if len(self.pending_transactions) >= self.max_transactions_per_block:
            self.mine_pending_transactions()

    def mine_pending_transactions(self) -> Block:
        """Create a new block from pending transactions.

        Returns the newly created block.
        """
        if not self.pending_transactions:
            raise ValueError("No pending transactions to mine.")
        block = Block(
            index=len(self.chain),
            transactions=list(self.pending_transactions),
            previous_hash=self.last_block.block_hash,
        )
        self.chain.append(block)
        self.pending_transactions.clear()
        return block

    def is_chain_valid(self) -> bool:
        """Verify the integrity of the blockchain.

        Checks that each block's hash matches its contents and that
        the previous_hash field points to the previous block's hash.
        """
        for i in range(1, len(self.chain)):
            current = self.chain[i]
            previous = self.chain[i - 1]
            # Validate hash
            if current.block_hash != current.compute_hash():
                return False
            # Validate previous hash linkage
            if current.previous_hash != previous.block_hash:
                return False
        return True