from functools import lru_cache
from pathlib import Path
from typing import Literal
from urllib.parse import parse_qs, urlsplit

from pydantic import Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="GUILDFLOW_", extra="ignore", hide_input_in_errors=True
    )
    database_url: str = Field(
        default="postgresql+psycopg://guildflow:local_only@127.0.0.1:15432/guildflow", repr=False
    )
    rpc_url: str = "http://127.0.0.1:8545"
    chain_id: int = 31337
    allowed_origin: str = "http://localhost:3000"
    worker_max_age_seconds: int = 45
    rpc_max_age_seconds: int = 120
    registry_address: str | None = None
    registry_code_hash: str | None = None
    escrow_address: str | None = None
    escrow_code_hash: str | None = None
    evidence_address: str | None = None
    evidence_code_hash: str | None = None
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
    evidence_encryption_key: SecretStr | None = None
    functional_verification_public_keys: dict[str, str] = Field(default_factory=dict)
    github_app_id: int | None = None
    github_app_slug: str | None = None
    github_app_private_key: SecretStr | None = None
    github_client_id: str | None = None
    github_client_secret: SecretStr | None = None
    github_webhook_secret: SecretStr | None = None
    github_callback_url: str = "http://localhost:8000/api/v1/integrations/github/callback"
    ai_enabled: bool = False
    ai_endpoint: str | None = None
    ai_model: str | None = None
    ai_api_key: SecretStr | None = None
    ai_max_output_tokens: int = 4000
    ai_max_input_tokens: int = 24000
    ai_max_request_bytes: int = 65536
    ai_estimated_request_token_budget: int = 0
    ai_daily_jobs_per_user: int = 4
    ai_request_interval_seconds: int = 0
    ai_reasoning_effort: Literal["low", "medium", "high"] | None = None

    @field_validator("ai_reasoning_effort", mode="before")
    @classmethod
    def optional_reasoning_effort(cls, value):
        return None if value == "" else value

    @model_validator(mode="after")
    def intelligence_configuration(self):
        if self.ai_endpoint == "":
            self.ai_endpoint = None
        if self.ai_model == "":
            self.ai_model = None
        if self.ai_endpoint:
            endpoint = urlsplit(self.ai_endpoint)
            if (
                endpoint.username
                or endpoint.password
                or endpoint.query
                or endpoint.fragment
                or endpoint.scheme != "https"
                and not (
                    self.environment == "local"
                    and endpoint.scheme == "http"
                    and endpoint.hostname in {"localhost", "127.0.0.1"}
                )
                or not endpoint.hostname
            ):
                raise ValueError("AI endpoint requires HTTPS or explicit local loopback")
        if self.ai_enabled and not (self.ai_endpoint and self.ai_model):
            raise ValueError("Enabled AI requires an explicit endpoint and model")
        if (
            not 256 <= self.ai_max_output_tokens <= 8000
            or not 2000 <= self.ai_max_input_tokens <= 64000
            or not 1024 <= self.ai_max_request_bytes <= 262144
            or not (
                self.ai_estimated_request_token_budget == 0
                or 1024 <= self.ai_estimated_request_token_budget <= 128000
            )
            or not 1 <= self.ai_daily_jobs_per_user <= 20
            or not 0 <= self.ai_request_interval_seconds <= 65
        ):
            raise ValueError("AI limits exceed the bounded MVP configuration")
        return self

    @field_validator("registry_address", "escrow_address", "evidence_address", "token_address")
    @classmethod
    def deployment_address(cls, value):
        if value is None or value == "":
            return None
        from app.auth.crypto import normalize_address

        return normalize_address(value)

    @field_validator("registry_code_hash", "escrow_code_hash", "evidence_code_hash")
    @classmethod
    def code_hash(cls, value):
        import re

        if value == "":
            return None
        if value is not None and not re.fullmatch(r"0x[0-9a-fA-F]{64}", value):
            raise ValueError("registry_code_hash must be bytes32 hex")
        return value.lower() if value else None

    @field_validator("evidence_encryption_key")
    @classmethod
    def encryption_key(cls, value):
        if value is not None and value.get_secret_value() == "":
            return None
        if value is not None:
            import base64

            if len(base64.b64decode(value.get_secret_value(), validate=True)) != 32:
                raise ValueError("evidence_encryption_key must encode 32 random bytes")
        return value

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
        callback = urlsplit(self.github_callback_url)
        if callback.username or callback.password or callback.query or callback.fragment:
            raise ValueError("Invalid GitHub callback URL")
        if (
            self.github_client_id
            and callback.scheme != "https"
            and not (
                self.environment == "local"
                and callback.scheme == "http"
                and callback.hostname in {"localhost", "127.0.0.1"}
            )
        ):
            raise ValueError("GitHub callback requires HTTPS except local loopback")
        return self


@lru_cache
def get_settings() -> Settings:
    # Docker secret files stay outside image/env/Compose rendering. Explicitly
    # required mode fails before constructing Settings rather than falling back.
    import os

    directory = Path("/run/secrets")
    if os.environ.get("GUILDFLOW_SECRET_FILES_REQUIRED") == "true":
        for name in ["database_url", "evidence_encryption_key", "smtp_password"]:
            if not (directory / ("GUILDFLOW_" + name.upper())).is_file():
                raise ValueError("REQUIRED_RUNTIME_SECRET_FILE_MISSING")
    settings = Settings(_secrets_dir=directory if directory.is_dir() else None)
    if os.environ.get("GUILDFLOW_SECRET_FILES_REQUIRED") == "true":
        validate_hosted_files(settings, directory)
    return settings


def validate_hosted_files(settings, directory):
    database = urlsplit(settings.database_url)
    query = parse_qs(database.query)
    if (
        database.scheme not in {"postgresql", "postgresql+psycopg"}
        or query.get("sslmode") != ["verify-full"]
        or query.get("sslrootcert") != [str(directory / "db-root.crt")]
        or not (directory / "db-root.crt").is_file()
        or not settings.smtp_password
        or not settings.smtp_password.get_secret_value()
    ):
        raise ValueError("VERIFIED_TLS_DATABASE_AND_SMTP_SECRET_REQUIRED")
