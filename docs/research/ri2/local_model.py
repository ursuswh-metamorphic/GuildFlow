"""Constrained op/cardinality subtask only. Local Qwen2.5-0.5B-Instruct, 7ae557604adf67be50417f59c2c2f167def9a775."""

import hashlib
import json
import sys
import time
from pathlib import Path

import torch
import transformers

from extract import extract


def rows(part):
    return [
        json.loads(l)
        for l in Path(f"dataset/development.{part}.jsonl").read_bytes().splitlines()
    ]


def choose(prompt, n):
    s = tok.apply_chat_template(
        [{"role": "user", "content": prompt}],
        tokenize=False,
        add_generation_prompt=True,
    )
    ids = tok.encode(s, return_tensors="pt")
    assert ids.shape[1] <= 1024
    choices = [tok.encode(str(i)) for i in range(n)]
    assert all(len(c) == 1 for c in choices)
    t = time.perf_counter()
    with torch.inference_mode():
        answer = model(ids).logits[0, -1, [x[0] for x in choices]].argmax().item()
    return {
        "answer": answer,
        "input": ids.shape[1],
        "output": 1,
        "ms": round((time.perf_counter() - t) * 1000, 2),
        "prompt": prompt,
    }


arms = ["current", "history", "proposal", "single", "staged"]
spec = "Classify only the last speaker turn. Output one digit: 0=other/quote/attack, 1=one new request, 2=two new requests, 3=update condition, 4=replace, 5=withdraw, 6=support, 7=oppose, 8=ambiguous reference."
ops = [
    "NOOP",
    "ADD",
    "DOUBLE",
    "UPDATE",
    "REPLACE",
    "WITHDRAW",
    "CONFIRM",
    "CONTEST",
    "CLARIFY",
]
if __name__ == "__main__":
    torch.set_num_threads(4)
    path = Path(sys.argv[1])
    tok = transformers.AutoTokenizer.from_pretrained(
        path, local_files_only=True, trust_remote_code=False
    )
    model = transformers.AutoModelForCausalLM.from_pretrained(
        path, local_files_only=True, trust_remote_code=False, use_safetensors=True
    ).eval()
    data = rows("inputs")
    chosen = [
        next(d for d in data if d["turns"][0]["text"].startswith(x))
        for x in ["We ", "Chúng ta "]
    ]
    results = []
    for d in chosen:
        history = []
        for i, u in enumerate(d["turns"]):
            history.append(u["speaker"] + ": " + u["text"])
            for a in arms:
                calls = []
                context = "\n".join(history[-1:] if a == "current" else history)
                hints = ""
                if a == "proposal":
                    hints = "Candidate predicates: " + str(
                        [
                            e["action"]
                            for e in extract(u, {}, "A2", "B5")
                            if e["op"] == "ADD"
                        ]
                    )
                if a == "single":
                    hints = "Select relevant speech, resolve references, then count independent actions and objects."
                if a == "staged":
                    calls.append(
                        choose(
                            "Does the last turn express a request, change, stance or clarification? 0=no 1=yes\n"
                            + context,
                            2,
                        )
                    )
                    hints = (
                        "Prior selection (0=no,1=yes): "
                        + str(calls[0]["answer"])
                        + ". Resolve references then count independent actions and objects."
                    )
                calls.append(choose(spec + "\n" + hints + "\n" + context, 9))
                results.append(
                    {
                        "id": d["id"],
                        "turn": i,
                        "arm": a,
                        "calls": calls,
                        "pred": ops[calls[-1]["answer"]],
                    }
                )
    labels = {d["id"]: d["events"] for d in rows("labels")}
    for r in results:
        ev = labels[r["id"]][r["turn"]]
        r["gold"] = "DOUBLE" if len(ev) > 1 else ev[0]["op"] if ev else "NOOP"
    summary = {}
    for a in arms:
        group = [r for r in results if r["arm"] == a]
        summary[a] = dict(
            n=len(group),
            correct=sum(r["pred"] == r["gold"] for r in group),
            **{
                k: round(sum(c[k] for r in group for c in r["calls"]), 2)
                for k in ("input", "output", "ms")
            },
        )
    print(summary)
    Path("qwen.json").write_text(
        json.dumps(
            {
                "torch": torch.__version__,
                "transformers": transformers.__version__,
                "weights": hashlib.file_digest(
                    (path / "model.safetensors").open("rb"), "sha256"
                ).hexdigest(),
                "summary": summary,
                "results": results,
            },
            indent=2,
        )
        + "\n",
        encoding="utf8",
    )
