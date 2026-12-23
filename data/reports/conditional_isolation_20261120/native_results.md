# Kết quả ba câu DEV thực trên v17

Bốn request Qwen cục bộ cho ba câu hỏi, không dùng cache đáp án. Trạng thái `needs_human_review` nghĩa là có bản nháp qua kiểm tra cấu trúc/nguồn, không phải chứng nhận chính xác pháp lý.

| Câu | Lượt model | Tổng thời gian | Input token | Output token |
|---|---:|---:|---:|---:|
| conflict | 2 | 43.84 giây | 675 | 124 |
| conditional | 1 | 45.59 giây | 381 | 197 |
| reasoning | 1 | 64.60 giây | 592 | 273 |

## conflict

Theo khoản 1 Điều 9 Luật Đất đai 27/2023/QH15, đất được phân nhóm ra sao?

Có nhiều cách hiểu từ thông tin câu hỏi; các nguồn dưới đây là ứng viên cần xác nhận.

Nếu bạn đang hỏi theo văn bản 31/2024/QH15, Điều 9, khoản 1: Căn cứ vào mục đích sử dụng, đất đai được phân loại bao gồm nhóm đất nông nghiệp, nhóm đất phi nông nghiệp, nhóm đất chưa sử dụng. [S1]
Nếu bạn đang hỏi theo văn bản 27/2023/QH15, Điều 9, khoản 1: Trong phạm vi này, nhà ở được ghi nhận quyền sở hữu trong Giấy chứng nhận phải là nhà ở có sẵn. [S2]

## conditional

Khoản 1 Điều 19 giới hạn số lượng nhà ở của người nước ngoài ra sao?

Có nhiều cách hiểu từ thông tin câu hỏi; các nguồn dưới đây là ứng viên cần xác nhận.

Nếu bạn đang hỏi theo văn bản 27/2023/QH15, Điều 19, khoản 1: Giả định số lượng nhà ở của người nước ngoài được giới hạn như sau: (1) Đối với tổ chức, cá nhân nước ngoài quy định tại điểm b và điểm c khoản 1 Điều 17 của văn bản này, khi mua, thuê mua, nhận tặng cho, nhận thừa kế và sở hữu nhà ở chung cư thì không quá 30% số lượng căn hộ trong một tòa nhà chung cư; (2) Khi mua, thuê mua, nhận tặng cho, nhận thừa kế và sở hữu nhà ở riêng lẻ (bao gồm nhà biệt thự, nhà ở liền kề) thì trên một khu vực có quy mô về dân số tương đương một phường chỉ được mua, thuê mua, nhận tặng cho, nhận thừa kế và sở hữu không quá 250 căn nhà. [S1]

## reasoning

Đối chiếu khoản 1 Điều 28 và khoản 1 Điều 32 Nghị định 96/2024/NĐ-CP, điểm thi tối thiểu của người xin chứng chỉ môi giới và quyền hành nghề sau khi chứng chỉ hết hạn được quy định thế nào?

Phạm vi: chỉ các nguồn đã truy xuất, không xác minh hiệu lực hiện hành.

Theo khoản 1 Điều 28 Nghị định 96/2024/NĐ-CP, bài thi đạt yêu cầu để xin chứng chỉ môi giới phải có kết quả như sau: (a) Bài thi phần kiến thức cơ sở đạt từ 70 điểm trở lên (thang điểm 100); (b) Bài thi phần kiến thức chuyên môn đạt từ 70 điểm trở lên (thang điểm 100). [S1] [S1] [S1]
Theo khoản 1 Điều 32 Nghị định 96/2024/NĐ-CP, người có chứng chỉ đã hết hạn không được phép tiếp tục hành nghề môi giới bất động sản. Quy định này áp dụng cho tất cả các trường hợp chứng chỉ hết hạn, không phân biệt lý do hết hạn hay thời gian hết hạn. [S2]

## Giới hạn quan sát

Câu conflict: nhánh 31 phân loại đất đúng ba nhóm; nhánh 27 chỉ nêu một điều kiện về nhà ở có sẵn, còn ngắn và chưa giải thích trực tiếp rằng nguồn đó không trả lời việc phân nhóm đất. Câu reasoning giữ hai ngưỡng 70/100 và việc không được tiếp tục hành nghề sau hết hạn; câu cuối về mọi lý do/thời gian hết hạn là diễn giải của model, cần người đọc kiểm tra. Mã nguồn không tự chứng minh tính đầy đủ hoặc mọi suy luận. Chưa chạy lại benchmark 50 câu; không suy ra tỷ lệ chính xác từ ba câu này.
