# Ghi nhận nội dung và lỗi trong lượt chạy v17

Đối chiếu của AI theo corpus và log; không phải điểm nội dung do người duyệt pháp lý. Không sửa pipeline hoặc đáp án giữa lượt chạy.

- **Q003:** truy xuất đúng khoản phân loại đất nhưng request bị cắt tại 1.024 output token (`response_incomplete`). Không phục vụ phần raw như một câu trả lời hợp lệ. Lỗi và thời gian thực được giữ nguyên, không gọi lại trong cùng checkpoint.
- **Q009:** bản nháp hiện tại đã nêu đủ ba cấp hành chính và phần hồ sơ về thành lập, nhập, chia, điều chỉnh, mốc và đường địa giới. Đây là phần từng bị bỏ sót ở lượt detailed ngày 19/11; không suy ra mọi câu khác đều đầy đủ từ cải thiện này.
- **Q045:** câu hỏi có ngày 10/11/2026 rõ ràng nhưng mẫu “còn hiệu lực không” bị hiểu thành hiện nay. Gate trả `needs_clarification` thay vì nhãn lịch sử `temporal_verification_required`; không gọi model. Đây là hạn chế xử lý thời điểm, khác với năm câu phục hồi theo giả định có chủ ý.
