# Đánh giá truy xuất pháp luật — 24/10/2026

**Trạng thái: đã chạy DEV/TEST, chưa đạt nghiệm thu chất lượng.** TEST của cấu hình B đạt Hit@5 **30/34 = 88,2%**, dưới mục tiêu đề xuất 90%; Recall@20 đạt **97,1%**. Không dùng TEST này để chọn lại tham số. Gói truy xuất vẫn cho phép khảo sát nguồn, nhưng không nên coi là hệ thống đã đạt chất lượng cuối hoặc đã xác minh hiệu lực từng điều/khoản.

## Corpus, nhãn và môi trường

- Corpus `legal_f64d025715f6b133`: 6.405 chunk, 6.415 vector/passage; EmbeddingGemma 2 revision `914f7f89142e33e77833254d9c9b90c3cef7303b`.
- Project Owner xác nhận đã đối chiếu đủ 100 câu với PDF/DOC; `evaluation/gold_review_sheet_20261024.csv` ghi 100 quyết định `approved`, `evaluation/gold_questions_reviewed.jsonl` có 60 DEV và 40 TEST. QA độc lập kiểm nhất quán ID, nhóm, nguồn và nội dung nháp; QA không tự nhận đã đọc lại 100 ảnh nguồn.
- A = BM25; B = exact NumPy cosine; C = A+B, RRF `k=60`; D = C+Jina v3.5 revision `e8a93f33f0b22108f8c2364f8484ce3422552fbc`. Jina chạy trên Docker Linux CPU khoảng 4 lõi/3,82 GiB RAM, giấy phép `CC BY-NC 4.0`.
- Báo cáo từng câu có nội dung passage, ID, nguồn, thứ hạng, score, bộ lọc và thời gian: `data/reports/evaluation_dev_reviewed_v1/retrieval_results.jsonl` và `data/reports/evaluation_test_reviewed_v1/retrieval_results.jsonl`.

## DEV: chọn cấu hình trước khi xem TEST

60 câu gồm 51 `answerable`, 5 câu hỏi thời gian và 4 câu ngoài corpus. Chỉ tính Hit/Recall/MRR trên 51 câu trả lời được. Cả 9 câu nhiều nhóm bằng chứng đều có đủ nhóm trong Top-5 ở mọi nhánh.

| Cấu hình | Hit@5 | Recall@20 | MRR@10 | Median / p95 | Nguồn hợp lệ |
|---|---:|---:|---:|---:|---:|
| A — BM25 | 37/51 (72,5%) | 86,3% | 0,624 | 0,028 / 0,062 giây | 777/777 |
| B — vector | 47/51 (92,2%) | 94,1% | 0,729 | 0,170 / 0,391 giây | 777/777 |
| C — RRF | 42/51 (82,4%) | 96,1% | 0,747 | 0,313 / 1,071 giây | 777/777 |
| D — Jina | 44/51 (86,3%) | 90,2% | 0,701 | 79,160 / 281,715 giây | 677/677 kết quả đã trả |

**Chọn B trước TEST** vì B đạt hai mục tiêu DEV đề xuất (Hit@5 ≥ 90%, Recall@20 ≥ 90%), Top-5 cao nhất và độ trễ thấp. D cải thiện một số câu diễn đạt đời thường, nhưng 5 câu vượt ngân sách 8.000 token (cần 8.314–20.808 token), không trả kết quả; mã không cắt chữ âm thầm. Giấy phép Jina cũng không cho phép mặc định dùng thương mại. B bỏ lỡ Top-5 ở `legal_dev_029`, `034`, `036`, `048`: ba câu đời thường, một câu phụ lục.

Docker daemon ngắt sau 239/240 bản ghi DEV. `legal_dev_060` của D được chạy lại riêng cùng mã và cấu hình, rồi ghép ở vị trí cuối. `retrieval_results.partial_239.jsonl` và `data/reports/evaluation_dev_060_recovery_v1/` lưu bằng chứng khôi phục. QA độc lập xác nhận 239 dòng đầu và dòng khôi phục khớp byte, 240 ID đúng thứ tự, các metric và nguồn tính lại không sai lệch. `evaluation/config_frozen.json` khóa B bằng SHA của gold và báo cáo DEV.

## TEST: chỉ chạy B đã khóa

40 câu gồm 34 `answerable`, 3 câu hỏi thời gian và 3 câu ngoài corpus. TEST chạy đúng một lần sau khi khóa B. Kết quả: **Hit@5 30/34 = 88,2%**, Recall@20 **97,1%**, MRR@10 **0,654**, Evidence Coverage@5 **88,2%**, All-evidence Hit@5 **6/6**, nguồn **530/530**, median/p95 **0,148/0,278 giây**. Ba câu hỏi thời gian đều trả `temporal_verification_required`; ba câu ngoài corpus vẫn nhận gợi ý (`status=ok`).

Bốn câu không có gold trong Top-5:

| Câu | Nhóm | Hạng gold trong Top-20 | Phân loại quan sát |
|---|---|---:|---|
| `legal_test_011` | Chủ đề | 6 | Gần đạt Top-5 |
| `legal_test_013` | Chủ đề | 6 | Gần đạt Top-5 |
| `legal_test_019` | Đời thường | 18 | Truy xuất đúng nhưng xếp hạng thấp |
| `legal_test_023` | Đời thường | Ngoài Top-20 | Thiếu ứng viên gold |

QA độc lập **PASS tính toàn vẹn kỹ thuật** của TEST: đúng B, 40 ID, SHA gold/DEV, tính lại metric, độ trễ và 530/530 nguồn. **FAIL mục tiêu chất lượng Hit@5 ≥ 90%**; Recall@20 đạt. Không tinh chỉnh theo bốn câu TEST rồi gọi cùng TEST là tập đánh giá mới.

## Giới hạn và bước tiếp theo

- CV08 hoàn thành theo xác nhận nguồn của Project Owner và QA nhất quán dữ liệu. CV09 đã so bốn nhánh, khóa B và chạy TEST; tiêu chí Hit@5 đề xuất chưa đạt. CV10 có gói kỹ thuật/hướng dẫn nhưng chưa nghiệm thu chất lượng.
- Mọi truy vấn nêu ngày hoặc “hiện nay” vẫn phải bị chặn khi hiệu lực cấp điều/khoản chưa xác minh. Ba câu TEST ngoài corpus vẫn nhận gợi ý; cần cổng từ chối được hiệu chỉnh trên DEV trước khi thêm bước sinh câu trả lời.
- Nếu sửa retrieval hoặc nhãn để tăng Hit@5, hãy đánh giá trên DEV và lập bộ TEST mới chưa dùng để chọn cấu hình, có người duyệt nguồn. Không công bố tỷ lệ đạt mới từ chính TEST đã mở.
- Kết quả chẩn đoán trước duyệt nằm ở `data/reports/evaluation_dev_abc_draft_v7_20261024/`; chỉ giữ làm lịch sử, không dùng làm nghiệm thu.
- Ứng viên E sau TEST v1 và hai phiếu cần Project Owner rà nguồn được ghi tại `data/reports/retrieval_improvement_v2.md`; chưa chạy TEST mới.
