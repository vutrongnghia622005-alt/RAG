# Các điểm chặn nghiệm thu corpus pháp luật

**Ảnh chụp lịch sử trước lần accepted toàn bộ ngày 24/10/2026.** Trạng thái corpus mới và các giới hạn còn lại xem `data/reports/full_corpus_acceptance_2026-10-24.md`. Các số “7 accepted, 6.398 chưa duyệt” bên dưới không còn là trạng thái hiện tại.

Ngày cập nhật: 24/10/2026, sau xuất 7 chunk Luật 43/2024 đã qua QA. Đây là kiểm kê ứng viên, không phải kết luận toàn bộ chữ pháp lý đã đúng. `data/processed/chunks_legal.jsonl` hiện có 7 chunk `accepted` về chữ nguồn và ranh giới; 6.405 chunk ứng viên vẫn được giữ trong `data/interim/chunks_by_document/`, trong đó 6.398 chưa được đưa vào corpus. Xem `data/reports/accepted_chunks_2026-10-24.md`.

Kiểm tra lại đầu vào embedding trước vòng sửa OCR: `data/reports/full_readiness_recheck_2026-10-23.md` (số liệu lịch sử). Workspace hiện không có module `src.embedding.embeddinggemma2` hoặc `requirements-embeddinggemma2.txt` mà tài liệu CV02 nêu.

QA độc lập cho vòng sửa chunk trước: `data/reports/chunking_fix_qa_2026-10-23.md`. Vòng OCR/pháp lý hiện tại: `data/reports/ocr_legal_qa_2026-10-23.md` và `data/reports/ocr_fix_qa_2026-10-23.md` (PASS kỹ thuật/vùng sửa; NOT_VERIFIED QA toàn văn và hiệu lực cấp điều/khoản). QA 7 chunk accepted ghi tại `data/reports/accepted_chunks_2026-10-24.md`.

Đợt rà tiếp theo: `data/reports/ocr_full_audit.md` kiểm toàn bộ 898 trang ở mức nguồn/hash. Project Owner xác nhận đã so từng dòng OCR với ảnh, gồm dấu nhận, chữ ký số và bảng phụ lục; xem `data/reports/ocr_owner_attestation_2026-10-24.md` và 898 khóa trang trong `data/review/ocr_owner_review_2026-10-24.jsonl`. Hash bản đã so khớp 897 trang hiện tại; trang 1 Bộ luật Dân sự được sửa một dòng sau xác nhận và QA kiểm vùng đó. Không có quyết định riêng từng trang hoặc QA độc lập toàn văn. Ảnh đã xác nhận sai khác cụ thể ở NĐ 49 trang 1, NĐ 50 trang 1, phụ lục NĐ 102 trang 1, NĐ 96 trang 272 và Bộ luật Dân sự (91 Signed) trang 1; các vị trí rõ đã sửa. `data/reports/legal_status_review.md` đối chiếu mốc hiệu lực của 12 văn bản và quan hệ phụ lục, nhưng chưa lập bản đồ sửa đổi theo điều/khoản. CV01 đã mở cho tập con 7 chunk, chưa cho toàn corpus.

Lần thử kiểm ảnh tiếp theo xác nhận thêm sai khác ở NĐ 96 trang 272 (`nam`/`năm`, ba dòng chấm mẫu bị bỏ) và Bộ luật Dân sự (91 Signed) trang 1; Apple Vision không cung cấp OCR đối chiếu trong môi trường hiện tại. Xem `data/reports/ocr_visual_verification_attempt_2026-10-23.md` và `data/review/ocr_visual_findings.jsonl`. Hiện có 5 trang từng có lỗi ảnh cụ thể; cả 5 đã có bản sửa trong cache và vùng sửa qua QA độc lập. Cổng QA độc lập toàn văn vẫn 0/898.

## Số liệu theo văn bản

`OCR` là số trang đọc bằng `vision_ocr`; `Cờ` đếm **chunk** có `review_reason`: A = chuỗi khoản mơ hồ, F = phụ lục/mẫu, U = có thể chứa Điều OCR chưa tách. `Dài` là chunk trên 8.000 ký tự. `Ngoài Điều` là ký tự không trắng trong `pages_clean.jsonl` chưa được bất kỳ `source_spans` chunk nào bao phủ. `Thiếu nguồn OCR` là bản ghi OCR thiếu `ocr_engine` hoặc `ocr_revision`.

| `document_id` | Trang PDF | OCR | Chunk | Cờ A/F/U | Dài | Ngoài Điều | Thiếu nguồn OCR |
|---|---:|---:|---:|---:|---:|---:|---:|
| `amendment_law_43_2024` | 2 | 0 | 9 | 0/0/0 | 0 | 525 | 0 |
| `civil_code_2015` | 172 | 172 | 1.943 | 37/1/0 | 0 | 2.477 | 172 |
| `decree_101_2024` | 137 | 137 | 370 | 3/4/0 | 1 | 1.474 | 0 |
| `decree_102_2024` | 140 | 140 | 539 | 10/5/0 | 2 | 2.217 | 0 |
| `decree_102_2024_appendix` | 47 | 47 | 40 | 0/40/0 | 2 | 1.952 | 0 |
| `decree_226_2025` | 41 | 41 | 14 | 7/3/0 | 3 | 982 | 0 |
| `decree_49_2026` | 37 | 37 | 64 | 4/2/0 | 3 | 1.414 | 0 |
| `decree_50_2026` | 30 | 30 | 54 | 1/1/0 | 1 | 1.243 | 0 |
| `decree_96_2024` | 294 | 294 | 398 | 3/242/0 | 11 | 871 | 0 |
| `housing_law_2023` | 155 | 0 | 978 | 0/0/0 | 0 | 1.945 | 0 |
| `land_law_2024` | 255 | 0 | 1.490 | 2/0/0 | 0 | 2.378 | 0 |
| `real_estate_law_2023` | 69 | 0 | 427 | 0/0/0 | 0 | 1.305 | 0 |
| `resolution_254_2025` | 0¹ | 0 | 79 | 0/0/0 | 0 | 555 | 0 |
| **Tổng** | **1.379** | **898** | **6.405** | **67/298/0** | **23** | **19.338** | **172** |

¹ Tệp DOC có một trang giả trong dữ liệu để giữ văn bản; không phải số trang gốc.

## Chặn nghiệm thu đã thấy bằng máy

- **OCR và nguồn gốc OCR:** Project Owner xác nhận đã so 898 trang của 9 PDF; chưa có biên bản quyết định từng trang hoặc QA độc lập toàn văn. Hai mươi trang có sửa vị trí đã đối chiếu ảnh; mẫu 169 trang chưa ghi quyết định. Cả 172 bản ghi OCR của `civil_code_2015` thiếu engine/revision; 172 hash văn bản được thêm sau OCR. Ví dụ `file_dd2c45f8dee4e0d7_p0001` (`data/raw/Bộ Luật Dân sự/91.pdf`, trang vật lý 1). Không suy đoán engine từ các tệp OCR khác.
- **Cấu trúc Điều/khoản:** 67 chunk mang cờ A và 298 mang cờ F. Tám tiêu đề `Điêu` được đối chiếu ảnh đã tách thành Điều 79/143/298/62/9/28/85/4; Điều 563 được sửa dấu phẩy thành dấu chấm. Bộ tách không còn coi 17 dòng tham chiếu `Điều <số>,` là tiêu đề. Thân các Điều này vẫn có thể sai OCR. Các mẫu trong phụ lục chưa được xem là quy định độc lập đã xác minh.
- **Đoạn dài và chữ ngoài Điều:** 23 chunk trên 8.000 ký tự chưa được kiểm theo tokenizer embedding. Ví dụ `decree_101_2024_article_68_1__article` dài 48.184 ký tự, bắt đầu ở trang 91 của `file_dc5764aa9ce1332e`. Tổng 19.338 ký tự không trắng ngoài vùng chunk gồm phần mở đầu, tiêu đề cấu trúc, điểm nối và nội dung chưa phân tích; không mặc nhiên coi là nội dung có thể bỏ.
- **Chuỗi Điều:** `data/review/review_queue.jsonl` có 5 văn bản bị đánh dấu thiếu/lặp/ngoại lệ số Điều: `civil_code_2015`, `decree_101_2024`, `decree_102_2024`, `decree_49_2026`, `decree_96_2024`. Đây là cảnh báo regex, chưa chứng minh luật gốc thiếu Điều.
- **Trang ngoài OCR cần xem:** ba trang `pdfplumber` vẫn có `quality_status=needs_review`: `file_c647b16e5570e74a_p0094` của Luật Nhà ở; `file_2558044082ee7681_p0094` và `file_651797458d2399fd_p0095` của Luật Đất đai. `resolution_254_2025` là DOC đã chuyển bằng `textutil`, chưa đối chiếu trình bày với bản gốc.
- **Lỗi chunk PDF có lớp chữ đã sửa:** hai chunk Luật 43/2024 không còn chứa header Công báo hoặc dòng chữ ký. Vùng loại được ghi ở `excluded_source_spans` và `data/reports/chunking_report.md`; nguồn gốc trong `pages_clean.jsonl` còn nguyên. Các chunk này vẫn chờ duyệt toàn văn.
- **Metadata:** Luật 43/2024 đã có `title`, `document_type`, `issued_date`, `effective_from` và `source_url` từ VBPL; cổng ghi hết hiệu lực một phần, còn hiệu lực từng điều/khoản chưa xác minh. Mười hai bản ghi còn lại vẫn thiếu metadata xác minh; không thể gắn hiệu lực hiện hành hoặc trích dẫn chính thức cho các chunk đó.

## Lỗi đã đối chiếu ảnh và việc người cần làm

Ảnh các trang lỗi đã được xem trực tiếp ở vị trí sửa. Manifest `data/review/ocr_corrections.jsonl` hiện có 20 bản ghi trang với `before`/`after`, hash nguồn và lý do. NĐ 49 trang 1 giữ chữ dấu nhận `Ngày 03/02/2025` đúng như ảnh; mốc này mâu thuẫn với ngày ký `31/01/2026` và cần xác minh nguồn. NĐ 50 trang 1, phụ lục NĐ 102 trang 1, NĐ 96 trang 272 và Bộ luật Dân sự (91 Signed) trang 1 đã có bản sửa theo ảnh. Dòng `Văn bản gửi đăng Công báo` ở trang 1 Bộ luật Dân sự được sửa ngày 24/10 và QA xác nhận; bản trước lưu trong `data/review/history/`. Cache gốc còn nguyên. Điều 366 đã sửa chữ sai rõ trên ảnh; Điều 369 đã phục hồi số khoản `1.` và chia lại thành dẫn nhập, khoản 1, khoản 2. Bảy chunk Luật 43/2024 đã qua QA; các chunk khác vẫn chờ duyệt ranh giới, metadata và hiệu lực.

Thứ tự rà soát đề xuất:

1. Lưu quyết định hoặc ngoại lệ từng trang từ xác nhận của Project Owner, gắn với hash phiên bản; QA độc lập kiểm các trang rủi ro và sửa OCR có nhật ký `before`/`after`/trang/người duyệt. Dấu viết tay trang 1 Bộ luật Dân sự vẫn cần quyết định cách biểu diễn.
2. Rà 67 chunk A, 23 chunk dài, điểm nối các PDF và cảnh báo chuỗi Điều. Kiểm tra bảng, mẫu biểu và 298 chunk F; tách lại chỉ khi ảnh xác nhận ranh giới.
3. Đối soát 19.338 ký tự ngoài Điều và header/footer/chữ ký còn nằm trong các chunk khác. Hai ví dụ Luật 43/2024 đã sửa; tiếp tục giữ lý do loại và nguồn cho mọi trường hợp mới.
4. Xác minh số hiệu, loại, ngày ban hành, hiệu lực, quan hệ sửa đổi/phụ lục và nguồn chính thức cho từng văn bản. So trực quan DOC với bản gốc.
5. Lấy mẫu OCR có seed cố định **ít nhất 10% từng PDF** theo Guide §12: 93 trang tối thiểu (10+8 Bộ luật Dân sự; 14 NĐ101; 14 NĐ102; 5 phụ lục NĐ102; 5 NĐ226; 4 NĐ49; 3 NĐ50; 30 NĐ96). Đây chỉ là mức bắt đầu; khi có lỗi hệ thống phải mở rộng. Duyệt từng chunk trước khi xuất `chunks_legal.jsonl`.

## Cách tái lập số đếm

Nguồn đếm: `data/processed/documents.jsonl`, `data/manifests/files.jsonl`, `data/interim/pages_clean.jsonl`, `data/interim/ocr_cache/*.jsonl`, 13 tệp `data/interim/chunks_by_document/*.jsonl`, `data/review/review_queue.jsonl`. Nhóm theo `document_id`; đếm `extraction_method=vision_ocr`, `review_reason`, `len(text)>8000`, và bản ghi OCR thiếu `ocr_engine` hoặc `ocr_revision`. Với `Ngoài Điều`, lấy hợp các khoảng nửa mở `[clean_char_start, clean_char_end)` của mọi chunk trên từng cặp `(file_id, page_number)`, rồi đếm ký tự không trắng của `pages_clean.text` ngoài hợp đó. `joiner_before` là dấu xuống dòng tổng hợp, không thuộc offset trang. Mẫu OCR tối thiểu là tổng `ceil(0,1 × số trang OCR)` theo **từng file**, không làm tròn sau khi gộp.
