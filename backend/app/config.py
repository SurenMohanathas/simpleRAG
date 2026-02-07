from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # API Keys
    anthropic_api_key: str
    voyage_api_key: str | None = None
    openai_api_key: str | None = None

    # Database
    database_url: str = "sqlite:///./rag.db"

    # Vector DB
    chroma_persist_dir: str = "../chroma_db"

    # Storage
    upload_dir: str = "../uploads"
    max_file_size: int = 10485760  # 10MB

    # Server
    port: int = 8000
    host: str = "0.0.0.0"

    # CORS
    allowed_origins: str = "http://localhost:3000"

    # Chunking
    chunk_size: int = 1000
    chunk_overlap: int = 200

    # Search
    default_top_k: int = 5

    # Claude Model
    claude_model: str = "claude-sonnet-4-5-20250929"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False
    )

    @property
    def allowed_origins_list(self) -> List[str]:
        """Convert comma-separated origins to list"""
        return [origin.strip() for origin in self.allowed_origins.split(",")]


# Global settings instance
settings = Settings()
