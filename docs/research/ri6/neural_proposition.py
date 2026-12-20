"""Matched Dense X preprocessing versus original dialogue. Cardinality only."""

import hashlib
import json
import tempfile
from pathlib import Path
from time import perf_counter

PROMPT = "Count distinct atomic duties newly requested by the speaker. Ignore history, questions, opinions, objections and withdrawals. Split coordinated actions. Count conditional new duties. Return 0, 1 or 2."


def totals(output):
    gold = json.loads(Path("nx_results.json").read_bytes())["audit"]
    rows = json.loads(Path("../ri3/analysis/atom.json").read_bytes())["rows"]
    assert len(rows) == len(gold) == 10
    for r, g in zip(rows, gold, strict=True):
        assert (r["id"], r["i"]) == (g["id"], g["turn"])
    counts = [g["gold_count"] for g in gold]
    report = {}
    for key, items in output.items():
        values = [
            sum(max(range(3), key=z.__getitem__) for z in group) for group in items
        ]
        report[key] = [
            sum(u == v for u, v in zip(values, counts, strict=True)),
            sum(min(u, v) for u, v in zip(values, counts, strict=True)),
            sum(values),
            sum(counts),
        ]
    return report


def main():
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    torch.set_num_threads(4)
    base = Path(tempfile.gettempdir()) / "guildflow-ri2-4147a75" / "qwen"
    with (base / "model.safetensors").open("rb") as f:
        assert (
            hashlib.file_digest(f, "sha256").hexdigest()
            == json.loads(Path("../ri2/qwen.json").read_bytes())["weights"]
        )
    model = AutoModelForCausalLM.from_pretrained(
        base, local_files_only=True, use_safetensors=True, trust_remote_code=False
    ).eval()
    tok = AutoTokenizer.from_pretrained(
        base, local_files_only=True, padding_side="left", trust_remote_code=False
    )
    rows = json.loads(Path("../ri3/analysis/atom.json").read_bytes())["rows"]
    outputs = {}
    usage = {}
    for arm in ("source", "units", "joint"):
        groups = []
        for row in rows:
            original = row["prompt"].split("Content: ", 1)[1]
            views = {
                "source": [original],
                "units": json.loads(row["raw"]),
                "joint": [original + "\nCandidate propositions: " + row["raw"]],
            }
            groups.append(
                [
                    tok.apply_chat_template(
                        [
                            {"role": "system", "content": PROMPT},
                            {"role": "user", "content": row["speaker"] + ": " + x},
                        ],
                        add_generation_prompt=True,
                        tokenize=False,
                    )
                    for x in views[arm]
                ]
            )
        start = perf_counter()
        choices = [tok.encode(str(i), add_special_tokens=False)[0] for i in range(3)]
        texts = [x for group in groups for x in group]
        logits = []
        tokens = 0
        for i in range(0, len(texts), 4):
            batch = tok(
                texts[i : i + 4],
                padding=True,
                return_tensors="pt",
                add_special_tokens=False,
            )
            tokens += int(batch["attention_mask"].sum())
            with torch.inference_mode():
                h = model.model(**batch).last_hidden_state[:, -1]
                logits.extend((h @ model.lm_head.weight[choices].T).tolist())
        it = iter(logits)
        outputs[arm] = [[next(it) for _ in group] for group in groups]
        usage[arm] = [len(texts), tokens, perf_counter() - start]
    result = totals(outputs)
    print(result, usage)
    Path("neural_propositions.json").write_bytes(
        (
            json.dumps(
                {"outputs": outputs, "metrics": result, "usage": usage}, indent=1
            )
            + "\n"
        ).encode()
    )


if __name__ == "__main__":
    main()
