
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


ROOT_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    APP_NAME: str = "Social Media Studio"
    APP_ENV: str = "development"
    APP_HOST: str = "127.0.0.1"
    APP_PORT: int = 8000

    DATABASE_URL: str = "sqlite:///./social_studio.db"

    PUBLISHER_ADAPTER: str = "mastodon"
    MASTODON_BASE_URL: str = ""
    MASTODON_ACCESS_TOKEN: str = ""

    AI_PROVIDER: str = "template"
    GEMINI_API_KEY: str = ""

    SCHEDULER_INTERVAL_SECONDS: int = 5
    MAX_PUBLISH_RETRIES: int = 3

    MASTODON_VISIBILITY: str = "unlisted"
    PUBLISH_TIMEOUT_SECONDS: float = 15.0

    WORKER_LEASE_SECONDS: int = 90
    RETRY_BASE_SECONDS: int = 10
    RETRY_MAX_SECONDS: int = 300
    REAL_RECOVERY_WINDOW_SECONDS: int = 600
    WORKER_ENABLED: bool = False

    model_config = SettingsConfigDict(
        env_file=ROOT_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()
