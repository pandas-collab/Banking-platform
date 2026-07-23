"""Application configuration management with Pydantic."""
from typing import Optional
from pydantic import BaseSettings, Field


class Settings(BaseSettings):
    """Application settings."""

    # App settings
    app_name: str = Field(default="Banking API", env="APP_NAME")
    debug: bool = Field(default=False, env="DEBUG")
    version: str = Field(default="1.0.0", env="VERSION")

    # Database
    database_url: str = Field(..., env="DATABASE_URL")

    # Redis
    redis_url: str = Field(default="redis://localhost:6379", env="REDIS_URL")

    # Security
    secret_key: str = Field(..., env="SECRET_KEY")
    algorithm: str = Field(default="HS256", env="ALGORITHM")
    access_token_expire_minutes: int = (
        Field(default=30, env="ACCESS_TOKEN_EXPIRE_MINUTES")
    )

    # CORS
    cors_origins: list = Field(default=["http://localhost:3000"], env="CORS_ORIGINS")

    # Celery
    celery_broker_url: str = (
        Field(default="redis://localhost:6379/1", env="CELERY_BROKER_URL")
    )
    celery_result_backend: str = (
        Field(default="redis://localhost:6379/2", env="CELERY_RESULT_BACKEND")
    )

    # Email
    smtp_host: Optional[str] = Field(default=None, env="SMTP_HOST")
    smtp_port: Optional[int] = Field(default=587, env="SMTP_PORT")
    smtp_user: Optional[str] = Field(default=None, env="SMTP_USER")
    smtp_password: Optional[str] = Field(default=None, env="SMTP_PASSWORD")

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
