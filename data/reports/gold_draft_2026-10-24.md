# CV08 — Bộ câu hỏi và bằng chứng nháp

- Corpus: `legal_f64d025715f6b133`; tệp `evaluation/gold_questions_draft.jsonl` SHA-256 `4169719dcaaf57b3167e1524df09101cde5bca86d897571a398867103bf185fb`.
- 100 câu: 60 DEV, 40 TEST; 20 nêu rõ điều/khoản, 25 tìm theo chủ đề, 15 diễn đạt đời thường, 15 cần hai nhóm bằng chứng, 10 mẫu biểu/phụ lục, 15 âm tính hoặc hỏi hiệu lực.
- 85 `answerable` có 100 ID chunk bằng chứng duy nhất, `gold_unit_ids`, nhóm bằng chứng và `source_spans` trích trực tiếp từ corpus; 8 `temporal_verification_required`, 7 `unanswerable_in_corpus` không có gold giả.
- Kiểm máy PASS: 100 JSON hợp lệ; ID câu duy nhất; mọi ID chunk và unit có trong snapshot; citations khớp nguyên `source_spans`; câu nhiều căn cứ có hai nhóm; mỗi article unit dùng làm bằng chứng chỉ thuộc một split. Các câu được đan xen DEV/TEST giữa ba luật chính để tránh lệch miền quá mức.
- **Trạng thái: `needs_human_review` cho cả 100 câu.** Đây là nhãn dự thảo từ chữ trong corpus, chưa phải gold được người gán nhãn đối chiếu PDF/DOC. Không dùng số liệu đánh giá trên tệp này để tuyên bố đạt chuẩn hay chọn cấu hình cuối.
- Rủi ro nổi bật: mẫu biểu NĐ 102 và NĐ 96 từng có cờ cấu trúc/OCR; tám câu hỏi thời gian chưa có metadata hiệu lực cấp điều/khoản. Người duyệt cần xác nhận câu hỏi, đáp án chuẩn, nhóm bằng chứng và câu âm tính trên nguồn gốc; sau duyệt tạo tệp gold phiên bản mới, giữ tệp nháp này để đối chiếu.
