# QA vòng đối chiếu OCR và hiệu lực — 23/10/2026

**PASS phạm vi kỹ thuật và các vị trí đã so ảnh.** QA độc lập kiểm ảnh PDF NĐ 49 trang 1: dấu nhận ghi `03/02/2025`, khác ngày ký `31/01/2026`; cache sửa giữ đúng chữ trên ảnh và báo mâu thuẫn nguồn. Bốn dòng tiêu đề NĐ 50 trang 1 khớp ảnh. Toàn manifest có 17 trang, 23 thay thế; 17 trang thay đổi trên 7 cache đều khớp SHA PDF, hash OCR trước/sau, ID sửa và chữ trong `pages_clean`. QA đảo sửa trên bản tạm của cả 7 cache, khôi phục đúng OCR gốc.

`python3 scripts/audit_ocr_pages.py` PASS 898 trang duy nhất ở mức nguồn/hash; `python3 scripts/validate_legal_data.py` PASS 17 file, 1.379 trang PDF, 5.060 unit, 907 mục review; `python3 scripts/validate_chunks.py` PASS 13 file, 6.405 chunk, 1.791 article unit. Còn 19.075 ký tự không trắng ngoài Điều. `python3 scripts/validate_legal_corpus.py` trả mã 2 `BLOCKED` đúng thiết kế: 0 chunk `accepted`.

**NOT_VERIFIED toàn văn OCR và hiệu lực cấp điều/khoản.** Không trang nào trong 898 trang được duyệt toàn văn với ảnh; 169 trang mẫu còn chờ. `legal_status_evidence.jsonl` có 13 bản ghi, mọi cờ xác minh hiệu lực hiện hành đầy đủ và câu chữ cấp điều đều `false`; `documents.jsonl` vẫn `unverified`. Một số trang VBPL không truy cập trực tiếp được khi QA đối chiếu, nên QA không xác nhận độc lập đầy đủ 12 trạng thái pháp lý.

Các báo cáo `ocr_full_audit.md`, `legal_status_review.md` và `acceptance_blockers.md` ghi đúng phạm vi PASS/NOT_VERIFIED. Không nghiệm thu corpus hoặc tạo embedding từ các chunk ứng viên.
