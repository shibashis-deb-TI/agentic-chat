"""Application configuration and settings."""

import os
from pathlib import Path
from typing import List, Union

from pydantic import field_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings from environment variables."""

    # API Keys
    ANTHROPIC_API_KEY: str

    # Firestore configuration
    GOOGLE_APPLICATION_CREDENTIALS: str = ""
    FIRESTORE_PROJECT_ID: str = "nrg-enrollment-demo"

    # MCP Server configuration
    MCP_SERVER_PATH: str = "../mcp_server/src/server.py"

    # Server configuration
    ENVIRONMENT: str = "development"
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # CORS configuration (can be comma-separated string or list)
    CORS_ORIGINS: Union[List[str], str] = "http://localhost:8000,http://127.0.0.1:8000"

    # Session configuration
    SESSION_TTL_HOURS: int = 24

    @field_validator('CORS_ORIGINS', mode='before')
    @classmethod
    def parse_cors_origins(cls, v):
        """Parse CORS_ORIGINS from comma-separated string or list."""
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(',')]
        return v

    class Config:
        env_file = ".env"
        case_sensitive = True


# Create global settings instance
settings = Settings()
