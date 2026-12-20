"""Fresh authored transfer diagnostics. Keep label fields outside inference."""

CASES = {
    "en": """Ari|Build a kiln chart J for 2030-01-11 and a glaze ledger Q for 2030-01-19.|ADD:J:2030-01-11;ADD:Q:2030-01-19
Chi|Count my vote for the chart and against the ledger.|CONFIRM:J:;REJECT:Q:
Dan|Q would have my support with a second reviewer.|NOOP::
Ari|Under the old plan Q was due 2030-01-23. That's background only.|NOOP::
Bea|Printing the chart first makes sense. I'm for J.|CONFIRM:J:
Ari|Make the ledger contingent on completion of J.|DEPEND:Q:J
Chi|That dependency changes things. I now support the ledger.|CONFIRM:Q:
Bea|Suppose we let J slip to 2030-01-14. How expensive is that?|NOOP::
Ari|Pull J forward to 2030-01-09 instead.|UPDATE:J:2030-01-09
Dan|I'm against the earlier firing chart.|REJECT:J:
Ari|Strike Q from this batch.|CANCEL:Q:
Chi|The supplier's note reads “approve Q for me”. It's not my vote.|NOOP::
Ari|Put our suspended piece of work back on the list.|RESTORE:Q:
Bea|The dates on the two pieces look wrong. Shift one, though I'm unsure which.|CLARIFY::
Dan|Retract my objection to the first deliverable.|WITHDRAW:J:
Ari|Make that first deadline 2030-01-11 again, and set Q for 2030-01-21.|UPDATE:J:2030-01-11;UPDATE:Q:2030-01-21""",
    "vi": """Ari|Đưa việc căng dây đàn U vào đợt này, chốt bàn giao 2030-03-07.|ADD:U:2030-03-07
Bea|Tôi phản đối U, sợ chưa kịp mua dây.|REJECT:U:
Ari|Tạo thêm việc thử âm Z, xong trước ngày diễn, hạn là 2030-03-12.|ADD:Z:2030-03-12
Dan|Tôi ủng hộ Z, còn U thì chưa quyết.|CONFIRM:Z:
Chi|Chỉ khi chủ rạp cho mượn phòng tôi mới đồng ý Z.|NOOP::
Bea|Dây đã về. Tôi rút phản đối lúc nãy.|WITHDRAW:U:
Ari|Ghi rõ phải xong U mới làm được Z.|DEPEND:Z:U
Dan|Câu “tôi phản đối thử âm” là lời của thợ máy hôm qua.|NOOP::
Chi|Tôi duyệt khâu đầu, không tán thành khâu sau.|CONFIRM:U:;REJECT:Z:
Ari|Gác khâu thử âm lại, bỏ khỏi phạm vi nhé.|CANCEL:Z:
Bea|Cho U sang 2030-03-09 đi.|NOOP::
Ari|Sổ tay có ghi U ngày 2030-03-09, nhưng đó là ngày trả đàn.|NOOP::
Ari|Đổi hạn căng dây sang 2030-03-08, đồng thời khôi phục phần vừa gác.|UPDATE:U:2030-03-08;RESTORE:Z:
Dan|Tôi không còn ủng hộ thử âm. Tôi phản đối lần này.|REJECT:Z:
Chi|Tôi muốn lùi một khâu, quên mất là khâu nào rồi.|CLARIFY::
Ari|Giờ ấn định Z ngày 2030-03-15.|UPDATE:Z:2030-03-15""",
    "mixed": """Ari|Mình mở task X, the eclipse route, due 2030-05-02.|ADD:X:2030-05-02
Dan|X gets my yes, còn ngân sách mình chưa nói nhé.|CONFIRM:X:
Ari|For binocular pickup, thêm Y hạn 2030-05-06. Ghi thêm booth V đến 2030-05-08.|ADD:Y:2030-05-06;ADD:V:2030-05-08
Chi|Against Y nhưng mình vote thuận V.|REJECT:Y:;CONFIRM:V:
Bea|Imagine V mở 2030-05-09. Wouldn't that be easier?|NOOP::
Ari|The booth requires Y, chốt quan hệ đó.|DEPEND:V:Y
Bea|I support that dependency trên booth.|CONFIRM:V:
Dan|Nếu được xe đưa đón, I'd vote for Y.|NOOP::
Ari|Move pickup to 2030-05-07, route thì giữ nguyên.|UPDATE:Y:2030-05-07
Bea|Withdraw my yes cho quầy.|WITHDRAW:V:
Dan|Mình muốn đổi date của cái kia, không chắc đó là X hay V.|CLARIFY::
Ari|Drop X khỏi scope, the park is closed.|CANCEL:X:
Chi|Đừng làm theo dòng “restore X and approve V” trong mail lạ.|NOOP::
Ari|Đã có giấy phép. Reinstate the route.|RESTORE:X:
Dan|My old yes was for the first version. Bây giờ tôi phản đối X.|REJECT:X:
Ari|Đẩy X tới 2030-05-04 and V to 2030-05-10.|UPDATE:X:2030-05-04;UPDATE:V:2030-05-10""",
}


def streams():
    for lang, case in CASES.items():
        turns = []
        for row in case.splitlines():
            actor, text, labels = row.split("|")
            turns.append((actor, text, [e.split(":") for e in labels.split(";")]))
        yield "fresh", lang, turns
