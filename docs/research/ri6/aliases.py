"""Exploratory ablation after the frozen run. Store only accepted creation spans."""

import json
import re
from datetime import date
from pathlib import Path

from grounded import ASK, SKIP, clean
from intent import CONDITION, CREATE, DENY, EDIT, HYP, Intent
from long_eval import STREAMS, score, simulate
from semantic import ISO, has, targets

STOP = {
    "a",
    "an",
    "the",
    "we",
    "i",
    "to",
    "do",
    "it",
    "if",
    "from",
    "in",
    "by",
    "be",
    "also",
    "put",
    "can",
    "now",
    "on",
    "new",
    "first",
    "second",
    "job",
    "have",
    "will",
    "our",
    "this",
    "as",
    "and",
    "had",
    "task",
    "up",
    "that",
    "for",
    "of",
    "due",
    "need",
    "deadline",
    "day",
    "date",
    "work",
    "is",
    "only",
    "add",
    "open",
    "create",
    "include",
    "deliver",
    "old",
    "set",
    "target",
    "give",
    "please",
    "at",
    "ship",
    "today",
    "with",
    "item",
    "version",
    "tên",
    "mục",
    "để",
    "mã",
    "phần",
    "cho",
    "là",
    "tôi",
    "tớ",
    "mình",
    "mới",
    "đó",
    "đã",
    "đi",
    "này",
    "lịch",
    "hạn",
    "thêm",
    "ngày",
    "tạo",
    "vào",
    "với",
    "cái",
    "bộ",
    "về",
    "đến",
    "của",
    "và",
    "giao",
    "cần",
    "còn",
    "kèm",
    "đầu",
    "nhé",
    "nữa",
    "những",
    "lần",
    "làm",
    "rồi",
    "bổ",
    "sung",
    "một",
    "theo",
    "ấy",
    "cũng",
}


def tokens(x):
    return {
        s
        for s in re.findall(r"[^\W\d_]+", x.casefold())
        if len(s) > 1 and s not in STOP
    }


def words_to_item(x, index):
    words = tokens(x)
    scores = {k: len(v & words) for k, v in index.items() if v & words}
    if len(scores) == 1:
        return next(iter(scores))
    return ""


REQUEST = (
    EDIT
    + r"|chỉnh|pulling|pencil in|new cutoff|new date|fix|make .* due|finish .* by|give .* until|now falls|đổi hạn"
)
INTRO = (
    CREATE + r"|pencil in|register|track|we also owe|we owe|ghi vào scope|đề mục mới"
)
NEGATIVE = r"tưởng tượng|unchanged|giữ nguyên|no change|do not|previously|đang ghi|ảnh|ghi trên|previous version|voucher|example|originally|hôm qua|previous deadline|shows|archive|screenshot|chỉ là|report|suggest|đề nghị|trong file|báo cáo|assuming|phương án|only after|in the past"


class Clause(Intent):
    aliases = False

    def __init__(self, mode="B6"):
        super().__init__(mode)
        self.names = {}

    def interpret(self, actor, text):
        result = super().interpret(actor, text)
        dates = re.findall(ISO, text)
        if actor != "Ari" or not dates:
            return result
        if has(CONDITION + "|" + HYP + "|" + DENY + "|" + NEGATIVE, text) or re.search(
            '[?“”«»"‘]', text
        ):
            return SKIP
        if len(dates) != 1:
            return result
        # A second sentence can describe the previous schedule or a sibling.
        clause = next(s for s in re.split(r"(?<=[.!;])\s+", text) if dates[0] in s)
        clause = re.split(
            r",\s*(?:but keep|nhưng giữ|I got)\b", clause, flags=re.IGNORECASE
        )[0]
        if has(
            "not|không|chưa|still|was|would|were|suggested|said|says|bảo|phải đợi",
            clause,
        ):
            return SKIP
        if result and result[0][0] in ("ADD", "UPDATE"):
            return result
        if not has(REQUEST + "|" + INTRO, clause):
            return result
        keys = targets(clean(clause))
        if len(keys) > 1:
            return ASK
        key = keys[0] if keys else ""
        if not key and self.aliases:
            key = words_to_item(clause, self.names)
        if not key:
            return result
        try:
            date.fromisoformat(dates[0])
        except ValueError:
            return ASK
        if key in self.state:
            if not has(REQUEST, clause) or self.state[key]["due"] == dates[0]:
                return ASK
            return [["UPDATE", key, dates[0]]]
        if has(INTRO, clause) and not has("move|delay|chuyển|dời|lùi", clause):
            return [["ADD", key, dates[0]]]
        return ASK

    def step(self, actor, text, oracle=None, first_only=False):
        events, held = super().step(actor, text, oracle, first_only)
        spans = re.split(ISO, text)
        for i, (op, k, _) in enumerate(events):
            if op == "ADD":
                self.names[k] = tokens(spans[i])
        return events, held


class Alias(Clause):
    aliases = True


class Guarded(Alias):
    """Require an unambiguous content match. Do not treat pronouns as names."""

    def interpret(self, actor, text):
        events = super().interpret(actor, text)
        if not re.search(ISO, text):
            return events
        if has(
            r"no (?:\w+ )?change|no revision|not changing|không .*thay đổi|không đổi",
            text,
        ):
            return SKIP
        if any(e[0] == "UPDATE" for e in events) and not targets(clean(text)):
            weak = {
                "one",
                "that",
                "this",
                "other",
                "ấy",
                "đó",
                "cái",
                "việc",
                "mới",
                "vừa",
                "finish",
                "move",
                "reschedule",
                "change",
                "earlier",
                "later",
                "instead",
                "please",
                "làm",
                "đổi",
                "chỉnh",
                "chuyển",
                "hạn",
            }
            index = {k: v - weak for k, v in self.names.items()}
            if (
                not words_to_item(text, index)
                or words_to_item(text, index) != events[0][1]
            ):
                return ASK
        return events


def experiment():
    data = {}
    for model in (Clause, Alias, Guarded):
        d = {k: simulate(model, v) for k, v in STREAMS.items()}
        data[model.__name__] = {
            "traces": d,
            "scores": {
                "all": score(list(d.values())),
                "en_vi": score([d["en"], d["vi"]]),
                **{l: score([v]) for l, v in d.items()},
            },
        }
    return data


if __name__ == "__main__":
    result = experiment()
    for k, v in result.items():
        a = v["scores"]["all"]
        print(
            k,
            a["updates"],
            a["indirect_edits"],
            a["unsafe"],
            a["active"],
            a["references"],
            a["prefix"],
        )
    Path("alias_scores.json").write_bytes(
        (json.dumps(result, separators=(",", ":")) + "\n").encode()
    )
