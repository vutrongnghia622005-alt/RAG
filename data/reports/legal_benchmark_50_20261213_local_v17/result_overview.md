# Kết quả benchmark 50 câu — ngày 13/12/2026

Đã chạy mới đủ **50/50 câu**, dùng **48 request Qwen local** trên 6.405 chunk được chấp nhận và 6.415 vector EmbeddingGemma2 thuộc 13 văn bản. Không gọi cloud hoặc dịch vụ trả phí. Đây là bộ chẩn đoán phát triển đã dùng trước đó, không phải TEST chưa từng quan sát.

| Kết quả | Số câu |
|---|---:|
| Có bản nháp qua kiểm cấu trúc/trích dẫn | 41 |
| Chỉ có bản trả lời một phần | 2 |
| Đầu ra bị cắt, chưa có bản nháp hợp lệ | 2 |
| Bị chặn về hiệu lực hoặc thời điểm | 5 |

Trong 41 bản nháp có 36 câu thuộc nhóm 40 câu có đáp án chuẩn và 5 câu trả lời theo giả định. Kiểm cấu trúc không chứng minh đầy đủ nội dung hoặc chính xác pháp lý. Q003/Q019 bị cắt tại 1.024 output token; Q037/Q039 chỉ có bản một phần. Năm trường hợp chặn gồm bốn gate hiệu lực và Q045 bị lỗi hiểu thời điểm nên yêu cầu làm rõ.

## Điểm, token và thời gian

- Chọn đủ nhóm nguồn tham chiếu cho **40/40** câu có đáp án. Bao phủ nguồn được chọn không chứng minh đã giải thích hết các khoản.
- Điểm proxy nhóm có đáp án: **93.75/100**. Điểm lịch sử cả 50 câu: **83.00/100**.
- Năm nhãn lịch sử cần làm rõ hiện được trả lời theo giả định: **5/5** qua kiểm soát luồng/nguồn, chưa có gold nội dung mới hoặc điểm của người duyệt. Giữ nguyên nhãn và điểm lịch sử; điểm 0 của nhóm này không tự động nghĩa là sai nội dung.
- Raw usage đối chiếu đủ 48 request: **23.083 input + 9.932 output = 33.015 token**. Có 46 raw `stop`, hai `length`, **không timeout hoặc thiếu usage**.
- Trung vị truy xuất: **0.0200 giây**, p95 **0.0573 giây**, n=50. Nhiều câu chỉ rõ Điều/Khoản, không suy rộng thành tốc độ mọi truy vấn ngữ nghĩa.
- Trung vị sinh: **47.065 giây**, p95 **143.63 giây**, n=45 câu có gọi model. Tính tổng các request của mỗi câu và giữ cả thời gian request lỗi.
- Trung vị tổng staged: **44.80 giây**, p95 **141.74 giây**, n=50. Truy xuất/sinh được chạy tách giai đoạn, không phải latency web đồng thời.

**Điểm proxy không phải phần trăm chính xác pháp lý.** Công thức nguồn/cụm từ/cấu trúc vẫn có thể chấm cao khi sai số hiệu, thiếu điều kiện hoặc suy diễn ngoài nguồn. Các cột người duyệt trong CSV vẫn để trống.

## So với lượt 26/11

Cả 22 đầu vào đóng băng, trạng thái và nội dung được phục vụ của 50 câu đều trùng lượt trước. Có 48 raw response ID mới, duy nhất, không trùng lượt trước. Đây là lần thực thi mới, không phải sao chép đáp án cũ.

Trung vị sinh tăng từ **36.59** lên **47.065 giây**. Không thay code/model hoặc chính sách; tải máy/lập lịch CPU chưa được kiểm soát thành thí nghiệm nên không xác định nguyên nhân bằng phép so này. Không tuyên bố cải thiện chất lượng hoặc tốc độ.

Cache đáp án và vector truy vấn của ứng dụng đã tắt. Server vẫn báo tái sử dụng **9.232 token tiền tố ở 32 request**, nên không gọi đây là phép đo mọi prompt ở trạng thái nguội. Không loại các token này khỏi usage server.

## Lỗi nội dung còn lại

- **Q016:** sai số luật, thiếu điều kiện nhà ở có sẵn; vẫn nhận 90 điểm proxy.
- **Q017:** suy diễn thuê đơn vị xây dựng bị loại khỏi trường hợp trực tiếp đầu tư; nguồn không chứng minh sự loại trừ đó. Có metadata thừa trong bản nháp.
- **Q026:** thiếu mức 70% trước bàn giao, mức 50% cho bên bán có vốn đầu tư nước ngoài và điều kiện tiến độ.
- **Q037/Q039:** thiếu nội dung/trích dẫn từ S2, giữ là bản một phần.
- **Q045:** có ngày 10/11/2026 nhưng mẫu “còn hiệu lực không” bị hiểu thành hiện nay; giữ lỗi gate, không sửa câu hỏi giữa benchmark.
- **Q047 S1:** thiếu các mức 30%/70%/95% và điều kiện tiến độ trong nguồn; PASS kiểm soát giả định không chứng minh đáp án đầy đủ.

Xem [case_notes.md](case_notes.md) để đọc các hạn chế khác. Đây là ghi nhận AI theo nguồn, chưa phải rà nội dung pháp lý toàn diện hoặc xác minh hiệu lực hiện hành.

## Điều kiện thực thi

Cửa sổ chạy từ **16:31:52 đến 17:21:25 giờ Việt Nam ngày 13/12/2026**, khoảng **49.55 phút**. Log `pmset` không báo Sleep/Wake/DarkWake trong cửa sổ này; điều đó không loại trừ ảnh hưởng tải máy. Chống ngủ tạm thời đã kết thúc; web/model được giữ chạy và đã kiểm health/slot sau lượt chạy.

## Tệp để kiểm tra

- [50 câu, đáp án thực và đáp án tham chiếu](answers_50.md)
- [Bảng điểm CSV](scores_50.csv)
- [Báo cáo benchmark](benchmark_report.md)
- [Chính sách giả định và thời điểm](policy_review.md)
- [Lỗi nội dung](case_notes.md)
- [So với lượt trước](comparison_previous.md)
