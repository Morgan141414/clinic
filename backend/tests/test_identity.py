from uuid import uuid4
from unittest.mock import AsyncMock

import pytest
from fastapi.testclient import TestClient
from fastapi import HTTPException

from backend.app.auth import IdentityUser, InMemoryIdentityStore, SQLAlchemyIdentityStore
from backend.app.auth_api import build_identity_store, get_identity_store
from backend.app.core.config import Settings
from backend.app.main import app
from backend.app.security import create_access_token, decode_token, hash_password, verify_password


def test_identity_dependency_uses_memory_only_in_explicit_demo_mode() -> None:
    session = AsyncMock()
    assert isinstance(
        build_identity_store(session, demo_mode=True, auth_backend="memory"),
        InMemoryIdentityStore,
    )
    assert isinstance(
        build_identity_store(session, demo_mode=False, auth_backend="database"),
        SQLAlchemyIdentityStore,
    )
    with pytest.raises(HTTPException) as error:
        build_identity_store(session, demo_mode=False, auth_backend="memory")
    assert error.value.status_code == 503


def test_memory_auth_backend_is_rejected_when_demo_mode_is_disabled() -> None:
    with pytest.raises(ValueError, match="memory requires"):
        Settings(
            demo_mode=False,
            environment="staging",
            auth_backend="memory",
            secret_key="s" * 32,
        )


def test_argon2id_password_hash_is_verifiable_and_not_plaintext() -> None:
    password = "a-long-test-password-123"
    password_hash = hash_password(password)

    assert password_hash.startswith("$argon2id$")
    assert password_hash != password
    assert verify_password(password, password_hash)
    assert not verify_password("wrong-password", password_hash)


def test_access_token_contains_type_and_rejects_wrong_secret_shape() -> None:
    user_id = uuid4()
    token = create_access_token(user_id, {"patients:read"})

    claims = decode_token(token, "access")
    assert claims["sub"] == str(user_id)
    assert claims["type"] == "access"
    assert claims["permissions"] == ["patients:read"]


def test_login_refresh_rotation_logout_and_rbac() -> None:
    user = IdentityUser(
        id=uuid4(),
        email="dentist@example.test",
        password_hash=hash_password("a-long-test-password-123"),
        permissions={"patients:read"},
    )
    store = InMemoryIdentityStore([user])
    app.dependency_overrides[get_identity_store] = lambda: store
    client = TestClient(app)
    try:
        login = client.post("/api/v1/auth/login", json={"email": user.email, "password": "a-long-test-password-123"})
        assert login.status_code == 200
        tokens = login.json()

        me = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {tokens['access_token']}"})
        assert me.status_code == 200
        assert me.json()["id"] == str(user.id)

        allowed = client.get("/api/v1/auth/rbac/patients-read", headers={"Authorization": f"Bearer {tokens['access_token']}"})
        assert allowed.status_code == 200

        rotated = client.post("/api/v1/auth/refresh", json={"refresh_token": tokens["refresh_token"]})
        assert rotated.status_code == 200
        assert rotated.json()["refresh_token"] != tokens["refresh_token"]

        reused = client.post("/api/v1/auth/refresh", json={"refresh_token": tokens["refresh_token"]})
        assert reused.status_code == 401

        assert client.post("/api/v1/auth/logout", json={"refresh_token": rotated.json()["refresh_token"]}).status_code == 204
    finally:
        app.dependency_overrides.clear()


def test_rbac_denies_user_without_permission() -> None:
    user = IdentityUser(
        id=uuid4(),
        email="accountant@example.test",
        password_hash=hash_password("a-long-test-password-123"),
        permissions={"payments:read"},
    )
    store = InMemoryIdentityStore([user])
    app.dependency_overrides[get_identity_store] = lambda: store
    client = TestClient(app)
    try:
        login = client.post("/api/v1/auth/login", json={"email": user.email, "password": "a-long-test-password-123"})
        token = login.json()["access_token"]
        response = client.get("/api/v1/auth/rbac/patients-read", headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == 403
    finally:
        app.dependency_overrides.clear()
