"""Execute inspected upstream components only, then a local sentence-selection control."""

from __future__ import annotations

import ast
import csv
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score

ROOT = Path(".ri2")


def verified(name, digest):
    content = (ROOT / name).read_bytes()
    if name.endswith(".py"):
        content = content.replace(b"\r\n", b"\n")
    if hashlib.sha256(content).hexdigest() != digest:
        raise ValueError(name)
    return content.decode("utf-8-sig")


def functions(path, digest, names):
    tree = ast.parse(verified(path, digest))
    selected = [
        n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name in names
    ]
    assert len(selected) == len(names)
    # Only pinned researcher-reviewed Python. No text from models or datasets is executed.
    ns = {}
    code = compile(ast.Module(selected, []), path, "exec")
    exec(code, ns)  # noqa: S102 - reviewed functions pinned by SHA-256 above
    return ns


def components():
    oie = functions(
        "openie6/data.py",
        "b8818978afda3eb7c7269a743513c72229934fea3b850742185995d6184ac593",
        (
            "coords_to_sentences",
            "get_sentences",
            "get_tree",
            "is_parent",
            "remove_unbreakable_conjuncts",
        ),
    )
    coord = {}
    for link in ["and", "or", "&", "nor"]:
        words = f"Users may export {link} print reports".split()
        hand = SimpleNamespace(cc=3, conjuncts=[(2, 2), (4, 4)])
        coord[link] = oie["coords_to_sentences"]({3: hand}, words)[0]
    base = "ReqLens/ReqLens/src/reqlens/agents/"
    dedup = functions(
        base + "extraction_agent.py",
        "b4169f3c51aec041ca8caea9ea9148652081cff97b4a2607d05894f5daa56a55",
        ["_deduplicate"],
    )["_deduplicate"]
    retrieve = functions(
        base + "evidence_agent.py",
        "13f8256aa4c2b21014cfb9962040ce64ccb013bd75d695e8fa57c32f098f2be7",
        ["_retrieve_evidence_spans"],
    )["_retrieve_evidence_spans"]
    index = SimpleNamespace(
        get_many=lambda keys: [k for k in keys if k == "Ada"],
        search_by_text=lambda text, top_k: ["fallback"],
    )
    candidates = [
        SimpleNamespace(text=t, speaker=s, source_span_ids=[s, "missing"])
        for s, t in [("Ada", "Print"), ("Lin", " print "), ("Ren", "Print.")]
    ]
    kept = dedup(candidates)
    return {
        "explicit_oracle_coordination": coord,
        "retained_speakers": [c.speaker for c in kept],
        "stub_index_lookup": [
            retrieve(SimpleNamespace(span_index=index), c) for c in candidates
        ],
    }


def selection():
    content = verified(
        "claimify.csv",
        "2f006e0a49f918bd5eb898e744c260fb3d8b9d4608e59a38225f80d71e5c4979",
    )
    rows = list(csv.DictReader(content.splitlines(keepends=True)))

    def fold(r):
        return (
            int(hashlib.sha256(r["question"].strip().lower().encode()).hexdigest(), 16)
            % 10
        )

    train = [r for r in rows if fold(r) < 8]
    test = [r for r in rows if fold(r) >= 8]

    def text(rs):
        return [r["sentence"].strip().lower() for r in rs]

    def label(rs):
        return [r["contains_factual_claim"] == "True" for r in rs]

    seen = set(text(train))
    clean = [r for r in test if r["sentence"].strip().lower() not in seen]
    vec = TfidfVectorizer(ngram_range=(1, 2), min_df=2)
    clf = LogisticRegression(max_iter=500).fit(
        vec.fit_transform(text(train)), label(train)
    )
    pred = clf.predict(vec.transform(text(clean))).tolist()

    def score(p):
        return f1_score(label(clean), p, average="macro")

    return {
        "rows": len(rows),
        "train": len(train),
        "eval_size": len(clean),
        "removed_overlaps": len(test) - len(clean),
        "always_true_macro_f1": score([True] * len(clean)),
        "tfidf_macro_f1": score(pred),
        "predictions": [
            [r["answer_id"], r["sentence_id"], y] for r, y in zip(clean, pred)
        ],
    }


if __name__ == "__main__":
    results = dict(**components(), claimify_control=selection())
    Path(__file__).with_name("components.json").write_text(
        json.dumps(results, indent=2) + "\n", encoding="utf8"
    )
    results["claimify_control"].pop("predictions")
    print(results)
