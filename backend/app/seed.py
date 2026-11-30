"""Idempotent identity seed for a new clinic environment.

All administrator credentials are read from environment-backed settings. This
module never contains a default password or a real person’s information.
Run with: ``python -m app.seed`` from the backend directory.
"""
from __future__ import annotations

import asyncio
from uuid import uuid4

from sqlalchemy import select

from .core.config import get_settings
from .db.session import SessionLocal
from .models.domain import Clinic, Permission, Role, User, role_permissions, user_roles
from .security import hash_password

ROLE_PERMISSIONS: dict[str, tuple[str, ...]] = {
    "super_admin": ("*",),
    "owner": (
        "patients:read", "patients:write", "doctors:read", "appointments:read", "appointments:write",
        "finance:read", "finance:write", "users:read", "users:write", "content:write",
    ),
    "administrator": ("patients:read", "patients:write", "doctors:read", "appointments:read", "appointments:write"),
    "dentist": ("patients:read", "medical:read", "medical:write", "doctors:read", "appointments:read"),
    "accountant": ("finance:read", "finance:write"),
    "marketing_manager": ("content:read", "content:write"),
}


async def seed_identity() -> None:
    settings = get_settings()
    if not settings.seed_admin_email or not settings.seed_admin_password:
        raise RuntimeError(
            "Set CLINIC_SEED_ADMIN_EMAIL and CLINIC_SEED_ADMIN_PASSWORD before running the seed"
        )
    if settings.demo_mode:
        raise RuntimeError("Identity seed is disabled in demo mode")

    async with SessionLocal() as session:
        clinic = await session.scalar(select(Clinic).order_by(Clinic.created_at).limit(1))
        if clinic is None:
            clinic = Clinic(id=uuid4(), name=settings.seed_clinic_name)
            session.add(clinic)
            await session.flush()

        permissions: dict[str, Permission] = {}
        for permission_name in sorted({name for names in ROLE_PERMISSIONS.values() for name in names}):
            permission = await session.scalar(select(Permission).where(Permission.name == permission_name))
            if permission is None:
                permission = Permission(id=uuid4(), name=permission_name)
                session.add(permission)
            permissions[permission_name] = permission
        await session.flush()

        roles: dict[str, Role] = {}
        for role_name, permission_names in ROLE_PERMISSIONS.items():
            role = await session.scalar(select(Role).where(Role.name == role_name))
            if role is None:
                role = Role(id=uuid4(), name=role_name)
                session.add(role)
                await session.flush()
            existing_permission_ids = set(
                await session.scalars(
                    select(role_permissions.c.permission_id).where(
                        role_permissions.c.role_id == role.id
                    )
                )
            )
            for permission_name in permission_names:
                permission_id = permissions[permission_name].id
                if permission_id not in existing_permission_ids:
                    await session.execute(
                        role_permissions.insert().values(
                            role_id=role.id,
                            permission_id=permission_id,
                        )
                    )
            roles[role_name] = role

        email = settings.seed_admin_email.strip().casefold()
        admin = await session.scalar(select(User).where(User.email == email))
        if admin is None:
            admin = User(
                id=uuid4(),
                clinic_id=clinic.id,
                email=email,
                password_hash=hash_password(settings.seed_admin_password.get_secret_value()),
                is_active=True,
            )
            session.add(admin)
            await session.flush()
        elif admin.clinic_id != clinic.id:
            raise RuntimeError("Seed admin already exists in a different clinic")
        has_super_admin = await session.scalar(
            select(user_roles.c.role_id).where(
                user_roles.c.user_id == admin.id,
                user_roles.c.role_id == roles["super_admin"].id,
            )
        )
        if has_super_admin is None:
            await session.execute(
                user_roles.insert().values(
                    user_id=admin.id,
                    role_id=roles["super_admin"].id,
                )
            )
        await session.commit()


if __name__ == "__main__":
    asyncio.run(seed_identity())
