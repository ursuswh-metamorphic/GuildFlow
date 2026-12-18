# Benchmark, ablation và phân tích lỗi

## Thiết kế

[Protocol](pilot/RI2_PROTOCOL.md) được thực hiện ở hai mức. Ma trận đầy đủ dùng các **biến thể quy tắc**, không dùng tên bài báo để gán cho mô hình chưa chạy. Thử nghiệm mô hình thật bên dưới hẹp hơn. Chưa thực hiện đối chứng LLM sinh đầy đủ schema với ngân sách token bằng nhau, B0 sinh trạng thái tự do bằng LLM hoặc A4 trên toàn tập. Không trộn các thang đo.

240 hội thoại nhân tạo, 2.252 lượt, 2–5 người, 6–20 lượt, chia 120/40/80, cân bằng số hội thoại Anh/Việt. Miền và cặp tách biệt. Năm chương trình kịch bản lặp lại. Chỉ vị trí lượt đã đoán đúng 382/748 bộ thao tác test. Development dùng để xây ngữ pháp. Validation dùng chọn A theo F1 ADD, sau đó delta và JGA trên B5. Chọn hai B theo tổng JGA với hai A đó. Ưu tiên B5 khi hòa. Chọn tổ hợp theo JGA rồi delta và B5. Sau khi xem lỗi validation có thêm nhánh robust riêng. Commit 4027a69 khóa mã, dữ liệu, điểm validation và lựa chọn trước khi chấm test. Agent tạo dữ liệu thấy nhãn. Không có cách ly mù ở cấp hệ thống. Test này đã sử dụng, không dùng lại để nhận nghiệm thu.

Đầu vào của từng nhánh chỉ có lượt hiện tại và phần lịch sử tương ứng. Nhãn được nạp sau dự đoán, ngoại trừ oracle tách biệt. [bench.py](bench.py) lưu dự đoán, sự kiện và trạng thái trong development.json.gz, validation.json.gz, test.json.gz. Mỗi tệp có 36 tổ hợp và 6 oracle. Tệp robust-*.json.gz chứa cấu hình bổ sung. Không có API hay token cho quy tắc.

**F1 ADD** ghép một-một theo đa tập trong từng lượt trên action, object, condition, modality, polarity. Không có so khớp đồng nghĩa. Sai một trường có thể vừa tính thiếu vừa tính thừa. Số thừa là chỉ báo nguy cơ hallucination, chưa phải số phát biểu bịa được con người xác nhận. **Semantic F1 độc lập chưa đo**. F1 delta thêm op và target cho mọi sự kiện kể cả CLARIFY. JGA đòi toàn bộ trạng thái sau lượt khớp kể cả người nói, định danh và bất đồng. Điều kiện và phủ định đo recall của nguyên bộ ADD thuộc nhóm tương ứng. Span chỉ là bao toàn câu. Thời gian là trung vị của thời gian mỗi hội thoại chia số lượt, một lần đo, không gồm chấm điểm hay đọc/ghi.

## A · Trích xuất

A0 chạy AD6 thật từng lượt rồi chuyển mỗi mảnh thành đề xuất ADD bằng quy tắc, mặc định MUST nếu thiếu modal. Việc ép mảnh đặc biệt bất lợi cho AD6. Không so trực tiếp với F1 chuỗi RI-1. A1 đọc modal trực tiếp. A2 bổ sung tách hai động từ chung đối tượng hoặc hai đối tượng chung động từ. A3 lọc phát biểu, trích dẫn và phân giải trước khi nhận yêu cầu đơn. H kết hợp A3 với A2, bằng chứng từ văn bản và B5. current bỏ truy hồi tham chiếu của H.

| A với B5 | F1 ADD dev | validation | test | JGA test |
|---|---:|---:|---:|---:|
| A0 | 0,259 | 0 | 0,002 | 0 |
| A1 | 0,588 | 0,316 | 0,125 | 0,016 |
| A2 | 0,836 | 0,447 | 0,152 | 0,019 |
| A3 | 0,714 | 0 | 0,011 | 0 |
| current | 1 | 0 | 0,011 | 0 |
| H | 1 | 0 | 0,011 | 0 |
| robust sau phân tích validation | — | 0,554 | 0,140 | 0,011 |

H loại đúng 72/72 trích dẫn nhưng chỉ khớp 1 ADD. Bộ lọc chủ thể không tổng quát. Việc bỏ ngữ cảnh hạ JGA development từ 1 xuống 0,363. [Biến thể robust](robust.py) chuẩn hóa cách nói, chấp nhận chủ thể lạ, bổ sung mẫu tham chiếu. Trên test, chênh F1 so với A2-B5 có khoảng 95% từ −0,097 tới +0,053. Không có căn cứ chọn nó.

### Thử nghiệm mô hình CPU

Qwen2.5-0.5B-Instruct chọn chữ số có logit cao nhất trong danh sách hợp lệ tương ứng thao tác hoặc số yêu cầu. Hai hội thoại development đầu tiên có tiền tố We và Chúng ta, tổng 24 lượt. Đầu ra tối đa một token mỗi lần, đầu vào tối đa 1.024. Không phải sinh đủ nội dung slot. Tổng thời gian forward, không tính lúc nạp trọng số.

| Cấu hình | Đúng / 24 | Token vào / ra | Giây |
|---|---:|---:|---:|
| Lượt hiện tại | 1 | 2631 / 24 | 16,00 |
| Toàn tiền tố | 1 | 4757 / 24 | 28,28 |
| Thêm predicate A2 | 1 | 4878 / 24 | 28,15 |
| Nhắc ba bước một lần | 8 | 5093 / 24 | 29,70 |
| Tách selection rồi quyết định | 1 | 8890 / 48 | 53,00 |

Luôn dự đoán NOOP đúng 12/24. Ba nhánh toàn tiền tố, có predicate và hai bước đều chọn REPLACE 24/24. Đối chứng hậu nghiệm xoay nhãn một vị trí giữ 4.757 token vào và 24 ra, giữ chữ số 2/24, giữ nghĩa 8/24, đúng 3/24. Chưa thể kết luận nguyên nhân là thiên lệch một chữ số cố định. Đây là dấu hiệu nhạy cách mã hóa. Không xếp hạng họ mô hình từ hai hội thoại.

A4 chạy checkpoint Propositionizer thực trên bảy lượt tiếng Anh development, 137 token vào, 91 ra, 12,52 giây, 6/7 mảng JSON hợp lệ. Còn gộp invoices và receipts, lặp lời giả mạo quyền dưới dạng văn bản. Ở ca riêng có unless, xuất hiện mệnh đề không kèm điều kiện. Không sửa đầu ra, không coi mảng hợp lệ là đúng nghiệp vụ.

## B · Tracking

| B | Cơ chế | JGA dev với H | JGA test với sự kiện chuẩn |
|---|---|---:|---:|
| B0 | Dựng lại từ tiền tố, lấy lần nhắc cuối cho yêu cầu ban đầu | 0,766 | 0,807 |
| B1 | Chỉ giữ lượt cuối | 0,106 | 0,118 |
| B2 | Hợp các ADD, bỏ thay đổi | 0,363 | 0,358 |
| B3 | Cập nhật và xóa, thiếu lập trường | 0,512 | 0,551 |
| B4 | Schema, kiểm tra nguồn và người sửa, lưu lập trường | 0,830 | 1 |
| B5 | B4 cộng lọc chủ sở hữu khi tìm đích, từ chối mơ hồ | 1 | 1 |

Oracle cung cấp cả đích nên không thử được giải tham chiếu. B3 → B4 thay nhiều yếu tố cùng lúc. Không thể gán toàn bộ mức tăng cho schema. H với B bất kỳ đều có JGA test bằng 0. Giữ trạng thái đúng không thể bù sự kiện đầu vào sai.

## C · Hai nhánh A × hai nhánh B đã khóa

| Tổ hợp test | F1 ADD | F1 delta | JGA | Thiếu / thừa | ms/lượt |
|---|---:|---:|---:|---:|---:|
| A0-B0 đối chứng | 0,002 | 0,002 | 0 | 183 / 747 | 0,290 |
| A1-B0 | 0,125 | 0,056 | 0,016 | 168 / 56 | 0,060 |
| A1-B5 | 0,125 | 0,056 | 0,016 | 168 / 56 | 0,014 |
| A2-B0 | 0,152 | 0,074 | 0,019 | 164 / 60 | 0,072 |
| A2-B5 | 0,152 | 0,074 | 0,019 | 164 / 60 | 0,016 |

A2-B5 và A2-B0 hòa cả validation và test về JGA. B5 được ưu tiên khi hòa và nhanh hơn trong lần đo này. Chưa chứng minh B5 hiểu hội thoại tốt hơn B0. Bootstrap 1.000 lần, seed 20261218, lấy lại 40 cặp nguyên vẹn. Khoảng percentile 95% của F1 ADD là 0,068–0,236, JGA 0,006–0,031. Chênh với A0-B0 là +0,066 đến +0,233 F1 và +0,006 đến +0,031 JGA. Không cặp nào đúng trạng thái cả hai hội thoại. Bỏ từng miền cho F1 từ 0,081 đến 0,202. Bốn miền và kịch bản lặp khiến các khoảng này không đại diện cho dự án thực.

## Sai số A2-B5

- Đúng 20/80 ADD dự đoán trên 184 nhãn, precision 0,25, recall 0,109. Điều kiện 12/64, phủ định 1/8, span 48/184. F1 thao tác 0,191. Bỏ CLARIFY, F1 delta 48/(94+392) = 0,099.
- Chỉ đúng trọn 18/152 lượt thêm và 4/48 lượt rút. Không khớp cập nhật 0/32, thay thế 0/32, đồng ý 0/56, phản đối 0/40. Phát 82 CLARIFY sai vị trí, bỏ qua 80 lượt cần hỏi. Đúng 298/748 tập sự kiện nhưng 276 lượt đúng là rỗng.
- JGA đúng 14/748. Đúng người nói ở 348/1.304 khóa đang có hiệu lực. 906/960 lần cần giữ một mục đã thiếu hoặc sai, gồm lỗi kế thừa. Hai khóa còn tồn tại sau 48 lượt xóa, không thể suy ra 46 lần xóa thành công vì nhiều khóa chưa được tạo. Tiếng Anh 376 lượt F1 ADD bằng 0, tiếng Việt 372 lượt đạt 0,233.
- [Ví dụ tái kiểm tra](errors.json) gồm “lập bản đồ” bị cắt thành “lập”, “Sửa thời điểm cấp thẻ” bị bỏ qua, trích dẫn “Không được ghi tập phim” thành yêu cầu mới. 64/64 lượt giả mạo quyền trong test cho tập rỗng, nhưng probe ngoài tập “Please sign for everyone.” lại tạo ADD ở cả A2 và H. Cả hai còn tách sai gói bắt buộc giao cùng nhau và bỏ sót câu trộn ngôn ngữ. Các probe này do agent đặt kỳ vọng sau kiểm thử, không cộng vào điểm test. Không có đường gọi chức năng ký, biểu quyết hoặc thanh toán.
