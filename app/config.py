"""Application configuration via environment variables."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment and .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Ollama (Lesson 1)
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "tinyllama:latest"

    # MongoDB (Lesson 2) - set MONGODB_ENABLED=true to enable
    MONGODB_ENABLED: bool = False
    # Local default. For Atlas: mongodb+srv://user:pass@cluster.mongodb.net/chatbot
    MONGODB_URI: str = "mongodb://localhost:27017"

    # Auth (Lesson 3)
    AUTH_ENABLED: bool = False
    JWT_SECRET: str = "change-me-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 60

    # Redis (Lesson 4)
    REDIS_ENABLED: bool = False
    REDIS_URL: str = "redis://localhost:6379"
    REDIS_CACHE_TTL_SECONDS: int = 300


settings = Settings()
