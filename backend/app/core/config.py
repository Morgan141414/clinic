from functools import lru_cache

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
    environment: str = "development"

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
        if self.demo_mode:
            return self
        if not self.database_url.startswith(("postgresql://", "postgresql+psycopg://")):
            raise ValueError("CLINIC_DATABASE_URL must point to PostgreSQL when demo mode is disabled")
        if len(self.secret_key.get_secret_value()) < 32 or self.secret_key.get_secret_value().startswith("demo-only"):
            raise ValueError("CLINIC_SECRET_KEY must be a strong value in non-demo environments")
        if self.environment == "production" and "localhost" in self.database_url:
            raise ValueError("Production must not use a localhost database")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
