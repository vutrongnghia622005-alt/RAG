# Kế hoạch đối chiếu OCR theo ảnh

Seed cố định: `20261022`. Tỷ lệ mẫu ngẫu nhiên: `ceil(10% × số trang)` cho từng tệp; cộng trang đầu, trang cuối và trang có lỗi/rủi ro OCR. Tạo lại bằng `python3 scripts/prepare_ocr_review.py`.

| PDF nguồn | Trang | Mẫu ngẫu nhiên | Trang bắt buộc | Tổng chọn | OCR cache |
|---|---:|---:|---:|---:|---:|
| `data/raw/Bộ Luật Dân sự/91 Signed.pdf` | 94 | 10 | 2 | 11 | 94 |
| `data/raw/Bộ Luật Dân sự/91.pdf` | 78 | 8 | 2 | 10 | 78 |
| `data/raw/nghị định 101:2024:NĐ-CP.pdf` | 137 | 14 | 26 | 34 | 137 |
| `data/raw/nghị định 102:2024:NĐ-CP/Signed Document Oct 28 2025.pdf` | 140 | 14 | 2 | 16 | 140 |
| `data/raw/nghị định 102:2024:NĐ-CP/Report Oct 28 2025.pdf` | 47 | 5 | 20 | 22 | 47 |
| `data/raw/Nghi định số 226:2025:NĐ-CP(bổ sung).pdf` | 41 | 5 | 2 | 7 | 41 |
| `data/raw/Nghị định 49:2026:NĐ-CP.pdf` | 37 | 4 | 4 | 7 | 37 |
| `data/raw/Nghị định 50:2026:NĐ-CP.pdf` | 30 | 3 | 2 | 5 | 30 |
| `data/raw/nghị định 96:2024:NĐ-CP.pdf` | 294 | 30 | 34 | 57 | 294 |

- Tổng PDF scan: 9; trang vật lý: 898; trang chọn: 169.
- Số trang theo lý do chọn: {'first_page': 9, 'last_page': 9, 'ocr_confidence_below_0.80': 79, 'seeded_10_percent': 93}.
- Mỗi dòng `data/review/ocr_review_sample.jsonl` có tệp nguồn, số trang PDF vật lý, preview, confidence và trạng thái `pending_manual_review`.
- `data/review/ocr_review_sheet.html` đặt ảnh preview cạnh OCR text và liên kết PDF gốc ở đúng trang; không có nút duyệt giả.
- Chạy lại sẽ dừng trước khi ghi tệp nếu sample đã có `review_decision` hoặc `review_status` khác `pending_manual_review`.
- Preview JPEG 110 DPI dùng để định vị trang. Khi duyệt chữ nhỏ, số, dấu và bảng, mở PDF gốc ở đúng trang và phóng lớn để đối chiếu.
- Preview được render lại từ PDF và ghi SHA-256 ở mỗi lần chạy, tránh dùng ảnh cache sai trang.
- Project Owner xác nhận đã so từng dòng OCR với ảnh trên 898 trang, gồm cả dấu nhận, chữ ký số và bảng phụ lục; xem `data/reports/ocr_owner_attestation_2026-10-24.md`. Tệp mẫu này vẫn chưa có quyết định từng trang.
- Không đổi `quality_status` hay đưa OCR vào `chunks_legal.jsonl` chỉ từ xác nhận cấp tập dữ liệu; cần xử lý ngoại lệ QA và duyệt chunk/metadata.

## Việc người duyệt cần làm

Đối chiếu từng trang được chọn với PDF gốc, đặc biệt từ phủ định, số điều/khoản, thời hạn, tỷ lệ, bảng và phần bị dấu đóng che. Ghi lỗi theo `file_id`/`page_number`; nếu có lỗi lặp theo mẫu, mở rộng kiểm tra toàn bộ nhóm trang liên quan. Kết quả mẫu 10% không chứng minh tất cả trang OCR đúng.
