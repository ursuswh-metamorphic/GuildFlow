from scripts.research_boundary import check


def test_frozen_live_span_review_and_counterexamples():
    run = check()
    assert [r["case"] for r in run["observed"] if r["separateClauses"]] == ["billing"]
    probes = {row["case"]: row for row in run["probes"]}
    assert probes["bundle"]["conjunction"] and not probes["bundle"]["separateClauses"]
    assert not probes["compound"]["separateClauses"] and probes["compound"]["expected"]
    assert probes["qualifier"]["separateClauses"] and not probes["qualifier"]["expected"]
    assert not run["externalRequests"] and not run["changesOutput"]
