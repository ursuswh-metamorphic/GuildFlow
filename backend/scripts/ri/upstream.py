"""Run reviewed pure methods only, with pinned bodies. No module imports from clones."""

import __future__

import ast
import collections
import hashlib
import json
import sys
from itertools import combinations
from pathlib import Path
from types import SimpleNamespace as Obj

from scripts.research_pool import pool
from scripts.research_sources import nli, requirements

BODIES = {
    "_deduplicate": "66fd3ffb001042285a245a77b46ef12b3620eed52d80360bd778a97214ccbe55",
    "_generate_candidate_pairs": "b2ef73853375aa2b34e4f8f71b937af134efffc72e58769f6f7b7e6926e60a86",
    "_retrieve_evidence_spans": "015d08947beb4cfd473b3186cadaef68709e64f1db3b6363be77632ee57750de",
    "compute_predictions_logits": (
        "e0faa21bde0dad43be7a8f61470a557cdf666fbb5138259fb7bf9910938fae1e"
    ),
}


def reviewed(path, name, **extra):
    tree = ast.parse(path.read_bytes())
    (node,) = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == name]
    src = ast.unparse(node)
    if hashlib.sha256(src.encode()).hexdigest() != BODIES[name]:
        raise ValueError("Upstream method changed")
    ns = dict(
        __builtins__=dict(
            len=len,
            list=list,
            set=set,
            sorted=sorted,
            enumerate=enumerate,
            abs=abs,
            staticmethod=staticmethod,
        ),
        combinations=combinations,
        **extra,
    )
    exec(compile(src, name, "exec", flags=__future__.annotations.compiler_flag), ns)
    return ns[name]


def probe(root):
    import numpy as np

    # Warm NumPy's lazy reduction modules before entering the restricted namespace.
    np.ones((2, 2)).mean(0)
    np.ones((2, 2)).sum(0)
    agents = root / "ReqLens/ReqLens/src/reqlens/agents"
    dedup = reviewed(agents / "extraction_agent.py", "_deduplicate")
    pairs = reviewed(agents / "dependency_agent.py", "_generate_candidate_pairs")
    link = reviewed(agents / "evidence_agent.py", "_retrieve_evidence_spans")
    examples = [
        Obj(id=i, text=s)
        for i, s in enumerate(["Show status", " show STATUS ", "Show status.", "Hide status"])
    ]
    index = Obj(
        get_many=lambda ids: [s for s in ids if s == "linked"],
        search_by_text=lambda q, top_k: list(range(top_k)),
    )
    links = [
        link(Obj(span_index=index), Obj(source_span_ids=ids, text="q"))
        for ids in [["linked", "missing"], ["missing"], []]
    ]
    counts = {}
    for n in [20, 21]:
        rows = [Obj(id=i) for i in range(n)]
        selected = pairs(Obj(vector_store=None), rows)
        counts[n] = dict(
            total=n * (n - 1) // 2, selected=len(selected), lastPair=tuple(rows[-2:]) in selected
        )

    def softmax(x, axis=0):
        values = np.exp(np.asarray(x) - np.max(x, axis=axis, keepdims=True))
        return values / values.sum(axis=axis, keepdims=True)

    aggregate = reviewed(
        root / "contract-nli-bert/contract_nli/postprocess.py",
        "compute_predictions_logits",
        np=np,
        collections=collections,
        softmax=softmax,
        IdentificationClassificationResult=Obj,
    )
    # Two overlapping windows, fixed probabilities. Control of aggregation only.
    features = [
        Obj(example_index=0, unique_id=i, span_to_orig_map={0: [i], 1: [i + 1]}) for i in range(2)
    ]
    logits = [
        Obj(unique_id=i, class_logits=np.log(c), span_logits=np.log([[1 - s, s]] * 2))
        for i, (s, c) in enumerate([(0.9, [0.8, 0.1, 0.1]), (0.1, [0.05, 0.05, 0.9])])
    ]
    controls = {}
    for weighted in (False, True):
        (out,) = aggregate([Obj(data_id="a", splits=[0, 1, 2])], features, logits, weighted, None)
        controls[str(weighted)] = dict(
            span=out.span_probs[:, 1].round(5).tolist(), relation=out.class_probs.round(5).tolist()
        )
    upstream = json.loads(
        (Path(__file__).resolve().parents[3] / "docs/research/runs/upstream-v4.json").read_bytes()
    )
    if (
        nli(root / "contract-nli") != upstream["ContractNLI"]
        or requirements(root / "ReqLens") != upstream["ReqLens"]
    ):
        raise ValueError("Earlier replay drift")
    return dict(
        bodies=BODIES,
        retained=[x.id for x in dedup(examples)],
        links=links,
        pairs=counts,
        windows=controls,
        pool=pool(root / "ReqLens")["summary"],
        matchedPreviousInventory=True,
    )


if __name__ == "__main__":
    print(json.dumps(probe(Path(sys.argv[1])), indent=2))
