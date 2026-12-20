"""Research-only multilingual surface parser. Returns unresolved referents."""

import re
from datetime import date

POS = r"support|agree|confirm|approve|accept|ok|đồng ý|ủng hộ|duyệt|yes"
NEG = r"oppose|object|objection|reject|against|disagree|phản đối|từ chối"
ADD = r"add|create|include|thêm|tạo"
MOVE = r"move|shift|reschedule|delay|dời|lùi|đưa|chuyển"
CANCEL = r"cancel|remove|hủy|huỷ|bỏ"
RESTORE = r"restore|recover|khôi phục"
DENY = r"never|not|no|didn't|don't|chưa|không|chẳng"
ISO = r"\b\d{4}-\d\d-\d\d\b"


def has(pattern, text):
    return re.search(rf"\b(?:{pattern})\b", text, re.IGNORECASE) is not None


def ids(text):
    # First-person subjects and quoted product titles are not item identifiers.
    text = re.sub(
        r"\bI(?=\s+(?:now|support|accept|agree|oppose|reject|confirm|withdraw|cancel|object|approve|am|disagree)|['’])",
        "",
        text,
    )
    return re.findall(r"\b[A-Z]\b", text)


def predict(actor, text):
    """Return ordered [operation, target, value] triples on the fixture taxonomy."""
    noop = [["NOOP", "", ""]]
    ask = [["CLARIFY", "", ""]]
    if re.search('[“”"‘]|\\x27[^\\x27]+\\x27', text) or has(
        r"says|said|reporting|báo lại|trích dẫn", text
    ):
        return noop
    if "?" in text or has(r"uncertain|not sure|quên|không nhớ", text):
        return ask
    if has(DENY, text):
        return noop
    text = re.sub(
        r"\([^()]*\)", lambda m: m[0] if re.fullmatch(r"\([A-Z]\)", m[0]) else "", text
    )
    targets = ids(text)
    if has(r"withdraw|retract|rút lại", text):
        if len(targets) == 1:
            return [["WITHDRAW", targets[0], ""]]
        yes, no = has(POS, text), has(NEG, text)
        if targets or yes == no:
            return ask
        return [["WITHDRAW", "@yes" if yes else "@no", ""]]
    if has(r"depends on|requires|phụ thuộc|cần", text):
        if actor != "Ari":
            return noop
        return [["DEPEND", *targets]] if len(targets) == 2 else ask
    if has(RESTORE, text):
        if actor != "Ari":
            return noop
        if len(targets) == 1:
            return [["RESTORE", targets[0], ""]]
        if not targets and has(r"last|recent|vừa|mới", text):
            return [["RESTORE", "@cancel", ""]]
        return ask
    if has(CANCEL, text):
        if actor != "Ari":
            return noop
        return [["CANCEL", targets[0], ""]] if len(targets) == 1 else ask
    if has(ADD, text) or has(MOVE, text):
        if actor != "Ari":
            return noop
        dates = re.findall(ISO, text)
        if len(dates) != len(targets) or not dates or has(ADD, text) == has(MOVE, text):
            return ask
        try:
            for value in dates:
                date.fromisoformat(value)
        except ValueError:
            return ask
        op = "ADD" if has(ADD, text) else "UPDATE"
        return [[op, k, d] for k, d in zip(targets, dates, strict=True)]
    out = []
    for clause in re.split(
        r"\s*(?:[,;]|\b(?:but|nhưng|and|và)\b)\s*", text, flags=re.IGNORECASE
    ):
        if not clause:
            continue
        yes, no = has(POS, clause), has(NEG, clause)
        ks = ids(clause)
        if not ks and has("first|đầu tiên", clause):
            ks = ["@first"]
        if yes == no or len(ks) != 1:
            return ask
        out.append(["CONFIRM" if yes else "REJECT", ks[0], ""])
    return out or ask
