from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# In the local repository this resolves to the project root. In the backend
# container, Compose injects environment variables, so the absent root .env is
# not required inside the image.
PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_env: str = "development"
    app_name: str = "SupplySentry2 API"
    api_v1_prefix: str = "/api/v1"
    database_url: str = (
        "postgresql+psycopg://supplysentry:change_this_local_password"
        "@localhost:5433/supplysentry2"
    )
    cors_origins: list[str] = ["http://localhost:5173"]
    source_storage_path: Path = Path("data/source-snapshots")

    @property
    def resolved_source_storage_path(self) -> Path:
        """Resolve relative snapshot paths from the repository root."""
        if self.source_storage_path.is_absolute():
            return self.source_storage_path
        return (PROJECT_ROOT / self.source_storage_path).resolve()


@lru_cache
def get_settings() -> Settings:
    return Settings()
