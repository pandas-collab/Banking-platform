from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    app_name: str = "Banking API"
    debug: bool = True
    secret_key: str = "your-secret-key-here"
    database_url: str = "sqlite:///./banking.db"

    class Config:
        env_file = ".env"

settings = Settings()
