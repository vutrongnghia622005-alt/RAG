# Đối chiếu OCR toàn bộ trang: kiểm máy và phạm vi kiểm ảnh

- 9 PDF scan, 898/898 trang có bản ghi kiểm nguồn PDF, số trang, hash OCR, cache sửa, manifest sửa và chữ `pages_clean`. Các phép kiểm máy đều PASS.
- 20 trang có sửa OCR đúng vị trí đã đối chiếu ảnh; chưa có biên bản kiểm độc lập toàn văn các trang này.
- Project Owner xác nhận đã so từng dòng OCR với ảnh cho 898 trang; xem `data/reports/ocr_owner_attestation_2026-10-24.md`. Bản chụp xác nhận khớp 897 trang hiện tại; 1 trang đã đổi một dòng sau xác nhận và QA kiểm dòng sửa. Đây là xác nhận chung mở rộng thành khóa trang, không phải 898 quyết định riêng. QA độc lập toàn văn: 0/898; 169/169 trang mẫu chưa có quyết định riêng.
- Trạng thái xác nhận theo hash: {'attested_current_text': 897, 'attested_prior_text': 1}.
- Đã thử OCR độc lập bằng Apple Vision ở độ phân giải khác, bật sửa ngôn ngữ trên cả 898 trang. Môi trường trả `Failed to create CVPixelBuffer` ở 898/898 trang; 0 trang có chữ. Phép đối chiếu thứ hai là **NOT_VERIFIED** và không được dùng để thay cache hoặc đánh giá độ đúng. Nhật ký tóm tắt ở `data/review/ocr_crosscheck_attempt.json`.
- Cờ rủi ro (có thể cùng xuất hiện trên một trang): {'low_or_missing_confidence': 79, 'missing_ocr_provenance': 172, 'owner_attestation_prior_text': 1, 'sample_decision_not_recorded': 169, 'targeted_correction_only': 20, 'unexpected_cyrillic': 4, 'visual_defect_confirmed': 5}.
- Số trang theo văn bản: {'civil_code_2015': 172, 'decree_101_2024': 137, 'decree_102_2024': 140, 'decree_102_2024_appendix': 47, 'decree_226_2025': 41, 'decree_49_2026': 37, 'decree_50_2026': 30, 'decree_96_2024': 294}.
- Trang có lỗi đối chiếu ảnh cụ thể: 5; đã áp dụng bản sửa ở các vị trí ghi trong manifest. Xem `data/review/ocr_visual_findings.jsonl`.
- Đầu ra từng trang: `data/review/ocr_page_audit.jsonl`; trường `full_text_visual_review_status` phản ánh bằng chứng kiểm độc lập/từng trang, không phủ nhận xác nhận của Project Owner.
- Chạy lại: `python3 scripts/audit_ocr_pages.py`.

## Điều kiện để hoàn tất đối chiếu toàn văn

Project Owner đã xác nhận đối chiếu 898 trang. Cần ghi quyết định từng trang hoặc biên bản nghiệm thu có thể truy vết phiên bản; QA độc lập rà các ngoại lệ và vùng rủi ro. Bản sửa OCR phải có manifest/hash trước sau. Không nâng `quality_status` hoặc xuất embedding trước khi chunk và metadata liên quan được duyệt.
