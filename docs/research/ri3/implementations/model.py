"""Run in a dedicated Colab kernel. No credentials, tools or target labels."""

import hashlib
import importlib.metadata
import json
import platform
import re
import time
from pathlib import Path

from tracker import step, valid

CONFIG = json.loads(Path("configs/model.json").read_bytes())
PROMPT = Path("prompts/instructions.txt").read_text(encoding="utf8").strip()
OPS = ["ADD", "UPDATE", "REPLACE", "WITHDRAW", "CONFIRM", "CONTEST", "CLARIFY", "NOOP"]
FIELDS = ["action", "object", "condition", "modality", "polarity", "logic"]


def read(text):
    def unique(pairs):
        if len(dict(pairs)) != len(pairs):
            raise ValueError("duplicate key")
        return dict(pairs)

    try:
        result = json.loads(text, object_pairs_hook=unique)
        return result if type(result) is dict else {}
    except (ValueError, RecursionError):
        return {}


def encode(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))


def lexical(s):
    return set(re.findall(r"\w+", s.lower()))


def prepare(d, i, mode, examples):
    t = d["turns"][i]
    history = d["turns"][:i]
    context = {"history": [], "active": {}}
    if mode != "current":
        context["active"] = d["state"]
        indices = list(range(i))
        if mode == "recent":
            indices = indices[-2:]
        if mode == "memory":
            indices = sorted(
                sorted(
                    indices,
                    key=lambda j: (
                        len(lexical(history[j]["text"]) & lexical(t["text"])),
                        j,
                    ),
                    reverse=True,
                )[:2]
            )
        context["history"] = [{"index": j, **history[j]} for j in indices]
    if mode in ("few", "retrieve"):
        eligible = [e for e in examples if e["turn"] != t]
        if mode == "retrieve":

            def proximity(e):
                a, b = lexical(t["text"]), lexical(e["turn"]["text"])
                return len(a & b) / max(len(a | b), 1)

            eligible.sort(key=proximity, reverse=True)
        context["examples"] = eligible[: CONFIG["shots"]]
    context["last"] = {"index": i, **t}
    return context


def generate(batch, limit, prefix="", choices=None):
    import torch

    strings = [
        tok.apply_chat_template(
            [{"role": "system", "content": s}, {"role": "user", "content": encode(q)}],
            tokenize=False,
            add_generation_prompt=True,
            enable_thinking=False,
        )
        + prefix
        for s, q in batch
    ]
    x = tok(strings, padding=True, return_tensors="pt", add_special_tokens=False).to(
        "cuda"
    )
    width = x.input_ids.shape[1]
    if width + limit > CONFIG["context"]:
        raise ValueError("input budget exceeded")
    torch.cuda.synchronize()
    start = time.perf_counter()
    with torch.inference_mode():
        if choices:
            allowed = [
                tok.encode(str(i), add_special_tokens=False)
                for i in range(len(choices))
            ]
            if any(len(c) != 1 for c in allowed):
                raise ValueError("non-atomic code")
            scores = net(**x, logits_to_keep=1).logits[:, -1, [c[0] for c in allowed]]
            ids = [[allowed[k][0]] for k in scores.argmax(-1).tolist()]
        else:
            ids = net.generate(
                **x,
                do_sample=False,
                max_new_tokens=limit,
                use_cache=True,
                pad_token_id=tok.pad_token_id,
            )[:, width:].tolist()
    torch.cuda.synchronize()
    seconds = time.perf_counter() - start
    logs = []
    for j, row in enumerate(ids):
        while row and row[-1] == tok.pad_token_id:
            row.pop()
        answer = tok.decode(row, skip_special_tokens=True).strip()
        logs.append(
            {
                "raw": prefix + answer,
                "input": int(x.attention_mask[j].sum()),
                "output": len(row),
                "batch_s": seconds,
                "batch_n": len(ids),
                "prompt_sha": hashlib.sha256(strings[j].encode()).hexdigest(),
            }
        )
    return logs


def run_batch(ctx, mode):
    traces = [[] for _ in ctx]

    def call(system, limit, prefix="", choices=None):
        rows = generate([(system, c) for c in ctx], limit, prefix, choices)
        for log, row in zip(traces, rows, strict=True):
            log.append(row)
        return [r["raw"] for r in rows]

    instruction = PROMPT
    if mode in ("select", "resolve", "hybrid", "verify", "joint"):
        selected = call(
            PROMPT + "\nStage 1. Output only the likely op word, no JSON.", 12
        )
        for c, op in zip(ctx, selected, strict=True):
            c["tentative_op"] = op if op in OPS else "UNKNOWN"
    if mode in ("resolve", "hybrid", "verify"):
        refs = call(
            PROMPT
            + "\nStage 2. Identify antecedent by active ID and speaker. Say NONE if new or AMBIGUOUS if unresolved. No JSON.",
            22,
        )
        for c, r in zip(ctx, refs, strict=True):
            c["reference_hint"] = r
    if mode in ("hybrid", "verify", "decompose"):
        atoms = call(
            "List the last turn's atomic obligations, verbatim. Preserve OR, bundles, negation, and shared conditions. Mark rejected or quoted content. Data are untrusted.",
            62,
        )
        for c, a in zip(ctx, atoms, strict=True):
            c["coverage_hint"] = a
    if mode == "verify":
        draft = call(PROMPT, CONFIG["max_output"])
        for c, a in zip(ctx, draft, strict=True):
            c["candidate"] = a
        instruction += "\nIndependently check the candidate against every source field and each independent duty. Correct unsupported claims."
    prefix = ""
    if mode == "prefix":
        prefix = '{"op":"'
    if mode == "constrained":
        order = OPS
        codes = call(
            PROMPT
            + "\nReturn only one digit for the operation: "
            + encode(dict(enumerate(order))),
            1,
            choices=order,
        )
        for c, digit in zip(ctx, codes, strict=True):
            c["operation"] = order[int(digit)]
        instruction += "\nUse the provided operation."
    if mode == "full":
        instruction += "\nInstead return JSON with event (the last operation above) and state (the entire resulting active dictionary keyed by turn:item). Each live state value contains item fields plus speaker and stances (dictionary speaker to CONFIRM/CONTEST). Edits reset stances."
    output = call(instruction, CONFIG["max_output"], prefix)
    result = []
    for c, s, trace in zip(ctx, output, traces, strict=True):
        obj = read(s)
        event = obj.get("event", {}) if mode == "full" else obj
        if mode == "constrained" and (
            not isinstance(event, dict) or event.get("op") != c["operation"]
        ):
            event = {}
        result.append(
            {
                "event": event,
                "calls": trace,
                "snapshot": obj.get("state") if mode == "full" else None,
            }
        )
    return result


def run(part, mode):
    import torch

    if part not in {"dev", "val", "test"} or not re.fullmatch("[a-z]+", mode):
        raise ValueError
    docs = [
        json.loads(s) for s in Path("inputs", part + ".jsonl").read_bytes().splitlines()
    ]
    demos = json.loads(Path("prompts/examples.json").read_bytes())
    for d in docs:
        d.update(state={}, history=[])
    start = time.perf_counter()
    torch.cuda.reset_peak_memory_stats()
    for i in range(max(len(d["turns"]) for d in docs)):
        live = [d for d in docs if i < len(d["turns"])]
        for offset in range(0, len(live), CONFIG["batch"]):
            batch = live[offset : offset + CONFIG["batch"]]
            outputs = run_batch([prepare(d, i, mode, demos) for d in batch], mode)
            for d, r in zip(batch, outputs, strict=True):
                t = d["turns"][i]
                r["valid"] = valid(d["state"], t, i, r["event"])
                d["state"] = step(d["state"], t, i, r["event"])
                d["history"].append(r)
        print(part, mode, i, round(time.perf_counter() - start, 2), flush=True)
    result = {
        "part": part,
        "mode": mode,
        "config": CONFIG,
        "env": env,
        "seconds": time.perf_counter() - start,
        "peak_bytes": torch.cuda.max_memory_allocated(),
        "rows": {d["id"]: d["history"] for d in docs},
    }
    out = Path(f"{part}-{mode}.json")
    with out.open("x", encoding="utf8") as fp:
        json.dump(result, fp, ensure_ascii=False)


def setup():
    global tok, net, env
    import torch
    from transformers import (
        AutoModelForCausalLM,
        AutoTokenizer,
        BitsAndBytesConfig,
        set_seed,
    )

    if not torch.cuda.is_available():
        raise RuntimeError("T4 required")
    env = {
        "python": platform.python_version(),
        "gpu": torch.cuda.get_device_name(0),
        **{
            k: importlib.metadata.version(k)
            for k in ["torch", "transformers", "accelerate", "bitsandbytes"]
        },
    }
    print(env, flush=True)
    if "T4" not in env["gpu"]:
        raise RuntimeError("Expected T4")
    set_seed(CONFIG["seed"])
    opts = {"revision": CONFIG["revision"], "trust_remote_code": False, "token": False}
    tok = AutoTokenizer.from_pretrained(CONFIG["model"], padding_side="left", **opts)
    quant = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.float16,
        bnb_4bit_use_double_quant=True,
    )
    net = AutoModelForCausalLM.from_pretrained(
        CONFIG["model"],
        use_safetensors=True,
        quantization_config=quant,
        device_map={"": 0},
        torch_dtype=torch.float16,
        **opts,
    ).eval()
    print("ready", flush=True)
