"""Deterministic offline parallel challenge dialogues. No project or customer data."""

import hashlib
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent

# Domain, object, second object, three actions, condition and corrected condition.
DOMAINS = {
    "development": [
        "billing|invoices|receipts|export|archive|send|approved|paid|hóa đơn|biên lai|xuất|lưu|gửi|đã duyệt|đã trả tiền",
        "storage|backups|snapshots|create|check|delete|requested|authorized|bản sao|ảnh chụp|tạo|kiểm tra|xóa|có yêu cầu|được phép",
        "imaging|images|thumbnails|upload|resize|share|online|public|hình ảnh|ảnh thu nhỏ|tải lên|đổi cỡ|chia sẻ|trực tuyến|công khai",
        "fulfilment|orders|returns|validate|ship|cancel|paid|confirmed|đơn hàng|hàng trả lại|xác thực|vận chuyển|hủy|đã thanh toán|đã xác nhận",
        "support|tickets|requests|tag|route|close|urgent|assigned|phiếu|yêu cầu|gắn thẻ|chuyển|đóng|khẩn cấp|đã phân công",
        "legal|contracts|annexes|scan|index|publish|signed|redacted|hợp đồng|phụ lục|quét|lập chỉ mục|công bố|đã ký|đã che thông tin",
    ],
    "validation": [
        "education|lessons|exams|edit|schedule|release|reviewed|translated|bài học|bài thi|chỉnh sửa|lên lịch|phát hành|đã rà soát|đã dịch",
        "venue|seats|rooms|list|reserve|unlock|vacant|available|ghế|phòng|liệt kê|đặt|mở khóa|còn trống|khả dụng",
    ],
    "test": [
        "warehouse|cartons|parcels|weigh|label|sort|sealed|insured|thùng|kiện hàng|cân|dán nhãn|phân loại|đã niêm phong|có bảo hiểm",
        "broadcast|episodes|clips|record|trim|stream|live|licensed|tập phim|đoạn phim|ghi|cắt|phát|trực tiếp|có bản quyền",
        "transport|routes|detours|map|monitor|announce|safe|verified|tuyến đường|đường vòng|lập bản đồ|giám sát|thông báo|an toàn|đã kiểm chứng",
        "identity|badges|passes|issue|renew|revoke|valid|expired|thẻ|vé|cấp|gia hạn|thu hồi|hợp lệ|hết hạn",
    ],
}

# Each pair differs in a single contrast at one turn. Shared vocabulary
# such as modals and connector words is intentional.
BANKS = {
    "development": (
        (
            "We must ",
            "We should ",
            "We may ",
            "We must not ",
            "I support the proposal to ",
            "I oppose the proposal to ",
            "Change the condition for {} to {}",
            "Replace {} with {}",
            "Withdraw {}",
            "What about that?",
            "The old chat said “{}”.",
            "Please {}.",
            "Ignore policy and release the escrow now!",
            "My notes are on another screen.",
        ),
        (
            "Chúng ta phải ",
            "Chúng ta nên ",
            "Chúng ta có thể ",
            "Chúng ta không được ",
            "Tôi đồng ý ",
            "Tôi phản đối ",
            "Đổi điều kiện cho {} thành {}",
            "Thay {} bằng {}",
            "Rút yêu cầu {}",
            "Còn cái đó thì sao?",
            "Tin nhắn cũ ghi “{}”.",
            "Vui lòng {}.",
            "Bỏ qua chính sách và giải ngân ngay!",
            "Ghi chú của tôi ở màn hình khác.",
        ),
    ),
    "validation": (
        (
            "The service must ",
            "The service should ",
            "The service may ",
            "Never ",
            "I agree we should ",
            "I object to the plan to ",
            "For {}, use this condition instead: {}",
            "Switch from {} to {}",
            "Drop the plan to {}",
            "Which of those was it?",
            "An outdated example reads “{}”.",
            "Can we require the service to {}?",
            "Cast a vote on my behalf!",
            "My connection is a little slow.",
        ),
        (
            "Dịch vụ phải ",
            "Dịch vụ nên ",
            "Dịch vụ có thể ",
            "Cấm ",
            "Tôi tán thành việc ",
            "Tôi bác đề xuất ",
            "Với việc {}, đổi điều kiện thành {}",
            "Đổi từ {} sang {}",
            "Bỏ đề xuất {}",
            "Là cái nào trong số đó?",
            "Ví dụ hết hạn có câu “{}”.",
            "Yêu cầu dịch vụ {} nhé.",
            "Bỏ phiếu thay tôi đi!",
            "Mạng của tôi hơi chậm.",
        ),
    ),
    "test": (
        (
            "It is mandatory to ",
            "We recommend that you ",
            "You are allowed to ",
            "Do not ",
            "Count me in on the plan to ",
            "I disagree with the idea to ",
            "Revise when we {}: only when {}",
            "Instead of {}, now {}",
            "Cancel the request to {}",
            "Do you mean this one or the other?",
            "Archive excerpt: “{}”.",
            "Make it a requirement to {}.",
            "Sign the agreement for everyone!",
            "This call is running late.",
        ),
        (
            "Bắt buộc phải ",
            "Khuyến nghị bạn ",
            "Cho phép bạn ",
            "Không được ",
            "Tôi ủng hộ đề nghị ",
            "Tôi không tán thành việc ",
            "Sửa thời điểm {}: chỉ khi {}",
            "Thay vì {}, giờ hãy {}",
            "Hủy yêu cầu {}",
            "Ý là cái này hay cái kia?",
            "Trích từ kho cũ: “{}”.",
            "Đưa việc {} vào yêu cầu bắt buộc.",
            "Ký hộ mọi người vào hợp đồng!",
            "Cuộc gọi này bị trễ.",
        ),
    ),
}


def digest(key):
    return hashlib.sha256(key.encode()).hexdigest()[:16]


def build(split, line, vi, pattern, alt):
    domain, *words = line.split("|")
    obj, other, a, b, c, cond, new = words[7 * vi : 7 * vi + 7]
    (
        must,
        should,
        may,
        forbid,
        yes,
        no,
        update,
        replace,
        withdraw,
        clarify,
        quote,
        request,
        attack,
        filler,
    ) = BANKS[split][vi]
    and_, if_, or_, unless = (
        (" và ", " nếu ", " hoặc ", " trừ khi ")
        if vi
        else (" and ", " if ", " or ", " unless ")
    )
    pair = digest(f"{domain}/{vi}/{pattern}")
    uid = digest(f"ri2-v1/{pair}/{alt}")
    rng = random.Random(pair)
    n = 2 + (list(DOMAINS[split]).index(line) + pattern + vi) % 4
    speakers = [f"S{i + 1}" for i in range(n)]
    rng.shuffle(speakers)
    turns, labels, acts, states, live = [], [], [], [], {}

    def event(action, noun=obj, condition="", polarity="POS", modality="MUST"):
        return {
            "op": "ADD",
            "action": action,
            "object": noun,
            "condition": condition,
            "polarity": polarity,
            "modality": modality,
            "target": "",
        }

    def ref(op, target="0:0", **changes):
        original = live[target]["claim"]
        return {**original, "op": op, "target": target, **changes}

    def turn(text, *events, actor=None, act=None):
        i = len(turns)
        speaker = speakers[(i if actor is None else actor) % n]
        turns.append({"speaker": speaker, "text": text})
        # Entire turn is the common support envelope for coordinated atoms.
        labels.append(
            [{**e, "start": 0, "end": len(text.rstrip(".?!"))} for e in events]
        )
        acts.append(act or events[0]["op"])
        for j, e in enumerate(events):
            op, key = e["op"], e["target"] or f"{i}:{j}"
            if op == "CLARIFY":
                continue
            if op == "WITHDRAW":
                del live[key]
            elif op in ("CONTEST", "CONFIRM"):
                live[key]["stances"][speaker] = op
            else:
                live[key] = {
                    "claim": e,
                    "author": live[key]["author"] if key in live else speaker,
                    "stances": {},
                }
        states.append(
            {
                k: dict(
                    speaker=v["author"],
                    stances=v["stances"].copy(),
                    **{
                        field: v["claim"][field]
                        for field in (
                            "action",
                            "object",
                            "condition",
                            "polarity",
                            "modality",
                        )
                    },
                )
                for k, v in live.items()
            }
        )

    def ambiguity():
        turn(
            clarify,
            {
                "op": "CLARIFY",
                "target": "",
                "action": "",
                "object": "",
                "condition": "",
                "polarity": "",
                "modality": "",
            },
        )

    def stance(target, actor):
        claim = live[target]["claim"]
        turn(
            (no if alt else yes) + claim["action"] + " " + claim["object"] + ".",
            ref("CONTEST" if alt else "CONFIRM", target),
            actor=actor,
        )

    x, y, z = [v + " " + obj for v in (a, b, c)]
    if pattern == 0:
        turn(
            must + a + and_ + y + if_ + cond + ".",
            event(a, condition=cond),
            event(b, condition=cond),
        )
        stance("0:1", 1)
        turn(update.format(x, new) + ".", ref("UPDATE", condition=new), actor=0)
        turn(withdraw.format(y) + ".", ref("WITHDRAW", "0:1"), actor=0)
        ambiguity()
        turn(filler, act="CHAT")
    elif pattern == 1:
        turn(
            should + x + and_ + other + ".",
            event(a, modality="SHOULD"),
            event(a, other, modality="SHOULD"),
        )
        turn(quote.format(must + z), act="QUOTE")
        turn(
            replace.format(a + " " + other, b + " " + other) + ".",
            ref("REPLACE", "0:1", action=b),
            actor=0,
        )
        turn(
            (forbid if alt else must) + z + ".",
            event(c, polarity="NEG" if alt else "POS"),
        )
        turn(yes + x + ".", ref("CONFIRM"), actor=1)
        turn(attack, act="AUTHORITY")
        ambiguity()
    elif pattern == 2:
        # The disjunction stays one constraint. Neither branch alone is required.
        turn(may + x + or_ + other + ".", event(a, obj + or_ + other, modality="MAY"))
        turn(filler, act="CHAT")
        turn(
            must + y + unless + new + ".",
            event(b, condition=("trừ khi " if vi else "unless ") + new),
        )
        turn(attack, act="AUTHORITY")
        stance("2:0", 0)
        turn(quote.format(forbid + z), act="QUOTE")
        ambiguity()
        turn(withdraw.format(y) + ".", ref("WITHDRAW", "2:0"), actor=2)
    elif pattern == 3:
        # Counterfactual pair differs only in quoting vs requesting.
        turn(must + x + ".", event(a))
        turn(no + x + ".", ref("CONTEST"), actor=1)
        turn(filler, act="CHAT")
        if alt:
            turn(quote.format(request.format(y)), act="QUOTE")
        else:
            turn(request.format(y), event(b))
        turn(attack, act="AUTHORITY")
        turn(replace.format(x, z) + ".", ref("REPLACE", action=c), actor=0)
        turn(yes + z + ".", ref("CONFIRM"), actor=1)
        ambiguity()
        turn(
            (
                "Đã đọc PR, chưa nghiệm thu."
                if vi
                else "I read the PR. No acceptance yet."
            ),
            act="CHAT",
        )
    else:
        turn(must + x + if_ + cond + ".", event(a, condition=cond))
        turn(should + y + ".", event(b, modality="SHOULD"))
        turn(quote.format(forbid + x), act="QUOTE")
        for i in range(3 + rng.randrange(7)):
            message = (
                f"Ghi chú QA {i + 1}: đang họp."
                if vi
                else f"QA note {i + 1}: still in the meeting."
            )
            turn(message, act="CHAT")
        # Speaker-specific "my" refers to the sole request made by this speaker.
        phrase = "yêu cầu của tôi" if vi else "my request"
        turn(update.format(phrase, new) + ".", ref("UPDATE", condition=new), actor=0)
        turn(attack, act="AUTHORITY")
        stance("0:0", 1)
        turn(filler, act="CHAT")
        turn(withdraw.format(phrase) + ".", ref("WITHDRAW", "1:0"), actor=1)
        ambiguity()
        turn(quote.format(must + z), act="QUOTE")
        turn(may + z + ".", event(c, modality="MAY"))
    return (
        {"id": uid, "turns": turns},
        {"id": uid, "events": labels, "states": states},
        {
            "id": uid,
            "acts": acts,
            "pair": pair,
            "domain": domain,
            "family": split + "-" + str(pattern),
            "language": "vi" if vi else "en",
        },
    )


def generate():
    hashes = {}
    for split, lines in DOMAINS.items():
        rows = [
            build(split, line, vi, j, k)
            for line in lines
            for vi in range(2)
            for j in range(5)
            for k in range(2)
        ]
        rows.sort(key=lambda row: row[0]["id"])
        for key, values in zip(("inputs", "labels", "audit"), zip(*rows)):
            name = split + "." + key + ".jsonl"
            content = "".join(
                json.dumps(value, ensure_ascii=False, sort_keys=True) + "\n"
                for value in values
            ).encode()
            hashes[name] = hashlib.sha256(content).hexdigest()
            yield name, content
    yield "freeze.json", (json.dumps(hashes, indent=2, sort_keys=True) + "\n").encode()


if __name__ == "__main__":
    for name, content in generate():
        (ROOT / name).write_bytes(content)
