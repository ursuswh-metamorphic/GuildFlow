# Tổng quan nghiên cứu và báo cáo tái lập

## Xác minh nguồn

Đã đọc tài liệu RI-1 trong [requirement-intelligence](../requirement-intelligence/), bao gồm các sổ đăng ký, đánh giá, thử nghiệm âm và báo cáo cuối. Mốc mã nguồn 67dd351fbe587b88393c0a299ab1a0f704038fec. [baseline.py](baseline.py) chỉ gọi hàm tính AD6. Kết quả validation và từng dự đoán discourse khớp dữ liệu lưu. 24/25 dự đoán đúng trên 24 chuỗi validation, F1 0,97959. Trên discourse chỉ 9/54 đúng với 22 đáp án, F1 0,23684, đúng trọn 3/12 ca, checker bỏ sót 9 ca. Đây là ghép chuỗi chuẩn hóa. Điểm scope RI-1 là nhiệm vụ khác. Không chạy lại LLM từ xa hay ghi vào RI-1.

GuildFlow-RI2-Reproduction-Pilot.zip SHA-256 `4147a75a65f7a08b90c6d6a59c92fc89e275f20b170a26d121a78a6dae9941a5`. Đã kiểm tra và giải nén bảy tệp gồm README, protocol, ba script và hai JSON. [Manifest](pilot-hashes.json) ghim nguyên byte. ZIP không chứa corpus. [verify.py](verify.py) kiểm tra tệp, sao ra thư mục mới, chạy bộ tải kiểm tra Git blob cho hai shard SGD, hai tập CaRB và mã RefPyDST. Kiểm tra thêm SHA-256 mã nguồn trước khi chạy. Chỉ dùng bản đã rà soát. Chế độ Python -I không cung cấp cách ly bảo mật. Không chạy mã sinh bởi mô hình.

- [Pilot](pilot-replay.json) khớp toàn bộ trường được cung cấp. predicate_results.json bằng nhau khi parse. results.json khác đúng một khóa bổ sung error_examples do script sinh ra, không công bố nội dung trường này. Sáu đối chứng thêm, thay, xóa, lặp và bất biến đầu vào đều qua.
- SGD có 179 hội thoại, 1.044 khung người dùng trên ba dịch vụ. Đầu vào đã có nhãn INFORM/SELECT. So sánh tập giá trị chính xác cho reset 0,18582, union 0,31705, overwrite 0,38506. Overwrite chỉ đúng 23/99 khung có cập nhật. Không có xóa tự nhiên. Oracle 1.044/1.044 không đo suy luận từ lời nói. Xem [độ nhạy](method.md) trước khi so sánh với điểm chính thức.
- CaRB dùng development để huấn luyện. Chỉ 1.010/2.120 chuỗi quan hệ test có một vị trí khớp duy nhất, giữ lại 586/634 câu. F1 token word-majority 0,46510 và logistic có ngữ cảnh 0,57793. Trong 302 câu có dấu hiệu phối hợp là 0,43549 và 0,55462. Không đo đủ bộ ba quan hệ. Trong 424 câu được giữ lại vẫn có quan hệ không chiếu được. Nhãn âm có thể sai.

## Bảy phương pháp

Chi tiết thuật toán, dependency, phiên bản mã, dữ liệu và số liệu do tác giả công bố nằm tại [semantic](semantic/README.md) và [dst](dst/README.md). Sáu kho Git đã được clone vào không gian tạm. Claimify dùng bài báo và tập Microsoft. Không gọi kết quả dưới đây là tái lập toàn bộ bài báo.

| Nguồn | Đã chạy trên CPU | Giới hạn, bài học |
|---|---|---|
| [ReqLens](https://aclanthology.org/2026.aacl-demo.10/) | Hai hàm gốc, dedup và tra bằng chứng với chỉ mục giả lập | Có thể mất người phát biểu và thiếu liên kết. Chưa chạy pipeline Azure và vector DB. |
| [OpenIE6](https://aclanthology.org/2020.emnlp-main.306/) | Hàm tách gốc với tọa độ cung cấp trước | and/or cho cùng các mảnh. Giữ loại liên từ. Torch 1.2/CUDA 10 không khả dụng trong môi trường CPU 3.12. |
| [Claimify](https://aclanthology.org/2025.acl-long.348/) | TF-IDF logistic trên nhãn thật, 6.490 câu, loại 71 câu trùng, 1.174 câu chấm, macro F1 0,7870 so với 0,3815 luôn dương | Đây là đối chứng tự xây. Chưa xác minh được bản chạy đầy đủ chính thức. Phát hiện phát biểu kiểm chứng được khác với yêu cầu. |
| [Propositionizer](https://aclanthology.org/2024.emnlp-main.845/) | FLAN-T5-large checkpoint gốc, khớp ví dụ model card. Xem [đầu ra](semantic/propositionizer.json) | A4 chỉ thử tiếng Anh, chưa tái lập truy hồi Wikipedia. Thấy mất điều kiện và gộp đối tượng. |
| [SOM-DST](https://aclanthology.org/2020.acl-main.53/) | Tạo nhãn thao tác và hậu xử lý, bộ chuyển ký hiệu thay WordPiece | Thiếu mô hình cũ và stack BERT. 368 quan sát đa trị bị rút còn giá trị đầu. |
| [RefPyDST](https://aclanthology.org/2023.findings-acl.344/) | Tính delta, cập nhật thật với dictdiffer, đồng thời kiểm tra trên 256 cặp trạng thái như SOM-DST | Không chạy Codex, retrieval hoặc Python do mô hình sinh. Chuỗi [DELETE] có thể gây xóa. |
| [FnCTOD](https://aclanthology.org/2024.acl-long.471/) | Bộ chuyển schema gốc trên 21 dịch vụ và 160 slot | 12 xung đột kiểu/enum, 2 kiểu time không chuẩn, 16 dịch vụ có bất nhất required. Không chạy GPT-4 hoặc fine-tune. Cần rà soát giấy phép trước khi tái dùng. |

## Tái chạy

Dùng bản sao checkout để giữ nguyên thời gian và tệp đã công bố. Từ thư mục này, các lệnh chính đã thực thi trên Windows CPU. Python mặc định 3.12.9 cho benchmark. Pilot dùng Python 3.12.2 riêng thay 3.12.16 trong ZIP. Sau khi Windows chặn _special_ufuncs của bộ SciPy mới, cài wheel tương thích. Venv backend cần chạy từ phiên có quyền đọc interpreter gốc.

~~~powershell
uv venv --python 3.12 $tmp/env
uv pip install --python $tmp/env/Scripts/python.exe scikit-learn==1.8.0 numpy==2.3.5 scipy==1.16.3 threadpoolctl==3.8.0 joblib==1.6.0
& $tmp/env/Scripts/python.exe -X utf8 verify.py $tmp/verified4
../../../backend/.venv/Scripts/python.exe -X utf8 -B baseline.py
python -B -X utf8 bench.py development
python -B -X utf8 bench.py validation
python -B -X utf8 robust.py validation
python -B -X utf8 bench.py test
python -B -X utf8 robust.py test
python -B -X utf8 audit.py
python -B -X utf8 -m unittest test_research
Push-Location dataset
python -B -X utf8 -m unittest test_dataset
Pop-Location
../../../backend/.venv/Scripts/ruff.exe check *.py dataset dst semantic
../../../backend/.venv/Scripts/ruff.exe format --check *.py dataset dst semantic
~~~

Đặt $tmp trỏ tới thư mục tạm mới. Đường dẫn verified4 chưa được tồn tại. Xem hướng dẫn riêng trong hai báo cáo thành phần. Chạy lại probe DST sau sửa lint cho cùng JSON. Sau lỗi Windows 4551 chặn llama.dll, chuyển sang Transformers 4.45.2, torch 2.5.1+cpu, bốn luồng, cùng venv với Propositionizer. Tải [Qwen2.5-0.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/tree/7ae557604adf67be50417f59c2c2f167def9a775) vào $tmp/qwen gồm config.json, tokenizer.json, tokenizer_config.json, vocab.json, merges.txt, model.safetensors. Không dùng remote code. SHA-256 trọng số trong qwen.json. Chạy `python -X utf8 -B local_model.py $tmp/qwen` rồi `python -X utf8 -B rotation.py $tmp/qwen`. Không retry lần suy luận lỗi. Thời gian thực phụ thuộc tải máy.

Chín kiểm thử nghiên cứu và ba kiểm thử dataset qua, kể cả chấm lại 126 tổ hợp trên ba tập và hai lần chạy biến thể bổ sung. Không lint hay thay đổi tệp trong ZIP.

Ruff check và format --check qua 18 tệp Python mới. git diff --check phát hiện một khoảng trắng cuối dòng 20 của RI2_PROTOCOL.md trong ZIP. Giữ nguyên byte để đối chiếu SHA-256, kiểm tra whitespace riêng cho phần ngoài pilot. Đã bỏ dòng trống dư ở cuối security.md.
