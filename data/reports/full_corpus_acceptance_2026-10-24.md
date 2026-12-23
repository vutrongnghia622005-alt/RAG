# Corpus accepted toàn bộ ứng viên — 24/10/2026

Project Owner xác nhận đã kiểm 6.398 chunk còn lại. Quyết định này được áp dụng cho chữ nguồn và ranh giới chunk, **không xác minh hiệu lực pháp lý cấp điều/khoản**. Bảy chunk accepted trước đó được giữ nguyên. Corpus mới có 6.405 chunk thuộc 13 văn bản.

- Đầu vào: 13 tệp `data/interim/chunks_by_document/*.jsonl`, 6.405 ứng viên; bản gốc của corpus 7 chunk và manifest nằm trong `data/review/history/*before_full_accept_20261024*`.
- Quyết định cho 6.398 chunk mới: `data/review/accepted_chunk_decisions_full_2026-10-24.jsonl`. Mỗi dòng ghi hash ứng viên, hash chữ, cờ review ban đầu và mã xác nhận của chủ dự án.
- 365 cờ ứng viên được ghi ở `resolved_review_reason` trong corpus: 67 `ambiguous_clause_sequence`, 298 `appendix_or_form_structure`. Cờ gốc trong interim vẫn giữ để đối chiếu.
- `data/processed/chunks_legal.jsonl`: 6.405 dòng, `quality_status=accepted`; SHA-256 tệp `8e9dbe50b21df16836d43599173d20b4a5fc37a2581f52209dc157495b18b4d6`.
- `data/manifests/corpus_manifest.json`: `READY_FOR_CV02`, 6.405 accepted hợp lệ, 0 rejected, phiên bản `legal_f64d025715f6b133`.
- Kiểm tự động: `validate_legal_corpus.py` PASS; `validate_chunks.py` PASS 13 tệp, 6.405 chunk, 1.791 article units; `validate_legal_data.py` PASS 17 tệp, 1.379 trang PDF, 6.405 accepted.
- QA độc lập **PASS cho cấu trúc, nguồn và sổ quyết định**: 6.405 ID duy nhất; 6.398 hash quyết định khớp ứng viên; 7 chunk cũ giữ nguyên; chữ và `source_spans` của cả 6.405 chunk khớp ứng viên. QA không kiểm lại ảnh của 898 trang hoặc xác định hiệu lực hiện hành.

Giới hạn còn lại: 19.338 ký tự không trắng ở ngoài vùng chunk, 907 mục trong `review_queue`, 23 chunk trên 8.000 ký tự và 2 chunk trên 8.192 token model. Hai chunk vượt token được chia thành passage chỉ ở bước embedding; chữ và ID của chunk accepted gốc không đổi.
