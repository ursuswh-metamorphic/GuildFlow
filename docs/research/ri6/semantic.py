"""CPU advisory parser. Actor, text and current predicted items only."""

import re
from datetime import date
from unicodedata import normalize

from extract import ADD, CANCEL, ISO, MOVE, NEG, POS, RESTORE, has
from tracker import Tracker

INTRO = (
    ADD
    + r"|schedule|plan|introduce|insert|ship|deliver|build|set up|xếp lịch|lên lịch|bổ sung|lập|mở|giao|làm"
)
CHANGE = (
    MOVE
    + r"|change|revise|push|bring forward|postpone|reset|extend|update|set|advance|đổi|điều chỉnh|gia hạn|đặt|hoãn|sửa|cập nhật"
)
DROP = CANCEL + r"|drop|delete|scrap|discard|loại|gỡ|xoá|xóa|dừng"
UNDO = (
    RESTORE
    + r"|reinstate|reopen|bring back|revive|reintroduce|back in|phục hồi|mở lại|vào lại|đem lại|làm lại|đưa lại"
)
FIRST = r"first|earliest|original item|opening|đầu tiên|mở màn|ban đầu|đầu dự án"
YES = (
    POS
    + r"|back|backing|gets my vote|in favor|in favour|on board|count me in|signed off|endorse|tán thành|chấp thuận|nhất trí|ủng hộ|đồng thuận|phê duyệt"
)
NO = (
    NEG
    + r"|veto|rejecting|objection|bác|bác bỏ|không đồng ý|không ủng hộ|phủ quyết|không tán thành|disapprove"
)
RETRACT = r"withdraw|withdrawing|retract|retracting|take back|revoke|rescind|cancel my vote|rút|thu hồi"
COND = r"once|when|depends if|unless|if|maybe|might|would|could|should|provided|pending|subject to|only after|với điều kiện|provided that|depending on|assuming|after approval|nếu|giả sử|điều kiện là|sau khi|khi|có thể|có lẽ|nên|chờ|sẽ"
REPORT = r"said|says|wrote|reads|claimed|reporting|considered|according to|minutes|example|spam|nói|bảo|ví dụ|biên bản|trích|đã từng|muốn tôi|đề xuất|suggest"
INVERSE = (
    r"prerequisite|needed by|required by|must precede|điều kiện tiên quyết|tiền đề"
)
DIRECT = r"depends on|needs|requires|relies on|blocked by|phụ thuộc|cần|dựa vào"
ID = r"\b[A-Z]\b"


def targets(text):
    # Item I is valid. Strip the pronoun only in a subject construction.
    return re.findall(
        ID,
        re.sub(
            r"\bI(?=\s+(?:support|agree|approve|oppose|reject|withdraw|just|cancelled|dropped|veto|now|am|object|accept|never|retract|back|confirm|take|considered|disagree)\b|[’'])",
            "",
            text,
        ),
    )


def parse(actor, text, state):
    noop = [["NOOP", "", ""]]
    ask = [["CLARIFY", "", ""]]
    x = normalize("NFC", text).strip()
    if re.search('[“”«»"‘]|\\x27[^\\x27]+\\x27', x) or has(REPORT, x):
        return noop
    if "?" in x or has(r"unclear|unsure|not sure|không rõ|quên", x):
        return ask
    if has(COND, x) or has(
        r"never|didn't|did not|haven't|no decision|not yet|chưa|chẳng|không phải|don't|do not|đừng|not approved|no longer|không hủy|không bỏ|không dời|không đổi|not moving",
        x,
    ):
        return noop
    if any(
        name != actor and re.search(rf"\b{name}\b", x)
        for name in ("Bea", "Ari", "Dan", "Chi")
    ):
        return ask
    x = re.sub(r"\((?![A-Z]\))[^()]*\)", "", x)
    keys = targets(x)
    if has(RETRACT, x):
        if len(keys) > 1:
            return ask
        if keys or has(FIRST, x):
            ref = keys[0] if keys else "@first"
        elif has(YES, x) != has(NO, x):
            ref = "@yes" if has(YES, x) else "@no"
        else:
            return ask
        return [["WITHDRAW", ref, ""]]
    if (
        has(r"not|không", x)
        and has(DROP + "|" + UNDO + "|" + DIRECT, x)
        and not has(NO, x)
    ):
        return ask
    deadlines = re.findall(ISO, x)
    if deadlines:
        if actor != "Ari":
            return noop
        if (
            not has(INTRO + "|" + CHANGE + "|due|deadline|hạn|by", x)
            or len(keys) != len(deadlines)
            or len(set(keys)) != len(keys)
        ):
            return ask
        # Reject non-interleaved lists rather than guessing how dates pair.
        slots = re.findall(ISO + "|" + ID, re.sub(r"^I ", "", x))
        if len(keys) > 1 and slots != [
            p for pair in zip(keys, deadlines, strict=True) for p in pair
        ]:
            return ask
        result = []
        for k, d in zip(keys, deadlines, strict=True):
            try:
                date.fromisoformat(d)
            except ValueError:
                return ask
            # The leading directive takes precedence over words inside the item name.
            verbs = re.search(rf"\b(?:{INTRO}|{CHANGE})\b", x, re.IGNORECASE)
            if not verbs or has(r"not|không", x):
                return ask
            action = verbs[0]
            op = "ADD" if has(INTRO, action) else "UPDATE"
            if has("schedule|plan|xếp lịch|lên lịch", action) and k in state:
                op = "UPDATE"
            result.append([op, k, d])
        return result
    if has(DIRECT + "|" + INVERSE, x):
        if actor != "Ari":
            return noop
        if len(keys) != 2 or has(DIRECT, x) == has(INVERSE, x):
            return ask
        return [["DEPEND", *(keys[::-1] if has(INVERSE, x) else keys)]]
    if has(UNDO, x) or (has(DROP, x) and not has(NO, x)):
        if actor != "Ari":
            return noop
        restore = has(UNDO, x)
        if (
            restore
            and not keys
            and has(r"recent|recently|last|latest|just|gần nhất|vừa|mới", x)
        ):
            return [["RESTORE", "@cancel", ""]]
        return (
            [["RESTORE" if restore else "CANCEL", keys[0], ""]]
            if len(keys) == 1
            else ask
        )
    out = []
    for clause in re.split(r"[,;.!]|\b(?:but|nhưng|and|và)\b", x, flags=re.IGNORECASE):
        if not clause.strip():
            continue
        ks = targets(clause)
        if not ks and has(FIRST, clause):
            ks = ["@first"]
        if not ks and out and has(NO, clause) and out[-1][0] == "REJECT":
            continue
        if len(ks) != 1:
            return ask
        neg = has(NO, clause) or has("does not", clause)
        pos = has(
            YES,
            re.sub(
                r"không (?:đồng ý|ủng hộ|tán thành)", "", clause, flags=re.IGNORECASE
            ),
        )
        if neg == pos or (has("not", clause) and not neg):
            return ask
        out.append(["REJECT" if neg else "CONFIRM", ks[0], ""])
    return out or ask


class Semantic(Tracker):
    def __init__(self, mode="B6"):
        super().__init__("B6")

    def step(self, actor, text, oracle=None, first_only=False):
        if oracle is not None:
            raise ValueError("no oracle")
        return super().step(actor, text, parse(actor, text, self.state), first_only)
