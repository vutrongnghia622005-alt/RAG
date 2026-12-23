# Nội dung gói benchmark local ngày 26/11/2026

Gói lưu các kết quả mới, nguồn đầu vào đóng băng, mã runner/pipeline được ghi hash, log, snapshot code và báo cáo kiểm chứng. Mở `data/reports/legal_benchmark_50_20261126_local_v17/answers_50.md` hoặc `result_overview.md` để đọc.

Đây là checkpoint bằng chứng benchmark, không phải bộ triển khai offline hoàn chỉnh. GGUF 2,74 GB, Docker images, Hugging Face cache và PDF/DOC gốc vẫn là phụ thuộc bên ngoài; phiên bản/hash được ghi trong model/corpus manifests. Không đóng gói `.env`, khóa API hoặc thư mục `checkpoints/private`.

`package_manifest.json` ghi SHA-256 và kích thước từng thành viên khác trong archive. Manifest không tự chứa hash của chính nó. QA receipt đặt ngoài archive để tránh tự tham chiếu. `task_contract_snapshot.json` là ảnh quản trị bất biến tại bước trình nghiệm thu; `task.json` vẫn thay đổi trạng thái nên không được đóng gói.

QA PASS và quyết định APPROVE chỉ xác nhận thực thi/đo lường/bàn giao. Các sai sót nội dung vẫn được giữ nguyên, không có nghiệm thu pháp lý hoặc điểm nội dung do người duyệt.
