from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # Database
    database_url: str = "postgresql://localhost/fashion_ai"

    # API Keys
    openai_api_key: str = ""
    anthropic_api_key: str = ""

    # LLM Provider: "openai" or "anthropic"
    llm_provider: str = "openai"

    # CLIP Model
    clip_model: str = "openai/clip-vit-base-patch32"

    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = True

    # CORS
    cors_origins: list[str] = ["http://localhost:5173", "http://localhost:3000"]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
