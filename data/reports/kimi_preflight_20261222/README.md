# Địa Luật · Kiểm tra trước khi gọi Kimi

Ngày 22/12/2026. Bộ dữ liệu `legal_f64d025715f6b133`. Kết quả chi tiết ở [timing.csv](timing.csv) và [summary.json](summary.json).

## Kết quả 50 câu

Đã chạy C trên Docker với EmbeddingGemma 2, 6.415 vector chuẩn hóa L2, 6.405 chunk và 13 văn bản. Chỉ mục và tập câu hỏi không thay đổi. Kiểm tra khởi động tìm đúng khoản 1 Điều 29 Luật Đất đai ở hạng đầu cho truy vấn mẫu.

| Nhóm theo đáp án chuẩn | Số câu | Kết quả |
| --- | ---: | --- |
| Có đủ dữ liệu, một khoản | 35 | Đủ nhóm nguồn và đóng gói được 35 prompt |
| Có đủ dữ liệu, nhiều căn cứ | 5 | Đủ nhóm nguồn và đóng gói được 5 prompt |
| Cần kiểm chứng hiệu lực | 5 | Giữ lại cả 5 câu |
| Cần làm rõ | 5 | Hỏi lại cả 5 câu |

Quyết định xử lý trùng nhãn 50/50. Độ phủ nhóm căn cứ tham chiếu đạt 40/40 trong nhóm có đáp án. Chỉ số này đếm mỗi nhóm có ít nhất một ID khớp. Chỉ số `selected_gold_group_coverage` chung có 45 mẫu vì 5 câu về hiệu lực cũng có ID tham chiếu. Cổng kiểm tra thời điểm đã dừng 5 câu này trước khi xếp hạng.

Thời gian từ lúc nhận câu hỏi đến khi có prompt, sau khởi động, trên 40 câu đủ nguồn có P50 23,1 ms và P95 54,371 ms. Riêng 5 câu nhiều căn cứ có P50 22,233 ms, P95 54,9 ms. Cả 40 câu nêu rõ Điều hoặc Khoản. Các số đo này chỉ đại diện cho tra cứu metadata và chuẩn bị nguồn. Chưa đo sinh câu trả lời hoặc thời gian người dùng chờ trên trình duyệt.

## Đối chứng và thử nghiệm riêng

- Câu `benchmark50_037` chạy Qwen thật, tắt cache câu trả lời. Tổng 107,227 giây tính cả khởi tạo truy xuất, trong đó 106,424 giây gọi model. Một lượt với 674 token đầu vào và 272 token đầu ra. Trạng thái `partial_review`. Người dùng xác nhận 300 giây là ước lượng. Xem [phép đo riêng trên câu hỏi bốn mốc thanh toán](../kimi_internal_multi_20261222/README.md).
- Câu 37 chạy B với bộ đếm token của Qwen thật và phản hồi từ HTTPX MockTransport. Cùng 674 token đầu vào và một lần gọi giả lập. Kiểm tra cấu trúc đạt. Chỉ dùng kết quả này để xác nhận cách nối luồng.
- Trên web thử nghiệm trong Docker, yêu cầu trích toàn bộ Điều 29 trả đúng một nguồn cha từ ba chunk. Không gọi LLM. Yêu cầu giải thích khi chưa có quyền chỉ hiện nguồn.
- Truy vấn thử ba ý về điều kiện, hạn chế và thủ tục chuyển nhượng đất trên Docker 3,82 GiB mất 79,21 giây ở lần chạy đầu với Jina. Riêng Jina mất 78,44 giây, gồm nạp model. Đây là một lần đo trước khi bổ sung dẫn chiếu. Sau khi bổ sung dẫn chiếu, cùng câu khi tắt Jina có 60 đoạn nguồn. Ba lần với một nhóm chạy đồng thời mất 524,3 / 661,9 / 541,6 ms. Ba lần với hai nhóm mất 815,5 / 740,7 / 712,5 ms. Các cấu hình có thể chọn căn cứ khác nhau. Cần đối chiếu nội dung trước khi đổi mặc định.
- 207 kiểm thử Python đạt, gồm 18 kiểm thử mới. Phản hồi Kimi trong kiểm thử là giả lập. Đã kiểm tra cú pháp JavaScript và Bash.

## Phạm vi chưa nghiệm thu

Chưa có `MOONSHOT_API_KEY` trong môi trường chạy. Không gửi yêu cầu tới Moonshot. Chưa có điểm chất lượng câu trả lời thật, cặp A/B/C hợp lệ, số đo API hoặc bằng chứng đạt mục tiêu 30 giây. Giữ A làm mặc định. Xem [hướng dẫn chạy và quay lại Qwen](../../../md/Kimi_DiaLuat.md).

Kiểm tra trích dẫn tự động chỉ xác nhận mã nguồn, phiên bản, đoạn trích và mức độ bao phủ cấu trúc. Đánh giá đúng nghĩa pháp lý vẫn cần người duyệt.
