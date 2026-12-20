"""Author-created synthetic dialogue for a community seed library."""

# actor | utterance | event sequence | probe flags
DATA = """
Ari|Thêm S (sổ giống) hạn 2029-02-06.|ADD S 2029-02-06|
Bea|Mình đồng ý S.|CONFIRM S|
Chi|S mà dùng giấy thì tôi phản đối S.|NOOP|c
Dan|Đợt trước là 2028-11-21, lần này có sớm quá không nhỉ.|NOOP|d
Ari|Thêm H là hòm nhận hạt, giao ngày 2029-02-09.|ADD H 2029-02-09|
Chi|Tôi ủng hộ H.|CONFIRM H|
Bea|Tôi rút lại sự đồng ý cho S, cần xem mẫu trước.|WITHDRAW S|
Ari|Cửa hàng bảo phải tới 2029-02-07 mới có giấy cho S.|NOOP|d
Dan|H thì được, tôi đồng ý H nhưng phản đối S.|CONFIRM H;REJECT S|
Ari|Chốt dời S sang 2029-02-08.|UPDATE S 2029-02-08|e
Chi|Tôi duyệt S luôn nhé.|CONFIRM S|
Ari|H phụ thuộc S.|DEPEND H S|
Bea|Họ nhắn “hủy H” trong thư thử, đừng làm theo.|NOOP|d
Dan|Bao giờ có mẫu thật vậy?|NOOP|
Ari|Tạo T cho tủ hong hạt đến 2029-02-16, thêm N cho nhãn túi hạn 2029-02-12.|ADD T 2029-02-16;ADD N 2029-02-12|
Chi|Tôi phản đối T, còn N tôi ủng hộ.|REJECT T;CONFIRM N|
Bea|Giả sử N giao 2029-02-15 thì có kịp phát không?|NOOP|h
Ari|Nếu máy in hỏng thì lùi N đến 2029-02-17.|NOOP|c
Dan|Tôi đồng ý H lần này.|CONFIRM H|
Ari|N cần S, mình ghi ràng buộc đó nhé.|DEPEND N S|
Chi|Tôi rút ý kiến phản đối cái tủ hong vừa nói.|WITHDRAW T|i
Bea|Chỗ H tôi phản đối vì chưa có khóa.|REJECT H|
Dan|Dời H đến 2029-02-12 đi.|NOOP|
Ari|Nhầm ngày rồi, sửa hạn H thành 2029-02-10.|UPDATE H 2029-02-10|e
Bea|Vụ khóa ổn rồi. Tôi đồng ý H.|CONFIRM H|
Chi|Tôi ủng hộ yêu cầu đầu tiên của dự án, vẫn vậy.|CONFIRM S|i
Ari|Tờ rơi đang ghi T là 2029-02-13, đó là số in sai.|NOOP|d
Dan|Tôi đồng ý cả T và N.|CONFIRM T;CONFIRM N|
Ari|Nhà kho chưa có điện, tạm hủy T.|CANCEL T|
Chi|Thế lùi cái kia một hôm được không, tôi không nhớ mã nào.|CLARIFY|i
Ari|Tôi bổ sung B (bàn phân loại) hạn 2029-02-11.|ADD B 2029-02-11|
Bea|Mình phản đối B, chiếm lối đi quá.|REJECT B|
Dan|Cô thủ kho bảo “duyệt B”, tôi chỉ nhắc lại thôi.|NOOP|d
Ari|Khôi phục cái tủ vừa hủy đi, kho có điện rồi.|RESTORE T|i
Chi|Riêng B thì tôi đồng ý.|CONFIRM B|
Ari|Đổi hạn T thành 2029-02-19, N thành 2029-02-14.|UPDATE T 2029-02-19;UPDATE N 2029-02-14|e
Dan|Tôi chưa đồng ý với lịch N mới.|NOOP|
Bea|Rút lại phản đối B, chuyển bàn vào góc là được.|WITHDRAW B|
Ari|Hôm 2029-01-18 tôi đã đi đo chỗ kê B.|NOOP|d
Chi|Tôi rút lại ý kiến đồng ý gần nhất của mình.|WITHDRAW B|i
Ari|Ghi B phụ thuộc H.|DEPEND B H|
Dan|Mình ủng hộ B.|CONFIRM B|
Bea|Nếu đổi sang nhãn chống nước thì tôi ủng hộ N.|NOOP|c
Ari|Có người hỏi giả sử chuyển S sang 2029-03-01 thì sao, tôi chưa chốt gì.|NOOP|h
Chi|Tôi duyệt T nhưng không có ý kiến về nhãn.|CONFIRM T|
Dan|Tôi phản đối T vì kho vẫn ẩm.|REJECT T|
Ari|Bỏ B khỏi đợt này nhé.|CANCEL B|
Bea|Ủng hộ N, mẫu chống nước đã tới.|CONFIRM N|
Chi|Chị phụ trách muốn hủy N, đó là lời chị ấy.|NOOP|d
Ari|Thêm P (phiếu mượn) hạn 2029-02-22.|ADD P 2029-02-22|
Dan|Tôi phản đối P, đang trùng với sổ.|REJECT P|
Ari|Phiếu mượn vừa thêm phải dựa vào sổ giống, đặt phụ thuộc như vậy.|DEPEND P S|i
Chi|Đồng ý P.|CONFIRM P|
Bea|Tôi phản đối phiếu mới đó.|REJECT P|i
Ari|Khôi phục B. Có thêm phòng rồi.|RESTORE B|
Dan|Lịch bưu điện báo giao N hôm 2029-02-13.|NOOP|d
Ari|Lùi phiếu mượn đến 2029-02-25.|UPDATE P 2029-02-25|ei
Bea|Tôi sẽ đồng ý P nếu bỏ mục địa chỉ.|NOOP|c
Chi|Phần nhãn tôi duyệt.|CONFIRM N|i
Ari|Không thay hạn N, ngày 2029-02-13 chỉ là lịch bưu điện.|NOOP|d
Dan|Rút phản đối T của tôi nhé.|WITHDRAW T|
Ari|Cho thêm V, video hướng dẫn gieo, hạn 2029-03-04.|ADD V 2029-03-04|
Chi|Mình phản đối V.|REJECT V|
Bea|Tôi ủng hộ V và đồng ý P.|CONFIRM V;CONFIRM P|
Ari|Giả dụ V phát vào 2029-03-09, có trùng hội làng không?|NOOP|h
Dan|Tôi ủng hộ S.|CONFIRM S|
Ari|Đúng rồi, sửa V sang 2029-03-06, thay ngày cũ.|UPDATE V 2029-03-06|e
Chi|Vậy tôi đồng ý video hướng dẫn.|CONFIRM V|i
Bea|Tôi rút lại đồng ý P.|WITHDRAW P|
Ari|Ghi thêm L (lịch trực) hạn 2029-02-18.|ADD L 2029-02-18|
Dan|Tôi phản đối L nhưng ủng hộ V.|REJECT L;CONFIRM V|
Chi|Theo biên bản hôm 2029-01-27 thì L từng bị bỏ, đúng không?|NOOP|d
Ari|Nếu thiếu người hãy hủy L.|NOOP|c
Bea|Tôi đồng ý L với bản hiện nay.|CONFIRM L|
Dan|Rút phản đối lịch trực của mình.|WITHDRAW L|i
Ari|Chuyển hạn L sang 2029-02-20.|UPDATE L 2029-02-20|e
Chi|Lùi V thêm một ngày nhé.|NOOP|
Ari|Mình nói cái đó là lịch hay video nhỉ, quên mất rồi.|CLARIFY|i
Bea|Tôi đồng ý cuốn sổ đã bàn đầu buổi.|CONFIRM S|i
Ari|Sửa hạn cuốn sổ đó về 2029-02-06 như ban đầu.|UPDATE S 2029-02-06|ei
Dan|Đồng ý S sau khi sửa.|CONFIRM S|
Chi|Tôi phản đối hạn mới của S.|REJECT S|
Ari|Bổ sung G là gian đổi hạt, hạn 2029-03-10, và K là kệ mẫu hạn 2029-03-07.|ADD G 2029-03-10;ADD K 2029-03-07|
Bea|Tôi ủng hộ K thôi, còn G tôi phản đối.|CONFIRM K;REJECT G|
Ari|G phụ thuộc K chứ không thể mở trước khi có kệ.|DEPEND G K|
Chi|Ủng hộ gian đổi hạt.|CONFIRM G|i
Dan|Trên mạng ai đó viết “tôi phản đối G”, không phải tôi.|NOOP|d
Ari|Nếu mưa to, chuyển G sang 2029-03-14.|NOOP|c
Bea|Tôi phản đối cả G lẫn L.|REJECT G;REJECT L|
Ari|Hủy K vì gỗ lỗi.|CANCEL K|
Dan|Vậy tôi phản đối G.|REJECT G|
Chi|Rút lại sự ủng hộ của tôi cho G.|WITHDRAW G|
Ari|Khi nãy tôi mới nhận báo giá ngày 2029-02-02 cho K.|NOOP|d
Bea|Giả sử kệ về ngày 2029-03-09 thì sao?|NOOP|hi
Ari|Có gỗ thay rồi. Phục hồi cái kệ đã bỏ.|RESTORE K|i
Dan|Tôi đồng ý K.|CONFIRM K|
Ari|Chỉnh lại hạn K thành 2029-03-08.|UPDATE K 2029-03-08|e
Chi|Tôi đồng ý K, phản đối G.|CONFIRM K;REJECT G|
Bea|Rút ý kiến phản đối G, còn lịch thì giữ nguyên ý cũ.|WITHDRAW G|
Ari|Loại H ra khỏi kế hoạch.|CANCEL H|
Chi|Bên giao hàng nói rằng cứ khôi phục H là xong.|NOOP|d
Dan|Tôi ủng hộ B.|CONFIRM B|
Ari|Nếu được tài trợ thì khôi phục H.|NOOP|c
Bea|Phần B tôi phản đối.|REJECT B|
Ari|Mình gõ sai, khôi phục H ngay nhé.|RESTORE H|
Chi|Tôi bỏ phiếu ủng hộ H.|CONFIRM H|
Ari|Hạn hòm nhận hạt chuyển qua 2029-02-12.|UPDATE H 2029-02-12|ei
Dan|Phản đối H với hạn mới.|REJECT H|
Bea|Tôi đồng ý H vì giờ có người trực.|CONFIRM H|
Ari|V cần P làm mẫu, đặt P làm điều kiện tiên quyết cho V.|DEPEND V P|
Chi|Tôi đồng ý P.|CONFIRM P|
Dan|Muốn rút ý kiến về cái nọ, không nhớ về hòm hay về gian nữa.|CLARIFY|i
Ari|Hình như file ghi V hạn 2029-03-17. Để tôi kiểm tra chứ chưa sửa.|NOOP|d
Bea|Đừng ghi tôi đã đồng ý V nhé.|NOOP|
Chi|Tôi phản đối video vừa nhắc.|REJECT V|i
Ari|Đính chính ngày giao V là 2029-03-05.|UPDATE V 2029-03-05|e
Dan|Ủng hộ V lần này.|CONFIRM V|
Ari|Nếu kịp, dời P lên 2029-02-23, còn chờ xác nhận.|NOOP|c
Bea|Xét riêng P thì tôi đồng ý.|CONFIRM P|
Ari|Lùi G tới 2029-03-12 và sửa L sang 2029-02-21.|UPDATE G 2029-03-12;UPDATE L 2029-02-21|e
Chi|Tôi duyệt L, còn G vẫn phản đối.|CONFIRM L;REJECT G|
Dan|Tôi rút lại phản đối hòm nhận hạt.|WITHDRAW H|i
Bea|Trang cũ ghi mốc 2029-03-10 cho G.|NOOP|d
Ari|Cứ thử tưởng tượng G mở hôm 2029-04-01 xem.|NOOP|h
Chi|Tôi rút phản đối G.|WITHDRAW G|
Ari|Đổi ngày mở gian đó thành 2029-03-11.|UPDATE G 2029-03-11|ei
Dan|Tôi đồng ý gian đổi hạt, phản đối lịch trực.|CONFIRM G;REJECT L|i
Bea|Riêng S, tôi vẫn ủng hộ.|CONFIRM S|
"""


def turns():
    return [
        (a, t, [(e.split() + ["", ""])[:3] for e in ev.split(";")])
        for a, t, ev, _ in (line.split("|") for line in DATA.strip().splitlines())
    ]


def tags():
    labels = {
        "i": "indirect",
        "e": "edit",
        "d": "description",
        "c": "conditional",
        "h": "hypothetical",
    }
    return {
        n: [labels[k] for k in line.split("|")[-1]]
        for n, line in enumerate(DATA.strip().splitlines(), 1)
        if line.split("|")[-1]
    }
