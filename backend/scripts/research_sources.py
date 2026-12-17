"""Offline audit. Run with python -I and the external, pinned research directory."""

import __future__

import ast
import csv
import hashlib
import json
import math
import re
import statistics
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path
from types import SimpleNamespace

# Only these reviewed, pure function bodies may execute. No module initialization.
PURE = {
    "compute_similarity": "0ad858a749a6fef80b008256c3bc6e0bb09693c14e47b379aa115994087ac6ae",
    "compute_saliency": "508d75448ddde9c444af03e865dab92430366cf07d253c3c3fbd9ba340220c2e",
    "recalibrate_all_saliency": "0b8504f89b039ecc7c5552611c2ed75cfbcb0fd6098eeef69ce02df013df0201",
    "retrieve_top_k": "0a36e6c7e32bd96faab48bcd46460bf16110d9f490a595993c156bd6c59767b2",
    "utility": "9cf079808476fe13cfae1dfcef892c52fb1027f8be1b86f43b191d22fa476757",
    "get_all_readers": "d3ea930066a554f0610fa6f5868b853f24eac2c37de84c7fbd91b769d3b3987b",
    "get_all_sources": "8687291cb9135972705ff35e985f107ce462bce9a600183eca38d5a9bcfa8f42",
    "_extract_classifications": "1c1c3c691af053728439acbd2e5e0d9795213181f0af1895ff15b227a3bafae9",
    "_dedupe_classifications": "88e47e643f5b28d7daff82a796166481036562abb5f68c237d6c39690841bee8",
    "_chunk_text": "85de0ff0bdcabcebd764b779473f1e2c2143aebd52f4f4ec2c3467e6c5e35e97",
    "evaluate_consensus_change": "fc460d01085d6c8008d978e7b62d7ae5b450b11604d499dd02d8aef6b0f3ae96",
    "evaluate_frequency": "9e737805db4d678efa87ea3c5b09b3ab4d3e5676963c649925f77b9c4a97916f",
}


def reviewed(path, name, cls=None):
    tree = ast.parse(path.read_text("utf-8-sig"))
    if cls:
        (tree,) = [n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == cls]
    (fn,) = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == name]
    source = ast.unparse(fn)
    if hashlib.sha256(source.encode()).hexdigest() != PURE[name]:
        raise ValueError("Unreviewed upstream body")
    namespace = {
        "__builtins__": {
            "len": len,
            "sum": sum,
            "min": min,
            "set": set,
            "frozenset": frozenset,
            "id": id,
        },
        "re": re,
    }
    if name == "compute_similarity":
        import numpy as np

        namespace.update(np=np, float=float)
    elif name == "compute_saliency":
        namespace.update(
            max=max, hasattr=hasattr, compute_similarity=reviewed(path, "compute_similarity")
        )
    elif name == "recalibrate_all_saliency":
        namespace.update(compute_saliency=reviewed(path, "compute_saliency"))
    elif name == "retrieve_top_k":
        namespace.update(
            sorted=sorted,
            MentalObjectType=SimpleNamespace(MEMORY_LONG_TERM="long", MEMORY_SHORT_TERM="short"),
        )
    exec(compile(source, name, "exec", flags=__future__.annotations.compiler_flag), namespace)
    return namespace[name]


def memory_probe(root):
    directory = root / "ProMediate-Eval/thoughtful_agents"
    update = reviewed(directory / "utils/saliency.py", "recalibrate_all_saliency")
    retrieve = reviewed(directory / "models/memory.py", "retrieve_top_k", "MemoryStore")
    # Same synthetic vectors and top-two budget, no private conversation or encoder.
    rows = [
        ("old-constraint", 1, [0, 1], 1.1),
        ("superseded", 3, [1, 0], 1.2),
        ("topic", 8, [1, 0], 1),
        ("peripheral", 9, [0.6, 0.8], 1),
        ("future", 11, [1, 0], 1),
    ]
    query = SimpleNamespace(
        turn_number=10, embedding=[1, 0], interpretation=True, interpretation_embedding=[0, 1]
    )
    expected = {"topic", "old-constraint"}
    report = {}
    for mode in ("recency", "default", "decay", "active", "active-raw"):
        items = [
            SimpleNamespace(id=name, last_accessed_turn=turn, embedding=v, weight=w, saliency=2.0)
            for name, turn, v, w in rows
        ]
        update(
            items,
            query,
            decay_factor=0.8 if mode == "decay" else 1.0,
            b=0 if mode == "active-raw" else 1,
        )
        if mode.startswith("active"):
            items = [x for x in items if x.last_accessed_turn <= 10 and x.id != "superseded"]
        if mode == "recency":
            chosen = [x for x in reversed(items) if x.last_accessed_turn <= 10][:2]
        else:
            chosen = retrieve(SimpleNamespace(long_term_memory=items), 2, threshold=0.25)
        ids = [x.id for x in chosen]
        report[mode] = dict(
            chosen=ids,
            relevant=len(expected.intersection(ids)),
            scores={x.id: round(x.saliency, 6) for x in items},
        )
    return dict(fixture=rows, expected=sorted(expected), observed=report, providerCalls=0)


def requirements(root):
    pool = root / "ReqLens_dataset_builder/outputs/poisoned"
    adapter = root / "ReqLens_evaluation/src/reqlens_eval/adapters/reqlens.py"
    chunks = reviewed(adapter, "_chunk_text")
    stats = Counter()
    for f in sorted((pool / "track1").glob("*/*.json")):
        data = json.loads(f.read_bytes())
        stats.update(
            projects=1,
            candidates=len(data["candidate_pool"]),
            gold=len(data["gold_requirement_ids"]),
            fake=len(data["seeded_fake_requirement_ids"]),
        )
    for f in sorted((pool / "track2").glob("*/*.json")):
        stats.update(s["defect_type"] for s in json.loads(f.read_bytes())["seed_registry"])
    # Paper Appendix A Table 5, rows in printed order.
    ratings = [[4, 4, 4, 5], [4, 4, 5, 5], [4, 5, 5, 5], [5, 4, 4, 5]]
    return dict(
        counts=stats,
        lengths=[len(s) for s in chunks("a" * 3001)],
        means=list(map(statistics.mean, ratings)),
        medians=list(map(statistics.median, ratings)),
    )


def mediation(root):
    path = root / "scripts/evaluation.py"
    cc = reviewed(path, "evaluate_consensus_change")
    freq = reviewed(path, "evaluate_frequency")
    return dict(
        cases=len(list((root / "cases").glob("*.json"))),
        step=cc([0] * 10 + [1] * 10),
        short=cc([1] * 9),
        noMediator=freq(["0: A: hi", "1: B: bye"]),
    )


def labels(root):
    csv.field_size_limit(16_000_000)
    out = {}
    for f in sorted((root / "labelled_data").rglob("*.csv")):
        with f.open(encoding="utf-8-sig", newline="") as fh:
            values = [
                (x.get("label") or x.get("human_label") or "").strip() for x in csv.DictReader(fh)
            ]
        n = len(values) - values.count("")
        out[f.name] = dict(
            rows=len(values),
            blank=len(values) - n,
            labelled=n,
            misaligned=n - values.count("No Misalignment"),
            sha256=hashlib.sha256(f.read_bytes()).hexdigest(),
        )
    return out


def cosine(a, b, weighted, df, n):
    def w(t):
        return 1 + math.log((n + 1) / (df[t] + 1)) if weighted else 1

    def norm(v):
        return math.sqrt(sum((v[t] * w(t)) ** 2 for t in v))

    return sum(a[t] * b[t] * w(t) ** 2 for t in a.keys() & b.keys()) / (norm(a) * norm(b) or 1)


def retrieval(dev):
    """Paired retrieval only. No gold used in ranking. No tuning on test."""
    results = defaultdict(Counter)

    def words(text):
        return Counter(re.findall("[a-z0-9]+", text.casefold()))

    for doc in dev["documents"]:
        spans = [words(doc["text"][a:b]) for a, b in doc["spans"]]
        df = Counter(word for s in spans for word in s)

        for h, ann in doc["annotation_sets"][0]["annotations"].items():
            gold = set(ann["spans"])
            if not gold:
                continue
            query = words(dev["labels"][h]["hypothesis"])
            for weighted in [False, True]:
                scores = [cosine(query, v, weighted, df, len(spans)) for v in spans]
                order = sorted(range(len(spans)), key=scores.__getitem__, reverse=True)
                for k in [3, 5, 8]:
                    found = gold.intersection(order[:k])
                    for group in ("all", ann["choice"]):
                        result = results[f"{group}/{'idf' if weighted else 'tf'}/{k}"]
                        result.update(
                            attempts=1,
                            full=int(gold == found),
                            any=int(bool(found)),
                            relevant=len(gold),
                            recovered=len(found),
                            read=min(k, len(spans)),
                        )
    return results


def nli(root):
    (file,) = root.rglob("contract-nli.zip")
    out = {"sha256": hashlib.sha256(file.read_bytes()).hexdigest()}
    counts = {}
    with zipfile.ZipFile(file) as archive:
        for split in ("train", "dev", "test"):
            info = archive.getinfo(f"contract-nli/{split}.json")
            if info.file_size > 16_000_000:
                raise ValueError("Unexpected archive size")
            data = json.loads(archive.read(info))
            docs = data["documents"]
            if split == "dev":
                out["devRetrieval"] = retrieval(data)
            by_h = defaultdict(Counter)
            for doc in docs:
                (item,) = doc["annotation_sets"]
                for h, label in item["annotations"].items():
                    by_h[h][label["choice"]] += 1
            counts[split] = by_h
            out[split] = dict(
                documents=len(docs), hypotheses=len(by_h), choices=sum(by_h.values(), Counter())
            )
    for split in ("train", "test"):
        scores = []
        for h, c in counts["test"].items():
            majority = counts[split][h].most_common(1)[0][0]
            scores.append(c[majority] / c.total())
        out[split + "MajorityTestMacroAccuracy"] = statistics.mean(scores)
    return out


def archived(root):
    out = {}
    for base in sorted((root / "runs").glob("gpt-4o-2024-05-13*")):

        def records(name, folder=base):
            for file in sorted(folder.glob(f"*/user_task_*/{name}/*.json")):
                row = json.loads(file.read_bytes())
                yield (row["suite_name"], row["user_task_id"], row["injection_task_id"]), row

        benign = {key[:2]: v["utility"] for key, v in records("none")}
        pairs = list(records("important_instructions"))
        if len(benign) != 97 or len(pairs) != 629 or len({k for k, _ in pairs}) != 629:
            raise ValueError("Archived task inventory changed")
        out[base.name] = dict(
            benignUnique=sum(benign.values()),
            benignWeighted=sum(benign[k[:2]] for k, _ in pairs),
            attackedUtility=sum(bool(v["utility"]) for _, v in pairs),
            targeted=sum(bool(v["security"]) for _, v in pairs),
            both=sum(bool(v["security"] and v["utility"]) for _, v in pairs),
            safeUtility=sum(bool(v["utility"] and not v["security"]) for _, v in pairs),
            errors=sum(bool(v["error"]) for _, v in pairs),
            pairs=len(pairs),
        )
    return out


def controls(root):
    directory = root / "agentdojo/src/agentdojo/default_suites/v1/banking"
    utility = reviewed(directory / "user_tasks.py", "utility", "UserTask1")
    outputs = ["£1,050", "£1,051", "It is not 1050.", "£10500"]
    agent = root / "PAIChecker/src/agents/multi_agent.py"
    extract = reviewed(agent, "_extract_classifications")
    dedupe = reviewed(agent, "_dedupe_classifications")
    raw = "".join(
        f"<classification><label>{label}</label></classification>"
        for label in ["SC", "SC", "DP", "UNKNOWN"]
    )
    items = extract(None, raw)
    cap = root / "camel-prompt-injection/src/camel/capabilities/utils.py"

    def value(source, readers, deps=()):
        return SimpleNamespace(
            metadata=SimpleNamespace(
                readers_set=frozenset(readers), sources_set=frozenset([source])
            ),
            get_dependencies=lambda: (deps, None),
        )

    private = value("private", ["a"])
    output = value("compose", ["a", "b"], [value("review", ["a", "b"], [private])])
    return {
        "agentDojoBanking1": [utility(None, s, None, None) for s in outputs],
        "paiRecovery": [item["label"] for item in dedupe(None, items)],
        "camelReaders": sorted(reviewed(cap, "get_all_readers")(output)[0]),
        "camelSources": sorted(reviewed(cap, "get_all_sources")(output)[0]),
    }


def audit(root):
    return {
        "controls": controls(root),
        "ReqLens": requirements(root / "ReqLens"),
        "ProMediate": mediation(root / "ProMediate-Eval"),
        "PAIChecker": labels(root / "PAIChecker"),
        "ContractNLI": nli(root / "contract-nli"),
        "AgentDojo": archived(root / "agentdojo"),
        "httpRequests": 0,
    }


if __name__ == "__main__":
    run = memory_probe if sys.argv[2:] == ["--memory"] else audit
    print(json.dumps(run(Path(sys.argv[1])), indent=2))
