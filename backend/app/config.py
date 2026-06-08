# -*- coding: utf-8 -*-
"""Application settings, loaded from environment / .env."""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # MySQL by default (the MVP target). Override with sqlite for quick local runs.
    database_url: str = "mysql+pymysql://trp:trp@localhost:3306/trp_tool?charset=utf8mb4"

    secret_key: str = "change-me-to-a-long-random-string"
    access_token_expire_minutes: int = 480
    algorithm: str = "HS256"

    admin_username: str = "admin"
    admin_password: str = "admin12345"
    admin_full_name: str = "مدیر سامانه"

    upload_dir: str = "uploads"
    max_upload_mb: int = 20

    cors_origins: str = "*"


settings = Settings()
