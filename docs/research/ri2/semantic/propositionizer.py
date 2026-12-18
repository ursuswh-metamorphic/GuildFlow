"""A4 external component diagnostic. No downloads and no service calls."""

import hashlib
import json
from pathlib import Path
from time import perf_counter

import torch
import transformers
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

root = Path(".ri2/flan")
sha = "d8d4d9be60d0150243c38d3d632432df197a7dac1cbb9229bd2c1bca033866e3"
with (root / "model.safetensors").open("rb") as f:
    if hashlib.file_digest(f, "sha256").hexdigest() != sha:
        raise ValueError("Wrong checkpoint")
torch.set_num_threads(4)
tok = AutoTokenizer.from_pretrained(
    root, local_files_only=True, trust_remote_code=False
)
model = (
    AutoModelForSeq2SeqLM.from_pretrained(
        root, local_files_only=True, use_safetensors=True, trust_remote_code=False
    )
    .eval()
    .cpu()
)
card = (root / "README.md").read_text(encoding="utf8").splitlines()
cases = [next(x for x in card if x.startswith("Title: "))]
expected = json.loads(next(x for x in card if x.startswith('["Prior')))
cases.extend(
    "Title: Project. Section: . Content: " + text
    for text in [
        "The client requires the app to export and print reports.",
        "The client requires the app to export or print reports.",
        "The client forbids exporting reports unless the reviewer agrees.",
        "Ada requested CSV. Lin rejected CSV and requested PDF instead.",
        "The client asked whether the app could export reports.",
        "The lead said: 'Do not send reports.'",
        "A reviewer may view records only if the owner approves.",
    ]
)
dev = Path(__file__).parent.parent / "dataset/development.inputs.jsonl"
with dev.open(encoding="utf8") as source:
    dialogue = json.loads(next(source))
assert dialogue["id"] == "014926d0815f51bb"
offset = len(cases)
cases.extend(
    "Title: Project. Section: . Content: " + t["text"] for t in dialogue["turns"]
)
rows = []
with torch.inference_mode():
    for i, prompt in enumerate(cases):
        start = perf_counter()
        ids = tok(prompt, return_tensors="pt").input_ids
        generated = model.generate(ids, max_new_tokens=512)
        raw = tok.decode(generated[0], skip_special_tokens=True)
        latency = round(1000 * (perf_counter() - start), 2)
        try:
            pred = json.loads(raw)
        except json.JSONDecodeError:
            pred = None
        rows.append(
            {
                "prompt": prompt,
                "raw": raw,
                "array": isinstance(pred, list)
                and all(isinstance(p, str) for p in pred),
                "input_tokens": ids.shape[1],
                "output_tokens": generated.shape[1] - 1,
                "elapsed_ms": latency,
            }
        )
        print(i, latency, flush=True)
        if not i:
            matches = pred == expected
Path(__file__).with_name("propositionizer.json").write_text(
    json.dumps(
        {
            "weights": sha,
            "torch": torch.__version__,
            "transformers": transformers.__version__,
            "matches_card": matches,
            "cpu_threads": 4,
            "api_cost_usd": 0,
            "development_id": dialogue["id"],
            "development_start": offset,
            "cases": rows,
        },
        indent=2,
    )
    + "\n",
    encoding="utf8",
)
