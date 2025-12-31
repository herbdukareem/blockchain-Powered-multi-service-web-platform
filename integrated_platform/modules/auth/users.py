"""User management with password hashing and authentication."""

from __future__ import annotations

import hashlib
import secrets
from typing import Dict, Optional
from datetime import datetime


class UserManager:
    """Manage user registration, authentication, and sessions."""

    def __init__(self) -> None:
        self._users: Dict[str, Dict[str, str]] = {}
        self._sessions: Dict[str, str] = {}  # session_token -> username

    def register(self, username: str, password: str, full_name: str, role: str = "consumer") -> bool:
        """Register a new user.
        
        Args:
            username: Unique username
            password: Plain text password (will be hashed)
            full_name: User's full name
            role: User role (consumer, provider, admin)
            
        Returns:
            True if registration successful, False if username exists
        """
        if username in self._users:
            return False
        
        # Generate salt and hash password
        salt = secrets.token_hex(16)
        password_hash = self._hash_password(password, salt)
        
        self._users[username] = {
            "password_hash": password_hash,
            "salt": salt,
            "full_name": full_name,
            "role": role,
            "created_at": datetime.now().isoformat()
        }
        
        return True

    def authenticate(self, username: str, password: str) -> Optional[str]:
        """Authenticate user and create session.
        
        Args:
            username: Username
            password: Plain text password
            
        Returns:
            Session token if successful, None otherwise
        """
        user = self._users.get(username)
        if not user:
            return None
        
        # Verify password
        password_hash = self._hash_password(password, user["salt"])
        if password_hash != user["password_hash"]:
            return None
        
        # Create session token
        session_token = secrets.token_urlsafe(32)
        self._sessions[session_token] = username
        
        return session_token

    def get_user_from_session(self, session_token: str) -> Optional[Dict[str, str]]:
        """Get user info from session token.
        
        Args:
            session_token: Session token
            
        Returns:
            User info dict or None if session invalid
        """
        username = self._sessions.get(session_token)
        if not username:
            return None
        
        user = self._users.get(username)
        if not user:
            return None
        
        return {
            "username": username,
            "full_name": user["full_name"],
            "role": user["role"],
            "created_at": user["created_at"]
        }

    def logout(self, session_token: str) -> None:
        """Logout user by removing session.
        
        Args:
            session_token: Session token to invalidate
        """
        if session_token in self._sessions:
            del self._sessions[session_token]

    def get_user(self, username: str) -> Optional[Dict[str, str]]:
        """Get user info by username.
        
        Args:
            username: Username
            
        Returns:
            User info dict (without password) or None
        """
        user = self._users.get(username)
        if not user:
            return None
        
        return {
            "username": username,
            "full_name": user["full_name"],
            "role": user["role"],
            "created_at": user["created_at"]
        }

    def list_users(self) -> list[Dict[str, str]]:
        """List all users (without passwords).
        
        Returns:
            List of user info dicts
        """
        return [
            {
                "username": username,
                "full_name": user["full_name"],
                "role": user["role"],
                "created_at": user["created_at"]
            }
            for username, user in self._users.items()
        ]

    @staticmethod
    def _hash_password(password: str, salt: str) -> str:
        """Hash password with salt using SHA-256.
        
        Args:
            password: Plain text password
            salt: Salt string
            
        Returns:
            Hexadecimal hash string
        """
        return hashlib.sha256(f"{password}{salt}".encode()).hexdigest()

    @property
    def users(self) -> Dict[str, Dict[str, str]]:
        """Get all users (for admin purposes)."""
        return self._users

