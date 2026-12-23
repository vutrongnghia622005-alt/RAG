# Kết quả benchmark 50 câu — ngày 26/11/2026

Đã xử lý đủ **50/50 câu**, với **48 request Qwen local** trên bộ dữ liệu hiện tại: 6.405 chunk được chấp nhận, 6.415 vector EmbeddingGemma2, 13 văn bản. Không gọi dịch vụ cloud hoặc trả phí. Không dùng cache đáp án hay vector truy vấn của ứng dụng; server vẫn tái sử dụng KV của tiền tố prompt.

| Kết quả | Số câu |
|---|---:|
| Có bản nháp qua kiểm cấu trúc và trích dẫn | 41 |
| Chỉ có bản trả lời một phần | 2 |
| Đầu ra bị cắt, chưa có bản nháp hợp lệ | 2 |
| Bị chặn về hiệu lực hoặc thời điểm | 5 |

Trong 41 bản nháp có 36 câu thuộc nhóm 40 câu có đáp án chuẩn và 5 câu trả lời theo giả định. Kiểm cấu trúc không chứng minh đáp án đầy đủ hoặc đúng pháp lý.

## Điểm và thời gian

- Chọn đủ nhóm nguồn tham chiếu: **40/40** câu có đáp án. Đây là bao phủ nguồn được chọn, không phải kiểm chứng nội dung đầy đủ.
- Điểm proxy trung bình trên 40 câu có đáp án: **93.75/100**; điểm lịch sử trên 50 câu: **83.00/100**.
- Năm câu mang nhãn lịch sử cần làm rõ hiện được trả lời theo giả định. Giữ nguyên gold; kiểm soát giả định **5/5** đạt, chưa chấm nội dung mới. Điểm lịch sử 0 của nhóm này không tự động có nghĩa trả lời sai.
- Trung vị truy xuất: **0.0173 giây** trên bộ câu cố định. Nhiều câu nêu rõ Điều/Khoản, nên không suy rộng thành tốc độ truy vấn ngữ nghĩa mọi trường hợp.
- Trung vị sinh đáp án: **36.59 giây**, p95 **131.00 giây**, trên 45 câu có gọi model. Tính cả request lỗi và tổng các request cho từng câu.
- Trung vị tổng thời gian staged: **34.36 giây**, p95 **124.72 giây**, trên cả 50 câu. Đây là phép chạy tách truy xuất/sinh, không phải latency web đồng thời.
- Raw usage: **23.083 input + 9.932 output = 33.015 token**; đủ usage cho cả 48 request, không có timeout. Server ghi 9.232 token tiền tố dùng lại ở 32 request; không coi mọi prompt đều nguội.

**Điểm proxy không phải phần trăm chính xác pháp lý.** Công thức nguồn/cụm từ/cấu trúc vẫn có thể cho điểm cao khi sai số hiệu, thiếu điều kiện hoặc suy diễn ngoài nguồn.

## Lỗi cần đọc

- **Q003/Q019:** raw kết thúc `length` tại 1.024 output token, không phục vụ bản chưa hoàn chỉnh.
- **Q016:** sai số luật `27/2014/QH12` thay vì `27/2023/QH15`, thiếu điều kiện nhà ở có sẵn; proxy vẫn 90/100.
- **Q017:** suy diễn thuê đơn vị xây dựng bị loại khỏi trường hợp trực tiếp đầu tư; nguồn ngắn không chứng minh điều đó. Có metadata thừa trong đáp án.
- **Q026:** thiếu mức 70% trước bàn giao, mức 50% cho bên bán có vốn đầu tư nước ngoài và điều kiện tiến độ.
- **Q037/Q039:** thiếu nội dung hoặc trích dẫn nguồn S2; giữ là bản một phần.
- **Q045:** câu có ngày 10/11/2026 nhưng mẫu “còn hiệu lực không” bị hiểu thành hiện nay, dẫn tới gate làm rõ. Không sửa câu hỏi hay gate giữa benchmark.
- **Q047:** nhánh S1 thiếu các mức 30%/70%/95% và điều kiện tiến độ trong nguồn. PASS kiểm soát giả định không chứng minh đầy đủ nội dung.

Các trường hợp khác và hạn chế của bộ đếm phần nguồn nằm trong [case_notes.md](case_notes.md). Các cột đánh giá của người duyệt trong CSV vẫn để trống.

## Điều kiện thực thi

Cửa sổ đo từ **10:39:46 đến 11:19:01 UTC**, tức **17:39:46–18:19:01 giờ Việt Nam**, ngày 26/11/2026, khoảng **39 phút 15 giây**. `pmset` không báo sự kiện Sleep/Wake/DarkWake trong cửa sổ này; không loại trừ ảnh hưởng tải máy hoặc lập lịch CPU. Chống ngủ tạm thời đã kết thúc; web/model vẫn khỏe, model rảnh.

Cả 22 đầu vào đóng băng trùng lượt 20/11 awake-v2. Trạng thái và nội dung được phục vụ của cả 50 câu cũng trùng lượt đó. Không có cải tiến chất lượng hay thay đổi pipeline trong lượt benchmark này; khác biệt latency chỉ là mô tả số đo, không xác định nguyên nhân.

## Tệp để kiểm tra

- [50 câu hỏi, đáp án thực và đáp án tham chiếu](answers_50.md)
- [Bảng điểm 50 câu CSV](scores_50.csv)
- [Báo cáo benchmark](benchmark_report.md)
- [Chính sách giả định và thời điểm](policy_review.md)
- [Lỗi nội dung cần đối chiếu](case_notes.md)
- [So với lượt ngày 20/11](comparison_previous.md)
