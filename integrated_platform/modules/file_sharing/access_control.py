"""Simple in‑memory access control list management.

The ``AccessControl`` class maintains a mapping from file IDs to
owners and permitted users.  It is used by the file sharing
contract to enforce read access policies.  In a real system this
would be enforced by smart contracts and cryptographic keys.
"""

from __future__ import annotations

from typing import Dict, List, Set


class AccessControl:
    """Manage access lists for files."""

    def __init__(self) -> None:
        # Map file ID -> {owner: str, users: set[str]}
        self._acls: Dict[str, Dict[str, any]] = {}

    def set_acl(self, file_id: str, owner: str, users: List[str]) -> None:
        """Define the owner and permitted users for a file."""
        self._acls[file_id] = {"owner": owner, "users": set(users)}

    def add_user(self, file_id: str, user: str) -> None:
        """Grant a user access to a file."""
        acl = self._acls.get(file_id)
        if not acl:
            raise KeyError(f"File {file_id} not found in ACL")
        acl["users"].add(user)

    def check_access(self, file_id: str, user: str) -> bool:
        """Return True if the user can access the file."""
        acl = self._acls.get(file_id)
        if not acl:
            return False
        return user == acl["owner"] or user in acl["users"]