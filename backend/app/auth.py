from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from .core.config import get_settings
from .models.domain import RefreshSession, Role, User
from .security import (
    AuthenticatedUser,
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    hash_refresh_token,
    verify_password,
)


@dataclass
class IdentityUser:
    id: UUID
    email: str
    password_hash: str
    permissions: set[str] = field(default_factory=set)
    clinic_id: UUID | None = None
    is_active: bool = True


@dataclass
class RefreshRecord:
    user_id: UUID
    expires_at: datetime
    revoked_at: datetime | None = None
    replaced_by: UUID | None = None


class IdentityStore:
    """Provider boundary shared by demo and database-backed identity stores."""

    async def get_user_by_email(self, email: str) -> IdentityUser | None:
        raise NotImplementedError

    async def get_user(self, user_id: UUID) -> IdentityUser | None:
        raise NotImplementedError

    async def save_refresh(self, token: str, user_id: UUID, expires_at: datetime) -> None:
        raise NotImplementedError

    async def rotate_refresh(self, token: str, new_token: str, new_expires_at: datetime) -> IdentityUser | None:
        raise NotImplementedError

    async def revoke_refresh(self, token: str) -> None:
        raise NotImplementedError


class InMemoryIdentityStore(IdentityStore):
    def __init__(self, users: list[IdentityUser] | None = None):
        self.users = {user.email: user for user in users or []}
        self.by_id = {user.id: user for user in users or []}
        self.refresh: dict[str, RefreshRecord] = {}

    async def get_user_by_email(self, email: str) -> IdentityUser | None:
        return self.users.get(email.casefold())

    async def get_user(self, user_id: UUID) -> IdentityUser | None:
        return self.by_id.get(user_id)

    async def save_refresh(self, token: str, user_id: UUID, expires_at: datetime) -> None:
        self.refresh[hash_refresh_token(token)] = RefreshRecord(user_id, expires_at)

    async def rotate_refresh(self, token: str, new_token: str, new_expires_at: datetime) -> IdentityUser | None:
        record = self.refresh.get(hash_refresh_token(token))
        now = datetime.now(timezone.utc)
        if record is None or record.revoked_at is not None or record.expires_at <= now:
            return None
        record.revoked_at = now
        record.replaced_by = uuid4()
        await self.save_refresh(new_token, record.user_id, new_expires_at)
        return await self.get_user(record.user_id)

    async def revoke_refresh(self, token: str) -> None:
        record = self.refresh.get(hash_refresh_token(token))
        if record and record.revoked_at is None:
            record.revoked_at = datetime.now(timezone.utc)


class SQLAlchemyIdentityStore(IdentityStore):
    """Identity store backed by the clinic PostgreSQL database."""

    def __init__(self, session: AsyncSession):
        self.session = session

    @staticmethod
    def _to_identity_user(user: User) -> IdentityUser:
        permissions = {
            permission.name
            for role in user.roles
            for permission in role.permissions
        }
        return IdentityUser(
            id=user.id,
            email=user.email,
            password_hash=user.password_hash,
            permissions=permissions,
            clinic_id=user.clinic_id,
            is_active=user.is_active,
        )

    @staticmethod
    def _user_query():
        return select(User).options(
            selectinload(User.roles).selectinload(Role.permissions),
        )

    async def get_user_by_email(self, email: str) -> IdentityUser | None:
        result = await self.session.execute(
            self._user_query().where(User.email == email.casefold())
        )
        user = result.scalar_one_or_none()
        return self._to_identity_user(user) if user else None

    async def get_user(self, user_id: UUID) -> IdentityUser | None:
        result = await self.session.execute(self._user_query().where(User.id == user_id))
        user = result.scalar_one_or_none()
        return self._to_identity_user(user) if user else None

    async def save_refresh(self, token: str, user_id: UUID, expires_at: datetime) -> None:
        self.session.add(
            RefreshSession(
                id=uuid4(),
                user_id=user_id,
                token_hash=hash_refresh_token(token),
                expires_at=expires_at,
            )
        )
        await self.session.commit()

    async def rotate_refresh(self, token: str, new_token: str, new_expires_at: datetime) -> IdentityUser | None:
        now = datetime.now(timezone.utc)
        result = await self.session.execute(
            select(RefreshSession)
            .where(RefreshSession.token_hash == hash_refresh_token(token))
            .with_for_update()
        )
        current = result.scalar_one_or_none()
        if current is None or current.revoked_at is not None or current.expires_at <= now:
            await self.session.rollback()
            return None

        replacement = RefreshSession(
            id=uuid4(),
            user_id=current.user_id,
            token_hash=hash_refresh_token(new_token),
            expires_at=new_expires_at,
        )
        self.session.add(replacement)
        # The self-referencing FK must point to an already inserted row.
        await self.session.flush()
        current.revoked_at = now
        current.replaced_by_id = replacement.id
        await self.session.commit()
        return await self.get_user(current.user_id)

    async def revoke_refresh(self, token: str) -> None:
        result = await self.session.execute(
            select(RefreshSession)
            .where(RefreshSession.token_hash == hash_refresh_token(token))
            .with_for_update()
        )
        session = result.scalar_one_or_none()
        if session is not None and session.revoked_at is None:
            session.revoked_at = datetime.now(timezone.utc)
            await self.session.commit()


def issue_tokens(user: IdentityUser) -> tuple[str, str, datetime]:
    settings = get_settings()
    access = create_access_token(user.id, user.permissions)
    refresh, _ = create_refresh_token(user.id)
    return access, refresh, datetime.now(timezone.utc) + timedelta(days=settings.refresh_token_days)


async def authenticate(store: IdentityStore, email: str, password: str) -> tuple[IdentityUser, str, str, datetime] | None:
    user = await store.get_user_by_email(email.casefold())
    if user is None or not user.is_active or not verify_password(password, user.password_hash):
        return None
    access, refresh, expires_at = issue_tokens(user)
    await store.save_refresh(refresh, user.id, expires_at)
    return user, access, refresh, expires_at


async def current_user_from_access(store: IdentityStore, token: str) -> AuthenticatedUser:
    payload = decode_token(token, "access")
    try:
        user_id = UUID(payload["sub"])
    except (KeyError, ValueError) as exc:
        raise ValueError("Invalid subject") from exc
    user = await store.get_user(user_id)
    if user is None or not user.is_active:
        from fastapi import HTTPException, status
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User inactive or not found")
    return AuthenticatedUser(user.id, user.permissions, user.clinic_id)
