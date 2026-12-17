"""Replay public observations without Groq, a private journal, or a wallet."""

import json

from scripts.research_choices import local_choices, materialize
from scripts.research_scope import DATA, cases, sentence, sources
from scripts.research_v4 import normalize
from scripts.scope_controls import report
from scripts.score_scope import score


def read(name):
    return json.loads((DATA.parent / "runs" / f"scope-{name}.json").read_bytes())


def test_replay_completed_arms_and_preserve_invalid_span_failure():
    l3, l4, l5 = [read(name) for name in ("l3", "l4", "l5")]
    assert l3["stopped"] and not l3["metrics"]
    assert l3["records"][1]["failure"] == "INVALID_REQUEST_SPAN"
    first = score(l3["records"][:1])
    assert (first["matched"], first["joint"]) == (1, 0)
    inputs = sources("DEF")
    assert local_choices(inputs) == l5["choice"]
    for observation, joint in [(l4, 1), (l5, 5)]:
        output = observation["output"]
        assert materialize(inputs, observation["choice"]) == output["atoms"]
        metrics = score([dict(panel="DEF", output=output)])
        assert observation["metrics"] == metrics
        assert metrics["expected"] == 5 and metrics["joint"] == joint
    calls = [*l3["records"], l4, l5]
    assert all(t["usageComplete"] and t["http"] == [200] * t["requests"] for t in calls)
    assert sum(t["requests"] for t in calls) == 6
    assert sum(t["inputTokens"] + t["outputTokens"] for t in calls) == 5979


def test_fixed_choice_baselines_count_extras_and_misses():
    inputs = sources("DEF")
    reference = {
        (k, normalize(action))
        for k, _, _, _, expected in cases()
        if k in inputs
        for action, _, _ in expected
    }
    assert len(reference) == 5
    for choice, expected in [("WHOLE", (1, 2, 4)), ("SEPARATE", (3, 3, 2))]:
        atoms = materialize(inputs, dict.fromkeys(inputs, choice))
        predicted = {
            (a["caseId"], normalize(sentence(inputs[a["caseId"]]["discussion"], a))) for a in atoms
        }
        assert (
            len(reference & predicted),
            len(predicted - reference),
            len(reference - predicted),
        ) == expected


def test_reproduce_literal_controls_and_publish_misses():
    results = report()
    assert results == read("controls")
    assert not results["falseHolds"]
    assert results["confirmedHolds"] >= 8
