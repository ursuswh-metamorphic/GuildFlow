"""Synthetic secret files/TLS configuration only. No real credential or network access."""

import base64
from urllib.parse import quote

import pytest

from app.core.config import Settings, validate_hosted_files
from scripts.local_health_probe import probe


def test_settings_reads_private_runtime_files_without_environment_values(tmp_path, monkeypatch):
    for name in [
        "GUILDFLOW_DATABASE_URL",
        "GUILDFLOW_EVIDENCE_ENCRYPTION_KEY",
        "GUILDFLOW_SMTP_PASSWORD",
    ]:
        monkeypatch.delenv(name, raising=False)
    (tmp_path / "GUILDFLOW_EVIDENCE_ENCRYPTION_KEY").write_text(
        base64.b64encode(b"s" * 32).decode()
    )
    (tmp_path / "GUILDFLOW_SMTP_PASSWORD").write_text("SYNTHETIC_ONLY_PASSWORD")
    certificate = quote(str(tmp_path / "db-root.crt"), safe="")
    url = (
        "postgresql+psycopg://fixture:synthetic@db.invalid/demo?sslmode=verify-full"
        f"&sslrootcert={certificate}"
    )
    (tmp_path / "GUILDFLOW_DATABASE_URL").write_text(url)
    (tmp_path / "db-root.crt").write_text(
        "SYNTHETIC CONFIGURATION FIXTURE; NO TLS CONNECTION CLAIM"
    )
    settings = Settings(_env_file=None, _secrets_dir=tmp_path)
    assert settings.database_url == url
    assert settings.smtp_password.get_secret_value() == "SYNTHETIC_ONLY_PASSWORD"
    assert "synthetic@" not in repr(settings) and "SYNTHETIC_ONLY_PASSWORD" not in repr(settings)
    validate_hosted_files(settings, tmp_path)
    for mode in ["disable", "require", "verify-ca"]:
        with pytest.raises(ValueError, match="VERIFIED_TLS"):
            validate_hosted_files(
                settings.model_copy(update={"database_url": url.replace("verify-full", mode)}),
                tmp_path,
            )


@pytest.mark.parametrize(
    "origin,requests,concurrency",
    [
        ("https://public.invalid", 20, 2),
        ("http://127.0.0.1:8000", 101, 2),
        ("http://127.0.0.1:8000", 20, 5),
        ("http://user:secret@localhost:8000", 20, 2),
    ],
)
def test_monitoring_stays_bounded_and_local(origin, requests, concurrency):
    with pytest.raises(ValueError, match="BOUNDED_LOOPBACK"):
        probe(origin, requests, concurrency)
