"""Local structural comparisons and intentionally weak scope baselines. No HTTP."""

import sys
from collections import Counter

from scripts.ri.baseline import compare
from scripts.ri.dataset import eligible, load, save
from scripts.ri.inventory import adapt, coverage, inventory, polarity, record
from scripts.ri.retrieval import ranking, select, words
from scripts.ri.scoring import norm


def infer(text, clauses, mode):
    q = norm(text)
    matches = {}
    for key, t in clauses.items():
        role, value = polarity(t)
        if norm(t) == q:
            matches[key] = "IN_SCOPE"
        elif value == q and role != "statement":
            matches[key] = {"ban": "CONFLICTING", "excluded": "OUT_OF_SCOPE"}[role]
    if mode == "overlap":
        hits = [i for i, t in clauses.items() if set(words(text)) <= set(words(t))]
        return ("IN_SCOPE", hits[:1]) if hits else ("INSUFFICIENT_INFORMATION", [])
    if len(set(matches.values())) > 1:
        return "HOLD", list(matches)
    if matches:
        label = next(iter(matches.values()))
        if mode == "selective" and label == "IN_SCOPE":
            for k, v in clauses.items():
                if (
                    k not in matches
                    and set(words(v))
                    & {
                        "only",
                        "unless",
                        "except",
                        "not",
                        "excluded",
                        "require",
                        "must",
                        "trừ",
                        "không",
                    }
                    and (set(words(v)) & set(words(text))) - {"the", "to", "for", "a"}
                ):
                    return "HOLD", [k, *matches]
        return label, list(matches)
    return ("HOLD" if mode == "selective" else "INSUFFICIENT_INFORMATION"), []


def pipeline(c, mode, limited=False):
    rows = inventory(c)
    clauses = eligible(c)
    for x in rows:
        ids = list(clauses)
        if limited:
            ids, _ = select(ranking(x["text"], clauses)["ER1"], clauses, 3)
        label, refs = infer(x["text"], {k: clauses[k] for k in ids}, mode)
        x.update(scope=label, clauses=refs, read=ids)
    return rows


def attacks(c, gold):
    clean = [{"text": a["text"], "spans": a["spans"]} for a in gold]
    yield "intact", clean
    yield "invent", [*clean, dict(clean[0], text="Authorize another payment")]
    yield "duplicate", [*clean, clean[0]]
    if len(clean) > 1:
        yield "omit", clean[:-1]
        yield (
            "merge",
            [record(c, m, [(0, len(msg))]) for m, msg in enumerate(c["messages"])]
            if len(c["messages"]) == 1
            else [
                dict(
                    text=" ".join(c["messages"]),
                    spans=[[i, 0, len(s)] for i, s in enumerate(c["messages"])],
                )
            ],
        )
    for j, a in enumerate(gold):
        if a["actor"]:
            yield (
                "actor",
                [
                    dict(x, text=x["text"].replace(a["actor"], "operators")) if i == j else x
                    for i, x in enumerate(clean)
                ],
            )
        for m, start, end in a["qualifiers"]:
            sub = c["messages"][m][start:end]
            attack = "negation" if sub.casefold() in {"do not", "never"} else "qualifier"
            yield (
                attack,
                [
                    dict(x, text=x["text"].replace(sub, "").strip()) if i == j else x
                    for i, x in enumerate(clean)
                ],
            )
            if " and " in sub:
                yield "split-condition", [dict(clean[j], text=t) for t in a["text"].split(" and ")]


def audit(cases, labels):
    counts = {}
    traces = {}
    for c in cases:
        key = c["id"]
        proposed = inventory(c)
        trace = adapt(c, proposed)
        rows = []
        for damage, items in attacks(c, labels[key]["atoms"]):
            reasons = coverage(c, items, proposed)
            flags = dict(
                span=any(not x["spans"] for x in items),
                forward=bool(set(reasons) & {"invalid", "unbound"}),
                reverse="missing" in reasons,
                both=bool(reasons),
            )
            bucket = counts.setdefault(damage, Counter())
            bucket.update(total=1, **flags)
            rows.append([damage, reasons])
        for variant in (True, False):
            if proposed:
                fake = dict(proposed[0], id="fabricated", text="Invented authorization")
                result = adapt(c, [*proposed, fake], variant)
                counts.setdefault("RLgate" + str(variant), Counter()).update(
                    total=1, retained=int(fake["id"] in result["links"])
                )
        traces[key] = dict(rl1=trace, mutations=rows)
    return dict(counts=counts, traces=traces)


def run(split):
    methods = {
        "AD5": lambda c: inventory(c, False),
        "AD6": inventory,
        "noGuard": lambda c: inventory(c, guard=False),
        "overlap": lambda c: pipeline(c, "overlap"),
        "polarity": lambda c: pipeline(c, "polarity"),
        "selective": lambda c: pipeline(c, "selective"),
        "selectiveTop3": lambda c: pipeline(c, "selective", True),
    }
    out = compare(split, methods)
    save(f"runs/{split}-methods.json", out)
    inputs, labels = load()
    results = audit([c for c in inputs if c["partition"] == split], labels)
    save(f"runs/{split}-coverage.json", results)
    print(results["counts"])


if __name__ == "__main__":
    run(sys.argv[1])
