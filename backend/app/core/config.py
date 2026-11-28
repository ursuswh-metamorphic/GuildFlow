from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="GUILDFLOW_", extra="ignore")
    database_url: str = "postgresql+psycopg://guildflow:local_only@127.0.0.1:15432/guildflow"
    rpc_url: str = "http://127.0.0.1:8545"
    chain_id: int = 31337
    allowed_origin: str = "http://localhost:3000"
    worker_max_age_seconds: int = 45
    rpc_max_age_seconds: int = 120


@lru_cache
def get_settings() -> Settings:
    return Settings()
