"""FastAPI dependency injectors for JWT authentication.

Usage:
    from aegis_core.auth.dependencies import require_auth, require_role

    @app.get("/api/v1/incidents")
    def list_incidents(current_user = Depends(require_auth)):
        ...

    @app.post("/api/v1/chaos/inject")
    def inject_chaos(current_user = Depends(require_role("operator"))):
        ...

When settings.ENABLE_AUTH is False (default) every dependency is a no-op
so existing tests keep passing without headers.
"""
from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

from aegis_core.auth.models import UserInDB, TokenData
from aegis_core.auth.security import decode_access_token
from aegis_core.auth.user_store import user_store
from aegis_core.core.config import settings

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token", auto_error=False)


def _get_current_user_from_token(token: Optional[str]) -> Optional[UserInDB]:
    """Decode the JWT and return the matching UserInDB, or None on failure."""
    if not token:
        return None
    payload = decode_access_token(token)
    if payload is None:
        return None
    username: Optional[str] = payload.get("sub")
    if username is None:
        return None
    return user_store.get_user(username)


async def require_auth(token: Optional[str] = Depends(oauth2_scheme)) -> Optional[UserInDB]:
    """Dependency: requires a valid JWT when ENABLE_AUTH=True; no-op otherwise."""
    if not settings.ENABLE_AUTH:
        return None   # Auth disabled — allow all

    user = _get_current_user_from_token(token)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if user.disabled:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account disabled")
    return user


def require_role(minimum_role: str):
    """Dependency factory: requires auth AND a minimum role level.

    Role hierarchy: viewer < operator < admin
    """
    _hierarchy = {"viewer": 0, "operator": 1, "admin": 2}

    async def _checker(current_user: Optional[UserInDB] = Depends(require_auth)):
        if not settings.ENABLE_AUTH:
            return None   # Auth disabled
        if current_user is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
        user_level = _hierarchy.get(current_user.role, 0)
        required_level = _hierarchy.get(minimum_role, 999)
        if user_level < required_level:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role '{minimum_role}' required. Your role: '{current_user.role}'"
            )
        return current_user

    return _checker
