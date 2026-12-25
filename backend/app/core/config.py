"""Application configuration loaded from environment variables."""

from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


ROOT_DIR = Path(__file__).resolve().parents[3]
BACKEND_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """Application settings with environment variable overrides."""

    app_name: str = "Krikbuzz Live"
    environment: str = "development"
    log_level: str = "INFO"

    # Database: PostgreSQL in production; SQLite fallback for local runs without Postgres
    database_url: str = f"sqlite:///{(BACKEND_DIR / 'krikbuzz_live.db').as_posix()}"

    # JWT Authentication
    jwt_secret_key: str = "dev-only-insecure-secret-change-in-production"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 1440

    # Admin seeding (controlled via env, never public registration)
    admin_email: str = "admin@krikbuzz.live"
    admin_password: str = "AdminPass123!"
    admin_name: str = "Match Admin"

    # CORS
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:5174,http://127.0.0.1:5174,http://localhost:4173"
    cors_origin_regex: str = r"https://.*\.vercel\.app"

    # Google Gemini AI
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"

    # External Cricket Data Provider (optional; uses demo simulator + sample schedules when omitted)
    cricket_api_key: str = ""
    cricket_api_base_url: str = ""

    # Ball Simulator
    simulator_interval_seconds: float = 3.0
    simulator_autostart: bool = True

    model_config = SettingsConfigDict(
        env_file=(str(ROOT_DIR / ".env"), str(BACKEND_DIR / ".env")),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def normalized_database_url(self) -> str:
        """Normalize postgres:// or postgresql:// URLs to use psycopg v3 driver."""
        url = self.database_url.strip()
        if url.startswith("postgres://"):
            return url.replace("postgres://", "postgresql+psycopg://", 1)
        if url.startswith("postgresql://") and "+psycopg" not in url:
            return url.replace("postgresql://", "postgresql+psycopg://", 1)
        return url

    @property
    def is_sqlite(self) -> bool:
        """Return True if using SQLite database."""
        return self.normalized_database_url.startswith("sqlite")

    @property
    def cors_origin_list(self) -> List[str]:
        """Parse comma-separated CORS origins."""
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def has_gemini_key(self) -> bool:
        """Return True if a real Gemini API key is configured."""
        key = self.gemini_api_key.strip()
        return bool(key) and key != "your-gemini-api-key-here"


@lru_cache
def get_settings() -> Settings:
    """Return cached settings instance."""
    return Settings()
