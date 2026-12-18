"""Frozen development-only Dense X propositionization probe."""

import hashlib
import json
import sys
from pathlib import Path
from time import perf_counter

import torch
import transformers
from safetensors.torch import load_file

base = Path(__file__).resolve().parent
root = Path(sys.argv[1])
source = base.parent / "datasets/inputs/dev.jsonl"
expected = "7fa542a657ede462f0afe844c6248f976c21a4234b0e37ecc90ac2991c16c967"
sha = "d8d4d9be60d0150243c38d3d632432df197a7dac1cbb9229bd2c1bca033866e3"
with (root / "model.safetensors").open("rb") as f:
    if hashlib.file_digest(f, "sha256").hexdigest() != sha:
        raise ValueError("Checkpoint mismatch")
if hashlib.sha256(source.read_bytes()).hexdigest() != expected:
    raise ValueError("Source mismatch")
torch.set_num_threads(4)
torch.manual_seed(123)
tok = transformers.AutoTokenizer.from_pretrained(
    root, local_files_only=True, trust_remote_code=False
)
config = transformers.AutoConfig.from_pretrained(
    root, local_files_only=True, trust_remote_code=False
)
with torch.device("meta"):
    model = transformers.AutoModelForSeq2SeqLM.from_config(
        config, trust_remote_code=False
    )
weights = load_file(root / "model.safetensors", device="cpu")
for component in ("encoder", "decoder"):
    weights[component + ".embed_tokens.weight"] = weights["shared.weight"]
model.load_state_dict(weights, strict=True, assign=True)
model.generation_config = transformers.GenerationConfig.from_pretrained(
    root, local_files_only=True
)
model.eval()
print("Loaded", model.num_parameters(), flush=True)
rows = []
for d in map(json.loads, source.read_bytes().splitlines()):
    if d["id"] not in {"1943e2", "92b093"}:
        continue
    for i, t in enumerate(d["turns"]):
        prompt = "Title: Project. Section: . Content: " + t["text"]
        start = perf_counter()
        with torch.inference_mode():
            ids = tok(prompt, return_tensors="pt").input_ids
            output = model.generate(ids, max_new_tokens=512, do_sample=False)
            raw = tok.decode(output[0], skip_special_tokens=True)
        elapsed = perf_counter() - start
        try:
            arr = json.loads(raw)
        except json.JSONDecodeError:
            arr = None
        rows.append(
            {
                "id": d["id"],
                "i": i,
                "speaker": t["speaker"],
                "prompt": prompt,
                "raw": raw,
                "array": type(arr) is list and all(type(s) is str for s in arr),
                "input_tokens": ids.shape[1],
                "output_tokens": output.shape[1] - 1,
                "ms": round(1000 * elapsed, 2),
            }
        )
        print(i, raw, flush=True)
report = {
    "model_sha256": sha,
    "input_sha256": expected,
    "torch": torch.__version__,
    "transformers": transformers.__version__,
    "cpu_threads": 4,
    "cost_usd": 0,
    "rows": rows,
    "totals": {
        k: round(sum(row[k] for row in rows), 2)
        for k in ("ms", "input_tokens", "output_tokens", "array")
    },
}
print(report["totals"])
(base / "atom.json").write_bytes((json.dumps(report, indent=2) + "\n").encode())
