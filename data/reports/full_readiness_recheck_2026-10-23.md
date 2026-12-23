# Kiểm tra lại toàn bộ đầu vào embedding — 23/10/2026

**Ảnh chụp trước vòng sửa 5 trang OCR sau đó.** Số liệu hiện tại xem `data/reports/acceptance_blockers.md` và `data/reports/ocr_full_audit.md`.

**Kết luận: CV01 `BLOCKED`; chưa đủ điều kiện tạo embedding pháp luật.** Đây là kiểm tra trạng thái dữ liệu và khả năng chạy pipeline, không phải chứng nhận nội dung pháp lý.

| Hạng mục | Kết quả kiểm lại | Đánh giá |
|---|---|---|
| Nguồn | 17 tệp, gồm 16 PDF/1 DOC; mở PDF đếm đúng 1.379 trang vật lý; SHA nguồn khớp manifest | PASS về toàn vẹn |
| JSONL | 54 tệp trong `data/`, 18.918 dòng khác rỗng đọc được JSON | PASS cú pháp |
| OCR | 898/898 trang scan khớp nguồn, hash và `pages_clean`; 0 trang đạt so ảnh toàn văn; 4 trang có sai khác ảnh đã ghi; 169/169 trang mẫu còn chờ; 172 bản ghi thiếu engine/revision | PASS kiểm máy; NOT_VERIFIED chữ |
| Làm sạch | 1.380 bản ghi trang gồm 1 trang DOC giả, 5.060 unit, 907 mục review | PASS cấu trúc; chưa nghiệm thu nội dung |
| Chia chunk | 13 tệp ứng viên, 6.405 ID duy nhất; tất cả `needs_review`/`unverified`; 23 chunk trên 8.000 ký tự, 67 cờ khoản mơ hồ, 298 cờ phụ lục/mẫu, 19.075 ký tự không trắng ngoài vùng Điều | PASS offset/nguồn; NOT_VERIFIED ranh giới pháp lý |
| Metadata | 13/13 văn bản `unverified`; `title`, `document_type`, ngày ban hành/hiệu lực, `legal_status`, `source_url` đều trống; bằng chứng hiệu lực cấp điều/khoản chưa có | NOT_VERIFIED |
| Corpus CV01 | `chunks_legal.jsonl` 0 byte; 0 chunk `accepted`, 0 vector index; manifest `indexable=false` | BLOCKED |
| Mã embedding CV02 | Tài liệu mô tả `src.embedding.embeddinggemma2` và `requirements-embeddinggemma2.txt`, nhưng các đường dẫn này không có trong workspace hiện tại | Chưa chạy được CV02 tại đây |

Nguồn chính thức được rà điểm: [thuộc tính Luật 43/2024/QH15 trên VBPL](https://vbpl.vn/TW/Pages/vbpq-thuoctinh.aspx?ItemID=170509) ghi văn bản hết hiệu lực một phần. Đây là trạng thái cấp văn bản, không chỉ ra mọi điều/khoản hiện hành; 13 bản ghi metadata dự án vẫn để `unverified`. Không lấy kiểm điểm này làm xác nhận toàn bộ lịch sử sửa đổi.

## Lệnh và kết quả

- `python3 scripts/validate_legal_data.py`: PASS, 17 file, 1.379 trang PDF, 5.060 unit, 907 review, 0 accepted.
- `python3 scripts/validate_chunks.py`: PASS, 13 file, 6.405 chunk, 1.791 article unit; các cảnh báo trong bảng trên.
- `python3 scripts/audit_ocr_pages.py`: PASS kiểm máy 898 trang; 0 trang so ảnh toàn văn.
- `python3 scripts/validate_legal_corpus.py`: mã thoát 2, `CV01 BLOCKED`, 0 accepted, 6.405 ứng viên.
- QA độc lập đếm lại và kiểm hash manifest: PASS cho staging; `NOT_VERIFIED` cho OCR toàn văn và hiệu lực cấp điều/khoản. Các báo cáo snapshot cũ có số đếm khác được giữ như lịch sử, không dùng làm trạng thái hiện tại.

## Điều kiện mở cổng

1. Sửa và duyệt OCR theo ảnh, xử lý bảng/mẫu và các vùng chữ chưa được bao phủ; giữ nguồn và nhật ký sửa.
2. Duyệt ranh giới Điều/khoản, 23 chunk dài và 365 chunk mang cờ review; kiểm token bằng tokenizer của model sẽ dùng.
3. Đối chiếu nguồn pháp lý chính thức tới cấp điều/khoản, điền metadata có bằng chứng và duyệt từng chunk trước khi gắn `accepted`.
4. Chạy lại CV01 đến `READY_FOR_CV02`; sau đó cung cấp mã/phụ thuộc embedding và chạy smoke test model thật theo tài liệu dự án.

Không tạo vector từ 6.405 chunk ứng viên để tránh diễn đạt OCR hoặc hiệu lực chưa xác minh như văn bản đã nghiệm thu.
