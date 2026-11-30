"""Configuration loaded once from environment via pydantic-settings."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings. All values come from environment or .env."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    environment: str = "development"
    debug: bool = False
    redis_url: str = "redis://localhost:6389/0"
    redis_results_url: str = "redis://localhost:6389/1"
    redis_timeout_seconds: float = 2.0
    cache_ttl_seconds: int = 3700
    model_artifacts_dir: str = "backend/artifacts"
    model_version: str = "1.0.0"
    api_host: str = "0.0.0.0"
    api_port: int = 8080
    log_level: str = "INFO"
    log_format: str = "json"
    cors_origins: str = "http://localhost:3030"
    async_length_threshold: int = 5005
    celery_broker_url: str = "redis://localhost:6389/0"
    celery_result_backend: str = "redis://localhost:6389/1"

    @property
    def cors_origins_list(self) -> list[str]:
        """Parse comma-separated CORS origins into a list."""
        if not self.cors_origins.strip():
            return []
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


def load_settings() -> Settings:
    """Load and validate settings. Called only by composition root."""
    return Settings()
