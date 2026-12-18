"""Reference ranking only. No state changes, tools or held-out benchmark access."""

import ast
import hashlib
import json
import platform
import re
import sys
from pathlib import Path
from time import perf_counter

import numpy as np
import sklearn
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

BASE = Path(__file__).resolve().parent
SOURCE = BASE / "memory.json"


def original(path):
    # Load only the inspected upstream method. No user/model-authored code.
    code = path.read_bytes().replace(b"\r\n", b"\n")
    if (
        hashlib.sha256(code).hexdigest()
        != "7d255e487b72a77d4b3443773ef83f8569fec45a1770221d2d9a41582ae897a9"
    ):
        raise ValueError("Unreviewed code")
    tree = ast.parse(code)
    cls = next(c for c in tree.body if isinstance(c, ast.ClassDef))
    tree.body = [
        next(
            f
            for f in cls.body
            if isinstance(f, ast.FunctionDef) and f.name == "select_k"
        )
    ]
    tree.body[0].returns = None
    for arg in tree.body[0].args.args:
        arg.annotation = None
    env = {"np": np, "cosine_similarity": cosine_similarity}
    exec(compile(tree, "reviewed", "exec"), env)  # noqa: S102 - pinned above
    return env["select_k"]


class Adapter:
    def __init__(self, x):
        self.retriever = self
        self.from_n_possible = len(x)
        self.discount_factor = 0.1
        self.x = x

    def data_item_to_label(self, t):
        return t

    def label_to_search_embedding(self, t):
        return self.x[t]


def rank(arm, hist, props, user, text, edit, upstream, gate=None):
    rows = [
        (i, owner, source, unit)
        for i, (owner, source, units) in enumerate(hist)
        for unit in units
    ]
    explicit = re.search(r"\bR(\d+)\b", text)
    if explicit:
        k = int(explicit[1]) - 1
        if k in range(len(rows)) and (not edit or rows[k][1] == user):
            return [k], k, 1
        return [], None, 0
    ids = [
        i
        for i, (turn, owner, _, _) in enumerate(rows)
        if (arm != "E3" or turn >= len(hist) - 3)
        and (arm == "raw" or not edit or owner == user)
    ]
    if not ids or arm == "E1":
        return [], None, 0

    def view(k):
        _, _, source, unit = rows[k]
        if arm == "E2":
            return " ".join(f"{u} {s}" for u, s, _ in hist) + " focus " + source
        if arm in ("E3", "E4"):
            return source
        if arm == "E5":
            return unit
        if arm == "E6":
            return props[k]
        if arm == "expanded":
            return source + " " + props[k]
        return unit + " " + props[k]

    docs = [view(i) for i in ids]
    vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True)
    mat = vec.fit_transform(docs).toarray()
    scores = (mat @ vec.transform([text]).toarray().T).ravel()
    order = sorted(range(len(ids)), key=lambda k: -scores[k])
    if arm == "diverse":
        a = Adapter(mat)
        rank_ids = upstream(
            a,
            iter([(k, float(np.sqrt(2 - 2 * min(1, scores[k])))) for k in order]),
            min(2, len(ids)),
        )[::-1]
    else:
        rank_ids = order[:2]
    margin = scores[order[0]] - (scores[order[1]] if len(order) > 1 else 0)
    if arm == "learned":
        features = [[float(scores[order[0]]), float(margin)]]
        if gate is None:
            return [], ids[order[0]], features[0]
        decision = bool(gate.predict(features)[0])
    else:
        decision = scores[order[0]] >= 0.24 and margin >= 0.06
    pred = ids[order[0]] if decision else None
    return [ids[i] for i in rank_ids], pred, sum(len(s) for s in docs)


def train_gate(dataset, held):
    # Leave whole thread out. Explicit IDs remain a separate bypass for all arms.
    X = []
    y = []
    for i, case in enumerate(dataset):
        if i == held:
            continue
        for speaker, text, edit, gold in case["queries"]:
            _, first, f = rank(
                "learned",
                case["history"],
                case["propositions"],
                speaker,
                text,
                edit,
                None,
            )
            if isinstance(f, list):
                X.append(f)
                y.append(first == gold)
    return make_pipeline(
        StandardScaler(), LogisticRegression(random_state=12, class_weight="balanced")
    ).fit(X, y)


def main(upstream):
    dataset = json.loads(SOURCE.read_bytes())
    results = {}
    for arm in [
        "E1",
        "E2",
        "E3",
        "E4",
        "E5",
        "E6",
        "E7",
        "raw",
        "expanded",
        "diverse",
        "learned",
    ]:
        if arm == "diverse" and upstream is None:
            continue
        rows = []
        for d, case in enumerate(dataset):
            gate = train_gate(dataset, d) if arm == "learned" else None
            owners = [u for u, _, units in case["history"] for _ in units]
            for i, (speaker, text, edit, gold) in enumerate(case["queries"]):
                t = perf_counter()
                top, pred, size = rank(
                    arm,
                    case["history"],
                    case["propositions"],
                    speaker,
                    text,
                    edit,
                    upstream,
                    gate,
                )
                rows.append(
                    {
                        "thread": d,
                        "index": i,
                        "top": top,
                        "prediction": pred,
                        "gold": gold,
                        "cross": gold is not None and owners[gold] != speaker,
                        "wrongOwner": edit
                        and pred is not None
                        and owners[pred] != speaker,
                        "chars": size,
                        "ms": round(1000 * (perf_counter() - t), 4),
                    }
                )
        definite = [r for r in rows if r["gold"] is not None]
        summary = {
            "target": sum(r["prediction"] == r["gold"] for r in definite),
            "recall2": sum(r["gold"] in r["top"] for r in definite),
            "cross": sum(r["prediction"] == r["gold"] and r["cross"] for r in definite),
            "reject": sum(r["gold"] is None and r["prediction"] is None for r in rows),
            "wrong": sum(
                r["prediction"] is not None and r["prediction"] != r["gold"]
                for r in rows
            ),
            "wrongOwner": sum(r["wrongOwner"] for r in rows),
            "ms": round(sum(r["ms"] for r in rows), 3),
            "chars": sum(r["chars"] for r in rows),
        }
        print(arm, summary)
        results[arm] = {"records": rows, "summary": summary}
    return {
        "python": platform.python_version(),
        "numpy": np.__version__,
        "sklearn": sklearn.__version__,
        "data": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        "arms": results,
    }


if __name__ == "__main__":
    res = main(original(Path(sys.argv[1])) if len(sys.argv) > 1 else None)
    print("cross", sum(r["cross"] for r in res["arms"]["E7"]["records"]))
    dest = "memory_results.json" if len(sys.argv) > 1 else "memory_subset.json"
    (BASE / dest).write_bytes((json.dumps(res, indent=2) + "\n").encode())
