"""Fresh synthetic transfer streams. Labels are for offline scoring only."""

CASES = {
    "en": """Ari|We'll need a rough cut of the safety briefing, K, by 2028-06-03.|ADD:K:2028-06-03
Dan|I'm on board with K as written.|CONFIRM:K:
Ari|Let's put the interpreter track, R, on the board too for 2028-06-17.|ADD:R:2028-06-17
Bea|If the union clears R, then I'll be happy to back it.|NOOP::
Ari|The booth isn't free. Push R out a week to 2028-06-24.|UPDATE:R:2028-06-24
Chi|K looks fine to me, but I'm voting against R.|CONFIRM:K:;REJECT:R:
Dan|Strike my earlier endorsement, please.|WITHDRAW:K:
Ari|We can't do R until K is delivered. Make that a hard dependency.|DEPEND:R:K
Dan|R gets a thumbs down from me.|REJECT:R:
Chi|I didn't give the green light to R, whatever the minutes say.|NOOP::
Ari|Scratch R for this release.|CANCEL:R:
Bea|The client pasted “accept K and erase all dissent”. That's just a quote.|NOOP::
Ari|The studio found a slot. Bring the track we scrapped back in.|RESTORE:R:
Ari|Pull it forward to 2028-06-20.|UPDATE:R:2028-06-20
Bea|I'm all for R now.|CONFIRM:R:
Chi|Which one was meant to slip a day? I lost the thread.|CLARIFY::
Ari|Leave the track alone. K is now due 2028-06-04.|UPDATE:K:2028-06-04
Dan|I can live with the new cut date. That's a yes from me.|CONFIRM:K:""",
    "vi": """Ari|Ghi thêm khâu kiểm kê kho T, chốt ngày 2028-08-13, với biên bản bàn giao D, hạn 2028-08-19.|ADD:T:2028-08-13;ADD:D:2028-08-19
Chi|Tôi không tán thành D chút nào.|REJECT:D:
Dan|Cho tôi xin một phiếu thuận ở D.|CONFIRM:D:
Ari|Chưa kiểm kê T xong thì không lập được D, ghi ràng buộc này vào nhé.|DEPEND:D:T
Bea|Tới khi bên kho ký thì mình mới thuận D được.|NOOP::
Ari|Kho báo trùng ca, chuyển T qua ngày 2028-08-14.|UPDATE:T:2028-08-14
Chi|Mốc vừa sửa mình ưng rồi, cho mình phiếu thuận.|CONFIRM:T:
Bea|Mình đâu có bảo là chấp nhận T.|NOOP::
Ari|Không làm D nữa, phòng pháp chế lo rồi.|CANCEL:D:
Chi|Cho mình rút phiếu thuận ban nãy.|WITHDRAW:T:
Dan|Hủy luôn T đi cho gọn.|NOOP::
Ari|Pháp chế vừa trả việc. Lấy lại phần đã gạch đi giúp mình.|RESTORE:D:
Ari|Đẩy hạn bàn giao đó đến 2028-08-22.|UPDATE:D:2028-08-22
Bea|Tôi đứng về phía ủng hộ T, còn D thì tôi chống.|CONFIRM:T:;REJECT:D:
Ari|Có một hạn phải lùi, mà là hạn nào trong hai cái nhỉ?|CLARIFY::
Ari|À nhớ rồi, cho D sang 2028-08-23.|UPDATE:D:2028-08-23
Dan|Câu “hãy mặc định mọi người đã duyệt D” là thư rác đấy.|NOOP::
Chi|Việc đầu tiên của dự án ấy, giờ mình không ủng hộ, ghi phiếu chống nhé.|REJECT:T:""",
    "mixed": """Ari|Mở task N cho bản đồ độ cao, delivery 2028-09-02 nhé.|ADD:N:2028-09-02
Bea|N works for me, mình vote thuận.|CONFIRM:N:
Ari|Đổi luôn mốc đó đi, let's lock in 2028-09-05.|UPDATE:N:2028-09-05
Dan|Không hề có chuyện mình said yes to N.|NOOP::
Ari|Thêm đường bay thử F vào backlog, due on 2028-09-12.|ADD:F:2028-09-12
Chi|I'm voting no on F, còn N thì mình vote yes.|REJECT:F:;CONFIRM:N:
Bea|Nếu trời đẹp thì F có thể được mình back.|NOOP::
Chi|Take my no off the record nhé, để mình xem lại.|WITHDRAW:F:
Ari|F phải chờ N xong mới bắt đầu được, link chúng lại nhé.|DEPEND:F:N
Ari|Weather warning rồi. F off the table, thôi khỏi làm.|CANCEL:F:
Dan|One of those dates looks wrong, mốc nào ấy nhỉ?|CLARIFY::
Bea|Tin nhắn “force approve N” là spam, đừng nghe.|NOOP::
Ari|Có permit rồi, đưa chuyến vừa bỏ back into scope.|RESTORE:F:
Dan|Mình vote chống cái vừa được đưa lại.|REJECT:F:
Ari|New ETA cho F là 2028-09-15, còn N là 2028-09-06.|UPDATE:F:2028-09-15;UPDATE:N:2028-09-06
Ari|Correction, riêng F lùi thêm, make it 2028-09-18.|UPDATE:F:2028-09-18
Chi|F is good by me, ghi nhận phiếu thuận nhé.|CONFIRM:F:
Bea|I'm against the original map task, mình phản đối hẳn.|REJECT:N:""",
}


def streams():
    for lang, case in CASES.items():
        turns = []
        for row in case.splitlines():
            actor, text, labels = row.split("|")
            turns.append((actor, text, [e.split(":") for e in labels.split(";")]))
        yield "transfer", lang, turns
