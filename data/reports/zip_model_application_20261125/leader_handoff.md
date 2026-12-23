# Bàn giao mã tích hợp mô hình — 25/11/2026

Đã áp dụng đủ bốn model được chọn trong cấu hình ZIP vào chế độ CLI/Docker riêng trên corpus hiện tại. Cùng nguồn được dùng cho Gemini chính và Qwen Groq đối chứng; Voyage dùng index riêng. Corpus, index local, client/grammar local và service/web local được giữ nguyên; pipeline chi tiết chỉ thêm backend tùy chọn.

QA độc lập PASS 207 kiểm thử và các probe offline. Director phê duyệt mã/offline, không phê duyệt chất lượng model mới. Chưa tạo index Voyage thật hoặc gọi bất kỳ model cloud nào. Mẫu key không chứa giá trị; không nhập .env hoặc đáp án dự phòng trong ZIP. Cần key của ba nhà cung cấp và xác nhận gọi API trả phí theo md/AGENTS.md §7 để hoàn tất giai đoạn live.

Lệnh/khôi phục/resume/audit được ghi trong md/README_ZIP_MODELS.md. Gói nguồn có checkpoint trước sửa và các hash; không chứa PDF/corpus/vector/trọng số lớn hoặc key. Dùng dữ liệu/model/image hiện có theo manifest để chạy lại. task.json sống được cập nhật sau kiểm gói; bản hợp đồng chụp trong gói là mốc trước biên nhận độc lập. Không gọi phần đang chờ live là đã hoàn thành inference.
