# Ghi nhận nội dung và lỗi — lượt giữ máy thức

Đối chiếu của AI theo corpus/log, không phải điểm nội dung do người duyệt pháp lý. Không sửa pipeline giữa lượt chạy.

- **Q003 và Q019:** request bị cắt tại 1.024 output token (`response_incomplete`), không phục vụ raw chưa hoàn chỉnh. Lỗi lặp lại trong lượt giữ máy thức; giữ riêng với timeout do ngủ máy ở lượt trước.
- **Q009:** đã nêu đủ các cấp hành chính và phần hồ sơ về thành lập, nhập, chia, điều chỉnh, mốc và đường địa giới; phần này từng thiếu trong lượt detailed ngày 19/11.
- **Q045:** có ngày 10/11/2026 rõ ràng nhưng mẫu “còn hiệu lực không” bị hiểu thành hiện nay, tạo mâu thuẫn ngày và gate `needs_clarification`. Đây là hạn chế xử lý thời điểm, không phải thay đổi có chủ ý cho năm câu giả định.

- **Q026:** chỉ trả lời mức 30% cho lần thanh toán đầu. Thiếu mức 70% trước bàn giao, mức 50% cho bên bán có vốn đầu tư nước ngoài và điều kiện tiến độ xây dựng trong nguồn. Các mức trước bàn giao/FDI được câu hỏi yêu cầu rõ; qua kiểm trích dẫn không đồng nghĩa đủ nội dung.

- **Điều kiện đo cache:** không dùng cache đáp án hoặc vector truy vấn của ứng dụng. llama.cpp vẫn tái sử dụng KV của tiền tố prompt chung giữa các câu; không coi đây là phép đo mọi prompt ở trạng thái nguội. Số token/usage giữ đúng phản hồi server.

- **Q037:** model ghép nội dung của hai khoản nhưng chỉ dẫn S1; thiếu S2 cho giới hạn sở hữu nhà ở của người nước ngoài. Pipeline trả `partial_review`, chưa có bản tổng hợp hợp lệ. Không tự thêm trích dẫn hoặc đổi thành câu thành công trong benchmark.
