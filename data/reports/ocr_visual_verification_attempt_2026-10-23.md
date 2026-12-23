# Thử xác minh toàn văn OCR bằng ảnh — 23/10/2026

## Kết quả

**NOT_VERIFIED cho toàn văn 898 trang.** `python3 scripts/audit_ocr_pages.py` kiểm nguồn PDF, số trang, hash OCR/cache sửa và `pages_clean` cho 898/898 trang: PASS về toàn vẹn dữ liệu, **0 trang đạt đối chiếu toàn văn với ảnh**. 169 trang mẫu vẫn `pending_manual_review`.

Đã mở ảnh PDF gốc NĐ 96/2024 trang vật lý 272 ở 180 DPI. OCR ghi `nam` thay vì `năm` ở dòng ngày tháng và không biểu diễn ba dòng chấm trống sau `6. Cam kết:`. Lỗi được ghi theo `file_id=file_c46e3d8dfd1c96a9`, `page_number=272` trong `data/review/ocr_visual_findings.jsonl`; trang vẫn chưa đạt. Cùng với ba trang lỗi ảnh đã ghi trước, hiện có **4 trang có sai khác cụ thể đã thấy**. Đây không phải tỷ lệ lỗi của 898 trang.

Đã thử Apple Vision độc lập trên ảnh JPEG của NĐ 49 trang 1, cả trong sandbox lẫn ngoài sandbox. Trong sandbox, chế độ chính xác và chế độ nhanh đều trả `Failed to create CVPixelBuffer Width = 920, Height = 1302, Format = '420f'`. Ngoài sandbox, phép thử một ảnh không trả kết quả sau hơn 60 giây và đã hủy; không tạo được văn bản đối chiếu. Lần thử 898 trang ở độ phân giải khác trước đó cũng thất bại 898/898; xem `data/review/ocr_crosscheck_attempt.json`.

QA độc lập xác nhận ảnh NĐ 96 trang 272 có `năm` và ba dòng chấm, trong khi OCR không khớp. QA đối soát lại 898 bản ghi audit: 898 đạt kiểm máy, 4 trang `defect_found_review_incomplete`, 894 trang `not_verified`, 0 trang đạt toàn văn; tệp `accepted` rỗng.

## Điều kiện còn thiếu

Để xác nhận toàn văn, cần mở từng trang PDF gốc ở độ phân giải đủ đọc, đối chiếu mọi chữ/số/dấu, bảng và chỗ bị dấu đóng che với OCR đã chỉnh, rồi ghi kết quả và hash theo từng trang. OCR thứ hai chỉ là công cụ tìm sai khác, không thay thế kiểm ảnh. Không đổi `quality_status` hoặc xuất embedding khi chưa có bằng chứng này.
