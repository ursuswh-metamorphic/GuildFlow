"""E3. Classify the current speech act before binding a date to an item."""

import re
from datetime import date
from unicodedata import normalize

from grounded import ASK, SKIP, Grounded, clean
from semantic import CHANGE, COND, FIRST, ISO, REPORT, has, targets
from tracker import PASSIVE

CONDITION = (
    COND
    + r"|as long as|contingent|only with|only upon|subject to|on condition|depending on|in case|until approved|chỉ sau|miễn là|tùy|tuỳ|trong trường hợp|trừ phi|phụ thuộc vào|mới được"
)
HYP = r"imagine|hypothetical|suppose|scenario|proposal|propose|tentative|possibly|potential|option|what about|draft|alternative|example|giả định|giả dụ|giả sử|ví dụ|ước tính|phương án|thử nghĩ|kịch bản|tạm tính|dự thảo|đề xuất|mô phỏng|hay là|cân nhắc"
DESC = (
    REPORT
    + r"|archived?|records?|history|historical|was|were|used to|still|originally|previous|previously|yesterday|snapshot|screenshot|displays?|shows?|listed|printed|remains|unchanged|report|as of|last week|cũ|lịch sử|vẫn|giữ nguyên|hiển thị|đang ghi|ghi là|trong ảnh|hôm qua|lần trước|trước đây|đã ghi|đang là|chỉ nhắc|không đổi|báo cáo"
)
DENY = r"never|don't|don’t|do not|did not|didn't|didn’t|not yet|haven't|won't|đừng|chưa từng|chưa hề|không phải|chưa duyệt|chưa đồng ý|chưa quyết|chưa chốt|không sửa|không đổi|không chuyển|không dời|không hủy"
CREATE = r"add|include|open|introduce|create|schedule|put|start|build|set up|we need|we'll need|deliver|ship|thêm|bổ sung|mở|lập|xếp lịch|lên lịch|tạo|giao"
EDIT = (
    CHANGE
    + r"|pull|rebook|bump|correct|correction|replace|bring .* forward|make it|lock in|replan|defer|finalize|đẩy|ấn định|đính chính|đặt|sửa|chốt|nâng|rút ngắn|gia hạn|cho .* sang"
)
REF = r"it|that one|this one|previous one|that item|vừa|đó|ấy|này|mới nhất|gần nhất"


def classify(x):
    if re.search('[“”«»"‘]', x) or has(DENY, x):
        return "reported"
    if has(HYP, x):
        return "hypothetical"
    if has(CONDITION, x):
        return "conditional"
    if "?" in x:
        return "question"
    if has(DESC, x.replace("biên bản bàn giao", "")):
        return "description"
    if has(EDIT, x):
        return "revision"
    return "creation" if has(CREATE, x) else "unknown"


class Intent(Grounded):
    indexed = True

    def __init__(self, mode="B6"):
        super().__init__(mode)
        self.links = {}
        self.order = []
        self.reason = ""
        self.proposed = []

    def resolve_text(self, x, actor):
        if not self.indexed:
            return self.focus if has(REF, x) else ""
        if has(FIRST, x):
            return self.order[0] if self.order else ""
        if has("second|thứ hai", x):
            return self.order[1] if len(self.order) > 1 else ""
        if has("former|latter", x) and len(self.order) == 2:
            return self.order[int(has("latter", x))]
        if has("restored|reopened|reinstated|mở lại|khôi phục|đưa lại", x):
            key = "RESTORE"
        elif has("updated|moved|rescheduled|revised|đổi|sửa|dời|chỉnh", x) and has(
            "just|latest|vừa|mới", x
        ):
            key = "UPDATE"
        elif has("my last|my previous|tôi vừa|mình vừa", x):
            key = actor
        elif has("last added|newest|vừa thêm|mới thêm|mới nhất", x):
            key = "ADD"
        else:
            return self.focus if has(REF, x) else ""
        link = self.links.get(key)
        return (
            link[0]
            if link and self.state.get(link[0], {}).get("rev") == link[1]
            else ""
        )

    def interpret(self, actor, text):
        x = normalize("NFC", text)
        self.reason = classify(x)
        dates = re.findall(ISO, x)
        if not dates:
            if has(DENY, x):
                return SKIP
            if (
                actor != "Ari"
                and not targets(clean(x))
                and has(REF, x)
                and "?" not in x
            ):
                k = self.resolve_text(x, actor)
                if k:
                    return super().interpret(actor, x + " " + k)
            return super().interpret(actor, x)
        if actor != "Ari" or self.reason in (
            "reported",
            "description",
            "conditional",
            "hypothetical",
        ):
            return SKIP
        if self.reason not in ("creation", "revision") or has(
            r"not|không|chưa|Bea|Dan|Chi", x
        ):
            return ASK
        keys = targets(clean(x)) or [self.resolve_text(x, actor)]
        if not all(keys) or len(set(keys)) != len(keys):
            return ASK
        if len(keys) == 1 and len(dates) == 2 and has("from|từ", x):
            if self.state.get(keys[0], {}).get("due") != dates[0]:
                return ASK
            dates = dates[1:]
        if len(keys) != len(dates):
            return ASK
        if len(keys) > 1:
            return super().interpret(actor, x)
        k, d = keys[0], dates[0]
        try:
            date.fromisoformat(d)
        except ValueError:
            return ASK
        if k in self.state:
            if self.reason == "creation" and not has("schedule|xếp lịch|lên lịch", x):
                return ASK
            return SKIP if self.state[k]["due"] == d else [["UPDATE", k, d]]
        return [["ADD", k, d]] if has(CREATE, x) else ASK

    def step(self, actor, text, oracle=None, first_only=False):
        events, held = super().step(actor, text, oracle, first_only)
        for op, k, _ in events:
            if op in PASSIVE:
                continue
            if op == "ADD":
                self.order.append(k)
            for name in (op, actor):
                self.links[name] = (
                    (k, self.state[k]["rev"]) if len(events) == 1 else None
                )
        return events, held


class FocusOnly(Intent):
    indexed = False
