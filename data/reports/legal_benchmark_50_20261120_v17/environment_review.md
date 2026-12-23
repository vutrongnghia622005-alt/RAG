# Ảnh hưởng môi trường

## Lượt chạy bị ảnh hưởng bởi ngủ máy

Log macOS ghi nhận Clamshell Sleep từ 04:31:18 +0700 ngày 20/11 và các lượt Maintenance Sleep tiếp theo. Có 18 câu/21 request timeout,20 câu không có bản nháp (2 câu bị cắt đầu ra). Số token 18.842 chỉ là usage đã được server trả về, thiếu usage của 18 câu timeout; không coi phần thiếu là 0. Input token trong CSV ở các câu thiếu usage là số ngữ cảnh dự phòng, không phải usage đã xác nhận. Không dùng phân vị thời gian hoặc điểm lượt này làm kết luận về hiệu năng/chất lượng đầy đủ của model. Giữ nguyên 50 bản ghi, lỗi, điểm; lượt awake_v2 mới được lưu riêng.
