from __future__ import annotations

import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from typing import Annotated, Callable
from uuid import UUID, uuid4

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError
from fastapi import Depends, HTTPException, status

from .core.config import get_settings

_password_hasher = PasswordHasher()


def hash_password(password: str) -> str:
    if len(password) < 12:
        raise ValueError("Password must contain at least 12 characters")
    return _password_hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return _password_hasher.verify(password_hash, password)
    except (InvalidHashError, VerificationError, VerifyMismatchError):
        return False


def hash_refresh_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def _encode_token(subject: UUID, token_type: str, lifetime: timedelta, permissions: set[str]) -> tuple[str, str]:
    settings = get_settings()
    now = datetime.now(timezone.utc)
    jti = str(uuid4())
    payload = {
        "sub": str(subject),
        "type": token_type,
        "jti": jti,
        "iat": now,
        "exp": now + lifetime,
    }
    if token_type == "access":
        payload["permissions"] = sorted(permissions)
    return jwt.encode(payload, settings.secret_key.get_secret_value(), algorithm=settings.jwt_algorithm), jti


def create_access_token(subject: UUID, permissions: set[str]) -> str:
    settings = get_settings()
    token, _ = _encode_token(subject, "access", timedelta(minutes=settings.access_token_minutes), permissions)
    return token


def create_refresh_token(subject: UUID) -> tuple[str, str]:
    settings = get_settings()
    return _encode_token(subject, "refresh", timedelta(days=settings.refresh_token_days), set())


def decode_token(token: str, expected_type: str) -> dict:
    settings = get_settings()
    try:
        payload = jwt.decode(token, settings.secret_key.get_secret_value(), algorithms=[settings.jwt_algorithm])
    except jwt.PyJWTError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token") from exc
    if payload.get("type") != expected_type or not payload.get("sub") or not payload.get("jti"):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token type")
    return payload


class AuthenticatedUser:
    def __init__(self, user_id: UUID, permissions: set[str], clinic_id: UUID | None = None):
        self.id = user_id
        self.permissions = permissions
        self.clinic_id = clinic_id


def require_permissions(*required: str) -> Callable:
    async def dependency(current_user: Annotated[AuthenticatedUser, Depends(get_current_user)]) -> AuthenticatedUser:
        if "*" not in current_user.permissions and not set(required).issubset(current_user.permissions):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Permission denied")
        return current_user

    return dependency


async def get_current_user() -> AuthenticatedUser:
    # The endpoint layer overrides this dependency with a store-aware implementation.
    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required")


__all__ = [
    "AuthenticatedUser", "create_access_token", "create_refresh_token", "decode_token",
    "get_current_user", "hash_password", "hash_refresh_token", "require_permissions", "verify_password",
]
