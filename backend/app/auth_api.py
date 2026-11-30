from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from .auth import InMemoryIdentityStore, IdentityStore, SQLAlchemyIdentityStore, authenticate, current_user_from_access
from .core.config import get_settings
from .db.session import get_db_session
from .security import AuthenticatedUser
from pydantic import BaseModel, ConfigDict, Field, field_validator

router = APIRouter(prefix="/auth", tags=["auth"])


class LoginRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    email: str = Field(min_length=3, max_length=320)
    password: str = Field(min_length=1, max_length=256)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        value = value.strip().casefold()
        if "@" not in value or value.startswith("@") or value.endswith("@"):
            raise ValueError("Invalid email")
        return value


class RefreshRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    refresh_token: str = Field(min_length=20, max_length=4096)


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class MeResponse(BaseModel):
    id: UUID
    permissions: list[str]
    clinic_id: UUID | None = None


_demo_identity_store = InMemoryIdentityStore()


def build_identity_store(session: AsyncSession, *, demo_mode: bool, auth_backend: str) -> IdentityStore:
    """Select the identity provider; memory is explicitly demo-only."""
    if demo_mode:
        return _demo_identity_store
    if auth_backend != "database":
        raise HTTPException(status_code=503, detail="Database identity store is required")
    return SQLAlchemyIdentityStore(session)


def get_identity_store(
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> IdentityStore:
    settings = get_settings()
    return build_identity_store(
        session,
        demo_mode=settings.demo_mode,
        auth_backend=settings.auth_backend,
    )


def bearer_token(authorization: Annotated[str | None, Header()] = None) -> str:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required")
    return authorization[7:].strip()


async def current_user(
    token: Annotated[str, Depends(bearer_token)],
    store: Annotated[IdentityStore, Depends(get_identity_store)],
) -> AuthenticatedUser:
    return await current_user_from_access(store, token)


async def get_domain_scope(
    authorization: Annotated[str | None, Header()] = None,
    store: Annotated[IdentityStore, Depends(get_identity_store)] = None,
) -> AuthenticatedUser | None:
    """Return the authenticated clinic scope for domain APIs.

    Demo mode intentionally keeps the public in-memory fixtures unauthenticated.
    Every non-demo request must instead provide a valid access token whose user
    carries a clinic scope.
    """
    if get_settings().demo_mode:
        return None
    token = bearer_token(authorization)
    return await current_user_from_access(store, token)


def require_domain_permission(*required: str):
    async def dependency(
        scope: Annotated[AuthenticatedUser | None, Depends(get_domain_scope)],
    ) -> AuthenticatedUser | None:
        if scope is None:
            return None
        if scope.clinic_id is None or ("*" not in scope.permissions and not set(required).issubset(scope.permissions)):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Permission denied")
        return scope

    return dependency


def require_auth_permissions(*required: str):
    async def dependency(user: Annotated[AuthenticatedUser, Depends(current_user)]) -> AuthenticatedUser:
        if "*" not in user.permissions and not set(required).issubset(user.permissions):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Permission denied")
        return user

    return dependency


@router.post("/login", response_model=TokenResponse)
async def login(payload: LoginRequest, store: Annotated[IdentityStore, Depends(get_identity_store)]) -> TokenResponse:
    result = await authenticate(store, payload.email, payload.password)
    if result is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    _, access, refresh, _ = result
    return TokenResponse(access_token=access, refresh_token=refresh)


@router.post("/refresh", response_model=TokenResponse)
async def refresh(payload: RefreshRequest, store: Annotated[IdentityStore, Depends(get_identity_store)]) -> TokenResponse:
    # Validate the signed token before touching the session store.
    from .security import decode_token, create_access_token, create_refresh_token
    from datetime import datetime, timedelta, timezone
    claims = decode_token(payload.refresh_token, "refresh")
    try:
        user_id = UUID(claims["sub"])
    except (KeyError, ValueError) as exc:
        raise HTTPException(status_code=401, detail="Invalid refresh token") from exc
    user = await store.get_user(user_id)
    if user is None or not user.is_active:
        raise HTTPException(status_code=401, detail="User inactive or not found")
    new_refresh, _ = create_refresh_token(user.id)
    settings = get_settings()
    new_expiry = datetime.now(timezone.utc) + timedelta(days=settings.refresh_token_days)
    rotated_user = await store.rotate_refresh(payload.refresh_token, new_refresh, new_expiry)
    if rotated_user is None:
        raise HTTPException(status_code=401, detail="Refresh session is invalid or already rotated")
    return TokenResponse(access_token=create_access_token(user.id, user.permissions), refresh_token=new_refresh)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(payload: RefreshRequest, store: Annotated[IdentityStore, Depends(get_identity_store)]) -> None:
    await store.revoke_refresh(payload.refresh_token)


@router.get("/me", response_model=MeResponse)
async def me(user: Annotated[AuthenticatedUser, Depends(current_user)]) -> MeResponse:
    return MeResponse(id=user.id, permissions=sorted(user.permissions), clinic_id=user.clinic_id)


@router.get("/rbac/patients-read", dependencies=[Depends(require_auth_permissions("patients:read"))])
async def rbac_patients_read() -> dict[str, str]:
    return {"status": "authorized"}
