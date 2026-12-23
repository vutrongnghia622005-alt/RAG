# Các điểm cần người duyệt đối chiếu — benchmark 50 câu v2

Đã chạy đủ 50 câu. 35 câu có request model: 34 bản nháp qua kiểm cấu trúc/trích dẫn và một câu bị cắt đầu ra. Năm câu nhiều căn cứ bị cổng chặn trước model; năm câu hiệu lực và năm câu cần làm rõ cũng không gọi model. Không sửa model, prompt, dữ liệu hoặc đáp án giữa lượt v2.

## Các lỗi đã xác định

| Câu | Quan sát | Cần kiểm tra |
|---|---|---|
| benchmark50_003 | Model chạm 1.024 output token, finish_reason=length; không phục vụ raw draft | Bản ghi public chỉ có nguồn; tổng staged khoảng 188,1 giây. Không coi đây là đáp án đầy đủ. |
| benchmark50_009 | Câu trả lời chỉ nêu cấp xã/huyện/tỉnh, thiếu phần thông tin hồ sơ địa giới hành chính mà câu hỏi yêu cầu | Đối chiếu các nội dung thành lập, sáp nhập, chia, điều chỉnh đơn vị hành chính và thông tin mốc/đường địa giới trong nguồn. Có từ xuất hiện trong quote không chứng minh đã được giải thích trong claim. |
| benchmark50_026 | Bản nháp qua citation nhưng thiếu mức trần 50% mà câu hỏi yêu cầu cho bên bán là tổ chức kinh tế có vốn đầu tư nước ngoài | Cần đối chiếu toàn bộ điều kiện tại khoản 1 Điều 25, kể cả tiến độ xây dựng. |
| benchmark50_028 | Bản nháp ghi số hiệu không đầy đủ “Luật Kinh doanh bất động sản 2023/QH15” | Metadata nguồn là 29/2023/QH15; citation S1 hợp lệ không tự bắt lỗi số hiệu nằm trong câu diễn giải. |
| benchmark50_036–040 | Có hai nguồn parent toàn Điều và có các nhóm gold, nhưng evidence_gate vẫn trả insufficient_evidence | Câu hỏi nêu khoản 1; parent có clause=None. Cổng kiểm khoản chỉ xét trường clause của evidence nên chặn trước model. Ngay cả khi nhận biết khoản trong thành viên parent, cổng bảo thủ cho nhiều Điều còn yêu cầu xác minh nhóm căn cứ (required_groups_checked); vì vậy không chỉ là một phép so sánh cần sửa. Đây là giới hạn định tuyến/cổng hiện tại, không phải bằng chứng corpus thiếu những Điều đó. |

Q009/Q026/Q028 được phát hiện khi QA đối chiếu mẫu nội dung với nguồn. Chưa chấm chuyên môn toàn bộ 50 câu; danh sách trên không khẳng định đã tìm mọi lỗi.

## Cách đọc điểm

- Điểm trung bình **89,0/100 của 40 câu có đáp án** là proxy tự động, không phải 89% đúng pháp lý.
- 40/40 câu có đủ nhóm gold trong nguồn đã chọn không có nghĩa model đã dùng đủ hoặc giải thích đúng. Dẫn một parent toàn Điều cũng không chứng minh đã nêu hết các khoản.
- 34/40 câu có đáp án được phục vụ dưới dạng bản nháp qua cấu trúc; không coi cả 34 đáp án đã được duyệt nội dung. 10 câu âm tính được chấm riêng để không làm tăng giả tỷ lệ trả lời đúng.
- CSV giữ nguyên câu hỏi, gold answer, model_answer được phục vụ, nguồn, token/thời gian và các cột người duyệt trống. Raw draft bị loại chỉ nằm trong generation_debug.jsonl.

## Phạm vi đo

Cùng corpus 6.405 chunk, cùng bộ 50 câu và model local; không dùng cache đáp án. Các ngày hiệu lực trong câu hỏi vẫn giữ nguyên như bộ dữ liệu, không đổi thành ngày chạy. Giai đoạn truy xuất và sinh được tách để vừa RAM. Thời gian staged không phải phép đo web phục vụ đồng thời, và model có thể tái dùng KV prompt trong cùng server; không xóa KV trước từng câu.

Thời gian sinh được đối chiếu lại từ generation_request_total, gồm cả request thất bại. Có 35 mẫu thời gian theo câu có gọi model, không phải 50 mẫu và không phải số lượt vật lý ở mọi lần chạy. Bản báo cáo ban đầu giữ trong report_original; timing_correction.json ghi thay đổi. Đáp án, nguồn và điểm không thay đổi bởi đối chiếu thời gian.

Lượt v1 lỗi công cụ ghi log có một request đã hoàn tất ở server nhưng không lưu được đáp án. Lượt đó giữ riêng, không tính vào kết quả 50 câu v2; tổng số request của cả công việc gồm 35 request v2 và một request v1. Không gọi dịch vụ inference trả phí.
