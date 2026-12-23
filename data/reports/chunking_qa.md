# QA chunking — 22/10/2026

Báo cáo này ghi nhận snapshot ngày 22/10/2026. Xem `data/reports/acceptance_blockers.md` để lấy số đếm ứng viên hiện tại; `data/reports/correction_qa_2026-10-23.md` là snapshot của vòng sửa trước.

**PASS cho dữ liệu chunk ứng viên.** QA độc lập kiểm 13 tệp JSONL với 6.308 `chunk_id` duy nhất: 4.513 khoản, 1.143 phần dẫn nhập Điều và 652 Điều giữ nguyên. Mọi `source_spans` thuộc đúng văn bản, có offset hợp lệ; nội dung khớp trang nguồn sau khi tính `joiner_before`. Cả 1.342 điểm nối trang có dấu xuống dòng. Không có chunk nối qua hai PDF; `data/processed/chunks_legal.jsonl` vẫn rỗng.

Năm đoạn có tiêu đề Điều OCR sai (`Điêu 23/34/48/55/70`) vẫn giữ đủ chữ và được đánh dấu `possible_unparsed_article_after_heading`. 184 phần tỉa còn lại dài 13–253 ký tự, đều có dạng tiêu đề Chương/Mục/Phần viết hoa trong phép kiểm QA.

**NOT_VERIFIED cho corpus pháp lý:** Chưa duyệt chất lượng OCR hoặc ranh giới khoản theo ảnh gốc. Có 18.790 ký tự không trắng ngoài các Điều nhận diện được và 25 chunk dài hơn 8.000 ký tự. Mọi chunk ứng viên giữ `quality_status=needs_review`; không được dùng như corpus đã nghiệm thu.

Kiểm tra: `python3 scripts/chunk_legal_data.py`; `python3 scripts/validate_legal_data.py`; đối soát độc lập từng ID, nguồn, offset, dấu nối và phần tỉa.
