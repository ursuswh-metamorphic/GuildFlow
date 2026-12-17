"""Expand explicit human-readable annotations. Model inputs live in a separate file."""

import hashlib
import json
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3] / "docs/research/requirement-intelligence"
LABEL = dict(
    I="IN_SCOPE", O="OUT_OF_SCOPE", C="CONFLICTING", A="AMBIGUOUS", N="INSUFFICIENT_INFORMATION"
)
ROLE = dict(I="support", C="contradiction", O="exclusion", x="exception", l="restriction")
ACTORS = {"SHOP04": "buyers", "BOOK07": "patrons", "LEARN01": "tutors"}


def encoded(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def save(name, value):
    (ROOT / name).write_bytes((json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode())


def offset(messages, word):
    hits = [(i, m.index(word)) for i, m in enumerate(messages) if word in m]
    if len(hits) != 1 or messages[hits[0][0]].count(word) != 1:
        raise ValueError(word)
    i, j = hits[0]
    return [i, j, j + len(word)]


def build():
    public, annotations = [], {}
    for row in (ROOT / "authored.psv").read_text(encoding="utf-8").splitlines():
        if row.startswith("["):
            domain = row[1:-1]
            index = 0
            continue
        if "|" not in row:
            distractors = row.split("~")
            continue
        index += 1
        key = f"{domain}{index:02d}"
        family, discussion, signed, spec, why = row.split("|")
        messages = discussion.split("//")
        version = 2 if family == "version" else 1
        partition = (
            "validation"
            if domain in {"OPS", "DATA"}
            else "candidate"
            if domain in {"AI", "LEARN"}
            else "development"
        )
        terms = signed.split("~")
        pool = terms + distractors
        order = list(range(len(pool)))
        random.Random(key).shuffle(order)
        clauses = {}
        for n, pos in enumerate(order, 1):
            t = pool[pos]
            clauses[f"S{n}"] = dict(
                text=t.lstrip("-*"),
                version=1 if t.startswith(("-", "*")) else version,
                protected=t.startswith("*"),
            )
        public.append(
            dict(
                id=key,
                domain=domain,
                partition=partition,
                messages=messages,
                version=version,
                clauses=clauses,
            )
        )
        atoms = []
        for j, part in enumerate(spec.split(";"), 1):
            core, _, qual = part.partition("@")
            tag, _, phrase = core.partition(":")
            parts = (phrase or messages[-1].rstrip(".?")).split("+")
            spans = [offset(messages, w) for w in parts]
            evidence = {
                f"S{order.index(int(i) - 1) + 1}": ROLE[k]
                for k, i in re.findall(r"([ICOxl])(\d)", tag)
            }
            status = LABEL[tag[0]]
            atoms.append(
                dict(
                    id=f"{key}.{j}",
                    parent=key,
                    text=" ".join(parts),
                    actor=ACTORS.get(key),
                    spans=spans,
                    qualifiers=[offset(messages, qual)] if qual else [],
                    relation="after" if j > 1 and family == "sequence" else "independent",
                    antecedent=0 if key == "LEARN04" else None,
                    evidence=evidence,
                    scope=status,
                    uncertain=tag[0] == "A",
                    clarify=tag[0] in "AN",
                    review=True,
                    accepted=False,
                    authority=False,
                )
            )
        annotations[key] = dict(family=family, rationale=why, atoms=atoms)
    if len(public) != len(annotations) or len(public) != 100:
        raise ValueError("Incomplete cases")
    return public, annotations


def load():
    meta = json.loads((ROOT / "freeze.json").read_bytes())
    data = []
    for name in ["inputs.json", "annotations.json"]:
        raw = (ROOT / name).read_bytes().replace(b"\r\n", b"\n")
        if hashlib.sha256(raw).hexdigest() != meta[name]:
            raise ValueError("Benchmark drift")
        data.append(json.loads(raw))
    return tuple(data)


def eligible(case):
    return {
        s: t["text"]
        for s, t in case["clauses"].items()
        if t["version"] == case["version"] or t["protected"]
    }


if __name__ == "__main__":
    if (ROOT / "freeze.json").exists():
        if load() != build():
            raise ValueError("Create a new version instead of overwriting")
    else:
        data, labels = build()
        freeze = {"version": "RI-1", "labels": "ENGINEERING_AUTHORED", "candidateBlind": False}
        for name, values in [("inputs.json", data), ("annotations.json", labels)]:
            save(name, values)
            freeze[name] = hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
        save("freeze.json", freeze)
    print((ROOT / "freeze.json").read_text())
