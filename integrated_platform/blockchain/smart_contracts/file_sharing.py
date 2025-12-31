"""Smart contract for secure file sharing.

This contract coordinates off‑chain file storage and on‑chain metadata
recording.  File content is stored using ``modules.file_sharing.storage``
and only a cryptographic hash plus owner/access information is
written to the blockchain.  Access control logic is managed by
``modules.file_sharing.access_control``.
"""

from __future__ import annotations

from typing import List

from ..transaction import Transaction
from ..blockchain import Blockchain
from ...modules.file_sharing import storage, access_control


class FileSharingContract:
    """Contract for handling file uploads and access rights."""

    def __init__(self, blockchain: Blockchain) -> None:
        self.blockchain = blockchain
        # In‑memory store of file metadata keyed by transaction ID
        self.files = {}
        self.acl = access_control.AccessControl()

    def upload_file(self, file_path: str, owner: str, permitted_users: List[str] | None = None) -> str:
        """Upload a file and record metadata on the blockchain.

        Args:
            file_path: Path to the file on local disk.
            owner: Identifier for the uploader.
            permitted_users: Optional list of other users who can access the file.

        Returns:
            file_id: The transaction ID associated with the file metadata.
        """
        if permitted_users is None:
            permitted_users = []
        # Store file off chain; compute hash
        file_hash = storage.save_file(file_path)
        # Record metadata transaction
        payload = {
            "file_name": storage.basename(file_path),
            "file_hash": file_hash,
            "owner": owner,
            "permitted_users": permitted_users,
        }
        tx = Transaction(tx_type="file", payload=payload, sender=owner)
        self.blockchain.add_transaction(tx)
        # Update in‑memory metadata and ACL
        self.files[tx.tx_id] = payload
        self.acl.set_acl(tx.tx_id, owner, permitted_users)
        return tx.tx_id

    def grant_access(self, file_id: str, user: str, granter: str) -> None:
        """Grant another user access to a previously uploaded file."""
        # Only the owner can grant access
        metadata = self.files.get(file_id)
        if metadata is None:
            raise KeyError(f"File {file_id} does not exist")
        if metadata["owner"] != granter:
            raise PermissionError("Only the owner can grant access")

        # Update permitted_users list in metadata
        if user not in metadata["permitted_users"]:
            metadata["permitted_users"].append(user)

        # Update ACL and record on chain
        self.acl.add_user(file_id, user)
        payload = {"file_id": file_id, "granted_to": user}
        tx = Transaction(tx_type="file_access", payload=payload, sender=granter)
        self.blockchain.add_transaction(tx)

    def has_access(self, file_id: str, user: str) -> bool:
        """Return True if the user is allowed to access the file."""
        return self.acl.check_access(file_id, user)