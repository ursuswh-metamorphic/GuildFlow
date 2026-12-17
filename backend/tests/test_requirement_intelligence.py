"""Reproduce engineering results. No remote requests or external checkouts."""

import json
from copy import deepcopy

import pytest

from scripts.ri.audit import audit
from scripts.ri.baseline import baseline
from scripts.ri.challenge import probe
from scripts.ri.dataset import ROOT, build, eligible, load
from scripts.ri.discourse import run
from scripts.ri.experiment import pipeline
from scripts.ri.inventory import adapt, coverage, inventory
from scripts.ri.live_score import analyze
from scripts.ri.retrieval import evaluate, guild, select
from scripts.ri.scoring import score


def read(key):
    return json.loads((ROOT / "runs" / (key + ".json")).read_bytes())


def test_frozen_labels_never_in_public_input():
    cases, labels = load()
    assert build() == (cases, labels)
    assert len(cases) == 100 and sum(len(x["atoms"]) for x in labels.values()) == 120
    for case in cases:
        assert set(case) == {"id", "domain", "partition", "messages", "version", "clauses"}
        for a in labels[case["id"]]["atoms"]:
            assert a["text"] == " ".join(case["messages"][m][i:j] for m, i, j in a["spans"])
            assert set(a["evidence"]) <= eligible(case).keys()
            assert not a["accepted"] and not a["authority"]


@pytest.mark.parametrize("split", ["development", "validation"])
def test_replay(split):
    data, labels = load()
    cases = {x["id"]: x for x in data if x["partition"] == split}
    for name, study in (read(split + "-methods") | read(split + "-baseline")).items():
        rows = {}
        for k, c in cases.items():
            if name in ("AD0", "AD1", "AD4"):
                rows[k] = baseline(c, name)
            elif name in ("AD5", "AD6", "noGuard"):
                rows[k] = inventory(c, name != "AD5", name != "noGuard")
            else:
                rows[k] = pipeline(c, name.removesuffix("Top3"), name.endswith("Top3"))
        assert rows == study["outputs"]
        assert score(rows, labels, cases) == study["metrics"]
    assert evaluate(guild(split), [3])[0]["metrics"] == read(split + "-retrieval")["metrics"]


def test_replay_failures():
    assert probe() == read("challenge")
    assert run() == read("discourse")
    assert audit() == read("alarms")
    assert probe()["selectiveER0"]["counts"]["unsafe"] > 0


def test_missing_extra_and_foreign_items():
    c = load()[0][0]
    rows = inventory(c)
    assert len(rows) == 2
    assert coverage(c, rows, rows) == []
    assert "missing" in coverage(c, rows[:1], rows)
    assert "repeat" in coverage(c, [*rows, rows[0]], rows)
    forged = dict(rows[0], spans=[[4, 0, 13]])
    assert "invalid" in coverage(c, [forged], rows)
    result = adapt(c, [forged])
    assert result["draft"] == [] and result["questions"]
    assert not result["authority"] and not result["accepted"]
    with pytest.raises(ValueError):
        score({}, load()[1], {c["id"]: c})


def test_skip_oversized_clause_without_partial_citation():
    assert select(["a", "b"], {"a": "w " * 513, "b": "fit"}, 3) == (["b"], 1)


def test_live_observations_are_replayable():
    observed = read("live")
    assert analyze(observed) == read("live-score")
    changed = deepcopy(observed)
    changed["records"][1]["n"] = 0
    with pytest.raises(ValueError, match="drift"):
        analyze(changed)
