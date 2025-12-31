"""Simple blockchain implementation for demonstrating
an integrated multi‑service platform.

This module defines classes to represent transactions,
blocks and a blockchain.  The goal of this implementation
is not to compete with production‑ready blockchains
(like Ethereum) but to provide a transparent, tamper‑evident
ledger for educational purposes.  Each operation within
the platform (file upload, booking or transport) is
recorded as a transaction on the chain.  Blocks are
created sequentially and linked via cryptographic hashes.

Note:
    This blockchain does not implement proof‑of‑work or
    consensus; the focus is on immutability and auditability
    rather than decentralisation.  For more advanced use
    cases one would integrate with a proper permissioned
    blockchain network such as Hyperledger Fabric or
    Ethereum.
"""

from __future__ import annotations

import hashlib
import json
import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


def compute_hash(data: str) -> str:
    """Return the SHA‑256 hash of the given string."""
    return hashlib.sha256(data.encode('utf‑8')).hexdigest()


@dataclass
class Transaction:
    """A record of an operation performed on the platform.

    Attributes:
        tx_type: A short string identifying the type of
            transaction (e.g. 'file', 'booking', 'transport').
        payload: A dictionary with arbitrary data relevant
            to the transaction type.
        sender: A string identifying the actor that initiated
            the transaction.  In a real system this would be
            an address or public key.
        timestamp: The UNIX timestamp when the transaction
            was created.
    """

    tx_type: str
    payload: Dict[str, Any]
    sender: str
    timestamp: float = field(default_factory=lambda: time.time())
    tx_id: str = field(init=False)

    def __post_init__(self) -> None:
        # Compute a deterministic transaction ID based on
        # content, sender and timestamp.  This acts as a
        # unique identifier and ensures immutability.
        tx_repr = json.dumps(
            {
                'type': self.tx_type,
                'payload': self.payload,
                'sender': self.sender,
                'timestamp': self.timestamp,
            },
            sort_keys=True,
        )
        self.tx_id = compute_hash(tx_repr)

    def to_dict(self) -> Dict[str, Any]:
        """Return a JSON‑serialisable representation."""
        return {
            'tx_id': self.tx_id,
            'type': self.tx_type,
            'payload': self.payload,
            'sender': self.sender,
            'timestamp': self.timestamp,
        }


@dataclass
class Block:
    """A single block in the blockchain.

    Attributes:
        index: Position of the block in the chain (0 for genesis).
        transactions: List of transactions included in this block.
        previous_hash: Hash of the previous block in the chain.
        timestamp: The UNIX timestamp when the block was created.
        nonce: A value used to alter the block hash.  Although
            proof‑of‑work is not implemented, the nonce is kept
            to illustrate where such mechanisms would be placed.
    """

    index: int
    transactions: List[Transaction]
    previous_hash: str
    timestamp: float = field(default_factory=lambda: time.time())
    nonce: int = 0
    block_hash: str = field(init=False)

    def __post_init__(self) -> None:
        self.block_hash = self.compute_block_hash()

    def compute_block_hash(self) -> str:
        """Compute the cryptographic hash of this block.

        The block hash is calculated from the block's index,
        the hashes of its transactions, the previous hash,
        the timestamp and the nonce.  If proof‑of‑work were
        implemented, the nonce would be incremented until the
        hash satisfied a given difficulty requirement.
        """
        block_data = {
            'index': self.index,
            'transactions': [tx.tx_id for tx in self.transactions],
            'previous_hash': self.previous_hash,
            'timestamp': self.timestamp,
            'nonce': self.nonce,
        }
        return compute_hash(json.dumps(block_data, sort_keys=True))

    def to_dict(self) -> Dict[str, Any]:
        """Return a JSON‑serialisable representation of the block."""
        return {
            'index': self.index,
            'transactions': [tx.to_dict() for tx in self.transactions],
            'previous_hash': self.previous_hash,
            'timestamp': self.timestamp,
            'nonce': self.nonce,
            'block_hash': self.block_hash,
        }


class Blockchain:
    """A simple blockchain to store a sequence of blocks.

    This implementation creates a new block for every set of
    pending transactions.  For simplicity the block is
    immediately appended without consensus.  Each block contains
    one or more transactions, depending on the configured
    max_transactions_per_block.
    """

    def __init__(self, max_transactions_per_block: int = 5) -> None:
        # Initialize chain with a genesis block
        self.chain: List[Block] = []
        self.pending_transactions: List[Transaction] = []
        self.max_transactions_per_block = max_transactions_per_block
        self.create_genesis_block()

    def create_genesis_block(self) -> None:
        """Create the first block in the chain (genesis)."""
        genesis_block = Block(index=0, transactions=[], previous_hash='0')
        self.chain.append(genesis_block)

    @property
    def last_block(self) -> Block:
        return self.chain[-1]

    def add_transaction(self, transaction: Transaction) -> None:
        """Add a transaction to the list of pending transactions.
        When enough transactions have accumulated, create a new block.
        """
        self.pending_transactions.append(transaction)
        # If threshold reached, mine a new block
        if len(self.pending_transactions) >= self.max_transactions_per_block:
            self.mine_pending_transactions()

    def mine_pending_transactions(self) -> Block:
        """Create a new block from pending transactions and append it.

        Returns the newly created block.
        """
        if not self.pending_transactions:
            raise ValueError("No pending transactions to mine")
        new_block = Block(
            index=len(self.chain),
            transactions=list(self.pending_transactions),
            previous_hash=self.last_block.block_hash,
        )
        self.chain.append(new_block)
        # Clear pending transactions
        self.pending_transactions = []
        return new_block

    def is_chain_valid(self) -> bool:
        """Verify the integrity of the blockchain.

        Checks that each block's hash is correct and that
        the previous_hash field matches the hash of the
        preceding block.
        """
        for i in range(1, len(self.chain)):
            current = self.chain[i]
            previous = self.chain[i - 1]
            # Verify block hash
            if current.block_hash != current.compute_block_hash():
                return False
            # Verify linkage
            if current.previous_hash != previous.block_hash:
                return False
        return True

    def to_dict(self) -> Dict[str, Any]:
        """Return the entire blockchain as a serialisable dict."""
        return {'chain': [block.to_dict() for block in self.chain]}

    def get_transactions_by_type(self, tx_type: str) -> List[Transaction]:
        """Return a list of transactions of the specified type."""
        txs: List[Transaction] = []
        for block in self.chain:
            for tx in block.transactions:
                if tx.tx_type == tx_type:
                    txs.append(tx)
        return txs
