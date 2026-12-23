# Kết quả chính — benchmark 50 câu, lượt giữ máy thức

Đã xử lý đủ **50/50 câu**, thực hiện **48 request Qwen cục bộ** trên pipeline v17. Không dùng cache đáp án hoặc vector truy vấn; llama.cpp có tái sử dụng KV của tiền tố prompt chung, nên đây không phải phép đo mọi prompt nguội. Không gọi dịch vụ trả phí hoặc đưa gold vào prompt/cổng.

| Kết quả | Số câu |
|---|---:|
| Có bản nháp qua kiểm cấu trúc/nguồn | 41 |
| Chỉ có bản trả lời một phần | 2 |
| Đầu ra bị cắt, chưa có bản nháp hợp lệ | 2 |
| Bị chặn về hiệu lực hoặc thời điểm | 5 |

Trong 41 bản nháp có 36 câu thuộc nhóm 40 câu có đáp án chuẩn và 5 câu trả lời theo giả định mới. Hai bản một phần là Q037/Q039; hai lỗi cắt tại 1.024 output token là Q003/Q019. Năm câu mơ hồ Q046–050 đều qua kiểm soát luồng giả định; chưa có điểm nội dung mới do người duyệt cho nhóm này.

## Điểm và thời gian

- Tìm đủ các nhóm nguồn tham chiếu: **40/40** câu có đáp án. Đây là bao phủ nguồn đã chọn, không chứng minh đã giải thích hết mọi khoản.
- Điểm proxy trung bình nhóm có đáp án: **93.75/100**. Điểm lịch sử trên cả 50 câu: **83.00/100**.
- Cả 50 vẫn dùng nhãn gold cũ. Năm câu có nhãn cần làm rõ nay được phép trả lời theo giả định, nên điểm lịch sử 0 không phải tự động là trả lời sai. Xem `policy_review.md`.
- Thời gian sinh theo câu có gọi model: trung vị **36.60 giây**, p95 **110.65 giây**; gồm cả lỗi và tổng các request của mỗi câu.
- Usage đã đối chiếu: **23,083 input + 9,932 output = 33,015 token**, có phản hồi usage cho mọi request của lượt mới.

Không coi điểm proxy là phần trăm chính xác pháp lý. Công thức chấm nguồn, cụm từ và cấu trúc không phát hiện hết sai ý nghĩa, điều kiện hoặc số hiệu.

## Các lỗi cần đọc trước khi nghiệm thu

- **Q016:** sai số luật `27/2014/QH12` thay vì `27/2023/QH15`, thiếu điều kiện nhà ở có sẵn; vẫn được 90 điểm proxy.
- **Q026:** chỉ nêu 30% lần đầu, thiếu 70% trước bàn giao và 50% cho trường hợp bên bán có vốn đầu tư nước ngoài, cùng điều kiện tiến độ.
- **Q037/Q039:** thiếu trích dẫn/nội dung từ S2; được giữ là bản một phần.
- **Q045:** câu có ngày 10/11/2026 nhưng mẫu “còn hiệu lực không” bị hiểu thành hiện nay, dẫn đến gate làm rõ thay vì gate hiệu lực mong đợi.
- **Q047:** nhánh S1 thiếu các mức 30%/70%/95% và phần tiến độ trong nguồn; PASS kiểm soát giả định chưa chứng minh đầy đủ nội dung.
- Bộ đếm thiếu phần nguồn trong một số câu so sánh không khớp tập citation thực. Bảng điểm dùng citation thực; không sửa public output giữa lượt chạy.

Các lỗi này cho thấy chưa thể nghiệm thu độ đầy đủ hoặc chính xác pháp lý chỉ bằng điểm proxy. Mở `case_notes.md` và đối chiếu bản nháp với đáp án tham chiếu trong `answers_50.md`.

## Điều kiện thực thi

Lượt đầu `legal_benchmark_50_20261120_v17` được giữ riêng: máy đóng nắp/ngủ làm 18 câu có timeout (21 request), thiếu usage phản hồi cho các lượt đó. Không trộn đáp án hoặc số liệu của lượt đầu vào lượt mới.

Lượt mới dùng chống ngủ tạm thời theo tiến trình. Log điện năng không có Sleep/Wake/DarkWake trong cửa sổ chạy từ 04:24:04 đến 05:02:03 UTC ngày 20/11/2026; thời gian toàn bộ cửa sổ khoảng 38 phút. Lượt mới không có timeout. Chống ngủ đã kết thúc cùng wrapper; web/model được giữ chạy và model đã rảnh. Không đổi cấu hình nguồn điện lâu dài, corpus, gold hoặc code product để cải thiện điểm.

## Tệp để kiểm tra

- [50 câu và đáp án thực](answers_50.md)
- [Bảng điểm 50 câu CSV](scores_50.csv)
- [Báo cáo benchmark đầy đủ](benchmark_report.md)
- [Chính sách giả định và thời điểm](policy_review.md)
- [Ghi nhận lỗi nội dung](case_notes.md)
- [So với lượt detailed ngày 19/11](comparison_previous.md)
