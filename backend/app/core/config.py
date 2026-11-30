from functools import lru_cache
from typing import Literal

from pydantic import Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Dental Atelier API"
    demo_mode: bool = True
    cors_origins: list[str] = ["http://localhost:5173", "http://localhost:3000"]
    database_url: str = "postgresql+psycopg://clinic:clinic@localhost:5432/clinic"
    secret_key: SecretStr = SecretStr("demo-only-change-me-before-production")
    access_token_minutes: int = Field(default=15, ge=5, le=60)
    refresh_token_days: int = Field(default=14, ge=1, le=90)
    jwt_algorithm: str = "HS256"
    auth_backend: Literal["database", "memory"] = "database"
    environment: Literal["development", "test", "staging", "production"] = "development"
    database_pool_size: int = Field(default=5, ge=1, le=50)
    database_max_overflow: int = Field(default=10, ge=0, le=100)
    seed_admin_email: str | None = None
    seed_admin_password: SecretStr | None = None
    seed_clinic_name: str = "Dental Atelier"
    public_booking_clinic_id: str | None = None
    public_booking_rate_limit: int = Field(default=5, ge=1, le=100)
    public_booking_rate_window_seconds: int = Field(default=60, ge=1, le=3600)
    redis_url: str | None = None

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="CLINIC_",
        extra="ignore",
        case_sensitive=False,
    )

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, value: object) -> list[str]:
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return value  # type: ignore[return-value]

    @model_validator(mode="after")
    def validate_runtime_safety(self) -> "Settings":
        if not self.database_url.startswith(("postgresql://", "postgresql+psycopg://")):
            raise ValueError("CLINIC_DATABASE_URL must point to PostgreSQL when demo mode is disabled")
        if not self.demo_mode and (len(self.secret_key.get_secret_value()) < 32 or self.secret_key.get_secret_value().startswith("demo-only")):
            raise ValueError("CLINIC_SECRET_KEY must be a strong value in non-demo environments")
        if self.environment == "production" and "localhost" in self.database_url:
            raise ValueError("Production must not use a localhost database")
        if self.environment == "production" and self.auth_backend != "database":
            raise ValueError("Production must use database-backed identity")
        if self.auth_backend == "memory" and not self.demo_mode:
            raise ValueError("CLINIC_AUTH_BACKEND=memory requires CLINIC_DEMO_MODE=true")
        if self.environment == "production" and self.demo_mode:
            raise ValueError("Production must not run in demo mode")
        if not self.demo_mode and not self.redis_url:
            raise ValueError("CLINIC_REDIS_URL is required outside demo mode")
        if not self.demo_mode and not self.public_booking_clinic_id:
            raise ValueError("CLINIC_PUBLIC_BOOKING_CLINIC_ID is required outside demo mode")
        if self.jwt_algorithm != "HS256":
            raise ValueError("Only the configured HS256 scaffold is supported")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
