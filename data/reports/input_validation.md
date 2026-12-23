# CV01 — Kiểm tra đầu vào embedding

Trạng thái: **READY_FOR_CV02**. Indexable: `true`.

- `chunks_legal.jsonl`: 6405 dòng; JSON hợp lệ: 6405; lỗi JSON/dòng trống: 0.
- Metadata: 13 văn bản logic; 17 tệp gốc; 1380 bản ghi trang.
- Chunk accepted và nguồn hợp lệ: 6405. Dòng bị loại khỏi đầu vào chỉ mục: 0.
- Lý do loại: {}.
- Ứng viên ở `data/interim/chunks_by_document/`: 6405; bản ứng viên được giữ nguyên để đối chiếu với corpus accepted.
- Theo văn bản: {'amendment_law_43_2024': 9, 'civil_code_2015': 1943, 'decree_101_2024': 370, 'decree_102_2024': 539, 'decree_102_2024_appendix': 40, 'decree_226_2025': 14, 'decree_49_2026': 64, 'decree_50_2026': 54, 'decree_96_2024': 398, 'housing_law_2023': 978, 'land_law_2024': 1490, 'real_estate_law_2023': 427, 'resolution_254_2025': 79}.
- Theo phiên bản: {'source_original_unverified': 6405}.
- Theo loại chunk: {'article_candidate': 624, 'article_intro': 1167, 'clause_candidate': 4614}.
- Theo cách trích xuất trang nguồn: {'pdfplumber': 2904, 'textutil_doc': 79, 'vision_ocr': 3422}.
- SHA-256 tệp corpus đầu vào: `8e9dbe50b21df16836d43599173d20b4a5fc37a2581f52209dc157495b18b4d6`.
- SHA-256 metadata văn bản: `70ccc6f6e7be7f38a0d87b097d9244e9133657337f397f2dcc3a90cb9bd9060d`.
- SHA-256 corpus chuẩn hóa để đóng băng: `f64d025715f6b133404cbf7718e6ec3339d0247245200cc189076208163e7c29`.
- Corpus version: `legal_f64d025715f6b133`. Vector index được gán: 6405.
- Thứ tự vector: đúng thứ tự dòng `accepted` trong `chunks_legal.jsonl`, không sắp xếp lại; builder phải kiểm SHA-256 tệp đầu vào trước khi đọc.
- Lệnh `python3 scripts/validate_legal_corpus.py` trả mã 2 khi `BLOCKED`, mã 0 khi có thể chuyển CV02.

## Điều kiện chặn

- Không có.

Chỉ các chunk `accepted` vượt kiểm schema, quan hệ văn bản và nguồn mới được xét lập chỉ mục. Kiểm tra này không thay thế đối chiếu nội dung với ảnh gốc. Không tạo vector trong CV01.
