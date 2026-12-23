# QA bản sửa OCR và chunk — 23/10/2026 (snapshot trước vòng sửa ranh giới Điều)

Các số đếm dưới đây thuộc vòng sửa trước. Xem `data/reports/acceptance_blockers.md` để biết số liệu ứng viên hiện tại.

**PASS cho tính toàn vẹn dữ liệu ứng viên. NOT_VERIFIED cho độ đúng toàn văn pháp luật.**

- Đã đối chiếu ảnh nguồn cho 6 trang PDF: Bộ luật Dân sự phần 2 trang 1; Nghị định 101 trang 28; Nghị định 96 trang 26; Nghị định 102 trang 59, 65, 82. Nhật ký `data/review/ocr_corrections.jsonl` chứa 6 bản ghi trang, gồm 10 thay thế tại các vị trí nhìn rõ trên ảnh. Cả 6 trang vẫn cần duyệt toàn văn.
- Cache OCR gốc không đổi. Cache chỉnh riêng chỉ đổi đúng 6 trang. Hash nguồn, hash chữ trước/sau và phép đảo ngược về cache gốc được kiểm trên bản tạm. Guard của `clean_legal_data.py` từ chối ID sửa giả, chữ/hash sửa thêm, metadata sửa thêm và SHA PDF không khớp.
- Chạy lại `clean_legal_data.py` từ chối corpus `chunks_legal.jsonl` không rỗng trước khi ghi bất kỳ đầu ra nào. QA kiểm bằng fixture tạm: nội dung và hash corpus đã duyệt giả lập giữ nguyên.
- Header Công báo và chữ ký trong hai chunk Luật 43/2024 đã tách khỏi thân chunk. Offset, nội dung và lý do loại nằm trong `excluded_source_spans`; validator đối soát chúng với `pages_clean.jsonl`.
- Năm Điều 23/34/48/55/70 được tách thành đơn vị Điều riêng. Đối soát ảnh, `source_spans`, ID và văn bản nguồn đạt. Mọi chunk vẫn `needs_review`/`unverified`.
- `python3 scripts/validate_legal_data.py`: **PASS**, 17 tệp, 1.379 trang PDF, 5.078 units, 909 mục review, 0 accepted.
- `python3 scripts/validate_chunks.py`: **PASS**, 13 tệp, 6.358 chunk ứng viên, 1.800 article units. Cảnh báo còn: 3.380 chunk dùng OCR, 22 chunk trên 8.000 ký tự, 380 `review_reason`, 19.070 ký tự không trắng ngoài vùng chunk, 193 unit có phần đuôi chưa bao phủ.
- `python3 scripts/validate_legal_corpus.py`: **BLOCKED** (mã 2), 0 accepted, 0 vector index. Đây là trạng thái đúng của cổng CV01.

Chưa thể PASS cho OCR toàn bộ 898 trang, metadata hiệu lực của 13 văn bản, ranh giới của 80 chunk mơ hồ, 300 chunk phụ lục/mẫu, 22 chunk dài hoặc nội dung pháp lý của 6.358 chunk. Mẫu đối chiếu 169 trang trong `data/review/ocr_review_sheet.html` vẫn chưa có quyết định duyệt.
