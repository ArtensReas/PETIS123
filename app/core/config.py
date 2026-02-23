from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # App
    app_port: int = 8000
    log_level: str = "INFO"

    # DB
    db_host: str = "db"
    db_port: int = 5432
    db_name: str = "petis"
    db_user: str = "petis"
    db_password: str = "petis"
    db_schema: str = "public"

    # S3/MinIO (пока только настройки)
    s3_endpoint: str | None = None
    s3_access_key: str | None = None
    s3_secret_key: str | None = None
    s3_bucket: str | None = None
    s3_region: str = "us-east-1"

    # Keycloak
    kc_issuer: str | None = None
    kc_audience: str | None = None

    @property
    def database_url_async(self) -> str:
        return (
            f"postgresql+asyncpg://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}"
        )


settings = Settings()
