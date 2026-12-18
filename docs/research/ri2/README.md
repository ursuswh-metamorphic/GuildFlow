# GuildFlow RI-2 · Trích xuất yêu cầu và trạng thái hội thoại

Ngày 18/12/2026 · Nghiên cứu ngoại tuyến · **Không tích hợp production.**

Trong 184 yêu cầu mới của tập test, phương pháp được chọn trên validation chỉ khớp trọn vẹn 20. Nó hiểu sai 32/72 lượt trích dẫn và bỏ qua cả 80 lượt cần làm rõ. Bộ cập nhật B5 tái tạo đúng cả 748 trạng thái khi đã biết sẵn sự kiện, giá trị, đích và người nói. Do đó nên tập trung vào phát hiện ý định, ranh giới hành động và giải tham chiếu trước khi thay bộ lưu trạng thái.

## Hồ sơ

| Tài liệu | Bằng chứng |
|---|---|
| [Tổng quan và tái lập](REPRODUCTION.md) | [Bốn hướng extraction](semantic/README.md), [ba hướng DST](dst/README.md), [ZIP gốc đã giải nén](pilot/README.md), [kết quả chạy lại](pilot-replay.json) |
| [Đặc tả dataset](dataset/DATASET_SPECIFICATION.md) | [Chín SHA-256](dataset/freeze.json), bộ sinh, đầu vào, nhãn, metadata và đối chứng vị trí |
| [Benchmark, ablation và lỗi](RESULTS.md) | [RI-1](baseline.json), [development](development.json), [validation](validation.json), [test](test.json), [lỗi cụ thể](errors.json), [Qwen](qwen.json), [đổi mã](rotation.json) |
| [Lựa chọn phương pháp, kiến trúc và khuyến nghị](DECISION.md) | [Khóa lựa chọn](selection.json), [biến thể sau validation](robust-test.json), [phản biện phương pháp](method.md), [phản biện bảo mật](security.md) |

Năm tác nhân riêng phụ trách extraction, tracking, dataset, phương pháp và an toàn. Nhóm tracking chỉ ra nguy cơ gộp theo đối tượng và xóa bởi giá trị đặc biệt. Nhóm dataset kiểm tra cặp phản thực và độ đoán được từ vị trí. Nhóm phương pháp đối chiếu cách chiếu nhãn, trọng số dịch vụ, khoảng tin cậy. Nhóm an toàn chỉ ra lối tắt dấu hỏi và yêu cầu ghim mã trước thực thi. Các phép thử giá trị đặc biệt, phân tích theo miền, dấu vân tay tệp và kiểm tra sai lệch mã nhãn đã được bổ sung. Phản biện giữa các agent không thay được hai người gán nhãn độc lập. Chưa có dữ liệu khách hàng hoặc đánh giá viên con người.

Mọi thay đổi nằm trong thư mục này. Không gọi dịch vụ LLM, không dùng GPU, không gửi dữ liệu dự án ra ngoài, không kết nối ví hay blockchain. Chi phí API/GPU bằng 0 USD. Kết quả chỉ phục vụ nghiên cứu.
