# CV01 — Kiểm tra đầu vào embedding

Trạng thái: **READY_FOR_CV02**. Indexable: `true`.

- `chunks_legal.jsonl`: 7 dòng; JSON hợp lệ: 7; lỗi JSON/dòng trống: 0.
- Metadata: 13 văn bản logic; 17 tệp gốc; 1380 bản ghi trang.
- Chunk accepted và nguồn hợp lệ: 7. Dòng bị loại khỏi đầu vào chỉ mục: 0.
- Lý do loại: {}.
- Ứng viên ở `data/interim/chunks_by_document/`: 6405; bản ứng viên vẫn được giữ sau khi một số ID được nhận vào corpus. Các ID còn lại chưa được nghiệm thu.
- Theo văn bản: {'amendment_law_43_2024': 7}.
- Theo phiên bản: {'source_original_unverified': 7}.
- Theo loại chunk: {'article_candidate': 3, 'clause_candidate': 4}.
- Theo cách trích xuất trang nguồn: {'pdfplumber': 7}.
- SHA-256 tệp corpus đầu vào: `55c94b9adfdff9b334f5ce38388ea94999384a3b2ef196b19aa330d707f05acc`.
- SHA-256 metadata văn bản: `70ccc6f6e7be7f38a0d87b097d9244e9133657337f397f2dcc3a90cb9bd9060d`.
- SHA-256 corpus chuẩn hóa để đóng băng: `acd6b575ce55738011644a419e9e0721b8595e8081c8cf7bf76ea366bf4fe083`.
- Corpus version: `legal_acd6b575ce557380`. Vector index được gán: 7.
- Thứ tự vector: đúng thứ tự dòng `accepted` trong `chunks_legal.jsonl`, không sắp xếp lại; builder phải kiểm SHA-256 tệp đầu vào trước khi đọc.
- Lệnh `python3 scripts/validate_legal_corpus.py` trả mã 2 khi `BLOCKED`, mã 0 khi có thể chuyển CV02.

## Điều kiện chặn

- Không có.

Chỉ các chunk `accepted` vượt kiểm schema, quan hệ văn bản và nguồn mới được xét lập chỉ mục. Kiểm tra này không thay thế đối chiếu nội dung với ảnh gốc. Không tạo vector trong CV01.
