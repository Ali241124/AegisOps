"""In-memory user store with a seeded admin account.

For production: replace with SQLAlchemy UserModel table.
The store is a module-level singleton so it persists across requests
within the same process (identical behaviour to a DB in test mode).
"""
from typing import Dict, Optional
from aegis_core.auth.models import UserInDB
from aegis_core.auth.security import hash_password, verify_password


class UserStore:
    """Thread-safe in-memory user registry."""

    def __init__(self):
        self._users: Dict[str, UserInDB] = {}
        # Seed a default admin so the platform is usable on first boot
        self._seed_defaults()

    def _seed_defaults(self):
        self.create_user("admin",    "aegisops-admin",    role="admin")
        self.create_user("operator", "aegisops-operator", role="operator")
        self.create_user("viewer",   "aegisops-viewer",   role="viewer")

    # ── CRUD ──────────────────────────────────────────────────────────────────
    def create_user(self, username: str, password: str, role: str = "operator") -> UserInDB:
        user = UserInDB(
            username=username,
            role=role,
            disabled=False,
            hashed_password=hash_password(password),
        )
        self._users[username] = user
        return user

    def get_user(self, username: str) -> Optional[UserInDB]:
        return self._users.get(username)

    def authenticate(self, username: str, password: str) -> Optional[UserInDB]:
        user = self.get_user(username)
        if not user:
            return None
        if user.disabled:
            return None
        if not verify_password(password, user.hashed_password):
            return None
        return user

    def all_users(self):
        return [
            {"username": u.username, "role": u.role, "disabled": u.disabled}
            for u in self._users.values()
        ]


# Global singleton
user_store = UserStore()
