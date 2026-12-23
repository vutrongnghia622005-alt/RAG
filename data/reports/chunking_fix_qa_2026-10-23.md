# QA sửa ranh giới chunk Điều — 23/10/2026

**PASS cho dữ liệu ứng viên và ranh giới đã sửa. NOT_VERIFIED cho toàn văn OCR và hiệu lực pháp lý.** QA kiểm độc lập ở trạng thái staging sau khi dựng lại dữ liệu.

- Tám tiêu đề OCR `Điêu` đã đối chiếu ảnh được tách thành Điều 79, 143, 298 (Bộ luật Dân sự), Điều 62 (NĐ 101), Điều 9, 28, 85 (NĐ 102), Điều 4 (NĐ 49). Điều 563 của Bộ luật Dân sự được đối chiếu ảnh trang vật lý 45 và sửa dấu phẩy OCR thành dấu chấm. Cả chín Điều có đúng một unit và chunk mở đầu tại đúng trang nguồn.
- Mười bảy dòng tham chiếu bắt đầu `Điều <số>,` còn trong `pages_clean.jsonl`, nhưng không còn tạo `article_candidate` giả. Bộ tách Điều chỉ nhận dấu chấm hoặc hai chấm sau số Điều.
- Manifest `data/review/ocr_corrections.jsonl` gồm 15 trang, 19 thay thế. QA đối chiếu SHA PDF, hash trang trước/sau, tính duy nhất của mỗi thay thế và xác nhận không trang ngoài manifest bị đổi. Đảo sửa trên sáu cache đã chỉnh trong tệp tạm khôi phục đúng OCR gốc.
- `python3 scripts/validate_legal_data.py`: **PASS**; 17 tệp, 1.379 trang PDF, 5.060 unit, 907 mục review, 0 chunk accepted.
- `python3 scripts/validate_chunks.py`: **PASS**; 13 tệp, 6.405 chunk, 1.791 article unit. Cảnh báo: 3.422 chunk dùng OCR, 23 chunk trên 8.000 ký tự, 19.070 ký tự không trắng ngoài vùng chunk, 193 unit có phần đuôi chưa bao phủ. Cả 6.405 chunk đều `needs_review`/`unverified`.
- `python3 scripts/validate_legal_corpus.py`: **BLOCKED**, exit 2; `chunks_legal.jsonl` rỗng, chưa có vector index. Đây là trạng thái đúng trước khi người duyệt nghiệm thu.
- Mẫu xem OCR đã dựng lại với 169 trang chờ duyệt; hai trang được sửa nằm trong mẫu khớp `pages_clean.jsonl`.

QA chưa xác minh toàn văn 898 trang OCR, phần lớn ranh giới Điều/khoản ngoài chín tiêu đề, nội dung mẫu/phụ lục, metadata hiệu lực hoặc sự phù hợp để embedding. Xem `data/reports/acceptance_blockers.md` để xử lý các điểm chặn còn lại.
