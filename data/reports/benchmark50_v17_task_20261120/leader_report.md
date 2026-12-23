# Bàn giao benchmark 50 câu v17

Đã chạy đầy đủ 50 câu bằng model Qwen cục bộ và hoàn thành báo cáo đọc đáp án, CSV điểm, phân tích chính sách, so sánh lần trước và ghi nhận lỗi. Lượt giữ máy thức thực hiện 48 request, có 41 bản nháp, 2 bản một phần, 2 lỗi cắt đầu ra, 5 gate chặn và không có timeout. Dữ liệu, nhãn, code product và model giữ nguyên; chỉ sửa phép đo thời gian lỗi của runner trước khi đóng băng, cùng tài liệu đánh giá.

QA độc lập PASS cho tính toàn vẹn phép đo, 50 dòng điểm, 48 raw response/context và usage 33.015 token. Không nghiệm thu chất lượng pháp lý: còn sai số luật, thiếu điều kiện, thiếu trích dẫn và hạn chế suy luận đã ghi trong final_qa.md/case_notes.md. Điểm proxy nhóm có đáp án 93,75/100 không phải 93,75% chính xác.

Lượt đầu bị ngủ máy được lưu riêng, với 18 câu timeout và usage thiếu; không trộn kết quả vào lượt mới. Chống ngủ tạm thời đã kết thúc cùng wrapper. Web/model được giữ chạy và đã xác nhận model rảnh sau benchmark. Không có gọi dịch vụ trả phí hoặc đổi thiết lập nguồn điện lâu dài.

Task contract được chụp tại thời điểm chuẩn bị đóng gói; task.json sống được cập nhật DONE sau biên nhận kiểm gói độc lập. Director phê duyệt phép đo trong phạm vi, không phê duyệt mọi câu trả lời. Gói không chứa corpus/PDF/weights lớn; cần bộ dữ liệu và model hiện có theo các hash/manifest đã ghi để chạy lại.
