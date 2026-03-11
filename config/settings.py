"""
Application settings — loaded from environment variables via Pydantic BaseSettings.
Never hard-code secrets; use .env or a secrets manager in production.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    # ── Database ──────────────────────────────────────────────────────────────
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/supply_chain"

    # ── App ───────────────────────────────────────────────────────────────────
    APP_ENV: str = "development"
    SECRET_KEY: str = "change-me-before-production"
    DEBUG: bool = False

    # ── CORS ──────────────────────────────────────────────────────────────────
    CORS_ORIGINS: List[str] = ["http://localhost:3000"]

    # ── Scanner ───────────────────────────────────────────────────────────────
    SCAN_INTERVAL_MINUTES: int = 60

    # ── Risk engine ───────────────────────────────────────────────────────────
    RISK_ALERT_THRESHOLD: float = 0.20   # Minimum score that triggers an alert


settings = Settings()
