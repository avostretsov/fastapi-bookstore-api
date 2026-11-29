"""
Configuration settings for the application.
"""
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Application settings."""
    PROJECT_NAME: str = "Wookie Books API"
    PROJECT_DESCRIPTION: str = "A marketplace for Wookies to self-publish their adventures"
    PROJECT_VERSION: str = "0.1.0"
    
    # Security. Override SECRET_KEY with an environment variable outside local development.
    SECRET_KEY: str = "dev-only-secret-change-me"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Database
    DATABASE_URL: str = "sqlite:///./wookie_books.db"
    
    # Updated to use model_config for Pydantic v2 compatibility
    model_config = {
        "case_sensitive": True
    }


settings = Settings()