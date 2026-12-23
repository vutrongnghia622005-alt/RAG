# So với lượt detailed ngày 26/11/2026

Cùng bộ 50 câu cố định và corpus. Cả 22 đầu vào đóng băng giống lượt trước; không thay code, model hoặc chính sách generation/gate. Khác biệt latency chưa được kiểm soát thành thí nghiệm tải máy. Các điểm là proxy; parent/child citation coverage không chứng minh nội dung đầy đủ.

| Chỉ số | Trước | Hiện tại v17 |
|---|---:|---:|
| questions | 50 | 50 |
| model_requests | 48 | 48 |
| all_selected_gold_groups | 40 | 40 |
| served_structural_drafts | 36 | 36 |
| mean_automatic_score_positive | 93.75 | 93.75 |
| negative_behavior_pass | 4 | 4 |

Nhãn cần làm rõ cũ không còn là mục tiêu cho năm câu có nguồn. Xem policy_review.md để phân biệt thay đổi có chủ ý với lỗi/hạn chế. Benchmark 10/11 dùng Top-5/384 token là luồng khác, không so trực tiếp điểm hoặc tốc độ.
