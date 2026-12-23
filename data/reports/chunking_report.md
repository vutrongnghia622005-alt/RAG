# Ứng viên chunk theo điều và khoản

- Văn bản logic: 13; tệp JSONL: 13.
- Chunk: 6405; theo loại: {'article_intro': 1167, 'clause_candidate': 4614, 'article_candidate': 624}.
- Trường hợp cần rà cấu trúc: {'gazette_header': 1, 'final_signature': 1, 'trailing_structural_heading_excluded': 189, 'ambiguous_clause_sequence': 99, 'article_cut_at_part_boundary': 4, 'appendix_or_form_structure': 298}.
- Chunk dài hơn 8.000 ký tự: 23; không cắt giữa quy định khi chưa rõ cấu trúc.
- Ký tự không trắng ngoài các Điều nhận diện được: 19338; chưa xuất thành chunk.
- Vùng lề loại khỏi chunk (vẫn ở pages_clean): 2; nguồn/offset/nội dung:
  - `file_859d1f08a3a9fd55` trang 2 [0, 40): gazette_header — `CÔNG BÁO/Số 987 + 988/Ngày 25-8-2024 93`
  - `file_859d1f08a3a9fd55` trang 2 [1746, 1778): final_signature — `CHỦ TỊCH QUỐC HỘI
Trần Thanh Mẫn`
- Chữ gốc lấy từ `pages_clean.jsonl`; `joiner_before` ghi dấu xuống dòng thêm ở ranh giới trang để tránh dính từ.
- Phần trước khoản 1 nằm trong `article_intro`; điều không có khoản là `article_candidate`.
- Phụ lục/mẫu biểu và chuỗi khoản không rõ giữ nguyên một điều, chờ rà thủ công.
- Điều ở cuối mỗi phần PDF dừng tại tệp đó; phần mở đầu của tệp kế tiếp không ghép vào khoản.
- Chỉ loại tiêu đề Chương/Mục/Phần có phần đuôi ngắn, rõ ràng; đuôi dài hoặc giống Điều/khoản OCR được giữ nguyên để rà.
- Một số chunk nhiều trang vẫn chứa số trang, header hoặc footer OCR từ `pages_clean.jsonl`; cần rà ảnh trước RAG.
- `data/processed/chunks_legal.jsonl` vẫn là cổng chỉ nhận chunk đã nghiệm thu.

Chạy lại: `python3 scripts/chunk_legal_data.py`.
