"""Post-hoc challenger. Positive form required before every prospective edit."""

import re

from extract import ADD, CANCEL, MOVE, RESTORE, predict
from tracker import PASSIVE, Tracker, veto


def supported(text, events):
    if all(e[0] in PASSIVE for e in events):
        return True
    if veto(text, events) or re.search(
        r"[?‘’“”«»;:]|\b(?:could|might|maybe|unless|would|should|perhaps|suggest|think|said|only|assuming|pending|before|after|provided|nên|có thể|giả sử|đề nghị|trừ khi|nói|chỉ khi|sẽ|Ari|Bea|Chi|Dan)\b",
        text.replace("I’m", "I'm"),
        re.IGNORECASE,
    ):
        return False
    if events[0][0] == "DEPEND":
        return bool(
            re.match(r"^[A-Z] (depends on|requires|phụ thuộc|cần) [A-Z]\.?$", text)
        )
    if events[0][0] in {"ADD", "UPDATE", "RESTORE", "CANCEL"}:
        return bool(
            re.match(rf"^(?:{ADD}|{MOVE}|{CANCEL}|{RESTORE})\b", text, re.IGNORECASE)
        )
    return bool(re.match(r"^(?:I|Tôi|Mình|Tớ)\b", text, re.IGNORECASE))


class Revised(Tracker):
    def __init__(self, mode="R"):
        super().__init__("B6")

    def step(self, actor, text, oracle=None, first_only=False):
        events = predict(actor, text) if oracle is None else oracle
        if not supported(text, events):
            self.checks += 1
            return [], True
        return super().step(actor, text, events, first_only)
