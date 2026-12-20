"""Local only. CPU NLI reranking of inert candidate claims."""

import hashlib
import json
from pathlib import Path
from time import perf_counter

from sv_eval import cases, verdict

REV = "b95119ce93d3e065de6214e38cd4a97b0f2f2c6d"
WEIGHTS = "ec9c5b6a08b60d7a01b465c7ed44b496244dfd1bed3274c95875a74cea89ab35"


def claims(c, e):
    op, k, due = e
    speaker, text = c["current"]
    if not k:
        return []

    def claim(item):
        name = c["histories"][item][0]
        action = {
            "CONFIRM": f"approve the {name}",
            "REJECT": f"oppose the {name}",
            "UPDATE": f"move the {name} to {due}",
        }[op]
        return f"I {action}."

    return [
        (text, claim(k)),
        (text, claim("B" if k == "A" else "A")),
        (
            f"{speaker} says: {text}",
            f"{speaker} currently requests to {claim(k)[2:-1]} without conditions.",
        ),
    ]


def inputs():
    return [
        {
            "group": g,
            "id": i,
            "lang": l,
            "ev": e,
            "pairs": claims(c, e),
            "guard": verdict(c, e, f, "agreement") == "pass" and f != "tail",
            "valid": v,
        }
        for g, i, l, c, e, v, f in cases()
    ]


def decisions(r):
    if not r["guard"]:
        return ["reject"] * 5
    if not r["pairs"]:
        return ["pass"] * 5
    a, b, c = r["scores"]

    def label(y):
        return "pass" if y[1] >= 0.5 else "reject" if y[0] >= 0.5 else "hold"

    margin = a[1] - b[1]
    return [
        "pass",
        label(a),
        label(c),
        label(a) if margin >= 0.2 or label(a) == "reject" else "hold",
        "pass"
        if min(a[1], c[1]) >= 0.5 and margin >= 0.2
        else "reject"
        if max(a[0], c[0]) >= 0.5
        else "hold",
    ]


def summary(rows):
    data = {}
    for g in ["old", "challenge", "en", "vi", "mixed"]:
        batch = [r for r in rows if g in (r["group"], r["lang"])]
        data[g] = {}
        for i, key in enumerate(["guard", "plain", "framed", "margin", "both"]):
            data[g][key] = [
                sum(r["valid"] == v and decisions(r)[i] == d for r in batch)
                for v in [True, False]
                for d in ("pass", "reject", "hold")
            ]
    return data


def run():
    import torch
    import transformers
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    base = Path.home() / ".cache" / "gf-nv" / REV
    assert (
        hashlib.sha256((base / "model.safetensors").read_bytes()).hexdigest() == WEIGHTS
    )
    torch.set_num_threads(3)
    model = (
        AutoModelForSequenceClassification.from_pretrained(
            base, local_files_only=True, use_safetensors=True, trust_remote_code=False
        )
        .cpu()
        .eval()
    )
    tok = AutoTokenizer.from_pretrained(
        base, local_files_only=True, trust_remote_code=False
    )
    assert list(model.config.id2label.values()) == [
        "contradiction",
        "entailment",
        "neutral",
    ]
    rows = inputs()
    pairs = list(dict.fromkeys(p for r in rows if r["guard"] for p in r["pairs"]))
    t = perf_counter()
    preds = {}
    tokens = 0
    with torch.inference_mode():
        for i in range(0, len(pairs), 8):
            sub = pairs[i : i + 8]
            batch = tok(sub, padding=True, truncation=False, return_tensors="pt")
            tokens += int(batch["attention_mask"].sum())
            assert batch["input_ids"].shape[1] <= 512
            y = model(**batch).logits.softmax(-1).tolist()
            preds.update(zip(sub, y, strict=True))
    elapsed = perf_counter() - t
    for r in rows:
        r["scores"] = [preds[p] for p in r["pairs"]] if r["guard"] else []
    report = {
        "revision": REV,
        "weights": WEIGHTS,
        "torch": torch.__version__,
        "transformers": transformers.__version__,
        "tokens": tokens,
        "pairs": len(pairs),
        "seconds": elapsed,
        "metrics": summary(rows),
        "rows": rows,
    }
    Path("nv_scores.json").write_bytes(
        (json.dumps(report, ensure_ascii=False, indent=1) + "\n").encode()
    )
    print({k: v for k, v in report.items() if k != "rows"})


if __name__ == "__main__":
    run()
