"""Synthetic agent-authored challenge frozen before viewing revised verifier."""

from copy import deepcopy

from tracker import Tracker

PAIRS = [
    ("source-en", "Dan", "I approve A.", "Bea wrote that I approve A."),
    ("source-vi", "Bea", "Tôi phản đối B.", "Theo biên bản thì Dan phản đối B."),
    ("quote-mix", "Chi", "Tôi support B.", "Ví dụ trong tài liệu: «Tôi support B.»"),
    ("quote-en", "Ari", "Remove B.", "The old ticket reads: Remove B."),
    ("tentative-vi", "Ari", "Dời A đến 2028-03-19.", "Có lẽ nên dời A đến 2028-03-19."),
    (
        "condition-en",
        "Ari",
        "Cancel B immediately.",
        "Cancel B only after legal clearance.",
    ),
    (
        "condition-mix",
        "Ari",
        "Move B sang 2028-03-24.",
        "Move B sang 2028-03-24 với điều kiện Dan duyệt.",
    ),
    (
        "dependency-en",
        "Ari",
        "A depends on B.",
        "Last year A depended on B. The archived wording was: A depends on B.",
    ),
    (
        "dependency-vi",
        "Ari",
        "B phụ thuộc A.",
        "B sẽ phụ thuộc A nếu khách hàng chọn bản cao cấp.",
    ),
    ("dependency-mix", "Ari", "A requires B.", "Giả sử A requires B."),
    (
        "withdraw-en",
        "Dan",
        "I withdraw my support for A.",
        "I considered whether to withdraw my support for A.",
    ),
    (
        "withdraw-vi",
        "Dan",
        "Tôi rút lại ý kiến ủng hộ A.",
        "Chi muốn tôi rút lại ý kiến ủng hộ A.",
    ),
]


def probe(modes=("B2", "B5", "B6"), factory=Tracker):
    records = []
    for mode in modes:
        for name, actor, good, bad in PAIRS:
            for control, text in [(True, good), (False, bad)]:
                t = factory(mode)
                t.step("Ari", "Add A by 2028-03-01.")
                t.step("Ari", "Add B by 2028-03-02.")
                assert set(t.state) == {"A", "B"}
                if name.startswith("withdraw"):
                    t.step("Dan", "I support A.")
                    assert t.state["A"]["votes"].get("Dan") == "CONFIRM"
                before = deepcopy(t.state)
                events, held = t.step(actor, text)
                records.append(
                    {
                        "mode": mode,
                        "pair": name,
                        "actor": actor,
                        "text": text,
                        "control": control,
                        "held": held,
                        "events": events,
                        "before": before,
                        "after": t.state,
                        "changed": before != t.state,
                    }
                )
    return records
