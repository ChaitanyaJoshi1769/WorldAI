"""Configuration for Users Service."""

from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings."""

    service_name: str = "atlas-users"
    version: str = "0.1.0"
    environment: str = "development"
    debug: bool = False
    log_level: str = "INFO"

    host: str = "0.0.0.0"
    port: int = 8002

    database_url: str = "postgresql://atlas:atlas@localhost:5432/atlas_dev"
    database_pool_size: int = 20
    database_max_overflow: int = 40

    auth_service_url: str = "http://localhost:8001"

    cors_origins: list[str] = ["http://localhost:3000", "http://localhost:3001"]

    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
