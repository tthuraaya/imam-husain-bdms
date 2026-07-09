"""
Authentication & Role-Based Access Control (RBAC)
--------------------------------------------------
Handles password hashing, JWT issuing/verification, and FastAPI
dependencies used to protect role-specific endpoints.
"""
import os
import datetime
from typing import Optional, List

import jwt
from fastapi import Header, HTTPException
from passlib.context import CryptContext

# In production, set this via an environment variable instead of the fallback.
SECRET_KEY = os.environ.get("BDMS_JWT_SECRET", "al-husain-bdms-dev-secret-change-me")
ALGORITHM = "HS256"
TOKEN_EXPIRY_HOURS = 12

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(plain_password: str) -> str:
    return pwd_context.hash(plain_password)


def verify_password(plain_password: str, password_hash: str) -> bool:
    try:
        return pwd_context.verify(plain_password, password_hash)
    except Exception:
        return False


def create_access_token(user_id: int, name: str, email: str, role: str) -> str:
    payload = {
        "sub": str(user_id),
        "name": name,
        "email": email,
        "role": role,
        "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=TOKEN_EXPIRY_HOURS),
        "iat": datetime.datetime.utcnow(),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def decode_access_token(token: str) -> dict:
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Session expired, please log in again.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid authentication token.")


def get_current_user(authorization: Optional[str] = Header(None)) -> dict:
    """FastAPI dependency: extracts & validates the bearer token, returns claims."""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or malformed Authorization header.")
    token = authorization.split(" ", 1)[1]
    claims = decode_access_token(token)
    return {
        "user_id": int(claims["sub"]),
        "name": claims.get("name"),
        "email": claims.get("email"),
        "role": claims.get("role"),
    }


def require_roles(allowed_roles: List[str]):
    """Returns a FastAPI dependency that only allows the given roles through."""
    def dependency(authorization: Optional[str] = Header(None)) -> dict:
        user = get_current_user(authorization)
        if user["role"] not in allowed_roles:
            raise HTTPException(status_code=403, detail="You do not have permission to perform this action.")
        return user
    return dependency
