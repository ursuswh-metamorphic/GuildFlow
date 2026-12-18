"""Dev-only trained operation and reference controls. No free-running oracle claim."""

import hashlib
import json
import platform
import sys
import time
from pathlib import Path

import sklearn
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.pipeline import make_pipeline

sys.path.insert(0, "implementations")
import functools
import operator

from tracker import step


def get(split):
    path = Path(f"datasets/{split}.jsonl")
    raw = path.read_bytes()
    assert (
        hashlib.sha256(raw).hexdigest()
        == json.loads(Path("datasets/freeze.json").read_bytes())["sha256"][path.name]
    )
    return list(map(json.loads, raw.splitlines()))


def examples(docs):
    for d in docs:
        live = {}
        prev = ""
        for i, t in enumerate(d["turns"]):
            yield t, prev, live
            prev = t["text"]
            live = step(
                live,
                {"speaker": t["speaker"], "text": t["text"]},
                i,
                {k: t[k] for k in ("op", "items", "target")},
            )


def features(row, arm):
    t, prev, live = row
    x = t["text"].lower()
    if arm == "prefix":
        return prev + " next " + x
    if arm == "state":
        role = (
            "own"
            if any(z["speaker"] == t["speaker"] for z in live.values())
            else "other"
            if live
            else "start"
        )
        return f"{x} {role}"
    return x


def classify(train, held, arm):
    return (
        make_pipeline(
            TfidfVectorizer(
                analyzer="word" if arm == "word" else "char_wb",
                ngram_range=(1, 2) if arm == "word" else (2, 5),
                sublinear_tf=True,
            ),
            LogisticRegression(
                C=4, random_state=31337, class_weight="balanced", max_iter=500
            ),
        )
        .fit([features(x, arm) for x in train], [x[0]["op"] for x in train])
        .predict([features(x, arm) for x in held])
        .tolist()
    )


def score(y, p):
    return {
        "n": len(y),
        "hits": sum(a == b for a, b in zip(y, p, strict=True)),
        "macro": round(
            f1_score(y, p, labels=sorted(set(y)), average="macro", zero_division=0), 5
        ),
        "raw": p,
    }


def main():
    dev = get("dev")
    val = get("val")
    result = {
        "sklearn": sklearn.__version__,
        "python": platform.python_version(),
        "source": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }
    for name, folds in [
        ("dev_loo", [(dev[:i] + dev[i + 1 :], [d]) for i, d in enumerate(dev)]),
        ("validation", [(dev, val)]),
    ]:
        rows = list(examples(dev if name == "dev_loo" else val))
        y = [r[0]["op"] for r in rows]
        tables = {"gold": y, "noop": score(y, ["NOOP"] * len(y))}
        for arm in ["word", "char", "prefix", "state"]:
            start = time.perf_counter()
            p = functools.reduce(
                operator.iadd,
                [
                    classify(list(examples(train)), list(examples(held)), arm)
                    for train, held in folds
                ],
                [],
            )
            tables[arm] = dict(**score(y, p), seconds=time.perf_counter() - start)
        for restrict in (False, True):
            pairs = []
            for t, _, live in rows:
                if not t["target"]:
                    continue
                choices = [
                    k
                    for k, x in live.items()
                    if not restrict
                    or t["op"] in {"CONFIRM", "CONTEST"}
                    or x["speaker"] == t["speaker"]
                ]
                docs = [
                    " ".join(live[k][f] for f in ["action", "object", "condition"])
                    for k in choices
                ]
                v = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5))
                mat = v.fit_transform(docs)
                sims = (mat @ v.transform([t["text"]]).T).toarray().ravel()
                idx = max(range(len(choices)), key=lambda j: (sims[j], j))
                pairs.append([t["target"], choices[-1], choices[idx]])
            tables["masked" if restrict else "all"] = {
                "n": len(pairs),
                "recent": sum(a == b for a, b, _ in pairs),
                "lexical": sum(a == b for a, _, b in pairs),
                "rows": pairs,
            }
        result[name] = tables
        print(
            name,
            {k: v["hits"] for k, v in tables.items() if "hits" in v},
            [
                (tables[k]["recent"], tables[k]["lexical"], tables[k]["n"])
                for k in ("all", "masked")
            ],
        )
    Path("analysis/learned.json").write_bytes(
        (json.dumps(result, indent=2) + "\n").encode()
    )


if __name__ == "__main__":
    main()
