# Gói kết quả benchmark local ngày 13/12/2026

Gói nhỏ chứa đầu ra mới của 50 câu, log, raw request/debug, CSV, bản đọc, báo cáo QA, hợp đồng bất biến và snapshot 13 tệp code. Mở result_overview.md hoặc answers_50.md trong thư mục legal_benchmark_50_20261213_local_v17.

Đây là gói bằng chứng kết quả, không phải bản sao toàn bộ dự án hoặc bộ triển khai offline. 22 đầu vào hiện hành (corpus/index/model manifest/code) được ghi hash trong freeze_hashes.json và được QA đối chiếu trực tiếp. Các tệp này không được đóng gói lại để tránh trùng khoảng 49 MB; một phần code có trong source_snapshot.tar.gz. PDF/DOC gốc, GGUF, Docker images và Hugging Face cache cũng là phụ thuộc bên ngoài.

package_manifest.json ghi hash và kích thước mọi thành viên khác; không tự chứa hash chính nó. QA receipt đặt ngoài archive. task_contract_snapshot.json được đóng gói bất biến; task.json là trạng thái quản trị thay đổi nên bị loại. Không đóng gói .env, khóa API, thư mục private hoặc hồ sơ khách hàng.

PASS của QA và APPROVE chỉ dành cho đo lường và bàn giao. Các sai sót nội dung giữ nguyên; không có nghiệm thu pháp lý hoặc điểm nội dung do người duyệt.
