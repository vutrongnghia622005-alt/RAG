# QA độc lập — benchmark 50

Ngày 10/11/2026. Reviewer: agent `local_rag_qa`, độc lập với Worker soạn bộ tham chiếu và mã benchmark.

**PASS gói benchmark kỹ thuật và bảng điểm.** Đối chiếu độc lập đủ 50 câu/đáp án theo phạm vi chữ nguồn, 50 gold citations và 6 nguồn ứng viên với offsets, chữ dựng lại và SHA của 6 PDF. Không đọc ảnh PDF từng dòng và không xác minh hiệu lực hiện hành.

50 kết quả truy xuất mới, 50 kết quả cổng/đầu ra và 50 dòng CSV điểm đúng thứ tự, ID không trùng. Hit@5 40/40 và Recall@20 100% cho nhóm có đáp án; đủ mọi nhóm Top-5 37/40. Có đúng 35 request sinh và 35 phản hồi raw; 11 bản nháp qua cấu trúc, 24 fallback do quote, 15 câu cổng chặn có 0 request. Gold không được dùng mở cổng hoặc đưa vào prompt.

Frozen input/code/corpus/model-manifest hashes và checksum checkpoint khớp. Mã đã có regression ngăn resume ghi lại checksum cho kết quả hoàn tất bị sửa. 35 kiểm thử mã đạt trong phiên, gồm kiểm số trong cụm từ, checkpoint và ghép điểm theo hash.

Ledger AI có 50 bản ghi, hash từng câu trả lời khớp. Bảng ghép giữ nguyên điểm tự động và các trường người duyệt trống. Điểm AI nội dung được phục vụ 1,1/4 trên 40 câu có đáp án; raw diagnostic 3,7714/4 trên 35 phản hồi. Mười câu âm tính được chấm điều khiển riêng. Quote không được dùng tự bù nội dung bị thiếu trong claim.

**NOT_VERIFIED:** phê duyệt chuyên môn pháp lý của người, hiệu lực Điều/Khoản và chất lượng TEST độc lập. Đây là phép chẩn đoán phát triển có nhiều câu chỉ rõ đơn vị pháp lý.
