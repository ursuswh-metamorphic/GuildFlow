import pytest

from scripts.research_diff import structural, suite


@pytest.mark.parametrize(
    "text",
    [
        "FORMATS = build()",
        "FORMATS = {'csv': 1}",
        "FORMATS = {**base}",
        "FORMATS = {'pdf': True}\nFORMATS.clear()",
        "x" * 2049,
        "FOO =",
    ],
)
def test_unrecognized_code_is_never_run_or_promoted(text):
    assert structural(text) == "REVIEW"


def test_last_assignment_wins_and_alias_is_an_explicit_miss():
    rows = {r["case"]: r for r in suite()["rows"]}
    assert rows["duplicate"]["typed"] == "CONFLICT"
    assert rows["replaced"]["typed"] == "ABSENT"
    assert rows["aliased"]["expected"] == "FULL" and rows["aliased"]["typed"] == "REVIEW"
    assert rows["comment"]["typed"] == "PARTIAL" and rows["comment"]["text"] == "FULL"
