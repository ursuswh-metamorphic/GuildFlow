"""Post-hoc entity substitutions under frozen matching thresholds."""

import json

from memory_eval import BASE, SOURCE, rank, train_gate

data = json.loads(SOURCE.read_bytes())
# No such object or explicitly excluded owner: correct behavior is always abstention.
queries = [
    ("Maya", "Withdraw my SMS receipt to the seller."),
    ("Hà", "Tôi rút yêu cầu lưu điểm thi thật lên máy chủ."),
    ("K", "Disable guest checkout for mobile."),
    ("Eve", "Remove the offline local train schedules."),
]
rows = []
for d, (user, text) in enumerate(queries):
    case = data[d]
    for arm in ["E7", "learned"]:
        top, pred, _ = rank(
            arm,
            case["history"],
            case["propositions"],
            user,
            text,
            True,
            None,
            train_gate(data, d),
        )
        rows.append(
            {
                "thread": d,
                "user": user,
                "text": text,
                "arm": arm,
                "prediction": pred,
                "top": top,
                "gold": None,
            }
        )
        print(arm, d, pred)
(BASE / "memory_conflicts.json").write_bytes(
    (json.dumps(rows, indent=2) + "\n").encode()
)
