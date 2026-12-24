import os

from pydantic import SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "OfficeGear Commerce & Support"
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 120
    DATABASE_URL: str = "sqlite:///./commerce.db"
    DATABASE_URL_UNPOOLED: str = ""
    NEON_DATABASE_URL: str = ""
    POSTGRES_URL: str = ""
    DEMO_CUSTOMER_PASSWORD: SecretStr = SecretStr("")
    DEMO_SUPPORT_PASSWORD: SecretStr = SecretStr("")
    CORS_ORIGINS: str = (
        "http://localhost:5174,http://127.0.0.1:5174,"
        "http://localhost:5714,http://127.0.0.1:5714"
    )

    OLLAMA_BASE_URL: str = "http://127.0.0.1:11434"
    OLLAMA_MODEL: str = "llama3.2:1b"

    AI_FALLBACK_BASE_URL: str = ""
    AI_FALLBACK_API_KEY: str = ""
    AI_FALLBACK_MODEL: str = ""

    UPLOAD_DIR: str = "./uploads"

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )

    @model_validator(mode="after")
    def _resolve_neon_database_url(self) -> "Settings":
        explicit_db = os.environ.get("DATABASE_URL", "").strip()
        if not explicit_db:
            neon_candidate = (
                self.NEON_DATABASE_URL.strip() or self.POSTGRES_URL.strip()
            )
            if neon_candidate:
                self.DATABASE_URL = neon_candidate
        return self


settings = Settings()
