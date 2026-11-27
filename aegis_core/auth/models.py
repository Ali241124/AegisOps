"""Pydantic models for AegisOps authentication."""
from typing import Optional
from pydantic import BaseModel


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int  # seconds


class TokenData(BaseModel):
    username: Optional[str] = None
    role: Optional[str] = None


class UserCreate(BaseModel):
    username: str
    password: str
    role: str = "operator"   # roles: admin | operator | viewer


class UserResponse(BaseModel):
    username: str
    role: str
    disabled: bool = False


class UserInDB(UserResponse):
    hashed_password: str
