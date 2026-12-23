# Báo cáo làm sạch dữ liệu pháp luật

Thời điểm chạy (UTC): 2026-10-24T04:36:34.151456+00:00

- Nguồn: thư mục `Dataset Luật/`; không tìm thấy ZIP gốc, nên `archive_entry_name=null`.
- Tệp tài liệu: 17 (PDF: 16, DOC: 1).
- Trang PDF vật lý: 1379. Trang DOC giả để giữ nội dung: 1, không phải số trang gốc.
- Trang theo trạng thái: {'extracted_unverified': 479, 'needs_review': 901}.
- Phương pháp đọc: {'pdfplumber': 481, 'vision_ocr': 898, 'textutil_doc': 1}.
- Lỗi hoặc thiếu OCR: {}. Trang liên quan giữ bản chữ PDF dự phòng và nằm trong hàng chờ kiểm tra.
- OCR provenance: 172 bản ghi thiếu metadata engine/revision; 172 hash văn bản được tính sau OCR. Không suy đoán metadata còn thiếu.
- Mục cần xem lại: 907.
- Nhóm trang trùng nguyên văn sau chuẩn hóa an toàn: 0; chỉ đánh dấu kiểm tra, không tự xóa.
- Văn bản có chuỗi Điều ứng viên thiếu/lặp: 5; chi tiết trong `data/review/review_queue.jsonl`, không tự sinh Điều thiếu.
- Khi chạy bước làm sạch: 0 chunk accepted. Ngày 24/10/2026, 7 chunk Luật 43/2024 được QA và xuất riêng; xem `data/reports/accepted_chunks_2026-10-24.md`. Project Owner xác nhận đã đối chiếu OCR với ảnh; các chunk còn lại chưa được duyệt.
- DOC đã chuyển thêm sang `data/interim/converted/resolution_254_2025.docx` bằng `textutil` để lưu định dạng có cấu trúc; chưa đối chiếu trực quan với DOC gốc.

## Cần hoàn tất trước khi nghiệm thu

1. Ghi và xử lý các ngoại lệ sau xác nhận đối chiếu OCR của Project Owner; lấy mẫu QA có seed cố định ít nhất 10% trang OCR trên từng tệp, tăng cỡ mẫu nếu có lỗi hệ thống.
2. Kiểm tra thứ tự đọc, bảng, mẫu biểu, chân trang, điểm nối các phần và chuỗi điều. `units.jsonl` lưu trang, tiêu đề và ứng viên điều ghép qua trang; chưa chứng minh cấu trúc điều hoàn chỉnh.
3. Xác minh số hiệu, ngày ban hành, hiệu lực và quan hệ sửa đổi từ nội dung/nguồn chính thức. `document_number` chỉ là ứng viên regex từ ba trang đầu.
4. Duyệt từng chunk theo nguồn trước khi chuyển `quality_status` sang `accepted`.

Tệp `pages_raw.jsonl` giữ bản đọc thô. `pages_clean.jsonl` chỉ chuẩn hóa Unicode NFC, xuống dòng và khoảng trắng không ngắt, không tự sửa chữ pháp lý.

## Chạy lại

Trên macOS có Swift/Vision, `textutil` và Python `pdfplumber`:

```sh
python3 scripts/run_ocr.py
python3 scripts/clean_legal_data.py
python3 scripts/validate_legal_data.py
```
