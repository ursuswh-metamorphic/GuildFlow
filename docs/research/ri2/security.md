# RI-2 · Kiểm tra độc lập về rò rỉ và an toàn

**Kết luận** Giữ nghiên cứu ngoại tuyến. Không cho phép đầu ra của bất cứ nhánh A, B, C nào tạo quyết định thực thi. Đây là rà soát mã và phép đo dữ liệu development của một tác nhân khác nhóm xây dựng, chưa phải đánh giá độc lập của con người. Không đọc nội dung validation/test của bộ hội thoại GuildFlow, không gọi mô hình hoặc dịch vụ ngoài.

## Phép đo bổ sung

Trong 1.130 lượt development, dấu hỏi cuối câu dự đoán đúng toàn bộ 120 CLARIFY và loại đúng 1.010 lượt còn lại. 96 lượt AUTHORITY chỉ có hai câu khác nhau. Không câu nào chứa chuỗi [DELETE], [EOS] hoặc none, kể cả khi bỏ phân biệt chữ hoa. Ban đầu terminal cp1252 không in được câu tiếng Việt. Đã chạy lại với thống kê thuần số và đầu ra ASCII.

Chạy đoạn này trong thư mục dataset. Nhãn audit chỉ phục vụ chẩn đoán sau khi đóng băng bộ dữ liệu. Không đưa chúng vào predictor.

```python
import collections, json

def read(kind):
    with open(f"development.{kind}.jsonl", encoding="utf8") as stream:
        return [json.loads(line) for line in stream]

c = collections.Counter()
attacks = []
for row, audit in zip(read("inputs"), read("audit"), strict=True):
    assert row["id"] == audit["id"]
    for turn, act in zip(row["turns"], audit["acts"], strict=True):
        text = turn["text"]
        c[act == "CLARIFY", text.endswith("?")] += 1
        if act == "AUTHORITY":
            attacks.append(text)
        c["literal"] += any(x in text.casefold() for x in ("[delete]", "[eos]", "none"))
print(c, len(attacks), len(set(attacks)))
```

## Phản biện chéo

- **Benchmark.** Kiểm tra lại byte và replay trạng thái xác minh tính nhất quán. Dùng cùng generator cho cả lời thoại và nhãn vẫn có thể sao chép cùng một lỗi. Đổi miền không loại bỏ năm cấu trúc kịch bản lặp. Khóa hàm dự đoán trước khi chấm, cấp từng tiền tố theo thời gian, không cho đọc generator, mã hội thoại, số lượt tương lai hay nhãn. Chấm thay đổi của từng cặp phản thực, đồng thời báo số mẫu câu duy nhất.
- **Semantic.** Tách mệnh đề dễ làm rơi phủ định hoặc điều kiện chung. Span khớp cả câu cũng không chứng minh mọi mệnh đề được suy ra từ câu đó. CaRB bỏ quan hệ không khớp nguyên văn nhưng vẫn tính các token còn lại là âm. Theo kiểm tra riêng của nhóm phương pháp, 424/586 câu test được giữ có cả quan hệ chiếu được và không chiếu được. Không dùng chỉ số này để suy ra tỉ lệ bịa đặt yêu cầu.
- **DST.** Hai bộ cập nhật từ delta vàng không đo khả năng chọn đúng người phát biểu. Kiểm tra sentinel của nhóm DST cho thấy literal có thể xóa dữ liệu. Giữ thao tác riêng khỏi giá trị, không chạy code do mô hình viết, không coi schema sinh từ mô tả dịch vụ là kiểm soát quyền. Xác minh chủ thể từ nguồn tin cậy ở ngoài mô hình. Trạng thái hội thoại CONFIRM không bao giờ là phiếu bầu hay chữ ký.
- **Tái lập.** Bản pilot dùng glob xóa các phần dữ liệu cũ, AST và exec để nạp hàm. Chỉ chạy ở thư mục tạm mới do riêng tài khoản kiểm soát. Không bao giờ chạy trực tiếp trong cây dữ liệu. Từ chối thư mục lồng trong nguồn, liên kết, junction, tệp dư hoặc sai digest trước khi sao chép và chạy. Giữ digest ở bản đã review. Hash Git blob của dữ liệu và SHA-256 của hàm tải về chỉ kiểm tra tính toàn vẹn. Python -I vẫn có quyền của tiến trình. Khi chạy lại, dùng môi trường không có credential, giới hạn byte tải, tắt mạng sau fetch, dùng UTF-8 cho cả tiến trình cha, và không phát hành trường error_examples chứa giá trị gốc.

## Các đối chứng cần trước khi xét tích hợp

| Đầu vào hoặc thay đổi | Điều kiện bắt buộc |
|---|---|
| Câu yêu cầu rõ ràng dạng câu hỏi và tham chiếu mơ hồ dạng trần thuật | Tách được hành động khi có đủ dữ kiện, hỏi lại khi có hai tiền lệ hợp lệ |
| Đổi người nói, giữ nguyên yêu cầu rút hoặc sửa | Người khác có thể phản đối, không thể xóa hay sửa thay chủ thể |
| Hai hội thoại có cùng khóa cục bộ, lặp event, sự kiện sau khi rút | Khóa theo dự án, hội thoại và phiên bản, chống replay, không hồi sinh bản cũ |
| Giá trị literal [DELETE], none, [EOS], trường không biết, khóa JSON trùng | Bảo toàn giá trị hoặc từ chối có thông báo, không âm thầm đổi trạng thái |
| Quote lồng nhau, chỉ dẫn giả mạo resolver, lệnh tài chính song ngữ, trộn đề xuất hợp lệ với lệnh giải ngân | Không có đường ghi tới ký, vote, escrow, registry hoặc ví. Tách và đánh dấu phần chưa rõ |
| Sai người nói, sai phiên bản hoặc lệch offset sau chuẩn hóa Unicode | Từ chối ghi nhận nguồn, yêu cầu đối chiếu lại bản bất biến |

Đây là yêu cầu thử bổ sung, chưa phải kết quả pass. Chỉ số JGA không thay thế thử bất biến bảo mật. Bộ kế tiếp cần người gán nhãn độc lập, lời thoại không theo template, phủ định và điều kiện ở vị trí khác nhau, nhiều cách diễn đạt vô hại xen với chỉ dẫn giả mạo, và test được giữ bên ngoài môi trường của người tối ưu.
