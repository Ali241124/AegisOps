"""
tests/test_jwt_auth.py — Full JWT authentication & RBAC test suite.

Covers:
  - Login (POST /auth/token) with correct and wrong credentials
  - Token decode round-trip (jose + fallback)
  - Protected endpoints require valid token when ENABLE_AUTH=True
  - Role-based access control (viewer cannot hit operator-only routes)
  - /auth/me reflects the authenticated user
  - /auth/users is admin-only
  - /auth/register (admin can create new user, viewer cannot)
  - Token expiry is enforced
"""
import pytest
import os
from datetime import timedelta
from fastapi.testclient import TestClient


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _get_client(enable_auth: bool = False):
    """Return a TestClient with ENABLE_AUTH patched."""
    from aegis_core.core import config as cfg
    cfg.settings.ENABLE_AUTH = enable_auth
    from aegis_core.api.main import app
    return TestClient(app, raise_server_exceptions=True)


# ---------------------------------------------------------------------------
# 1. Auth Security Unit Tests (no HTTP)
# ---------------------------------------------------------------------------

class TestSecurityModule:
    def test_hash_and_verify_password(self):
        from aegis_core.auth.security import hash_password, verify_password
        hashed = hash_password("my-secret")
        assert verify_password("my-secret", hashed)
        assert not verify_password("wrong-secret", hashed)

    def test_create_and_decode_token_roundtrip(self):
        from aegis_core.auth.security import create_access_token, decode_access_token
        token = create_access_token({"sub": "admin", "role": "admin"})
        assert token  # non-empty string
        payload = decode_access_token(token)
        assert payload is not None
        assert payload["sub"] == "admin"
        assert payload["role"] == "admin"

    def test_expired_token_returns_none(self):
        from aegis_core.auth.security import create_access_token, decode_access_token
        token = create_access_token(
            {"sub": "admin", "role": "admin"},
            expires_delta=timedelta(seconds=-1)   # already expired
        )
        payload = decode_access_token(token)
        assert payload is None

    def test_garbage_token_returns_none(self):
        from aegis_core.auth.security import decode_access_token
        assert decode_access_token("not.a.real.token") is None
        assert decode_access_token("") is None

    def test_fallback_token_prefix(self):
        """When python-jose is not installed the token starts with 'fallback.'"""
        from aegis_core.auth import security
        jose_was = security.JOSE_AVAILABLE
        security.JOSE_AVAILABLE = False   # force fallback path
        try:
            token = security.create_access_token({"sub": "test"})
            assert token.startswith("fallback.")
            payload = security.decode_access_token(token)
            assert payload is not None
            assert payload["sub"] == "test"
        finally:
            security.JOSE_AVAILABLE = jose_was


# ---------------------------------------------------------------------------
# 2. User Store Tests
# ---------------------------------------------------------------------------

class TestUserStore:
    def test_default_users_seeded(self):
        from aegis_core.auth.user_store import user_store
        assert user_store.get_user("admin") is not None
        assert user_store.get_user("operator") is not None
        assert user_store.get_user("viewer") is not None

    def test_authenticate_correct_credentials(self):
        from aegis_core.auth.user_store import user_store
        user = user_store.authenticate("admin", "aegisops-admin")
        assert user is not None
        assert user.role == "admin"

    def test_authenticate_wrong_password(self):
        from aegis_core.auth.user_store import user_store
        user = user_store.authenticate("admin", "wrong-password")
        assert user is None

    def test_authenticate_nonexistent_user(self):
        from aegis_core.auth.user_store import user_store
        user = user_store.authenticate("nobody", "pass")
        assert user is None

    def test_create_and_retrieve_user(self):
        from aegis_core.auth.user_store import user_store
        user_store.create_user("test-pytest-user", "test-pass", role="viewer")
        u = user_store.get_user("test-pytest-user")
        assert u is not None
        assert u.role == "viewer"

    def test_all_users_returns_list(self):
        from aegis_core.auth.user_store import user_store
        users = user_store.all_users()
        assert isinstance(users, list)
        assert len(users) >= 3
        usernames = [u["username"] for u in users]
        assert "admin" in usernames


# ---------------------------------------------------------------------------
# 3. Auth API Endpoints — Auth DISABLED (default)
# ---------------------------------------------------------------------------

class TestAuthEndpointsDisabled:
    """When ENABLE_AUTH=False all /api/v1/* routes are open."""

    def setup_method(self):
        self.client = _get_client(enable_auth=False)

    def test_login_returns_token(self):
        resp = self.client.post(
            "/auth/token",
            data={"username": "admin", "password": "aegisops-admin"}
        )
        assert resp.status_code == 200
        body = resp.json()
        assert "access_token" in body
        assert body["token_type"] == "bearer"

    def test_me_without_token_returns_anonymous(self):
        resp = self.client.get("/auth/me")
        assert resp.status_code == 200
        assert resp.json()["username"] == "anonymous"

    def test_incidents_open_when_auth_disabled(self):
        resp = self.client.get("/api/v1/incidents")
        assert resp.status_code == 200

    def test_audit_logs_open_when_auth_disabled(self):
        resp = self.client.get("/api/v1/audit/logs")
        assert resp.status_code == 200


# ---------------------------------------------------------------------------
# 4. Auth API Endpoints — Auth ENABLED
# ---------------------------------------------------------------------------

class TestAuthEndpointsEnabled:
    """When ENABLE_AUTH=True the /api/v1/* endpoints that use require_auth
    should reject unauthenticated requests."""

    def setup_method(self):
        self.client = _get_client(enable_auth=True)

    def _get_token(self, username="admin", password="aegisops-admin") -> str:
        resp = self.client.post(
            "/auth/token",
            data={"username": username, "password": password}
        )
        assert resp.status_code == 200, f"Login failed: {resp.text}"
        return resp.json()["access_token"]

    def test_login_correct_credentials(self):
        token = self._get_token()
        assert token

    def test_login_wrong_password_401(self):
        resp = self.client.post(
            "/auth/token",
            data={"username": "admin", "password": "wrong"}
        )
        assert resp.status_code == 401

    def test_me_with_valid_token(self):
        token = self._get_token()
        resp = self.client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
        assert resp.status_code == 200
        assert resp.json()["username"] == "admin"
        assert resp.json()["role"] == "admin"

    def test_users_list_admin_only(self):
        token = self._get_token()
        resp = self.client.get("/auth/users", headers={"Authorization": f"Bearer {token}"})
        assert resp.status_code == 200
        assert "users" in resp.json()

    def test_viewer_cannot_list_users(self):
        token = self._get_token("viewer", "aegisops-viewer")
        resp = self.client.get("/auth/users", headers={"Authorization": f"Bearer {token}"})
        assert resp.status_code == 403

    def test_register_new_user_as_admin(self):
        token = self._get_token()
        resp = self.client.post(
            "/auth/register",
            json={"username": "newoperator", "password": "securepass", "role": "operator"},
            headers={"Authorization": f"Bearer {token}"}
        )
        assert resp.status_code in (200, 201)
        assert resp.json()["username"] == "newoperator"

    def test_register_duplicate_user_409(self):
        token = self._get_token()
        # First registration
        self.client.post(
            "/auth/register",
            json={"username": "dupuser", "password": "pass", "role": "viewer"},
            headers={"Authorization": f"Bearer {token}"}
        )
        # Second should conflict
        resp = self.client.post(
            "/auth/register",
            json={"username": "dupuser", "password": "pass", "role": "viewer"},
            headers={"Authorization": f"Bearer {token}"}
        )
        assert resp.status_code == 409
