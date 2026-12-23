# Worker report — giao diện tích hợp ZIP

Task: `zip_integration_20261119`. Ngày 19/11/2026. Phạm vi chỉnh sửa: `src/web/index.html`, `src/web/app.js`, `src/web/styles.css`.

## Đã thực hiện

- Giao diện tiếng Việt gồm Hỏi đáp, Kho luật, Đối chiếu hợp đồng và Benchmark. Bố cục responsive dùng màu teal/navy, font hệ thống, không có dependency frontend, CDN hoặc font bên ngoài.
- Form hỏi đáp gửi câu hỏi, lựa chọn sinh bản nháp và ngày áp dụng qua API cùng origin. Form hợp đồng mặc định chỉ tra cứu nguồn. Giới hạn biểu mẫu khớp API: câu hỏi 5–12.000 ký tự, nội dung hợp đồng tối đa 24.000, tiêu đề 200.
- Job polling mỗi 1,5 giây, giữ hiển thị tiến trình thật và không có deadline 60 giây ở frontend. Khi tạm mất kết nối, giao diện giữ tác vụ và thử đọc lại thay vì gửi thêm request sinh.
- Chỉ render `review_draft` khi `status=needs_human_review`. Với `partial_review`, chỉ hiển thị `review_parts[].text` đã được service kiểm và gắn nhãn chưa đầy đủ. Không render raw draft lỗi, diagnostics hoặc mệnh đề chưa qua cổng.
- Mỗi nguồn có Điều/Khoản, nội dung đầy đủ trong phần mở rộng và liên kết tệp/trang qua `/api/v1/sources/{file_id}#page=N`. Kho luật có bộ lọc văn bản, Điều, Khoản, từ khóa và phân trang; màu giúp phân biệt chunk. Nhãn chấp nhận chữ/ranh giới không được trình bày thành hiệu lực pháp lý đã xác minh.
- Đối chiếu hợp đồng hiển thị từng đoạn nguyên văn cùng kết quả và nguồn để đọc lại, không có nhãn an toàn/rủi ro giả lập.
- Benchmark hiển thị báo cáo lịch sử dạng text và kết quả thật từng câu, có lọc trạng thái. Không khởi chạy benchmark mới hoặc suy ra thứ hạng model từ báo cáo cũ.
- Health hiển thị provider/model cấu hình hiện tại và ghi rõ `connection=not_checked` là chưa kiểm tra kết nối mô hình.
- Mọi nội dung người dùng, model, nguồn và báo cáo được gắn bằng DOM `textContent`; không dùng `innerHTML`, `insertAdjacentHTML` hoặc URL lấy trực tiếp từ nội dung người dùng.

## Kiểm tra đã chạy

- `node --check src/web/app.js`: PASS cú pháp.
- Kiểm HTML bằng Python `HTMLParser`: 51 ID duy nhất, các label trỏ đúng input, 40 tham chiếu ID literal trong JS đều tồn tại, tài nguyên JS/CSS cùng origin; không có API chèn HTML động: PASS.
- File tĩnh gọi `/app.js` và `/styles.css`; các API theo hợp đồng Leader cung cấp.

## Chưa kiểm tra

Worker không gọi model và không tự chạy browser; Leader thực hiện headless Chrome/CDP trên server `http://127.0.0.1:8765` cùng QA độc lập. Kiểm tra cú pháp/DOM không thay thế kiểm thử trình duyệt hoặc nghiệm thu nội dung pháp lý.

Trạng thái bàn giao: READY_FOR_QA. Ba file UI đã ổn định để Leader kiểm thử.
