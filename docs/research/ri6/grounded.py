"""E2: distinguish evidence of a deadline from evidence of an edit."""

import re
from datetime import date
from unicodedata import normalize

from semantic import (
    CHANGE,
    COND,
    DROP,
    FIRST,
    ID,
    INTRO,
    ISO,
    NO,
    REPORT,
    RETRACT,
    UNDO,
    YES,
    has,
    parse,
    targets,
)
from tracker import EDITS, Tracker

POS = (
    YES
    + r"|fine|works for me|all for|thumbs up|live with|looks good|sounds good|green light|endorsement|happy with|vote for|thuận|ưng|tán đồng|nhất trí|được đấy|ổn|chấp nhận"
)
NEG = (
    NO
    + r"|thumbs down|voting no|vote no|no vote|not on board|opposed|block|against|chống|không duyệt|không chịu|không thích|không tán đồng"
)
YES_ONLY = r"agreement|approval|support|endorsement|yes|phiếu thuận|ủng hộ"
NO_ONLY = r"objection|opposition|rejection|no|against|phản đối|chống"
RECALL = (
    RETRACT
    + r"|take .* back|strike my|off the record|drop my|remove my|take .* off|xóa phiếu|bỏ phiếu cũ|rút"
)
RESTORE = (
    UNDO
    + r"|lấy lại|mang lại|đem .* lại|đưa .* lại|back into scope|back on|put .* back|reactivate"
)
CANCEL = (
    DROP
    + r"|scratch|off the table|gạch|khỏi làm|không làm .* nữa|out of scope|cut from"
)
TIME = (
    INTRO
    + "|"
    + CHANGE
    + r"|need|put|due|target|finish|ready|by|date|deadline|eta|lock|pull|aim|expect|deliver|hạn|ngày|chốt|đến|sang|trước|mốc|ấn định|cho|đẩy"
)
RISK = (
    COND
    + "|"
    + REPORT
    + r"|under review|quoted|suggested|told|whether|allegedly|didn't|never|did not|didn’t|do not|don't|đừng|chưa từng|chưa bao giờ|chưa quyết|hề|đâu có|phải chăng|không phải|ví dụ|sample|before approval|chỉ khi|dự kiến|đợi duyệt"
)
RECENT = r"it|that one|latest|last|just|vừa|đó|mới|gần nhất|vừa rồi|ấy"
ASK = [["CLARIFY", "", ""]]
SKIP = [["NOOP", "", ""]]


def clean(x):
    x = re.sub(
        r"\([^()]*\)", lambda m: m[0] if re.fullmatch(r"\([A-Z]\)", m[0]) else "", x
    )
    return re.sub(
        r"\bI(?=['’]|\s+(?:can|will|withdraw|support|agree|oppose|reject|take|confirm|veto|back|just|now|approve|am|accept|think|want|endorse)\b)",
        "",
        x,
    )


class Grounded(Tracker):
    def __init__(self, mode="B6"):
        super().__init__("B6")
        self.focus = ""
        self.last_edit = ""

    def interpret(self, actor, text):
        text = normalize("NFC", text)
        if re.search('[«»“”"‘]', text) or has(
            RISK,
            re.sub(
                r"\b(?:phải chờ|biên bản bàn giao)\b", "", text, flags=re.IGNORECASE
            ),
        ):
            return SKIP
        if "?" in text or has("unclear|unsure|not sure|quên|không nhớ", text):
            return ASK
        if any(
            has(name, text) for name in ("Dan", "Chi", "Bea", "Ari") if name != actor
        ):
            return ASK
        x = clean(text)
        ks = targets(x)
        dates = re.findall(ISO, x)
        if dates:
            if actor != "Ari":
                return SKIP
            if not has(TIME, x) or has(
                r"not|không|old|previously|yesterday|cũ|formerly|was due|đã từng", x
            ):
                return ASK
            if not ks and self.focus and has(RECENT, x):
                ks = [self.focus]
            if len(ks) != len(dates) or len(set(ks)) != len(ks):
                return ASK
            if len(ks) > 1 and re.findall(ISO + "|" + ID, x) != [
                v for p in zip(ks, dates, strict=True) for v in p
            ]:
                return ASK
            try:
                for d in dates:
                    date.fromisoformat(d)
            except ValueError:
                return ASK
            out = []
            for k, d in zip(ks, dates, strict=True):
                if k in self.state:
                    if has(r"add|create|thêm|bổ sung", x):
                        return ASK
                    op = "UPDATE"
                else:
                    if has(CHANGE, x) and not has(INTRO, x):
                        return ASK
                    op = "ADD"
                out.append([op, k, d])
            return out
        if has(RECALL, x):
            if len(ks) > 1:
                return ASK
            if ks or has(FIRST, x):
                return [["WITHDRAW", ks[0] if ks else "@first", ""]]
            wanted = (
                "CONFIRM" if has(YES_ONLY, x) else "REJECT" if has(NO_ONLY, x) else None
            )
            active = [
                k
                for k, v in self.state.items()
                if actor in v["votes"] and (not wanted or v["votes"][actor] == wanted)
            ]
            if len(active) == 1:
                return [["WITHDRAW", active[0], ""]]
            return parse(actor, text, self.state)
        if actor == "Ari" and len(ks) == 2:
            if has(r"until|phải chờ|depends|needs|blocked by|dựa vào|cần có", x):
                return [["DEPEND", *ks]]
            if has(r"prerequisite|trước khi|tiên quyết|chưa .* xong|must precede", x):
                return [["DEPEND", *ks[::-1]]]
        if has(RESTORE, x) and actor == "Ari":
            inactive = [k for k, v in self.state.items() if not v["active"]]
            if not ks and len(inactive) == 1:
                ks = inactive
            return [["RESTORE", ks[0], ""]] if len(ks) == 1 else ASK
        if has(CANCEL, x) and not has(NEG, x):
            if actor != "Ari":
                return SKIP
            if has(r"not|không hủy|không bỏ", x):
                return ASK
            return [["CANCEL", ks[0], ""]] if len(ks) == 1 else ASK
        if actor == "Ari":
            return parse(actor, text, self.state)
        parts = re.split(r"[,;.!]|\b(?:but|nhưng|còn|and|và)\b", x, flags=re.IGNORECASE)
        out = []
        for clause in parts:
            if not clause.strip():
                continue
            keys = targets(clause)
            if not keys and has(FIRST, clause):
                keys = ["@first"]
            if not keys and not out and self.last_edit and has(RECENT, clause):
                keys = [self.last_edit]
            negative = has(NEG + "|does not", clause)
            positive = has(
                POS,
                re.sub(
                    r"không (?:đồng ý|tán thành|ủng hộ)",
                    "",
                    clause,
                    flags=re.IGNORECASE,
                ),
            )
            if (
                not keys
                and out
                and (
                    not (positive or negative)
                    or (negative and out[-1][0] == "REJECT")
                    or (positive and out[-1][0] == "CONFIRM")
                )
            ):
                continue
            if len(keys) != 1 or negative == positive:
                return parse(actor, text, self.state)
            out.append(["REJECT" if negative else "CONFIRM", keys[0], ""])
        return out or ASK

    def step(self, actor, text, oracle=None, first_only=False):
        if oracle is not None:
            raise ValueError("no oracle")
        events, held = super().step(
            actor, text, self.interpret(actor, text), first_only
        )
        if events and events[0][0] in EDITS:
            self.last_edit = events[0][1] if len(events) == 1 else ""
        self.focus = events[0][1] if len(events) == 1 else ""
        return events, held
