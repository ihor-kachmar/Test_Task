"""
Application configuration using pydantic-settings.
Loads from .env file and allows override via environment variables.
"""

from pydantic_settings import BaseSettings
from typing import Literal


class Settings(BaseSettings):
    """Application settings with environment variable support."""

    # Amazon API Configuration
    AMAZON_API_MODE: Literal["mock", "live"] = "mock"
    AMAZON_ACCESS_KEY: str = ""
    AMAZON_SECRET_KEY: str = ""
    AMAZON_PARTNER_TAG: str = "demo-affiliate-20"
    AMAZON_MARKETPLACE: str = "www.amazon.com"

    # Database
    DATABASE_URL: str = "sqlite:///./affiliate.db"

    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # CORS
    CORS_ORIGINS: list[str] = ["http://localhost:5173", "http://localhost:3000"]

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "case_sensitive": True,
    }


settings = Settings()
