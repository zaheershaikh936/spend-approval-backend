from __future__ import annotations
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    DATABASE_URL: str = "sqlite:///./spend_approval.db"
    SECRET_KEY: str = "dev-secret-key-change-in-production"
    FRONTEND_ORIGIN: str = "http://localhost:3000"
    TOKEN_EXPIRE_HOURS: int = 24
    SUPABASE_URL: str = ""
    SUPABASE_PUBLISHABLE_KEY: str = ""
    CRON_SECRET: str = "dev-cron-secret"
    GROQ_API_KEY: str = ""


settings = Settings()
