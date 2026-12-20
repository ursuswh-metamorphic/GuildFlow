"""Independent fixture oracle. Never pass these states to a predictor."""

from copy import deepcopy


def snapshots(turns):
    state = {}
    for actor, _, events in turns:
        for op, target, value in events:
            if op in {"NOOP", "CLARIFY"}:
                continue
            if op == "ADD":
                assert target not in state
                state[target] = {
                    "due": value,
                    "rev": 1,
                    "active": True,
                    "dep": "",
                    "votes": {},
                }
                continue
            row = state[target]
            if op in {"CONFIRM", "REJECT"}:
                row["votes"][actor] = op
            elif op == "WITHDRAW":
                del row["votes"][actor]
            else:
                row["rev"] += 1
                row["votes"] = {}
                if op == "DEPEND":
                    row["dep"] = value
                elif op == "UPDATE":
                    row["due"] = value
                elif op in {"CANCEL", "RESTORE"}:
                    row["active"] = op == "RESTORE"
                else:
                    raise ValueError(op)
        yield deepcopy(state)
