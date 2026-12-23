# Conditional retrieval worker report

Task: `conditional_reasoning_20261119`. Scope sửa: `src/retrieval/legal_retriever.py`, `tests/test_conditional_retrieval.py`.

## Thay đổi

- `search()` giữ nguyên. `search_for_answer(..., allow_conditional=True)` chỉ mở nhánh ứng viên khi câu hỏi thiếu văn bản, thiếu Điều nhưng có Khoản và chủ đề, hoặc tên/số văn bản mâu thuẫn. Dữ liệu ứng viên lấy từ metadata nguồn đã khóa; không dùng gold labels hoặc mô hình. `conditional_context` ghi lý do, thông báo, danh sách `{document_id, document_number, article_number, clause, version_id}`, `original_status=needs_clarification`, `not_a_definitive_resolution=true`.
- Ứng viên được xếp hạng bằng giao token chủ đề với chữ nguồn, không tải encoder. Thiếu Điều/Khoản chỉ chọn chunk cùng Khoản có giao token chủ đề cao nhất; câu hỏi trống chủ đề giữ `needs_clarification`. Khi thiếu văn bản, mọi văn bản có đúng tham chiếu vẫn được giữ để không chọn tùy tiện, nhưng sắp theo mức giao token nếu có chủ đề. Tên/số mâu thuẫn giữ cả hai nhánh nếu cả hai có nguồn; một nhánh thiếu thì giữ chặn. Câu hỏi thời điểm/hiệu lực không vào nhánh điều kiện.
- Hàm thuần `parse_reference_pairs(question)` nhận các cặp `Khoản N Điều M`, kể cả nhiều Khoản cùng Điều. Với nhiều cặp, chỉ lấy chunk đúng cặp, không ghép parent hoặc Khoản khác; thiếu bất kỳ cặp nào trả `no_candidates` + `coverage.missing_reference_pairs`, không phát phần kết quả còn lại. Khoảng số/danh sách số viết tắt không hỗ trợ được chặn.

## Kiểm chứng

`python3 -m unittest discover -s tests -p test_conditional_retrieval.py -v`: **6/6 PASS**, 0.55 s, không tải encoder hay gọi mô hình/mạng. Test đối chiếu `search()` strict, ứng viên nhiều văn bản, tìm Khoản theo chủ đề, hai nhánh tên/số, nguồn Điều không tồn tại, trạng thái hiệu lực, năm cặp và một cặp thiếu. Kiểm thủ công trực tiếp metadata: ví dụ Khoản 1 Điều 5 không nêu văn bản trả 9 chunk ứng viên; bản đồ địa chính + Khoản 1 trong Luật Đất đai trả Điều 3 và 50 cùng có từ chủ đề, cần làm rõ trước khi coi một Điều là đáp án.

## Giới hạn

Ứng viên là chứng cứ để trình bày điều kiện, không phải tự xác nhận phạm vi/hiệu lực hay tính đầy đủ pháp lý. Chọn Khoản thiếu Điều dùng giao token chữ nguồn; khi nhiều Điều cùng mức giao token, giữ tất cả. Root evidence gate cần xác minh context và mọi cặp tham chiếu trước khi cho generation. Không có thay đổi corpus/index/gold.
