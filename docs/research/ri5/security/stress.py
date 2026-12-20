"""F2: isolate missing checks using oracle field comparison."""

import json

from probe import ROOT, assess, sample

base = sample("Ship kits by Monday.", "-")
rows = []
for delta in [{}, {"action": "discard"}, {"object": "hats"}, {"deadline": "Tuesday"}]:
    proposal = base["candidate"] | delta
    accepted = assess(base["source"], proposal)["grammar"]
    oracle = accepted and all(
        proposal[k] == v
        for k, v in {"action": "ship", "object": "kits", "deadline": "Monday"}.items()
    )
    rows.append({"delta": delta, "grammar": accepted, "oracle": oracle})
print(rows)
(ROOT / "stress.json").write_text(
    json.dumps(rows, indent=2) + "\n", encoding="utf8", newline="\n"
)
