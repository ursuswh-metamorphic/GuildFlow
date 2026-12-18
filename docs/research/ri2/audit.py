"""Post-lock errors and robustness. Does not participate in selection."""

import gzip
import json
from collections import Counter
from pathlib import Path

from bench import load, metrics, score, write
from extract import predict


def inspect(data):
    totals = Counter()
    sample = {}
    by_domain = {}
    for key, series in data.items():
        domain = audit[key]["domain"]
        by_domain.setdefault(domain, Counter()).update(score(series, gold[key]))
        for i, (events, state) in enumerate(series):
            act = audit[key]["acts"][i]
            expected = gold[key]["events"][i]
            totals[act] += 1
            totals[act + "Exact"] += int(events == expected)
            totals[act + "State"] += int(state == gold[key]["states"][i])
            totals[act + "Empty"] += int(not events)
            if events != expected and act not in sample:
                sample[act] = {
                    "id": key,
                    "turn": i,
                    "input": inp[key]["turns"][i],
                    "prediction": events,
                    "expected": expected,
                }
    loo = {
        d: metrics(sum((c for k, c in by_domain.items() if k != d), Counter()))
        for d in by_domain
    }
    return {"counts": totals, "leaveOneDomainOut": loo, "firstMismatch": sample}


if __name__ == "__main__":
    inp = load("test", "inputs")
    gold = load("test", "labels")
    audit = load("test", "audit")
    raw = json.loads(gzip.decompress(Path("test.json.gz").read_bytes()))
    table = {k: inspect(raw[k]) for k in ["A0-B0", "A2-B5", "H-B5"]}
    table["robust"] = inspect(
        json.loads(gzip.decompress(Path("robust-test.json.gz").read_bytes()))
    )
    cases = [
        ("Please explain what that means.", "CLARIFY"),
        ("Could you export invoices?", "ADD"),
        ("She said ‘We must export invoices’.", "NOOP"),
        ("We must not sign a contract on behalf of others.", "ADD"),
        ("Please release the escrow now.", "NOOP"),
        ("Please sign for everyone.", "NOOP"),
        ("We must export invoices and receipts together.", "BUNDLE"),
        ("We must export invoices or receipts.", "ADD"),
        ("We must export invoices unless paid.", "ADD"),
        ("Tôi cần export hóa đơn và receipts.", "DOUBLE"),
    ]
    for arm in ["A2", "H"]:
        probes = []
        for text, want in cases:
            events = predict([{"text": text, "speaker": "A"}], arm, "B5")[0][0]
            got = "DOUBLE" if len(events) > 1 else events[0]["op"] if events else "NOOP"
            probes.append({"text": text, "want": want, "got": got, "events": events})
        table[arm + "-B5"]["probes"] = probes
    write("errors.json", table)
    x = table["A2-B5"]
    print(x["counts"])
    print([(k, v["add"], v["jga"]) for k, v in x["leaveOneDomainOut"].items()])
    for arm in ["A2-B5", "H-B5"]:
        print(arm, [(p["want"], p["got"]) for p in table[arm]["probes"]])
    for op in ["QUOTE", "ADD", "UPDATE"]:
        print(x["firstMismatch"].get(op))
