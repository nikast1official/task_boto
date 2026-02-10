"""Application configuration."""

from typing import Literal

from pydantic import ConfigDict
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings."""

    model_config = ConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )

    # Application
    app_name: str = "URL Shortener"
    app_version: str = "1.0.0"
    debug: bool = False

    # API
    api_prefix: str = ""
    host: str = "0.0.0.0"
    port: int = 8000

    # Database
    database_path: str = "data/urls.db"

    # URL Shortening
    short_code_length: int = 6
    base_url: str = "http://localhost:8000"

    # Logging
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    log_format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    log_file: str = "logs/app.log"


settings = Settings()
