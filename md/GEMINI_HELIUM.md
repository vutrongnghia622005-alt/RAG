# Gemini Helium cho Địa Luật

Web và terminal dùng model `gemini-helium` qua endpoint chính thức của Google `https://generativelanguage.googleapis.com/v1beta/openai/chat/completions`. Client nằm tại `src/generation/gemini_client.py`, dùng lại transport streaming HTTPX và giao diện JSON của pipeline.

Cả lượt chọn công cụ của agent và lượt tổng hợp/sửa câu trả lời đều sử dụng Gemini Helium. Truy xuất, đọc toàn Điều, embedding và kiểm tra trích dẫn chạy trên máy với corpus hiện có.

## Chạy web

Tạo API key trong [Google AI Studio](https://aistudio.google.com/apikey), rồi chạy tại thư mục gốc.

```bash
bash scripts/gemini_rag.sh web
```

Lệnh hỏi khóa bằng ô nhập ẩn trong Terminal. Khóa được truyền vào môi trường container qua `GEMINI_API_KEY`. Có thể đặt biến này sẵn trong môi trường backend. Khóa không nằm trong URL, mã nguồn hay JavaScript của trình duyệt.

Mở `http://127.0.0.1:8765`. Nhãn trạng thái hiển thị Gemini Helium Agent và Google. Khi chưa có khóa, web vẫn đọc được căn cứ và hiển thị hướng dẫn cấu hình khi cần sinh câu trả lời.

Google áp dụng quota và mức phí theo tài khoản. Kiểm tra hạn mức của project trong AI Studio trước khi chạy nhiều câu hỏi. Câu hỏi công khai và các đoạn luật được gửi tới Google khi bật soạn trả lời. Danh sách `KIMI_APPROVED_SHA256` vẫn có hiệu lực nếu operator đã cấu hình.

## Terminal

Khi cần tạm chạy Qwen local, dùng `bash scripts/qwen_local_web.sh start`. Web local dùng container riêng và chỉ kết nối mạng Docker nội bộ. Container Gemini cũ được dừng nguyên trạng; không đọc hoặc sao chép khóa từ môi trường Docker. `bash scripts/qwen_local_web.sh gemini` chuyển lại container Gemini đã có. Quota Google vẫn giữ nguyên khi chuyển chế độ. Chế độ Qwen dùng pipeline cục bộ hiện có, không phải vòng chọn công cụ Gemini.

```bash
bash scripts/gemini_rag.sh chat
bash scripts/gemini_rag.sh ask 'Giải thích khoản 1 Điều 29 Luật Đất đai 2024'
```

Terminal giữ cơ chế chỉ gửi các câu có SHA-256 được operator duyệt. Đặt `KIMI_APPROVED_SHA256` cho câu công khai đã duyệt trước khi chạy `ask` hoặc `chat`. Web cho câu công khai khi không có allowlist. Chức năng đối chiếu hợp đồng tiếp tục tra nguồn local.

## Hợp đồng tích hợp

- Provider mặc định của web và terminal là `DIALUAT_GENERATION_PROVIDER=gemini`.
- Model được cố định là `gemini-helium`. Client từ chối `GEMINI_MODEL` khác.
- Web và terminal dùng API gốc Google `streamGenerateContent` theo mặc định. `GEMINI_API_FORMAT=openai` chọn giao thức tương thích cũ để đối chứng; không tự chuyển giao thức trong một lượt sinh. Cả hai đều dùng cùng model, provider và khóa Gemini.
- API gốc gửi khóa trong header `x-goog-api-key`; chuyển `systemInstruction`, `thinkingLevel` và `responseJsonSchema` từ giao diện nội bộ. Nội dung có cờ `thought` và chữ ký suy luận không được đưa ra giao diện. Lượt trả lời chưa có `STOP` hoặc đã bị cắt vẫn bị từ chối như luồng cũ. Token suy luận được cộng vào thống kê đầu ra.
- Agent bật khi `DIALUAT_AGENTIC=1`. Dùng `DIALUAT_AGENTIC=0` để đo luồng một lượt.
- Streaming, hủy tác vụ, JSON mode, số token và kiểm trích dẫn sử dụng giao diện hiện có.
- Lượt tổng hợp Gemini dùng JSON Schema với `citation_id` và `quote_id`. Backend lấy nguyên văn từ các span khoản đã xác minh rồi chạy lại bộ kiểm tra trích dẫn. ID lạ, dẫn sai khoản hoặc thiếu khoản vẫn bị từ chối. Model chỉ chọn mã trích dẫn, không phải tự chép lại văn bản OCR.
- Backend dùng reasoning effort `minimal` cho bước chọn công cụ, `low` cho câu đơn giản và `high` cho phân tích tình huống hoặc tổng hợp phức tạp. Ngân sách đầu ra giữ theo độ phức tạp và giới hạn đóng gói nguồn của pipeline.
- Lượt phức tạp dành 24.576 token dự phòng suy luận bên cạnh ngân sách đầu ra. Khi đầu ra là 8.192 token, tổng `max_tokens` là 32.768. Đây là ngân sách tối đa, không phải số token thực dùng hoặc cam kết độ trễ.
- Một số khóa kết quả như `kimi_status`, mã lỗi `kimi_http_*` và biến cấu hình `KIMI_*` được giữ để tương thích các caller và benchmark. Provider thực được thể hiện bằng `generation_provider`, `provider.provider` và `model`.
- Các thí nghiệm Kimi cũ dùng `scripts/kimi_rag.sh` và `compose.kimi.yaml`, với `DIALUAT_GENERATION_PROVIDER=kimi` tường minh. Điểm benchmark cũ thuộc mô hình và cấu hình được ghi trong lần chạy đó.

`provider.connection=configured` chỉ xác nhận backend đã nhận khóa. `authenticated` được đặt khi model trả xong một lượt sinh hợp lệ. Các lỗi 400/401/403, 404, 429 và 504 hiển thị hướng dẫn tương ứng cho Gemini.

Khi Google trả HTTP 502/503/504 trước khi bắt đầu stream, client thử lại tối đa hai lần trên cùng model và cùng nội dung yêu cầu. Thời gian đợi tăng từ khoảng 1 lên 2 giây, kèm jitter tối đa 0,25 giây. Nút dừng vẫn hủy được trong lúc đợi. Backend ghi số lần thử lại vào `timing.provider_retries`. Lỗi khóa/quyền và phản hồi đã bắt đầu nhưng bị cắt không được gửi lại tự động. Nếu dịch vụ vẫn lỗi sau ba lần gửi, web báo lỗi cụ thể và giữ căn cứ đã tìm được.

Với HTTP 429, client đọc `Retry-After`, `RetryInfo` và các vi phạm quota khi Google cung cấp. Hạn mức theo phút hoặc thời gian thử lại rõ ràng không quá 60 giây được chờ và thử lại một lần, trong tổng ngân sách tối đa ba request. Nút dừng vẫn hoạt động trong lúc chờ. Hết quota ngày, quota bằng 0 hoặc thời gian chờ dài hơn không được thử lại tự động.

Trạng thái quota được giữ trong client thường trú: gửi lại câu hỏi trong thời gian bị chặn không tạo thêm request tới Google. Nếu API không nêu loại quota hay thời điểm phục hồi, backend dùng khoảng nghỉ cục bộ 60 giây để hạn chế gửi lặp; đây không phải cam kết quota phục hồi sau 60 giây. Hạn mức ngày tuân thủ thời gian Google đề nghị; nếu thiếu thời gian thì tạm chặn một giờ. Quota bằng 0 luôn tạm chặn ít nhất một giờ. Khởi động lại backend xóa trạng thái cục bộ này nhưng không thay đổi quota trên Google.

Endpoint tương thích OpenAI khi dùng streaming có thể trả lỗi RPC trong một mảng JSON, còn endpoint Gemini gốc trả một object. Parser xử lý cả hai dạng, gom các vi phạm quota và dùng thời gian đợi dài nhất. Không bỏ qua quota ngày khi phản hồi đồng thời có quota phút. Khi có `RetryInfo`, kết quả trả `provider_retry_after_seconds` và `retry_at` để web hiển thị thời điểm Google đề nghị thử lại theo giờ thiết bị; đó không phải cam kết dịch vụ sẽ thành công tại thời điểm này.

Web và `/api/v1/health` trả `rate_limit` gồm loại quota, thời gian chờ cục bộ và trạng thái chặn. Không trả thông báo thô, project ID hoặc khóa API từ Google. Khi lỗi 429, web giữ các căn cứ và dẫn tới [trang hạn mức AI Studio](https://aistudio.google.com/rate-limit). Không tự chuyển model, nhà cung cấp hay bật thanh toán. Quota áp dụng theo project, không theo từng API key; xem [tài liệu Google](https://ai.google.dev/gemini-api/docs/rate-limits).

## Kiểm thử

`tests/test_gemini.py` kiểm endpoint Google, cách gửi khóa, model ID, JSON mode, streaming, usage, loại bỏ nội dung suy nghĩ nội bộ, lỗi HTTP, phản hồi bị cắt và toàn luồng lập kế hoạch/tổng hợp trên corpus thật bằng API giả lập. Các test không dùng khóa thật hoặc gọi API tính phí. Kiểm thử giả lập chưa chứng minh model khả dụng với tài khoản Google của người chạy hoặc chất lượng suy luận thực tế.

Ngày 29/12/2026, bộ kiểm thử đạt 232/232 test. Web local đã khởi động với provider `gemini`, model `gemini-helium`, agent bật và tìm kiếm ngữ nghĩa sẵn sàng. Backend chưa nhận `GEMINI_API_KEY`, nên trạng thái kết nối là `missing_key` và chưa chạy inference thật với Google.

Ngày 30/12/2026, đã tái hiện HTTP 503 khi hỏi Điều 12 Luật Nhà ở. Client được bổ sung thử lại có giới hạn. Lượt tiếp theo vượt qua lỗi dịch vụ nhưng bị từ chối do kiểm tra trích dẫn. Sau khi chuyển lượt tổng hợp sang JSON Schema chọn `quote_id`, cùng câu hỏi đã trả đủ 7 khoản và vượt qua kiểm tra trích dẫn trong khoảng 131,7 giây, gồm 3 request. Lượt lập kế hoạch chiếm khoảng 92,6 giây. Không phát sinh lượt sửa trích dẫn trong lần thành công này. Đây là một câu kiểm thử thực tế, chưa phải benchmark chất lượng hoặc độ trễ của toàn bộ agent.

## Tài liệu Google

[Gemini Helium](https://ai.google.dev/gemini-api/docs/models/gemini-helium), [OpenAI compatibility](https://ai.google.dev/gemini-api/docs/openai).
