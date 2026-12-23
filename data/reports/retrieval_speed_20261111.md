# Tối ưu thời gian tra cứu — 11/11/2026

**PASS phần tăng tốc và kiểm tra nguồn.** Câu đã định danh đủ văn bản–Điều–Khoản giảm từ 93,39 xuống 1,22 giây trong phép đo chỉ tra cứu. Lượt có sinh trả lời mới mất 38,81 giây, trong đó tra cứu 0,77 giây và soạn phản hồi 36,97 giây. Đây là số đo tại máy, không phải cam kết độ trễ cho mọi câu hỏi.

## Nguyên nhân đã xác minh

Terminal chạy tiến trình con mới cho từng câu để giải phóng RAM trong Docker VM khoảng 4 GB. Trước tối ưu, mỗi câu nạp lại EmbeddingGemma dù người dùng đã nêu chính xác văn bản, Điều và Khoản. Trong phép đo mới trước sửa: query embedding **89,731 giây**, phép tìm vector **0,0102 giây**, tổng **93,392 giây**. Các log cũ của cùng máy có embedding 16–58 giây và generation 89–116 giây; tải RAM/cache và CPU làm số đo thay đổi.

Tìm trong ma trận 6.415 vector không phải phần chờ chính. Nạp/chạy encoder theo câu và sinh Qwen CPU là hai phần cần phân biệt.

## Thay đổi

- `chat` và `ask` dùng tra cứu định danh khi bộ lọc xác định một văn bản thực tế, một Điều và một Khoản; toàn bộ chunk khớp phải nằm trong giới hạn Top-5. Trả đầy đủ các chunk sau bộ lọc mà không nạp encoder. Câu có ngày/hiệu lực, tham chiếu mơ hồ, nhiều Điều/Khoản hoặc tập khớp quá lớn không đi đường này.
- Tìm kiếm ngữ nghĩa dùng cache vector ở `.cache/legal_query_vectors`. Khóa chứa model ID, revision, query prefix, nguyên câu hỏi, chiều vector và phiên bản cache. Vector đọc lại phải là `float32`, 768 chiều, hữu hạn và chuẩn hóa; tệp lỗi được tính lại, ghi qua tệp tạm và thay thế nguyên tử. Cache không chứa đáp án hoặc quyết định hiệu lực.
- API truy xuất mặc định vẫn tắt hai tùy chọn; CLI bật bằng `prefer_exact=True` và `query_cache_dir`. Dùng `--standard-retrieval` để đo lại đường B ban đầu.
- CLI ghi riêng thời gian khởi tạo, tra cứu, chờ generation và tổng. Lỗi timeout vẫn ghi được thời gian chờ generation. Terminal hiển thị **Tra cứu / Soạn trả lời / Tổng**.

## Số đo thật

Cùng câu hỏi: `Khoản 1 Điều 5 Luật Đất đai 31/2024/QH15 quy định gì?`

| Phép đo | Kết quả |
|---|---:|
| Trước tối ưu, không gọi sinh | 93,3917 giây tổng |
| Sau tối ưu, không gọi sinh | 1,2235 giây tổng; 1,1585 giây gồm khởi tạo và tra cứu |
| Trả lời đầy đủ sau tối ưu | 38,8081 giây tổng |
| Tra cứu trong lượt trả lời đầy đủ | 0,7674 giây |
| Chờ generation trong lượt trả lời đầy đủ | 36,9663 giây |

Cả hai lần tra cứu trả hai chunk intro/khoản của Điều 5, khoản 1. Bản nháp thật sau tối ưu dẫn `[S2]`, trang 8, qua kiểm tra quote. Lượt sinh cũ cùng câu từng mất tổng 134,174 giây; trạng thái cache và tải máy khác nhau nên không quy toàn bộ chênh lệch thời gian sinh cho thay đổi truy xuất.

Nguồn đo: [trước](retrieval_speed_before_20261111.json), [sau](retrieval_speed_after_20261111.json), [đầu cuối](retrieval_speed_end_to_end_20261111.json).

Câu ngữ nghĩa không chỉ rõ Điều/Khoản: `Trong Luật Đất đai 31/2024/QH15, tìm điều nói về sở hữu đất đai.` Lần đầu cache miss cần **14,9909 giây** cho search, chưa tính khởi tạo 0,9661 giây. Một tiến trình CLI mới đọc cache có tổng **0,7950 giây**, query embedding/cache **0,0026 giây**. Kiểm riêng dưới guard cấm nạp encoder xác nhận cùng thứ tự Top-5 và không có model embedding trong bộ nhớ.

[Cache miss](retrieval_speed_validation_20261111/semantic_first.json), [cache hit CLI](retrieval_speed_cache_hit_20261111.json), [kiểm thứ tự và model không nạp](retrieval_speed_validation_20261111/semantic_cache_hit_check.json).

## Đối chiếu nguồn và QA

Đã chạy lại truy xuất 50 câu phát triển với tùy chọn tăng tốc: **50/50 trạng thái và tập nguồn Top-5 khớp baseline**. Có 35 câu đi đường định danh; 5 câu phức tạp dùng dense B; 10 câu bị bộ lọc chặn trước encoder. File summary gộp 5 dense thực và 10 blocked vào route dự kiến `dense`; không phải 15 lần chạy embedding.

Tra cứu định danh dùng thứ tự corpus và `score=null`, không tạo điểm cosine giả. Thứ tự Top-5 đổi ở **19/50 câu** dù tập nguồn giữ nguyên, nên mã S1/S2 và prompt có thể thay đổi. Chưa chạy lại chất lượng sinh toàn bộ 50 câu. Cache semantic giữ nguyên cả thứ tự Top-5 trong phép đo lặp lại.

QA độc lập xác nhận **50/50 tests PASS**, gồm chặn thời điểm/mơ hồ, tham chiếu phức tạp, cache lỗi/khác revision, default API, timeout timing và không nạp encoder khi cache hit. Corpus, index, model manifest và checkpoint câu trả lời/truy xuất benchmark cũ giữ nguyên hash. Mã benchmark cũ nằm trong snapshot đã đóng băng; vì mã truy xuất hiện tại thay đổi, chạy benchmark mới phải dùng thư mục output mới, không ghi lại kết quả V1.

[Đối chiếu 50 câu](retrieval_speed_validation_20261111/summary.json), [từng câu](retrieval_speed_validation_20261111/retrieval_checks.jsonl), [thứ tự nguồn](retrieval_speed_validation_20261111/order_comparison.json).

## Sử dụng

Trong terminal cũ, nhập `thoát`, rồi mở lại từ thư mục dự án:

```bash
bash scripts/local_rag.sh chat
```

Ví dụ câu định danh nhanh: `Khoản 1 Điều 5 Luật Đất đai 31/2024/QH15 quy định gì?`. Model vẫn chạy nền để bạn dùng tiếp; không dừng phiên terminal đang mở của người dùng trong quá trình tối ưu.

Giới hạn: câu ngữ nghĩa mới chưa có cache vẫn phải nạp encoder. Sinh Qwen trên CPU tiếp tục chiếm phần lớn thời gian. Bộ lọc, kiểm nguồn và kiểm citation tiếp tục quyết định có hiển thị bản nháp hay trả đoạn tra cứu; tăng tốc không phải nghiệm thu nội dung pháp lý.
