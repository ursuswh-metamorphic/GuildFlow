"""One fixed synthetic fixture, isolated OCI execution; no user-code API or credentials."""

import argparse
import hashlib
import json
import subprocess
import time
from pathlib import Path
from uuid import uuid4

from eth_hash.auto import keccak

IMAGE = (
    "python:3.12.12-slim-bookworm@"
    "sha256:593bd06efe90efa80dc4eee3948be7c0fde4134606dd40d8dd8dbcade98e669c"
)
PROGRAM = """
import json,sys,types,csv,io
source=sys.stdin.read()
module=types.ModuleType('synthetic_csv')
exec(compile(source,'synthetic_csv.py','exec'),module.__dict__)
tests=[]
def check(name,condition):
    tests.append({'id':name,'result':'PASS' if condition else 'FAIL'})
check('header-and-sorted-columns',module.export_rows([{'role':'Engineer','name':'Ada'}])==
      'name,role\\nAda,Engineer\\n')
parsed=list(csv.DictReader(io.StringIO(module.export_rows([{'text':'comma,quote\"line\\nend'}]))))
check('quoted-values-round-trip',parsed==[{'text':'comma,quote\"line\\nend'}])
result='PASS' if all(t['result']=='PASS' for t in tests) else 'FAIL'
print(json.dumps({'tests':tests,'result':result}))
sys.exit(0 if all(t['result']=='PASS' for t in tests) else 1)
"""


def run():
    root = Path(__file__).parents[1]
    source = (root / "fixtures/functional/csv_export.py").read_bytes()
    name = "guildflow-functional-synthetic-" + uuid4().hex
    arguments = [
        "docker",
        "run",
        "--rm",
        "--name",
        name,
        "--label",
        "guildflow.purpose=synthetic-functional-verification",
        "--network",
        "none",
        "--read-only",
        "--cpus",
        "0.5",
        "--memory",
        "64m",
        "--memory-swap",
        "64m",
        "--pids-limit",
        "32",
        "--cap-drop",
        "ALL",
        "--security-opt",
        "no-new-privileges",
        "--user",
        "65534:65534",
        "--tmpfs",
        "/tmp:rw,noexec,nosuid,size=16m",
        "--ulimit",
        "nofile=64:64",
        "-i",
        IMAGE,
        "python",
        "-I",
        "-B",
        "-c",
        PROGRAM,
    ]
    started = time.time()
    try:
        result = subprocess.run(arguments, input=source, capture_output=True, timeout=15)
        if len(result.stdout) > 65536:
            raise RuntimeError("FUNCTIONAL_OUTPUT_LIMIT")
        parsed = json.loads(result.stdout)
        if result.returncode != 0 or parsed["result"] != "PASS":
            raise RuntimeError("FUNCTIONAL_FIXTURE_FAILED")
        return {
            "kind": "ACTUAL_ISOLATED_SYNTHETIC_FUNCTIONAL_EXECUTION",
            "image": IMAGE,
            "sourceArtifactSha256": hashlib.sha256(source).hexdigest(),
            "harnessSha256": hashlib.sha256(PROGRAM.encode()).hexdigest(),
            "sourceContentHash": "0x" + keccak(source).hex(),
            "sourceRevision": "synthetic-csv-v1:" + hashlib.sha256(source).hexdigest(),
            "criterion": "CSV export has a header, sorted columns and quoted-value round trips",
            "executionEnvironmentId": "oci:" + IMAGE.split("@", 1)[1],
            "startedAtUnix": started,
            "finishedAtUnix": time.time(),
            "exitCode": result.returncode,
            **parsed,
            "network": "none",
            "hostMounts": 0,
            "credentialsProvided": 0,
            "memoryMiB": 64,
            "cpus": 0.5,
            "pids": 32,
            "timeoutSeconds": 15,
            "humanAcceptance": False,
            "financialAuthority": False,
            "limitation": "Fixed synthetic fixture, not arbitrary contributor code "
            "or real-project acceptance",
        }
    except (subprocess.TimeoutExpired, json.JSONDecodeError, KeyError):
        raise RuntimeError("FUNCTIONAL_SANDBOX_UNAVAILABLE") from None
    finally:
        # Only this newly generated synthetic name can be targeted. No owner container.
        subprocess.run(["docker", "rm", "--force", name], capture_output=True, timeout=15)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--synthetic-only", action="store_true")
    args = parser.parse_args()
    if not args.synthetic_only:
        parser.error("Explicit fixed-synthetic-fixture execution required")
    try:
        print(json.dumps(run(), indent=2))
    except RuntimeError as exc:
        print(json.dumps({"state": "STOPPED", "code": str(exc)}))
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
