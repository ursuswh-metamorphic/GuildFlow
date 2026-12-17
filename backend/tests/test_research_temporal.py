from dataclasses import replace

import pytest

from scripts.research_temporal import HISTORY, select, trial


def test_clock_replay_and_stored_path():
    rows = trial()["trials"]
    assert rows[3]["witnesses"]["p3"] == ["h"]
    assert rows[5]["witnesses"]["p3"] == ["d", "f"]
    assert rows[2]["witnesses"]["p2"] == rows[8]["witnesses"]["p2"] == ["d", "e"]
    assert rows[11]["witnesses"]["next"] == ["d", "g"]
    for r in rows:
        if r["mode"] == "temporal":
            assert not any(
                r[k]
                for k in (
                    "extraParties",
                    "extraOther",
                    "missedObligations",
                    "missedParties",
                    "invalidWitnesses",
                )
            )
            assert r["witnesses"]["p1"] == ["a", "b"]
        if r["mode"] == "version":
            assert "locked" in r["missedObligations"]


@pytest.mark.parametrize("ref", ["b", "missing", "f", "d"])
def test_invalid_successor_is_not_applied(ref):
    fixture = tuple(replace(r, supersedes=ref) if r.revision == "f" else r for r in HISTORY)
    with pytest.raises(ValueError, match="Invalid replacement"):
        select(fixture, 5, 7, "temporal")


def test_unknown_and_false_hypotheses_cannot_retire_a_record():
    extra = replace(HISTORY[5], basis="HYPOTHESIS", revision="X")
    result = select((*HISTORY[:5], extra), 5, 7, "temporal")
    assert "e" in {r.revision for r in result}
    with pytest.raises(ValueError, match="Duplicate revision"):
        select((*HISTORY, extra, extra), 5, 7, "temporal")
