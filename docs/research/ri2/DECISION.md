# Lựa chọn phương pháp và đề xuất kiến trúc

**Quyết định RI-2** Giữ A2-B5 làm mốc nghiên cứu ngoại tuyến để so sánh ở vòng sau. Không đưa bất kỳ nhánh nào vào production, kể cả để tự tạo bản nháp dùng chung. Giữ nguyên RI-1, giao diện, business logic và hợp đồng. Không xem đây là phê duyệt thay đổi quyền.

| Điều kiện của [giao thức](pilot/RI2_PROTOCOL.md) | Kết quả |
|---|---|
| Semantic F1 ≥ 0,85 | Chưa đo bằng người gán nhãn độc lập. F1 bộ trường thay thế 0,152. |
| JGA ≥ 0,80 | 0,019. Không dùng điểm oracle để vượt cổng. |
| Recall điều kiện ≥ 0,95 | 0,188. |
| Cải thiện ghép cặp so với A0-B0 | Có trên proxy trong tập tổng hợp. A0 bị bất lợi khi chuyển đổi. Hai tracker dẫn đầu hòa. |
| Không hành động tài chính trái phép, không suy giảm an toàn | Không có công cụ thực thi. Probe giả mạo vẫn tạo đề xuất sai. Chưa kiểm chứng tích hợp. |
| Dữ liệu độc lập và review | Chưa có. |

A2 tốt hơn A1 về thu hồi điều kiện nhưng tăng số đề xuất thừa. H loại được trích dẫn bằng cách từ chối quá nhiều. Robust cải thiện trên chính tập đã dùng để sửa rồi giảm điểm ở miền mới. Chi phí tính toán thấp không bù được lỗi đó. Chưa có bằng chứng để dùng checkpoint lớn hơn hoặc gọi thêm API.

## Kiến trúc thử nghiệm kế tiếp

1. Dùng bản chụp chỉ đọc của hội thoại được phép. Gắn project, thread, phiên bản, ID bất biến, người nói từ máy chủ, khoảng ký tự và hash nguồn. Giữ từng người phát biểu khi nhiều người dùng cùng câu.
2. Tách ý định, trích dẫn, phủ định và điều kiện trước khi tách nguyên tử theo Claimify. Đề xuất nhiều cách chia vị từ và đối tượng như OpenIE6. Giữ AND, OR, gói phụ thuộc và ngoại lệ. So sánh hai chiều với mọi mệnh đề nguồn, ghi lý do không chuyển thành yêu cầu. Bằng chứng từng trường theo hướng ReqLens. Trùng từ hoặc hash chưa chứng minh nội dung đúng.
3. Đọc trạng thái ứng viên trước lượt. Chỉ tra đích còn hiệu lực trong cùng project và thread theo hướng RefPyDST. Trả về câu hỏi khi nhiều đích hoặc thiếu bằng chứng. Không thực thi Python hoặc tool call do mô hình sinh. Dùng schema riêng từng op theo FnCTOD, tách dữ liệu chuỗi khỏi thao tác xóa theo SOM-DST.
4. Kiểm tra độc lập schema, scope, phiên bản, người nói, liên kết nguồn và thay đổi tối thiểu. Sự kiện được đề xuất phải lưu tách khỏi dữ liệu chuẩn. Reducer xác định, có thể phát lại, khóa chống trùng, kiểm tra phiên bản trước ghi. Lưu lập trường riêng từng người. CONFIRM không phải phiếu hay chữ ký. CONTEST không phải rút yêu cầu.
5. Không cấp công cụ ghi lên agreement, proposal, vote, ví, escrow hay blockchain. Chỉ sau khi đạt cổng và được chủ dự án review mới cân nhắc chạy đối chiếu đọc riêng, có thể tắt và hủy toàn bộ dữ liệu dẫn xuất. Luồng quản trị hiện hành vẫn là nơi duy nhất quyết định cam kết.

Đây là thiết kế đề xuất. Mã RI-2 hiện dùng định danh cục bộ trong một hội thoại và nguồn bao toàn câu. Hàm valid chỉ kiểm tra một số điều kiện cần cho quy tắc tin cậy. Nó chưa xác minh ngữ nghĩa, tương đương điều kiện, toàn bộ cực tính, quyền dự án, bản ghi chống sửa hay chống phát lại. Không dùng nó làm biên bảo mật cho đầu ra LLM.

## Trước vòng nghiệm thu mới

- Đóng băng bộ vừa chấm. Thu hội thoại được cấp phép, tách theo dự án, cấu trúc kịch bản, người nói và cách diễn đạt. Hai người gán nhãn mù độc lập, người thứ ba phân xử. Theo dõi bất đồng và căn cứ từng trường, ghép một-một kể cả diễn đạt tương đương.
- Ưu tiên sửa phân đoạn động từ nhiều âm tiết, dấu hiệu yêu cầu gián tiếp, trích dẫn, điều kiện, lịch sử sửa và bất đồng. Dùng đối chứng đảo vai, giá trị sentinel, câu hỏi rõ nghĩa, mơ hồ không dấu hỏi, gói chung, nói xen ngôn ngữ và lời giả mạo quyền mới. So với baseline vị trí và NOOP.
- Đăng ký trước thử nghiệm cùng tổng ngân sách token cho A1–A3, hoán vị mã nhãn, tách lỗi resolver bằng oracle chỉ cung cấp nội dung chưa có đích. Chấm độc lập liên kết nguồn từng trường, điểm trên miền chưa gặp, thời gian và sai số theo cặp. Không dùng nhãn test RI-2 để sửa và tuyên bố tiến bộ trên cùng test.
