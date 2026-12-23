# Cải thiện truy xuất sau TEST đầu tiên — 24/10/2026

**Trạng thái: ứng viên DEV, chưa nghiệm thu.** TEST v1 đã mở và đạt Hit@5 30/34 (88,2%). Không dùng kết quả TEST v1 để sửa hoặc chọn E; E được thử trên DEV và cần một bộ TEST mới đã duyệt nguồn.

## Chẩn đoán trên DEV

B bỏ lỡ 4/51 câu: `legal_dev_029`, `034`, `036`, `048`. Ba nhãn đầu trỏ vào chunk `__intro` chỉ chứa tiêu đề Điều trong khi câu hỏi đòi nội dung các khoản. Trên toàn DEV có 9 câu diễn đạt đời thường như vậy (`legal_dev_028`–`036`). Bảng [dev_intro_label_review.csv](../../evaluation/dev_intro_label_review.csv) ghi câu hỏi, intro gold, các khoản cùng Điều và trang nguồn để Project Owner xác định lại bằng chứng. Bảng này **không sửa gold đã duyệt**; các ô quyết định vẫn trống. QA độc lập PASS ID/nguồn/cấu trúc, chưa xác minh nhãn sửa.

Với mỗi dòng, nếu chỉ muốn tìm vị trí Điều thì sửa cách hỏi cho rõ mục đích. Nếu cần trả lời nội dung, ghi ID các khoản thực sự đủ căn cứ vào `corrected_gold_chunk_ids` và nêu các khoản phải có đồng thời trong `reviewer_note`; đối chiếu PDF/DOC trước khi quyết định. Riêng câu hỏi về phạm vi doanh nghiệp ở Điều 10 có nhiều nhóm chủ thể, cần xác định câu hỏi muốn nhóm nào hoặc ghi đủ nhóm bằng chứng.

Thử RRF có trọng số BM25 trên 60 DEV không tăng Hit@5 vượt B; nhiều tỷ trọng làm giảm Top-5. Lọc ứng viên theo cờ metadata mẫu/phụ lục đưa gold `legal_dev_048` từ ngoài Top-20 lên hạng 9, vẫn chưa vào Top-5. Do đó chưa áp dụng hai thay đổi này.

## Ứng viên E

E giữ dense search của B nhưng chuẩn hóa hai cách nói trước khi embedding: `phải làm gì` → `có trách nhiệm gì`, `nhà chưa xây xong` → `nhà hình thành trong tương lai`. Bộ lọc pháp luật và corpus không đổi; B mặc định, cấu hình TEST v1 và gói chỉ mục giữ nguyên. Trường `search_query` trong kết quả cho biết câu thực sự được embedding. Đây là từ vựng hẹp được chọn trên DEV; chưa chứng minh tổng quát hóa.

| Cấu hình | Hit@5 trên 51 câu DEV | Recall@20 | MRR@10 | Nguồn hợp lệ |
|---|---:|---:|---:|---:|
| B gốc | 47/51 (92,2%) | 94,1% | 0,729 | 777/777 |
| E thử nghiệm | 49/51 (96,1%) | 96,1% | 0,752 | 777/777 |

E đưa `legal_dev_029` và `036` vào Top-5; vẫn bỏ lỡ `034`, `048`. Báo cáo từng câu: `data/reports/evaluation_dev_E_experimental_v1/`. Không so tốc độ bằng chênh lệch vài chục mili giây giữa hai lần chạy vì điều kiện tải CPU khác nhau.

QA độc lập đã tính lại 60 kết quả E: 49/51 Hit@5, 49/51 Recall@20, 777/777 nguồn hợp lệ, 55 `ok` và 5 `temporal_verification_required`; chỉ hai danh sách hạng DEV thay đổi so với B. Tám kiểm thử tự động qua. B vẫn là mặc định, còn `evaluation/config_candidate_E.json` chỉ ghi ứng viên trước TEST mới.

## TEST mới và cổng còn lại

`evaluation/gold_questions_test_v2_draft.jsonl` và `evaluation/gold_review_sheet_test_v2.csv` có 40 câu mới, 34 answerable, 3 temporal, 3 ngoài corpus. Các article/unit bằng chứng không trùng 100 câu cũ; nhãn đều `needs_human_review`, CSV chưa có quyết định. Không chạy đánh giá trên bộ này trước khi Project Owner đối chiếu nguồn và duyệt từng dòng.

Sau khi đối chiếu đủ 40 dòng, ghi `approved` vào `reviewer_decision` và `Project Owner` hoặc mã người duyệt vào `reviewer_name`; không sửa các cột nguồn/ID/hash. Tạo bản TEST đã duyệt bằng:

```bash
python3 scripts/gold_review.py apply \
  --draft evaluation/gold_questions_test_v2_draft.jsonl \
  --sheet evaluation/gold_review_sheet_test_v2.csv \
  --reviewed evaluation/gold_questions_test_v2_reviewed.jsonl \
  --expected-count 40
```

Lệnh hiện từ chối vì cả 40 ô quyết định còn trống. Bảng 9 nhãn DEV là phiếu đề xuất sửa bằng chứng; `reviewer_decision` và `corrected_gold_chunk_ids` cũng còn trống. Không tự thay gold theo danh sách candidate nếu chưa đối chiếu điều/khoản trong PDF/DOC.

QA độc lập xác nhận 40 dòng CSV khớp chính xác bản nháp và nguồn, không trùng article/unit đã dùng; lệnh duyệt chỉ dừng vì thiếu quyết định. QA chưa đối chiếu pháp lý các nhãn mới và chưa chạy TEST v2.

Sau khi rà 9 nhãn DEV, nếu phải sửa gold thì tạo phiên bản gold mới và tính lại DEV trên nhãn mới. Khi 40 TEST v2 được duyệt, khóa cấu hình được chọn cùng hash corpus, gold và mã truy xuất trước khi chạy TEST mới đúng một lần. CV10 chỉ có thể nghiệm thu theo ngưỡng đã thống nhất sau phép thử đó. Hiệu lực pháp lý cấp điều/khoản vẫn chưa xác minh.
