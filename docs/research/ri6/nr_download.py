"""Fetch pinned public data files only, never remote code."""

import hashlib
import tempfile
from pathlib import Path

import requests

REPO = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
REV = "e8f8c211226b894fcb81acc59f3b34ba3efd5f42"
ROOT = Path(tempfile.gettempdir()) / ("gf-neural-" + REV[:10])
if __name__ == "__main__":
    ROOT.mkdir(exist_ok=True)
    for name, digest in {
        "config.json": None,
        "tokenizer.json": "2c3387be76557bd40970cec13153b3bbf80407865484b209e655e5e4729076b8",
        "model.safetensors": "eaa086f0ffee582aeb45b36e34cdd1fe2d6de2bef61f8a559a1bbc9bd955917b",
    }.items():
        out = ROOT / name
        try:
            if not out.exists():
                with requests.get(
                    f"https://huggingface.co/{REPO}/resolve/{REV}/{name}",
                    stream=True,
                    timeout=60,
                ) as resp:
                    print(name, resp.status_code, flush=True)
                    resp.raise_for_status()
                    tmp = out.with_suffix(".partial")
                    with tmp.open("wb") as f:
                        for chunk in resp.iter_content(1024 * 1024):
                            f.write(chunk)
                    with tmp.open("rb") as f:
                        if (
                            digest
                            and hashlib.file_digest(f, "sha256").hexdigest() != digest
                        ):
                            raise ValueError("hash")
                    tmp.replace(out)
            with out.open("rb") as f:
                print(
                    name,
                    out.stat().st_size,
                    hashlib.file_digest(f, "sha256").hexdigest(),
                    flush=True,
                )
        except requests.RequestException as exc:
            raise SystemExit(type(exc).__name__) from None
