# Hoàn thiện web Địa Luật — 13/12/2026

Đã hoàn thiện ứng dụng hiện có cho phạm vi chạy trên máy hiện tại theo lựa chọn của người dùng. URL: http://127.0.0.1:8765. Không tạo hosting, tài khoản hoặc dịch vụ trả phí.

## Đã thay đổi

- Bố cục desktop và điện thoại, menu bàn phím, nhãn tiếng Việt, gợi ý câu hỏi, hướng dẫn sử dụng và favicon.
- Hỏi đáp với tiến độ tác vụ thật, giữ nguyên các trạng thái chỉ có nguồn, chưa đủ căn cứ, hiệu lực chưa xác minh và bản một phần.
- Đáp án có định dạng đoạn/nhóm, mã trích dẫn mở đúng căn cứ, liên kết PDF, sao chép và tải TXT kèm nguồn/lưu ý đối chiếu.
- Tối đa 12 câu hỏi hoàn tất lưu trên trình duyệt, mở lại không gọi model, hộp xác nhận xóa riêng lịch sử ứng dụng. Không thêm hợp đồng vào lịch sử trình duyệt.
- Kho văn bản có tên dễ đọc, lựa chọn nhanh ba luật chính, lọc Điều/Khoản/từ khóa, phân trang và xóa bộ lọc.
- Giữ đối chiếu hợp đồng và benchmark có sẵn; chọn benchmark mới nhất theo mặc định.
- Sửa hiển thị kết nối khi phản hồi JSON hỏng, chuẩn hóa lỗi quá hạn và chuyển focus ra khỏi menu ẩn trên điện thoại.

## Kiểm chứng

- 13 test API/dịch vụ PASS trong 4,600 giây, theo đầu ra thực thi của operator; reviewer không chạy lại. Xem api_verification.json.
- 36 tình huống Chrome PASS ở accepted_verification/browser_qa.json, không có lỗi JavaScript/CSP. Bao gồm nguồn PDF thật, tìm lọc/phân trang, benchmark, lịch sử, tải TXT, mã trích dẫn, bàn phím desktop/mobile và màn hình 1440/390/320 px.
- Một request sinh thật qua giao diện dùng model legal-qwen35-4b-q4, 392 input + 69 output = 461 token, tổng 19,539 giây. Các lượt lặp kiểm giao diện đọc cache đáp án hợp lệ nên không gọi sinh mới; không coi đó là phép đo tốc độ model.
- Kiểm riêng biểu mẫu hợp đồng thật với generate=false: một phần hợp đồng, một căn cứ, không sinh model; không thêm vào lịch sử. Xem contract_browser_qa.json.
- Sao chép được kiểm bằng clipboard spy để không ghi đè clipboard máy. Tải TXT ghi vào thư mục kiểm thử. Các trạng thái partial/queue/XSS/JSON hỏng/timeout dùng fixture chỉ trong trình duyệt kiểm thử, không thay phản hồi máy chủ hoặc dữ liệu ứng dụng.
- Cả 22 hash corpus/index/model/pipeline/benchmark đầu vào vẫn trùng lượt benchmark 13/12. LegalService không thay đổi; thay đổi backend duy nhất là cho phép phục vụ favicon.svg. Không chạy lại bộ benchmark 50 câu vì không sửa truy xuất hoặc sinh đáp án.

## Giới hạn

Đây là nghiệm thu giao diện và luồng chạy local, không nghiệm thu chất lượng pháp lý. Lượt sinh thử vẫn có sai diễn giải: model liên hệ khoản 1 Điều 5 với việc cấp Giấy chứng nhận trong khi nguồn được cung cấp chỉ nêu “Đúng mục đích sử dụng đất”. Giao diện giữ cảnh báo bản nháp và nguồn gốc; không tự sửa hoặc che lỗi model. Cần tiếp tục rà nội dung khi sử dụng.

Chưa triển khai Internet hoặc kiểm tải nhiều người dùng; chưa kiểm trình duyệt Safari/Firefox. Hệ thống vẫn xử lý từng câu độc lập. Lịch sử trình duyệt không xóa nhật ký đã có trên máy chủ. Web/model được giữ chạy cho người dùng; Chrome kiểm thử riêng sẽ được dừng sau khi hoàn tất QA.
