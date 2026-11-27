"""AegisOps Authentication Router — /auth/* endpoints.

Endpoints:
  POST /auth/token        — Login with username/password → JWT
  POST /auth/register     — Create a new user (admin only)
  GET  /auth/me           — Current user info
  GET  /auth/users        — List all users (admin only)
"""
from datetime import timedelta
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

from aegis_core.auth.models import Token, UserCreate, UserResponse
from aegis_core.auth.security import create_access_token, ACCESS_TOKEN_EXPIRE_MINUTES
from aegis_core.auth.user_store import user_store
from aegis_core.auth.dependencies import require_auth, require_role
from aegis_core.auth.models import UserInDB
from typing import Optional

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/token", response_model=Token, summary="Login — get a JWT access token")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    """
    Authenticate with username + password (OAuth2 Password Flow).
    Returns a Bearer JWT valid for `AEGIS_JWT_EXPIRE_MINUTES` minutes (default 60).
    """
    user = user_store.authenticate(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = create_access_token(
        data={"sub": user.username, "role": user.role},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    )
    return Token(
        access_token=token,
        token_type="bearer",
        expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user (admin only)",
)
async def register(
    payload: UserCreate,
    _admin=Depends(require_role("admin")),
):
    if user_store.get_user(payload.username):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"User '{payload.username}' already exists",
        )
    user = user_store.create_user(payload.username, payload.password, payload.role)
    return UserResponse(username=user.username, role=user.role, disabled=user.disabled)


@router.get("/me", response_model=UserResponse, summary="Current user info")
async def me(current_user: Optional[UserInDB] = Depends(require_auth)):
    if current_user is None:
        # Auth disabled — return anonymous info
        return UserResponse(username="anonymous", role="admin", disabled=False)
    return UserResponse(
        username=current_user.username,
        role=current_user.role,
        disabled=current_user.disabled,
    )


@router.get("/users", summary="List all users (admin only)")
async def list_users(_admin=Depends(require_role("admin"))):
    return {"users": user_store.all_users()}
