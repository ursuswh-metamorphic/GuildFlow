"""Private, local-only S3 plumbing. Creates/removes only its own random synthetic bucket."""

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import boto3
import httpx
from botocore.config import Config

endpoint = "http://127.0.0.1:19000"
bucket = "guildflow-smoke-" + uuid4().hex
payload = b"GuildFlow synthetic private storage smoke; no customer evidence.\n"
client = boto3.client(
    "s3",
    endpoint_url=endpoint,
    region_name="us-east-1",
    aws_access_key_id="guildflow_local",
    aws_secret_access_key="guildflow_local_only",
    config=Config(
        signature_version="s3v4",
        s3={"addressing_style": "path"},
        connect_timeout=5,
        read_timeout=5,
        retries={"max_attempts": 1},
    ),
)
report = {
    "checkedAt": datetime.now(UTC).isoformat(),
    "kind": "LOCAL_SYNTHETIC_S3",
    "endpoint": endpoint,
    "bucket": bucket,
    "transactions": [],
}
created = False
try:
    client.create_bucket(Bucket=bucket)
    created = True
    client.put_object(Bucket=bucket, Key="fixture.txt", Body=payload)
    assert client.get_object(Bucket=bucket, Key="fixture.txt")["Body"].read() == payload
    anonymous = httpx.get(endpoint + "/" + bucket + "/fixture.txt", timeout=5)
    assert anonymous.status_code == 403
    report.update(
        status="PASS",
        authenticatedRoundtrip=True,
        anonymousStatus=403,
        digestSha256=hashlib.sha256(payload).hexdigest(),
    )
except Exception as exc:
    report.update(status="FAIL", errorType=type(exc).__name__)
    raise
finally:
    if created:
        client.delete_object(Bucket=bucket, Key="fixture.txt")
        client.delete_bucket(Bucket=bucket)
    target = Path(__file__).resolve().parents[2] / "docs/testing/storage-smoke.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
