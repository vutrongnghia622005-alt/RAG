# Corpus accepted đầu tiên — 24/10/2026

**Báo cáo lịch sử cho đợt 7 chunk đầu tiên.** Corpus 6.405 chunk sau xác nhận của Project Owner được ghi tại `data/reports/full_corpus_acceptance_2026-10-24.md`.

**7/6.405 chunk ứng viên đã được nghiệm thu về chữ nguồn và ranh giới Điều/khoản.** Đây là tập con của Luật 43/2024/QH15; 6.398 ứng viên khác vẫn ở lớp interim. `data/processed/chunks_legal.jsonl` chỉ chứa 7 chunk có `quality_status=accepted`. Quyết định và hash từng chunk nằm ở `data/review/accepted_chunk_decisions_2026-10-24.jsonl`.

Phạm vi: Điều 1 khoản 1–4 và Điều 2–4. QA độc lập đối chiếu cả hai trang PDF gốc, số, ngày, phủ định, điều kiện, điểm a/b ở khoản 3, ranh giới qua trang và `source_spans`: **PASS cả 7**. Không đưa phần dẫn nhập Điều 1 đứng riêng hoặc Điều 5 có phần ghi nhận kỳ họp vào corpus này. PDF nguồn giữ nguyên; metadata trước khi bổ sung lưu tại `data/review/history/documents_before_first_accept_20261024.jsonl`.

Metadata định danh Luật 43/2024/QH15 (`title`, loại luật, ngày ban hành `29/06/2024`, hiệu lực bắt đầu `01/08/2024`) đối chiếu [thuộc tính VBPL](https://vbpl.vn/TW/Pages/vbpq-thuoctinh.aspx?ItemID=170509) và hai trang PDF. Cổng VBPL ghi **hết hiệu lực một phần ở cấp văn bản**; chưa xác định điều/khoản nào còn áp dụng tại ngày hỏi. Chunk giữ `article_legal_status=unverified`, `acceptance_scope=source_text_and_chunk_boundary_only`. Không dùng tập này để trả lời rằng một quy định đang có hiệu lực.

Kiểm tra sau xuất:

- `python3 scripts/validate_legal_data.py`: PASS, 17 tệp, 1.379 trang PDF, 5.061 unit, 7 chunk accepted.
- `python3 scripts/validate_chunks.py`: PASS, 13 tệp ứng viên, 6.405 chunk; 7 chunk accepted khớp nguyên văn và `source_spans` của ứng viên.
- `python3 scripts/validate_legal_corpus.py`: `CV01 READY_FOR_CV02`, 7 hợp lệ, 0 bị loại, 7 `index_entries`; xem `data/reports/input_validation.md`.
- SHA-256 tệp `chunks_legal.jsonl`: `55c94b9adfdff9b334f5ce38388ea94999384a3b2ef196b19aa330d707f05acc`; phiên bản corpus: `legal_acd6b575ce557380`.

CV01 chỉ mở cho tập con 7 chunk này. CV02 trong tài liệu dự án đòi thử 20 chunk đại diện và mã embedding hiện chưa có trong workspace; chưa tạo vector. Các chunk còn lại cần QA ranh giới/nguồn, xử lý cờ review và kiểm hiệu lực cấp điều/khoản nếu dùng để trả lời quy định hiện hành.

## QA độc lập sau xuất

**PASS**: 7 ID accepted và 7 quyết định duy nhất; chữ, `source_spans`, loại chunk và nhãn Điều/khoản khớp ứng viên; text dựng lại đúng từ `pages_clean`. Hash PDF, text quyết định, corpus, metadata và thứ tự 7 `index_entries` khớp manifest; `rejected_chunks.jsonl` rỗng. QA không xác nhận hiệu lực hiện hành của từng điều/khoản.
