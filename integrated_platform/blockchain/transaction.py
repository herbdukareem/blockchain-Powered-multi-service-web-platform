"""Transaction representation for the blockchain.

Each transaction records an operation performed on the platform.  A
transaction has a type identifier, a payload dictionary carrying
domain‑specific data, the identifier of the sender, a timestamp and
a deterministic transaction ID computed from its contents.  The
transaction ID is used as a unique key and provides immutability by
linking the payload to its hash.
"""

from __future__ import annotations

import json
import time
from dataclasses import dataclass, field
from typing import Any, Dict

from ..utils import cryptography


@dataclass
class Transaction:
    """A blockchain transaction.

    Parameters:
        tx_type: A short string identifying the transaction type (e.g. "file",
            "booking" or "transport").
        payload: A dictionary containing domain data relevant to the
            transaction.  The structure of the payload depends on the
            transaction type.
        sender: Identifier of the actor that created the transaction.
        timestamp: UNIX timestamp when the transaction was created.  If not
            supplied, it is set to the current time.
    """

    tx_type: str
    payload: Dict[str, Any]
    sender: str
    timestamp: float = field(default_factory=lambda: time.time())
    tx_id: str = field(init=False)

    def __post_init__(self) -> None:
        # Compute a deterministic ID from the transaction contents.  Sorting
        # the keys ensures that the same payload always yields the same
        # transaction ID regardless of dictionary ordering.
        tx_repr = json.dumps(
            {
                "type": self.tx_type,
                "payload": self.payload,
                "sender": self.sender,
                "timestamp": self.timestamp,
            },
            sort_keys=True,
        )
        self.tx_id = cryptography.sha256_hex(tx_repr)

    def to_dict(self) -> Dict[str, Any]:
        """Return a JSON‑serialisable representation of the transaction."""
        return {
            "tx_id": self.tx_id,
            "type": self.tx_type,
            "payload": self.payload,
            "sender": self.sender,
            "timestamp": self.timestamp,
        }