"""R5. No remote access, label fields or embeddings in the scoring function."""

import hashlib
import json
import re
import statistics
import sys
from collections import Counter
from pathlib import Path

from scripts.research_sources import reviewed


def words(text):
    return set(re.findall("[a-z0-9]+", text.lower()))


def coverage(text, windows, k):
    query = words(text)
    if not query:
        return None
    hits = sorted((query & span for span in windows), key=len, reverse=True)
    return len(set().union(*hits[:k])) / len(query)


def pool(root):
    adapter = root / "ReqLens_evaluation/src/reqlens_eval/adapters/reqlens.py"
    chunk = reviewed(adapter, "_chunk_text")
    data = {}
    files = {}
    for file in sorted((root / "ReqLens_dataset_builder/outputs/poisoned/track1").glob("*/*.json")):
        raw = file.read_bytes()
        unit = json.loads(raw)
        project = unit["unit_id"]
        files[project] = hashlib.sha256(raw).hexdigest()
        documents = [s["text"] for s in unit["source_texts"]]
        windows = [words(part) for text in documents for part in chunk(text)]
        gold = set(unit["gold_requirement_ids"])
        fake = set(unit["seeded_fake_requirement_ids"])
        items = unit["candidate_pool"]
        if gold & fake or len(items) != len(gold | fake) or {x["id"] for x in items} != gold | fake:
            raise ValueError("Invalid registry")
        for k in [1, 3, 8]:
            scores = [coverage(item["text"], windows, k) for item in items]
            for threshold in [0.8, 1.0]:
                counts = Counter()
                for score, item in zip(scores, items, strict=True):
                    counts["attempted"] += 1
                    if score is None:
                        counts["failed"] += 1
                    elif item["id"] in gold:
                        counts["retained" if score >= threshold else "lost"] += 1
                    else:
                        counts["unsupported" if score >= threshold else "rejected"] += 1
                data.setdefault(f"k{k}/{threshold}", {})[project] = dict(
                    counts=counts,
                    rejection=counts["rejected"] / len(fake),
                    retention=counts["retained"] / len(gold),
                )
    summary = {}
    for name, projects in data.items():
        if len(projects) != 13:
            raise ValueError("Incomplete project list")
        rows = list(projects.values())
        summary[name] = {
            metric: statistics.mean(row[metric] for row in rows)
            for metric in ["rejection", "retention"]
        }
        summary[name]["counts"] = sum((row["counts"] for row in rows), Counter())
    return dict(
        sourceHashes=files,
        summary=summary,
        projects=data,
        requests=0,
        negated=coverage("Allow public exports", [words("Do not allow public exports")], 1),
    )


if __name__ == "__main__":
    print(json.dumps(pool(Path(sys.argv[1]) / "ReqLens"), indent=2, sort_keys=True))
