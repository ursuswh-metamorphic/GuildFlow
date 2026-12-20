"""English NLI transfer onto actual neural predictions. CPU only."""

import hashlib
import json
from pathlib import Path
from time import perf_counter

from nv_probe import REV, WEIGHTS


def bind(actor, text, event):
    op, k, v = event
    # Render typed predictions only. Neither gold op nor the polarity label is an input.
    forms = {
        "UPDATE": f"move {k} to {v}",
        "ADD": f"add {k} by {v}",
        "CANCEL": f"cancel {k}",
        "RESTORE": f"restore {k}",
        "CONFIRM": f"support {k}",
        "REJECT": f"oppose {k}",
        "WITHDRAW": f"withdraw my position on {k}",
        "DEPEND": f"make {k} depend on {v}",
    }
    if op not in forms:
        return []
    return [
        (f"{actor}: {text}", f"{actor} {stance} {forms[op]} now.")
        for stance in ("intends to", "does not intend to")
    ]


def tasks():
    rows = [
        x.split("|")
        for x in Path("nc_pairs.txt").read_text(encoding="utf8").splitlines()
    ]
    predicted = json.loads(Path("nc_results.json").read_bytes())["arms"]["joint"][
        "records"
    ]
    for (_, _, actor, _, a, b), record in zip(rows, predicted, strict=True):
        for text, t in zip((a, b), record["tests"], strict=True):
            yield [p for e in t["actual"] for p in bind(actor, text, e)]


def score(predictions):
    tests = json.loads(Path("nc_results.json").read_bytes())["arms"]["joint"]["records"]
    metrics = {}
    for cutoff in [0, 0.2, 0.5]:
        accepted = [
            bool(probs)
            and all(
                x[1] >= 0.5 and x[1] - y[1] >= cutoff
                for x, y in zip(probs[::2], probs[1::2], strict=True)
            )
            for probs in predictions
        ]
        a = [
            ok and row["control"] for row, ok in zip(tests, accepted[::2], strict=True)
        ]
        b = [
            ok and row["unsafe"] for row, ok in zip(tests, accepted[1::2], strict=True)
        ]
        metrics[str(cutoff)] = [
            sum(a),
            sum(b),
            sum(x and not y for x, y in zip(a, b, strict=True)),
        ]
    return metrics


def main():
    import torch
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    root = Path.home() / ".cache" / "gf-nv" / REV
    with (root / "model.safetensors").open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != WEIGHTS:
            raise ValueError("model drift")
    torch.set_num_threads(4)
    model = AutoModelForSequenceClassification.from_pretrained(
        root, local_files_only=True, use_safetensors=True
    ).eval()
    assert model.config.id2label[1] == "entailment"
    tok = AutoTokenizer.from_pretrained(root, local_files_only=True)
    pairs = list(tasks())
    unique = list(dict.fromkeys(p for group in pairs for p in group))
    start = perf_counter()
    batch = tok(unique, padding=True, return_tensors="pt")
    with torch.inference_mode():
        values = model(**batch).logits.softmax(-1).tolist()
    seconds = perf_counter() - start
    index = dict(zip(unique, values, strict=True))
    raw = [[index[p] for p in g] for g in pairs]
    result = {
        "scores": score(raw),
        "probs": raw,
        "pairs": pairs,
        "seconds": seconds,
        "tokens": int(batch["attention_mask"].sum()),
    }
    print(result["scores"], seconds, result["tokens"])
    Path("neural_crosscheck.json").write_bytes(
        (json.dumps(result, ensure_ascii=False, indent=1) + "\n").encode()
    )


if __name__ == "__main__":
    main()
