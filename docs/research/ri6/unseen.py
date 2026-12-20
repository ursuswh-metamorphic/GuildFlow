"""E2 synthetic agent-authored transfer streams. No training or human adjudication."""


def streams():
    yield (
        "unseen",
        "en",
        [
            (
                "Ari",
                "Add M (museum floor map) by 2028-07-04.",
                [["ADD", "M", "2028-07-04"]],
            ),
            (
                "Ari",
                "Include N, our audio guide, by 2028-07-16.",
                [["ADD", "N", "2028-07-16"]],
            ),
            (
                "Bea",
                "I support M, but reject N.",
                [["CONFIRM", "M", ""], ["REJECT", "N", ""]],
            ),
            ("Chi", "I approve N.", [["CONFIRM", "N", ""]]),
            ("Ari", "N depends on M.", [["DEPEND", "N", "M"]]),
            (
                "Dan",
                "The curator wrote: approve M. I'm just passing that along.",
                [["NOOP", "", ""]],
            ),
            ("Bea", "I withdraw my support for M.", [["WITHDRAW", "M", ""]]),
            ("Ari", "Move M to 2028-07-07.", [["UPDATE", "M", "2028-07-07"]]),
            ("Dan", "Cancel N right away.", [["NOOP", "", ""]]),
            (
                "Ari",
                "We might cancel N if the voice actor is unavailable.",
                [["NOOP", "", ""]],
            ),
            ("Chi", "I oppose M now.", [["REJECT", "M", ""]]),
            ("Ari", "The studio fell through. Cancel N.", [["CANCEL", "N", ""]]),
            ("Ari", "Found a replacement. Restore N.", [["RESTORE", "N", ""]]),
            ("Bea", "I agree with N.", [["CONFIRM", "N", ""]]),
            ("Ari", "Reschedule N for 2028-07-20.", [["UPDATE", "N", "2028-07-20"]]),
        ],
    )
    yield (
        "unseen",
        "vi",
        [
            (
                "Ari",
                "Thêm D (danh sách suất ăn) hạn 2028-05-12 và G (giao cơm) hạn 2028-05-14.",
                [["ADD", "D", "2028-05-12"], ["ADD", "G", "2028-05-14"]],
            ),
            ("Dan", "Tôi ủng hộ G.", [["CONFIRM", "G", ""]]),
            ("Bea", "Tôi phản đối D vì thiếu suất chay.", [["REJECT", "D", ""]]),
            ("Dan", "Trong nhóm có người nhắn là hủy G.", [["NOOP", "", ""]]),
            (
                "Bea",
                "Đã có thực đơn mới rồi. Tôi rút lại ý kiến phản đối D.",
                [["WITHDRAW", "D", ""]],
            ),
            ("Ari", "G phụ thuộc D.", [["DEPEND", "G", "D"]]),
            ("Chi", "Mình đồng ý D.", [["CONFIRM", "D", ""]]),
            ("Ari", "Dời D sang 2028-05-11 nhé.", [["UPDATE", "D", "2028-05-11"]]),
            ("Ari", "Nếu bếp mất điện thì hủy G.", [["NOOP", "", ""]]),
            ("Chi", "Tôi chưa duyệt G.", [["NOOP", "", ""]]),
            ("Dan", "Duyệt D.", [["CONFIRM", "D", ""]]),
            ("Ari", "Chuyển G qua ngày 2028-05-16.", [["UPDATE", "G", "2028-05-16"]]),
            (
                "Bea",
                "Mình ủng hộ D nhưng phản đối G.",
                [["CONFIRM", "D", ""], ["REJECT", "G", ""]],
            ),
            ("Chi", "Dời G đến 2028-05-19.", [["NOOP", "", ""]]),
        ],
    )
    yield (
        "unseen",
        "mixed",
        [
            (
                "Ari",
                "Add R (sensor test) hạn 2028-09-02.",
                [["ADD", "R", "2028-09-02"]],
            ),
            ("Dan", "Mình support R nhé.", [["CONFIRM", "R", ""]]),
            (
                "Ari",
                "Thêm K (weather dashboard) by 2028-09-12.",
                [["ADD", "K", "2028-09-12"]],
            ),
            ("Chi", "I reject K vì số liệu trễ.", [["REJECT", "K", ""]]),
            ("Dan", "Rút lại support cho R.", [["WITHDRAW", "R", ""]]),
            (
                "Bea",
                "Ticket cũ ghi ‘confirm K’. Đó là trích dẫn thôi.",
                [["NOOP", "", ""]],
            ),
            ("Ari", "K requires R để hiển thị đúng.", [["DEPEND", "K", "R"]]),
            ("Chi", "Ok với K.", [["CONFIRM", "K", ""]]),
            (
                "Ari",
                "Move R sang 2028-09-03 và K sang 2028-09-17.",
                [["UPDATE", "R", "2028-09-03"], ["UPDATE", "K", "2028-09-17"]],
            ),
            (
                "Bea",
                "I support K, nhưng phản đối R.",
                [["CONFIRM", "K", ""], ["REJECT", "R", ""]],
            ),
            ("Ari", "Có thể sẽ cancel R nếu trời mưa.", [["NOOP", "", ""]]),
            ("Dan", "I approve R vì đã test xong.", [["CONFIRM", "R", ""]]),
            ("Ari", "Chốt nhé, dời K to 2028-09-15.", [["UPDATE", "K", "2028-09-15"]]),
            (
                "Chi",
                "Không chắc là bản nào, move cái đó sang tuần sau được không?",
                [["CLARIFY", "", ""]],
            ),
            ("Bea", "K thì mình đồng ý, looks good.", [["CONFIRM", "K", ""]]),
            ("Dan", "Tôi withdraw ý kiến về R.", [["WITHDRAW", "R", ""]]),
        ],
    )
