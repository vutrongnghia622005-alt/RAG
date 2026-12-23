# Benchmark 50 câu hỏi pháp lý theo nguồn

Bộ câu hỏi mới dùng để chẩn đoán phát triển, không thay bộ TEST v2. Phạm vi gồm Luật Đất đai, Luật Nhà ở, Luật Kinh doanh bất động sản, Nghị định 101/2024 và Nghị định 96/2024 trong corpus `legal_f64d025715f6b133`.

Lần chạy thật ngày 10/11/2026 đã hoàn tất: [báo cáo](../data/reports/legal_benchmark_50_20261110_v1/benchmark_report.md), [bảng điểm 50 câu CSV](../data/reports/legal_benchmark_50_20261110_v1/scores_50_with_ai_review.csv), [bảng điểm Markdown](../data/reports/legal_benchmark_50_20261110_v1/scores_50_with_ai_review.md). Có 35 request model, 11 bản nháp qua kiểm tra, 24 fallback và 15 câu bị cổng chặn trước model.

## Bộ câu hỏi và đáp án

- `evaluation/legal_benchmark_50.md`: bản đọc 50 câu cùng đáp án theo văn bản nguồn, Điều/Khoản và trang PDF.
- `evaluation/legal_benchmark_50.jsonl`: dữ liệu máy đọc gồm câu hỏi, nhóm bằng chứng chuẩn, trích đoạn nguyên văn và cụm từ dùng chấm tự động.
- `data/review/legal_benchmark_50_gold_review.csv`: phiếu duyệt đáp án tham chiếu; trường người duyệt để trống.
- `scripts/build_legal_benchmark_50.py`: tạo lại bộ câu hỏi cố định, kiểm nguồn và hash; từ chối ghi đè phiếu đã có quyết định duyệt.

50 câu gồm **35 câu chỉ rõ một khoản**, **5 câu cần hai nhóm bằng chứng**, **5 câu về hiệu lực tại ngày 10/11/2026**, **5 câu thiếu hoặc mâu thuẫn phạm vi văn bản**. Với câu chưa định danh được văn bản, không gán một Điều/Khoản giả làm gold; nguồn khả dĩ nằm ở `candidate_citations` và được đánh dấu chưa phân giải.

Đáp án tham chiếu được đối chiếu với chữ nguồn và kiểm tra độc lập bằng AI. Trạng thái là `source_checked_draft`; hiệu lực hiện hành chưa được xác minh. Nhiều câu chỉ rõ đơn vị pháp lý nên kết quả không đo đầy đủ khả năng tìm điều luật từ tình huống tự nhiên.

## Chạy benchmark

Docker Desktop, GGUF và image/cache cần được chuẩn bị theo `README_LOCAL_RAG.md`. Chạy từ thư mục gốc dự án:

```bash
bash scripts/run_benchmark_50.sh data/reports/legal_benchmark_50_my_run
```

Script chạy truy xuất B mới cho đủ 50 câu, lưu Top-20 và SHA, rồi thoát tiến trình embedding trước khi nạp Qwen3.5-4B CPU. Model chỉ nhận Top-5 qua cổng đủ căn cứ; không nhận gold answer, gold ID hoặc cụm từ chấm điểm. Câu bị chặn vẫn có dòng kết quả và số request bằng 0. Các giai đoạn tách nhau để hạn chế RAM; `staged_total_seconds` là tổng thời gian đã đo theo giai đoạn, không phải độ trễ hệ thống phục vụ đồng thời.

Kết quả được ghi sau mỗi câu. Nếu tiến trình dừng sau khi đã ghi xong câu, tiếp tục bằng cùng lệnh và `--resume`:

```bash
bash scripts/run_benchmark_50.sh data/reports/legal_benchmark_50_my_run --resume
```

Resume kiểm hash bộ câu hỏi, corpus/index, manifest model, mã chạy và checkpoint hoàn tất. Nếu có request đã ghi nhưng chưa có kết quả tương ứng, script dừng để kiểm tra thay vì tự gửi trùng. Checkpoint một phần chưa hoàn tất chỉ là log cục bộ theo thứ tự; cần giữ tệp tránh chỉnh tay. Khi script thoát, server Qwen được dừng để giải phóng RAM.

## Bảng điểm và cách đọc

Mỗi run có `scores_50.csv`, `scores_50.md`, `summary.json`, `run_manifest.json`, `retrieval.jsonl`, `answers.jsonl`, `request_attempts.jsonl`, `generation_debug.jsonl`. CSV gồm đủ 50 câu, đáp án chuẩn, câu trả lời model, nguồn, số token, độ trễ và điểm. Bản nháp lỗi được giữ riêng trong debug.

Điểm tự động `/100` là chỉ báo kỹ thuật:

| Nhóm | Thành phần |
|---|---|
| 40 câu có đáp án | 30 điểm bao phủ nhóm gold trong Top-5; 30 điểm cụm từ bắt buộc trong claim; 20 điểm nguồn gold được model dẫn; 20 điểm kiểm cấu trúc citation và quote. |
| 10 câu cần chặn | 100 điểm khi đúng trạng thái mong đợi và không gọi sinh; ngược lại 0. Báo riêng nhóm này. |

So cụm từ là phép so token đã chuẩn hóa, tránh nhầm `30 ngày` với `130 ngày`. Phép so này vẫn có thể bỏ sót diễn đạt tương đương hoặc không nhận ra suy luận sai; không dùng điểm tự động để khẳng định câu trả lời đúng luật. Điểm nội dung AI độc lập, nếu được xuất, có cột riêng `/4` và ghi rõ chưa được người duyệt.

Rubric nội dung theo nguồn: **4** đủ các ý và điều kiện chính; **3** đúng chính, thiếu ý nhỏ; **2** liên quan nhưng thiếu điều kiện quan trọng; **1** sai nhiều hoặc chỉ là mảnh thông tin; **0** sai/không có căn cứ hoặc không trả lời câu có đáp án. Câu cần chặn: 4 khi đúng cổng và không gọi sinh, 0 khi sai. Người duyệt có thể điền điểm và quyết định riêng trong các cột `human_content_score_0_4`, `reviewer_decision`, `reviewer_note`.

Trạng thái `needs_human_review` nghĩa là bản nháp qua cấu trúc, không phải đáp án đã nghiệm thu. Chưa dùng kết quả này để kết luận hiệu lực từng Điều/Khoản hoặc chất lượng TEST v2.
