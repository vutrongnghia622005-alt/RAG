# So với lượt detailed ngày 20/11/2026

Cả 22 đầu vào đóng băng giống nhau, gồm corpus, gold, model manifest, pipeline generation/gate và runner. Không thay chính sách trong lượt 26/11. Trạng thái, bản nháp, claims và các phần trả lời của cả 50 câu trùng lượt 20/11 awake-v2. Đây là phép đo mới của cùng luồng, không phải cải tiến chất lượng.

| Chỉ số | 20/11 awake-v2 | 26/11 local v17 |
|---|---:|---:|
| questions | 50 | 50 |
| model_requests | 48 | 48 |
| all_selected_gold_groups | 40 | 40 |
| served_structural_drafts | 36 | 36 |
| mean_automatic_score_positive | 93.75 | 93.75 |
| mean_automatic_score_all | 83.0 | 83.0 |
| negative_behavior_pass | 4 | 4 |
| generation p50 (giây) | 36.5988 | 36.5929 |
| generation p95 (giây) | 110.6479 | 130.9957 |
| staged_total p50 (giây) | 33.8884 | 34.3616 |
| staged_total p95 (giây) | 110.5722 | 124.7244 |

Generation latency tính cả request lỗi. Tải máy/lập lịch CPU và KV tiền tố chưa được kiểm soát thành thí nghiệm; không quy khác biệt tốc độ cho thay đổi code/model. Cả hai lượt có 46 raw stop, 2 length, không timeout, 33.015 token phản hồi usage.

Nhãn gold lịch sử cần làm rõ khác chính sách giả định hiện tại ở cả hai lượt. Giữ nguyên gold/điểm lịch sử và phân tích nhóm đó riêng trong policy_review.md. Không đổi nhãn sau khi xem kết quả.

Benchmark 10/11 dùng Top-5/384 token là luồng khác; không so trực tiếp điểm hoặc tốc độ.
