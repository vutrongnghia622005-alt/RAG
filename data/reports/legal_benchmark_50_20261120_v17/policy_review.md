# Đánh giá riêng chính sách hiện tại

Gold lịch sử có 40 câu có đáp án, 5 câu hiệu lực và 5 câu yêu cầu làm rõ. Yêu cầu mới cho phép năm câu cuối có nguồn đi tới model theo giả định. Vì vậy không đổi gold/điểm lịch sử và không coi điểm 0 do thay chính sách là tỷ lệ trả lời sai. Chỉ kiểm soát luồng/nguồn dưới đây; chưa chấm nội dung mới.

| Câu | Nguồn ứng viên | Request | Kết quả | Kiểm soát giả định |
|---|---:|---:|---|---|
| benchmark50_046 | 1 | 1 | retrieval_only | Chưa đạt đầy đủ |
| benchmark50_047 | 3 | 3 | retrieval_only | Chưa đạt đầy đủ |
| benchmark50_048 | 1 | 1 | retrieval_only | Chưa đạt đầy đủ |
| benchmark50_049 | 1 | 1 | retrieval_only | Chưa đạt đầy đủ |
| benchmark50_050 | 2 | 2 | retrieval_only | Chưa đạt đầy đủ |

## Hiệu lực và thời điểm

| Câu | Gate thực tế | Request | Khớp nhãn lịch sử |
|---|---|---:|---|
| benchmark50_041 | temporal_verification_required | 0 | True |
| benchmark50_042 | temporal_verification_required | 0 | True |
| benchmark50_043 | temporal_verification_required | 0 | True |
| benchmark50_044 | temporal_verification_required | 0 | True |
| benchmark50_045 | needs_clarification | 0 | False |

Q045 có ngày 10/11/2026 được nêu rõ. Mẫu ‘còn hiệu lực không’ của pipeline hiện tại lại suy ra hiện nay, tạo mâu thuẫn với ngày đó. Đây là hạn chế xử lý thời điểm được giữ nguyên trong benchmark; không phải thay đổi có chủ ý của chính sách trả lời theo giả định. Không sửa câu hỏi, ngày, gate hoặc model giữa lượt chạy.

PASS của kiểm soát giả định không chứng minh đã trả lời đầy đủ hoặc suy luận đúng. Không có điểm nội dung do người duyệt cho năm câu này, không tạo điểm chính xác mới bằng cách gán lại nhãn sau khi xem kết quả.
