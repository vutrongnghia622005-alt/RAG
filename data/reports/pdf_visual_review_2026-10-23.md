# Ghi nhận kiểm PDF và bộ chữ — 23/10/2026

**Bản ghi lịch sử.** Project Owner sau đó xác nhận đã so từng dòng OCR với ảnh cho 898 trang; xem `data/reports/ocr_owner_attestation_2026-10-24.md` để biết trạng thái mới.

Project Owner cho biết đã kiểm từng trang PDF và bộ chữ hiển thị của 898 trang scan, chưa lưu biên bản riêng. Khi được hỏi rõ, Project Owner xác nhận **chỉ kiểm PDF và bộ chữ hiển thị**, chưa đối chiếu từng dòng OCR trong `data/interim/pages_clean.jsonl` với ảnh PDF. Project Owner không báo thêm lỗi ngoài các trang đã nêu trước thời điểm kiểm độc lập dưới đây.

Phạm vi xác nhận này giúp biết PDF có thể mở và chữ trên ảnh có thể đọc. Nó **không xác nhận OCR toàn văn**, không thay thế quyết định duyệt từng trang và không đủ để gắn `accepted` cho chunk.

## Lỗi OCR phát hiện sau xác nhận và bản sửa

- `data/raw/Bộ Luật Dân sự/91 Signed.pdf`, trang vật lý 1 (`file_d2f9e486faa8aa20_p0001`): ảnh có đầy đủ Điều 1 và khoản 2 Điều 3. **Trước vòng sửa**, `pages_clean.jsonl` có chuỗi vô nghĩa `phc láp vê tro sản...` ở Điều 1; khoản 2 Điều 3 dừng ở `nghĩa vụ dân`. Bản hiện tại đã phục hồi chữ nhìn rõ theo ảnh; vẫn chờ duyệt toàn văn.
- Các lỗi ảnh đã ghi ở NĐ 49 trang 1, NĐ 50 trang 1, phụ lục NĐ 102 trang 1 và NĐ 96 trang 272 đã có bản sửa theo ảnh trong manifest/cache. Các vùng sửa đã qua QA độc lập; toàn văn vẫn chưa được duyệt. Xem `data/review/ocr_visual_findings.jsonl` và `data/reports/ocr_fix_qa_2026-10-23.md`.

Trạng thái: **PDF/bộ chữ đã được Project Owner kiểm bằng mắt theo lời xác nhận; OCR toàn văn `NOT_VERIFIED`**. Sau khi sửa các lỗi đã biết, cần tiếp tục đối chiếu OCR với ảnh nguồn theo từng trang. Không tự suy diễn 898 quyết định PASS từ việc kiểm PDF.
