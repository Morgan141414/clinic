import os

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Dental Atelier API"
    demo_mode: bool = True
    cors_origins: list[str] = ["http://localhost:5173", "http://localhost:3000"]

    model_config = SettingsConfigDict(env_file=".env", env_prefix="CLINIC_", extra="ignore")

    @property
    def safe_cors_origins(self) -> list[str]:
        return [origin.strip() for origin in os.getenv("CLINIC_CORS_ORIGINS", ",".join(self.cors_origins)).split(",") if origin.strip()]


settings = Settings()
settings.cors_origins = settings.safe_cors_origins
