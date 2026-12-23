# Địa Luật · Kiểm thử nội bộ ngày 22/12/2026

**Qwen3.5-4B chạy một lần trên câu mới, mất 174,555 giây.** Lời gọi mô hình chiếm 99,71% thời gian. Cấu hình C chuẩn bị xong dữ liệu cho cùng câu trong 29,821 mili giây. Chưa đo thời gian Kimi sinh câu trả lời. Hai số đo có phạm vi khác nhau nên chưa thể tính mức tăng tốc.

Mốc 300 giây là ước lượng của người dùng. Nhóm chưa có số đo cho câu ban đầu. Dùng `multi_apartment_01` để lặp lại thử nghiệm. Câu này nằm ngoài bộ 50 câu đã khóa. Chỉ mục `legal_f64d025715f6b133` giữ nguyên 6.405 chunk, 6.415 vector và 13 văn bản. Không gửi yêu cầu ra Moonshot.

## Câu hỏi thử nghiệm

> Tôi mua căn hộ hình thành trong tương lai. Chủ đầu tư yêu cầu đặt cọc 8% giá bán, thu lần đầu 35% giá trị hợp đồng đã gồm tiền cọc, thu lũy kế 75% trước bàn giao và 100% sau bàn giao khi tôi chưa có giấy chứng nhận. Đối chiếu khoản 5 Điều 23, khoản 1 Điều 25 và khoản 3 Điều 25 Luật Kinh doanh bất động sản 29/2023/QH15, từng mốc có phù hợp không? Hãy nêu điều kiện thu cọc, cách tính lần đầu, sự khác biệt theo loại bên bán và thời điểm thu phần còn lại.

[Tệp câu hỏi độc lập](../../../evaluation/kimi_internal_multi.jsonl) · [Số đo Qwen](qwen.json) · [Số đo chuẩn bị nguồn của C](final/preflight/timing.csv)

## Kết quả của câu mới

| Phần được hỏi | Căn cứ trong kho 29/2023/QH15 | Nhận xét về bản sinh của Qwen |
| --- | --- | --- |
| Tiền đặt cọc 8% | Khoản 5 Điều 23 | Có nêu giới hạn và cách ghi giá. Thiếu điều kiện đưa tài sản vào kinh doanh. Đoạn này còn gắn một tỷ lệ của khoản khác vào nguồn đặt cọc. |
| Thanh toán lần đầu 35% | Khoản 1 Điều 25 | Có xét tiền cọc trong lần thanh toán đầu. |
| Lũy kế 75% trước bàn giao | Khoản 1 Điều 25 và dẫn chiếu khoản 4 Điều 10 | Thiếu giới hạn chung và yêu cầu về tiến độ. Câu kết gộp mốc này với mốc sau bàn giao rồi chỉ dẫn khoản 3. |
| Thu đủ 100% khi chưa có giấy chứng nhận | Khoản 3 Điều 25 | Có nêu giới hạn và thời điểm thanh toán phần còn lại. |

Nhận xét dựa trên đối chiếu bản sinh với dữ liệu đầu vào của dự án. Chưa thẩm định pháp lý hoặc xác minh hiệu lực.

- **A** dùng Qwen thật trên CPU, tắt cache câu trả lời. Một lượt với 1.059 token vào và 642 token ra. Truy xuất mất 19,44 ms, chuẩn bị ngữ cảnh 481,17 ms, gọi mô hình 174,045 giây, kiểm tra 6,69 ms. Thời gian tính từ khi xử lý yêu cầu, không tính khởi động dịch vụ. Ba trích dẫn qua kiểm tra cấu trúc. Trạng thái `needs_human_review` vẫn cần người duyệt.
- **B** dùng lại đường truy xuất của A. Đã kiểm tra ba khoản trực tiếp trên máy. Chưa sinh bằng Kimi.
- **C** giữ ba nhóm căn cứ trong một prompt. Bảy đoạn gồm ba khoản chính, khoản 4 Điều 10 được dẫn chiếu và ba phần mở đầu Điều. Hai nhóm cùng dùng phần mở đầu Điều 25. Lần chạy Docker cuối mất 22,46 ms để truy xuất và 6,91 ms để kiểm tra nguồn. Không gọi LLM.

## Lỗi đã sửa và cách thử

Bộ đọc Điều và Khoản từng ghép nhầm hai vế qua dấu phẩy. Cả ba cấu hình nay đọc đúng các cặp (23, 5), (25, 1), (25, 3). Cấu hình C kiểm tra số khoản với đoạn trích, kể cả khi nguồn chứa toàn Điều.

Với câu yêu cầu xét từng mốc, C kiểm tra các tỷ lệ được nhắc lại sau khi ghép các phần. Khi mô hình dùng tỷ lệ có trong tài liệu và khác dữ kiện đề bài, đoạn trích của chính nhận định phải chứa tỷ lệ đó.

| Phản hồi giả lập qua HTTPX | Kết quả của C |
| --- | --- |
| Bốn mốc và các trích dẫn tương ứng | `pass` về cấu trúc |
| Thiếu mốc 75% dù đủ ba khoản | `partial`, báo thiếu mốc 75% |
| Thiếu khoản 3 Điều 25 và mốc 100% | `partial`, nêu cả hai thiếu sót |
| Tỷ lệ của khoản khác trong ý đặt cọc | `fallback`, giữ nguồn và ẩn bản sinh |
| Mã nguồn S999 không tồn tại | `fallback`, giữ nguồn và ẩn bản sinh |

Kiểm tra này chưa phát hiện được mọi lỗi suy luận, tỷ lệ tự tính, số liệu không có trong tài liệu hoặc hai mốc cùng tỷ lệ. Cần đọc lại nội dung ngay cả khi trích dẫn hợp lệ.

## Kiểm tra lại 50 câu

| Kiểm tra | Kết quả |
| --- | --- |
| Quyết định xử lý khớp nhãn chuẩn | 50/50 |
| Tìm đủ nhóm căn cứ trong số câu có đáp án | 40/40 |
| Giữ lại để xác minh hiệu lực | 5/5 |
| Yêu cầu làm rõ | 5/5 |
| Thời gian chuẩn bị 40 câu sau khởi động | P50 26,211 ms · P95 64,268 ms |
| Riêng 5 câu nhiều căn cứ | P50 24,422 ms · P95 91,970 ms |

[CSV từng câu](final/regression_50/timing.csv) · [Tổng hợp](final/regression_50/summary.json) · [Kết quả truyền dữ liệu giả lập](mock_stream_50.json)

Ở lần thử truyền dữ liệu, HTTPX trả lại 50 ký tự đầu của một nguồn trực tiếp cho mỗi nhóm. Có 40 câu qua kiểm tra cấu trúc và 10 câu dừng trước khi sinh. Đây là phép thử kết nối giữa các thành phần. Không dùng số này làm điểm đúng của mô hình. Tổng cộng 211 kiểm thử Python đạt.

## Chạy lại nội bộ

Dùng thư mục đầu ra mới mỗi lần. Hai lệnh benchmark dưới đây chạy trên mạng nội bộ của Docker. Bộ kiểm thử dùng HTTPX đã cài trong `.cache/kimi-deps`.

```bash
bash scripts/kimi_rag.sh benchmark --preflight --cases evaluation/kimi_internal_multi.jsonl --out data/reports/kimi_multi_check_02
bash scripts/kimi_rag.sh benchmark --preflight --out data/reports/kimi_50_check_02
PYTHONPATH=.cache/kimi-deps python3 -B -m unittest discover -s tests -q
```

Giữ Qwen làm mặc định trên web. Chưa nghiệm thu mục tiêu 30 giây. Bước đo tiếp theo khi có khóa và được duyệt gọi dịch vụ là chạy cùng ID, làm nóng ngoài tập, luân phiên A/B/C và so sánh chất lượng theo từng mốc.
