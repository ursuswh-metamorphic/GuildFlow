"""Post-hoc development-only digit bias probe. Cyclic reassignment, same prompts."""

import hashlib
import json
import re
import sys
from pathlib import Path

import local_model as m

model_dir = Path(sys.argv[1])
original = json.loads(Path("qwen.json").read_bytes())
with (model_dir / "model.safetensors").open("rb") as f:
    if hashlib.file_digest(f, "sha256").hexdigest() != original["weights"]:
        raise ValueError("checkpoint drift")
m.torch.set_num_threads(4)
m.tok = m.transformers.AutoTokenizer.from_pretrained(
    model_dir, local_files_only=True, trust_remote_code=False
)
m.model = m.transformers.AutoModelForCausalLM.from_pretrained(
    model_dir, local_files_only=True, trust_remote_code=False, use_safetensors=True
).eval()
rotated = re.sub(r"\d(?==)", lambda x: str((int(x[0]) + 1) % 9), m.spec)
records = []
for r in original["results"]:
    if r["arm"] != "history":
        continue
    c = r["calls"][0]
    obs = m.choose(c["prompt"].replace(m.spec, rotated, 1), 9)
    records.append(
        {
            "id": r["id"],
            "turn": r["turn"],
            "same_digit": obs["answer"] == c["answer"],
            "same_label": m.ops[obs["answer"] - 1] == r["pred"],
            "correct": m.ops[obs["answer"] - 1] == r["gold"],
            **obs,
        }
    )
summary = {
    k: sum(r[k] for r in records)
    for k in ("same_digit", "same_label", "correct", "ms", "input", "output")
}
print(summary)
Path("rotation.json").write_text(
    json.dumps({"summary": summary, "results": records}, indent=2) + "\n",
    encoding="utf8",
)
