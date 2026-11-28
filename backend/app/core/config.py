from functools import lru_cache
from typing import Literal
from urllib.parse import urlsplit

from pydantic import SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="GUILDFLOW_", extra="ignore")
    database_url: str = "postgresql+psycopg://guildflow:local_only@127.0.0.1:15432/guildflow"
    rpc_url: str = "http://127.0.0.1:8545"
    chain_id: int = 31337
    allowed_origin: str = "http://localhost:3000"
    worker_max_age_seconds: int = 45
    rpc_max_age_seconds: int = 120
    registry_address: str | None = None
    registry_code_hash: str | None = None
    escrow_address: str | None = None
    token_address: str | None = None
    confirmations: int = 2
    environment: Literal["local", "testnet"] = "local"
    allow_insecure_cookies: bool = False
    session_seconds: int = 43200
    login_seconds: int = 600
    wallet_challenge_seconds: int = 300
    smtp_host: str | None = None
    smtp_port: int = 1025
    smtp_starttls: bool = True
    smtp_username: str | None = None
    smtp_password: SecretStr | None = None
    mail_from: str = "noreply@guildflow.invalid"
    body_limit_bytes: int = 262144

    @field_validator("registry_address", "escrow_address", "token_address")
    @classmethod
    def deployment_address(cls, value):
        if value is None or value == "":
            return None
        from app.auth.crypto import normalize_address

        return normalize_address(value)

    @field_validator("registry_code_hash")
    @classmethod
    def code_hash(cls, value):
        import re

        if value == "":
            return None
        if value is not None and not re.fullmatch(r"0x[0-9a-fA-F]{64}", value):
            raise ValueError("registry_code_hash must be bytes32 hex")
        return value.lower() if value else None

    @model_validator(mode="after")
    def security_configuration(self) -> "Settings":
        origin = urlsplit(self.allowed_origin)
        if (
            origin.scheme not in {"http", "https"}
            or not origin.netloc
            or origin.username
            or origin.password
            or origin.query
            or origin.fragment
            or origin.path
        ):
            raise ValueError("allowed_origin must be an exact HTTP(S) origin, without a path")
        if self.allow_insecure_cookies and (
            self.environment != "local" or origin.hostname not in {"localhost", "127.0.0.1"}
        ):
            raise ValueError("Insecure cookies are restricted to explicit loopback development")
        if self.environment == "testnet" and (origin.scheme != "https" or not self.smtp_starttls):
            raise ValueError("Testnet hosted authentication requires HTTPS and SMTP STARTTLS")
        if self.confirmations < 1 or self.confirmations > 100:
            raise ValueError("confirmations must be between 1 and 100")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()
