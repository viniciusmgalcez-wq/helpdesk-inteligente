from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    openrouter_api_key: str = ""
    openrouter_model: str = "nvidia/nemotron-3.5-lightning"
    database_url: str = "sqlite+aiosqlite:///./helpdesk.db"
    cors_origins: str = "http://localhost:5173,http://localhost:8080"

    # Segurança
    helpdesk_api_key: str = ""
    enable_docs: bool = False
    rate_limit_triage_per_minute: int = 10
    rate_limit_write_per_minute: int = 30
    rate_limit_read_per_minute: int = 120

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
