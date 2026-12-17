"""Rank first, join annotations only in evaluate(). All power comes from the local document."""

import hashlib
import json
import math
import re
import statistics
import sys
import time
import zipfile
from collections import Counter
from pathlib import Path

from scripts.ri.dataset import ROOT, eligible, load, save

METHODS = ["ER0", "ER1", "ER2", "ER3", "ER5", "ER6", "ER7"]
LIMIT = {
    "not",
    "except",
    "unless",
    "excluded",
    "only",
    "without",
    "prohibited",
    "subject",
    "không",
    "trừ",
    "chỉ",
}


def words(t):
    return re.findall(r"[\w-]+", t.casefold())


def ranking(query, clauses):
    q = Counter(words(query))
    docs = {k: Counter(words(v)) for k, v in clauses.items()}
    n = len(docs)
    df = Counter(t for d in docs.values() for t in d)
    avg = sum(d.total() for d in docs.values()) / (n or 1) or 1

    def order(scores):
        return sorted(scores, key=scores.get, reverse=True)

    def cosine(d, w):
        def norm(a):
            return math.sqrt(sum((v * w.get(t, 1)) ** 2 for t, v in a.items()))

        return sum(q[t] * d[t] * w.get(t, 1) ** 2 for t in q if t in d) / (norm(q) * norm(d) or 1)

    weights = {t: 1 + math.log((1 + n) / (1 + df[t])) for t in sorted(df.keys() | q.keys())}

    def bm(d):
        return sum(
            math.log(1 + (n - df[t] + 0.5) / (df[t] + 0.5))
            * d[t]
            * 2.2
            / (d[t] + 1.2 * (0.25 + 0.75 * d.total() / avg))
            for t in q
            if t in d
        )

    tf = order({k: cosine(d, {}) for k, d in docs.items()})
    idf = order({k: cosine(d, weights) for k, d in docs.items()})
    sparse = order({k: bm(d) for k, d in docs.items()})

    def rr(xs):
        return {k: 1 / (10 + i) for i, k in enumerate(xs, 1)}

    a, b = rr(idf), rr(sparse)
    fusion = order({k: a[k] + b[k] for k in docs})
    pairs = set(zip(words(query), words(query)[1:], strict=False))

    def bonus(k):
        t = words(clauses[k])
        return len(pairs.intersection(zip(t, t[1:], strict=False))) / (len(pairs) or 1)

    rerank = order({k: a[k] + b[k] + 0.05 * bonus(k) for k in docs})
    counter = list(rerank)
    for k in rerank[1:]:
        if LIMIT.intersection(docs[k]) and (q.keys() & docs[k].keys()) - LIMIT:
            counter.remove(k)
            counter.insert(1, k)
            break
    return dict(zip(METHODS, [list(docs), tf, idf, sparse, fusion, rerank, counter], strict=True))


def select(order, clauses, k, full=False):
    result = []
    count = 0
    for i in order:
        size = len(clauses[i].split())
        if not full and count + size > 512:
            continue
        result.append(i)
        count += size
        if not full and len(result) == k:
            break
    return result, count


def metrics(rows):
    evidence = [x for x in rows if x["gold"]]
    relevant = found = read = full = 0
    rr = dcg = 0
    roles, hit = Counter(), Counter()
    for x in evidence:
        g = x["gold"]
        ids = x["read"]
        ranks = [i for i, key in enumerate(ids, 1) if key in g]
        relevant += len(g)
        found += len(ranks)
        full += len(ranks) == len(g)
        read += len(ids)
        rr += 1 / ranks[0] if ranks else 0
        dcg += sum(1 / math.log2(i + 1) for i in ranks) / sum(
            1 / math.log2(i + 2) for i in range(min(len(g), x["k"]))
        )
        roles.update(g.values())
        hit.update(g[i] for i in ids if i in g)
    return dict(
        queries=len(rows),
        withGold=len(evidence),
        emptyGold=len(rows) - len(evidence),
        found=found,
        total=relevant,
        read=read,
        complete=full,
        spanRecall=found / (relevant or 1),
        precision=found / (read or 1),
        irrelevantRate=1 - found / read if read else None,
        mrr=rr / (len(evidence) or 1),
        ndcg=dcg / (len(evidence) or 1),
        byRole={k: [hit[k], n] for k, n in roles.items()},
        meanWords=statistics.mean(x["words"] for x in rows),
    )


def evaluate(tasks, ks):
    traces = {}
    times = []
    for key, query, clauses, gold in tasks:
        start = time.perf_counter_ns()
        ranked = ranking(query, clauses)
        times.append(time.perf_counter_ns() - start)
        for name, order in ranked.items():
            for k in [len(order)] if name == "ER0" else ks:
                subset, count = select(order, clauses, k, name == "ER0")
                cfg = name if name == "ER0" else f"{name}@{k}"
                traces.setdefault(cfg, []).append(
                    dict(id=key, read=subset, k=k, gold=gold, words=count)
                )
    return dict(
        metrics={k: metrics(v) for k, v in traces.items()},
        rankAllMedianUs=statistics.median(times) / 1000,
        rankAllMs=sum(times) / 1e6,
    ), traces


def guild(partition):
    data, labels = load()
    return [
        (a["id"], a["text"], eligible(c), a["evidence"])
        for c in data
        if c["partition"] == partition
        for a in labels[c["id"]]["atoms"]
    ]


def contract(root):
    (path,) = root.rglob("contract-nli.zip")
    prior = json.loads((ROOT.parent / "runs/upstream-v4.json").read_bytes())["ContractNLI"]
    if hashlib.sha256(path.read_bytes()).hexdigest() != prior["sha256"]:
        raise ValueError("ContractNLI archive changed")
    with zipfile.ZipFile(path) as z:
        dev = json.loads(z.read("contract-nli/dev.json"))
    for n, doc in enumerate(dev["documents"]):
        spans = {str(i): doc["text"][a:b] for i, (a, b) in enumerate(doc["spans"])}
        for h, label in doc["annotation_sets"][0]["annotations"].items():
            yield (
                f"{n}.{h}",
                dev["labels"][h]["hypothesis"],
                spans,
                {str(i): label["choice"] for i in label["spans"]},
            )


if __name__ == "__main__":
    name = sys.argv[1]
    if name not in {"development", "validation", "contract"}:
        raise ValueError("Unregistered split")
    result, trace = evaluate(
        contract(Path(sys.argv[2])) if name == "contract" else guild(name),
        [3, 8] if name == "contract" else [3],
    )
    save(f"runs/{name}-retrieval.json", result)
    # Numeric span indices only for the third-party corpus. Preserve source order.
    if name == "contract":
        trace = {k: [r["read"] for r in v] for k, v in trace.items() if k != "ER0"}
        trace["order"] = [x[0] for x in contract(Path(sys.argv[2]))]
    (ROOT / f"runs/{name}-ranking.json").write_text(
        json.dumps(trace, separators=(",", ":")), encoding="utf8"
    )
    for method, row in result["metrics"].items():
        print(
            method,
            row["found"],
            row["total"],
            row["complete"],
            row["withGold"],
            round(row["meanWords"], 1),
        )
