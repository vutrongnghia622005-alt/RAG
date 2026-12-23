# Cho phép câu hỏi rộng qua cổng bao phủ — 11/11/2026

## Hành vi mới

`chat` và `ask` bật `allow_broad_questions=True`. Câu không chỉ rõ Khoản/Điểm có thể qua điều kiện xác nhận bao phủ đầy đủ trước khi gọi model. Câu chỉ rõ Khoản/Điểm giữ kiểm tra căn cứ cũ. Bộ phân loại dựa vào tham chiếu trong câu và bộ lọc, không dựa vào số chữ của câu hỏi.

Các kiểm tra nguồn gốc, chữ nguồn, trạng thái accepted, thiếu tham chiếu cụ thể, phạm vi mơ hồ, hiệu lực, ngân sách ngữ cảnh và citation/quote giữ nguyên. API và benchmark mặc định vẫn strict. Thay đổi không sửa corpus, trọng số, cấu hình Docker hoặc kết quả benchmark V1.

Khi thực sự bỏ qua cổng bao phủ, kết quả ghi `answer_scope="retrieved_sources_only"`, `coverage_verified=false`. Prompt và terminal nêu phạm vi các nguồn truy xuất, không khẳng định bao phủ toàn bộ câu hỏi.

## Kiểm tra thật

Đã chạy lại chính câu hỏi chuyển nhượng bị chặn trước đó. [Kết quả](broad_question_policy_smoke_20261111.json) và [nhật ký](broad_question_policy_smoke_20261111_audit.jsonl) xác nhận:

- `gate_status=answerable`, `generation_requests=1`.
- 2.491 input token, nằm trong giới hạn ngữ cảnh.
- Tra cứu 0,994 giây; chờ generation 120,107 giây; tổng 122,149 giây.
- Kết quả cuối `retrieval_only`, lý do `endpoint_timeout`. Model CPU không trả kịp trong 120 giây; chưa có bản nháp hoặc kết quả kiểm citation cho lượt này.

Điều kiện bao phủ đã được mở đúng yêu cầu. Lượt thật này không chứng minh khả năng sinh câu trả lời dài hoặc chất lượng câu trả lời. Ngân sách 384 output token, prompt tối đa hai ý ngắn và timeout 120 giây giữ nguyên; thay đổi hiện tại chỉ xử lý cổng câu hỏi rộng.

## Sử dụng

Nhập `thoát` trong phiên chat cũ, rồi chạy:

```bash
bash scripts/local_rag.sh chat
```

Snapshot trước sửa: `checkpoints/broad_question_gate_before_20261111.tar.gz`. Xem trạng thái và bằng chứng QA trong [hợp đồng nhiệm vụ](broad_question_gate_task_20261111.json).

## QA độc lập và bàn giao

QA `local_rag_qa`: **PASS phạm vi mở cổng**, 56/56 tests đạt. Replay đúng câu chuyển nhượng và năm nguồn hợp lệ trong audit: strict trả `insufficient_evidence`, bật tùy chọn trả `answerable`; flag được chuyển qua context tới mock generation. Mặc định gate cho 50 câu benchmark không đổi so với snapshot trước sửa. Các kiểm tra nguồn, temporal, thiếu nhóm bắt buộc, evidence rỗng, Khoản/Điểm, range, locator, token và citation tiếp tục hoạt động.

QA xác minh lượt smoke có đúng một request attempt và một kết quả timeout; không có `review_draft`. Leader nhận bàn giao; Director **APPROVE** thay đổi local trong phạm vi người dùng yêu cầu. Chất lượng generation và độ trễ model CPU không nằm trong kết luận PASS này. [Hash các tệp bàn giao](broad_question_gate_code_hashes_20261111.json).
