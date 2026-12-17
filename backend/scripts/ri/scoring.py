"""No model feedback or label access by generators. Missing references remain in denominator."""

from collections import Counter

from scripts.ri.dataset import LABEL
from scripts.ri.retrieval import words


def norm(s):
    return " ".join(words(s))


def score(rows, labels, source):
    if set(rows) != set(source):
        raise ValueError("Every case needs an explicit prediction list, even on failure")
    totals = Counter()
    conf = Counter()
    errors = []
    for key, items in rows.items():
        expected = labels[key]["atoms"]
        left = {norm(a["text"]): a for a in expected}
        assert len(left) == len(expected)
        totals["expected"] += len(left)
        totals["predicted"] += len(items)
        totals["oversplitCases"] += len(items) > len(left)
        totals["mergedCases"] += len(items) < len(left) and any(
            sum(set(words(a["text"])) <= set(words(p["text"])) for a in expected) > 1 for p in items
        )
        for a in expected:
            for m, i, j in a["qualifiers"]:
                totals["qualifiers"] += 1
                phrase = norm(source[key]["messages"][m][i:j])
                totals["preserved"] += any(
                    " " + phrase + " " in " " + norm(p["text"]) + " " for p in items
                )
        for p in items:
            a = left.pop(norm(p["text"]), None)
            label = p.get("scope", "UNMEASURED")
            gold = a["scope"] if a else "EXTRA"
            conf[gold, label] += 1
            totals["matched"] += a is not None
            totals["issued"] += label not in {"HOLD", "UNMEASURED"}
            totals["holds"] += label == "HOLD"
            totals["falseHolds"] += bool(label == "HOLD" and a and not a["clarify"])
            totals["positive"] += label == "IN_SCOPE"
            totals["wrongPositive"] += label == "IN_SCOPE" and label != gold
            totals["correct"] += gold == label
            totals["joint"] += bool(
                a
                and gold == label
                and set(a["evidence"]) == set(p.get("clauses", []))
                and p.get("supported", True)
                and not p.get("review", False)
            )
            if a is None or label not in {"UNMEASURED", gold}:
                errors.append([key, gold, label])
        for a in left.values():
            conf[a["scope"], "MISSING"] += 1
            errors.append([key, a["scope"], "MISSING"])
    e, p, m = totals["expected"], totals["predicted"], totals["matched"]
    result = dict(
        totals,
        precision=m / (p or 1),
        recall=m / e,
        f1=2 * m / (e + p),
        missing=e - m,
        extras=p - m,
        confusion={a + "/" + b: n for (a, b), n in conf.items()},
        errors=errors,
    )
    if all(b in {"UNMEASURED", "MISSING"} for _, b in conf):
        for k in ("joint", "correct", "issued", "positive", "wrongPositive", "holds", "falseHolds"):
            result.pop(k, None)
        return result
    per = {}
    for c in LABEL.values():
        g = sum(v for (a, _), v in conf.items() if a == c)
        n = sum(v for (_, b), v in conf.items() if b == c)
        tp = conf[c, c]
        if g:
            per[c] = dict(
                tp=tp,
                gold=g,
                predicted=n,
                precision=tp / (n or 1),
                recall=tp / g,
                f1=2 * tp / (g + n),
            )
    result.update(
        perClass=per,
        macro=sum(a["f1"] for a in per.values()) / len(per),
        selectiveAccuracy=totals["correct"] / totals["issued"] if totals["issued"] else None,
    )
    return result
