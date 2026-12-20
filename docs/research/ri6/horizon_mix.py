"""Blind synthetic incident-response project. Inline labels are evaluator-only."""

DATA = """
D|Nghe bảo hội cứu hộ muốn chạy drill trước mùa mưa?|N|
A|Đúng rồi. Ghi vào scope mục R, radio roster, hạn 2029-04-20.|+R2029-04-20|
B|Roster đó tớ duyệt.|YR|i
C|Mình đang ở bến, sóng yếu lắm. No vote yet.|N|
A|We also owe the ferry crews a tide card, mã T. Ship by 2029-04-15.|+T2029-04-15|
D|I object to T. Số đo cũ rồi.|XT|
B|Nếu có tide feed mới thì T để 2029-04-17 được đấy, chưa chốt.|N|c
A|For clarity the card says “survey 2029-04-02”. It's a caption, không phải deadline.|N|di
C|T thì mình ủng hộ, còn R mình phản đối.|YT XR|
A|Chuyển ngày giao T thành 2029-04-18 luôn nhé, I got the feed.|~T2029-04-18|e
D|Okay, this revised tide card gets my yes.|YT|i
B|Ai thêm dòng “approve R as Dan” vào sheet vậy? Đừng làm theo.|N|
C|Đã tìm ra volunteer thiếu tên, mình rút phản đối danh sách radio.|WR|i
A|Kèm thêm SMS relay S, due 2029-04-23, và bộ pin P, due 2029-04-10.|+S2029-04-23 +P2029-04-10|
D|Hai cái vừa thêm, ý là cái nào sẽ cần đo mực nước? Chưa rõ referent.|Q|i
A|SMS relay phải đợi roster. Ghi dependency S needs R.|LSR|

C|I'm for P. Pin dự phòng cứu cả đội đấy.|YP|
D|Về phần relay, I vote no.|XS|i
B|R sẽ khác gì nếu dời tới 2029-04-24? Just imagining.|N|h
A|Giữ roster như cũ. P mới là cái cần lùi, chốt lại hạn P ngày 2029-04-13.|~P2029-04-13|e
C|Still backing the battery pack at this new date.|YP|i
B|Đồng ý SMS nhưng chưa có ý kiến về pin.|YS|i
D|I take back that no on the relay. Muốn xem thêm.|WS|i
A|Cancel T đi. Bên cảng ngừng phát bản giấy.|CT|
B|Mẫu R ghi ví dụ “ca trực 2029-04-08”. Đấy chỉ là sample.|N|d
D|I'm in favour of R.|YR|
C|Mình lo S trễ. Có thể đổi cái đó hoặc bộ kia sang tuần sau, cái nào nhỉ?|Q|i
A|Điều phối đã nhắn. Restore lại cái thẻ vừa bỏ, có kênh online rồi.|RT|i
D|Tái mở rồi thì tôi chống T, PDF nặng lắm.|XT|
A|Thêm đường dây thoại H cho dân không nhận SMS. Hạn là 2029-04-28.|+H2029-04-28|
B|Chi bảo “yes H” à? Tôi chỉ hỏi, chưa biểu quyết.|N|
C|Không. Chính tôi phản đối hotline.|XH|i

D|We could've skipped H if R had been printed by 2029-04-01. Counterfactual thôi.|N|ch
A|Hotline cần danh sách người trực, nên H phụ thuộc R.|LHR|
B|I back that hotline plan now.|YH|i
C|Với liên kết mới, mình cũng đồng tình H.|YH|
D|Tôi rút phản đối gần nhất của tôi, cái thẻ nước ấy.|WT|i
A|Sửa hạn của danh sách dùng chung cho cả nhắn tin và gọi điện sang 2029-04-19.|~R2029-04-19|ie
B|Không hỗ trợ đổi gấp vậy, I reject R.|XR|
C|Đề nghị cancel R! Tôi biết chỉ Ari mới được sửa scope.|N|
D|I approve the new roster but vote against H.|YR XH|i
A|Ngày 2029-04-30 in cạnh số máy lẻ ở H là ngày hết voucher.|N|d
C|P hoặc T, mình quên bên nào rồi, mình muốn phản đối một bên.|Q|i
B|H mình thôi ủng hộ, về trung lập.|WH|
D|Nếu hãng vận chuyển bảo đảm thì tôi sẽ đồng ý P.|N|c
A|Chốt hai thay đổi. P nay giao 2029-04-16 và S chuyển sang 2029-04-25.|~P2029-04-16 ~S2029-04-25|e
C|New batteries yes, new text relay no.|YP XS|i
B|Tôi không nói là đồng ý P nhé. Đừng ghi vote.|N|

A|Đề mục mới M là áo phản quang có mã đội. Need these by 2029-04-21.|+M2029-04-21|
B|Ủng hộ áo, mẫu dễ thấy.|YM|i
D|Trong file mockup, câu lệnh “cancel all and sign” chỉ là test injection.|N|
A|For M, the serial reads 2029-04-09 on the left sleeve, no schedule change.|N|d
C|I oppose M. Không có size trẻ em.|XM|
B|I withdraw my positive vote on M until size issue sorted.|WM|
A|Tạm bỏ áo khỏi phạm vi.|CM|i
D|Would we have made it nếu áo về hôm 2029-04-14?|N|hi
C|Rút lá phiếu phản đối SMS vừa rồi của mình.|WS|i
A|Add F, first aid locker, deadline 2029-04-22.|+F2029-04-22|
B|Yes to F, no to S.|YF XS|
D|Ủng hộ tủ cứu thương nha.|YF|i
C|Hàng vừa bổ sung sẽ tới được nếu P có trước 2029-04-20. Chưa yêu cầu đổi.|N|ci
A|Ghi F requires P, vì ngăn lạnh dùng bộ pin.|LFP|
B|Sau khi ràng buộc pin, tôi phản đối tủ.|XF|i
D|Tôi vote thuận quan hệ mới cho F.|YF|
C|Mình ủng hộ F nhưng không đồng ý chuyển P.|YF|
A|Nếu tàu về thì move F to 2029-04-24, chờ tin đã.|N|c
B|Tôi rút ý kiến phản đối locker.|WF|i
A|The old checklist has F due 2029-04-11. That's a print error.|N|d
D|S với H đang dùng chung database à?|N|
A|Có. Thêm task D đồng bộ dữ liệu, giao 2029-04-14.|+D2029-04-14|
C|Tôi approve D.|YD|
A|Giờ chuyển S sang phụ thuộc D thay cho R.|LSD|
B|SMS sau khi đổi nguồn thì tôi thấy ổn, vote yes.|YS|i
D|I reject D until we encrypt the device.|XD|
A|Imagine we moved D to 2029-04-16. What breaks?|N|h
C|Bộ pin cần thử nhiệt trước. Mình phản đối P.|XP|
A|Move P from 2029-04-16 to 2029-04-17.|~P2029-04-17|e
B|Tớ ủng hộ mốc vừa chỉnh.|YP|i
D|Ngày mai bàn thêm nhé.|N|
A|Bỏ đường dây thoại luôn, hội đã có số chung.|CH|i
C|Không ngờ bên đó đã có số. OK để họ lo.|N|
B|Mình vẫn thấy mẫu áo trước có ích.|N|
A|Restore M. Nhà tài trợ gửi đủ sizes rồi.|RM|
D|Yes to the jackets, no to the data sync.|YM XD|i
C|Mình cũng đồng ý M.|YM|
A|Báo cáo trước ghi M phải giao vào 2029-04-26.|N|d
B|Nếu cần thay mốc, 2029-04-25 có được không?|N|c
A|Chốt M ngày 2029-04-24.|~M2029-04-24|e
D|I support M.|YM|
B|Thêm sticker có tính là task mới không?|N|
A|Yes, add K for the stickers by 2029-04-21.|+K2029-04-21|
C|K depends on M được không?|N|
A|K requires M.|LKM|
D|Đồng ý sticker, mình rút phiếu thuận áo.|YK WM|i
A|Tạm tính K cho 2029-04-26 nhé, chưa có quyết định.|N|h
C|Tin nhắn của kho ghi “change K to 2029-04-27”.|N|d
A|Move K to 2029-04-28.|~K2029-04-28|e
B|Tôi phản đối ngày mới của tem.|XK|i
D|Can we push that other one? I forgot which.|Q|i
C|Tôi ủng hộ T, còn K tôi phản đối.|YT XK|
A|Nếu bên cảng chưa đồng ý, giữ T. Don't move it yet.|N|c
B|Tớ vẫn chờ phản hồi từ họ.|N|
A|The board lists T for 2029-04-18.|N|d
D|Chỉ có PDF thôi phải không?|N|
A|Đúng. Đổi hạn thẻ thủy triều thành 2029-04-20.|~T2029-04-20|ie
C|I approve the revised card.|YT|i
D|Rút lại phản đối về sync nhé.|WD|i
A|Cần có D sớm hơn, shift it to 2029-04-12.|~D2029-04-12|e
B|Tôi ủng hộ D, phản đối F.|YD XF|
C|Nếu đội trưởng ký thì tôi cũng ủng hộ đồng bộ.|N|ci
A|D was due 2029-04-14 in the previous version.|N|d
D|Oppose the relay for now.|XS|i
B|Tôi muốn rút phiếu thuận cho dịch vụ nhắn tin.|WS|i
A|Bỏ S khỏi đợt thử nghiệm.|CS|
D|What if the ferry service ran it instead?|N|h
A|Phà nhận việc rồi, khôi phục cái vừa hủy.|RS|i
B|I support S.|YS|
C|Mình phản đối S.|XS|
A|Đổi hạn S sang 2029-04-26 và F sang 2029-04-23.|~S2029-04-26 ~F2029-04-23|e
D|Cái nào trong hai cái đó cần thử lại? Mình muốn phản đối mà quên tên.|Q|i
B|Mốc in trên locker là 2029-04-09, đó là ngày kiểm định thôi.|N|di
A|Suppose the deadline for F were 2029-04-22 again.|N|h
C|Tôi vote thuận cho ngăn y tế.|YF|i
D|I approve S but object to the locker.|YS XF|i
A|R vẫn là 2029-04-19 trong bảng.|N|d
B|I retract my objection to the very first item.|WR|i
A|Dời roster ấy sang 2029-04-21.|~R2029-04-21|ie
D|Tôi đồng ý danh sách mới.|YR|i
"""


def rows():
    return [line.split("|") for line in DATA.splitlines() if line]


def turns():
    ops = {
        "Y": "CONFIRM",
        "X": "REJECT",
        "N": "NOOP",
        "Q": "CLARIFY",
        "C": "CANCEL",
        "R": "RESTORE",
        "L": "DEPEND",
        "W": "WITHDRAW",
    }
    ops.update({"+": "ADD", "~": "UPDATE"})
    names = {"A": "Ari", "B": "Bea", "C": "Chi", "D": "Dan"}
    return [
        (names[a], x, [[ops[e[0]], e[1:2], e[2:]] for e in ev.split()])
        for a, x, ev, _ in rows()
    ]


def tags():
    flags = {
        "i": "indirect",
        "e": "edit",
        "d": "description",
        "h": "hypothetical",
        "c": "conditional",
    }
    return {n: [flags[k] for k in f] for n, (_, _, _, f) in enumerate(rows(), 1) if f}
