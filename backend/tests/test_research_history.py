import pytest

from scripts.research_history import categories, paired, parse_labels, totals


def test_whitespace_multiple_labels_and_identity():
    data = b'instance_id,human_label\na," SC-1, SC-3, UL-1 "\nb, No Misalignment  \n'
    counts = totals(parse_labels(data))
    assert counts["misaligned"] == counts["SC"] == counts["UL"] == 1
    assert categories("SC") == categories("SC-2")
    with pytest.raises(ValueError, match="Ambiguous"):
        parse_labels(data + b"a,Others\n")
    with pytest.raises(ValueError, match="Unknown"):
        categories("No Misalignment,,,")


def test_identical_rows_have_no_paired_effect_and_unpaired_inputs_fail():
    rows = {("suite", i, 1): (1, 0) for i in range(97)}
    assert paired(rows, rows)["targetHit"]["empiricalInterval"] == [0, 0]
    with pytest.raises(ValueError, match="Pair mismatch"):
        paired(rows, {})
