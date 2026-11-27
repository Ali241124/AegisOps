"""JWT creation, verification and password hashing for AegisOps.

Dependencies (graceful fallback when not installed):
  pip install python-jose[cryptography] passlib[bcrypt]
"""
import os
from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any

# -- Password Hashing ----------------------------------------------------------
try:
    from passlib.context import CryptContext
    _pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    PASSLIB_AVAILABLE = True
except ImportError:
    PASSLIB_AVAILABLE = False


def hash_password(plain: str) -> str:
    if PASSLIB_AVAILABLE:
        return _pwd_context.hash(plain)
    # Deterministic fallback (DO NOT use in production without passlib)
    import hashlib
    return "sha256:" + hashlib.sha256(plain.encode()).hexdigest()


def verify_password(plain: str, hashed: str) -> bool:
    if PASSLIB_AVAILABLE and not hashed.startswith("sha256:"):
        return _pwd_context.verify(plain, hashed)
    # Fallback comparison
    import hashlib
    return "sha256:" + hashlib.sha256(plain.encode()).hexdigest() == hashed


# -- JWT Token -----------------------------------------------------------------
try:
    from jose import JWTError, jwt as _jose_jwt
    JOSE_AVAILABLE = True
except ImportError:
    JOSE_AVAILABLE = False

SECRET_KEY: str = os.environ.get(
    "AEGIS_JWT_SECRET",
    "aegisops-super-secret-change-in-production-32chars!"
)
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.environ.get("AEGIS_JWT_EXPIRE_MINUTES", "60"))


def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    # Store expiry as unix float timestamp — works with both jose and fallback
    to_encode.update({"exp": expire.timestamp()})

    if JOSE_AVAILABLE:
        return _jose_jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    # Fallback: base64-encoded payload (NOT cryptographically signed — tests only)
    import base64, json
    payload_b64 = base64.urlsafe_b64encode(
        json.dumps(to_encode).encode()
    ).decode().rstrip("=")
    return f"fallback.{payload_b64}.sig"


def decode_access_token(token: str) -> Optional[Dict[str, Any]]:
    """Decode a JWT (or fallback token) and return the payload, or None if invalid/expired."""
    try:
        if JOSE_AVAILABLE and not token.startswith("fallback."):
            payload = _jose_jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            return payload
        # Fallback decode
        if token.startswith("fallback."):
            import base64, json
            parts = token.split(".")
            if len(parts) < 2:
                return None
            # Restore base64 padding
            b64 = parts[1] + "=" * (4 - len(parts[1]) % 4)
            payload = json.loads(base64.urlsafe_b64decode(b64))
            # Check expiry (stored as float unix timestamp)
            exp = payload.get("exp")
            if exp is not None and datetime.now(timezone.utc).timestamp() > float(exp):
                return None
            return payload
    except Exception:
        return None
    return None
