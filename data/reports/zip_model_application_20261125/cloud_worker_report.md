# Cloud client worker handoff — 25/11/2026

## Scope

Task `zip_model_application_20261125`: thêm riêng `src/generation/zip_cloud_client.py` và `tests/test_zip_cloud_client.py`, không sửa corpus/index/retrieval/CLI/web. ZIP không chứa trọng số và cấu hình hai LLM cloud, nên đây là adapter có điều kiện, chưa phải kết quả chạy live.

## Đã triển khai

- `CloudGeneration("primary")`: Gemini `gemini-4-hydrogen` qua endpoint Google `generateContent`, `systemInstruction`, JSON MIME/schema, temperature 0. Giữ `modelVersion` thực trả về; kiểm finish `STOP`, JSON object và không có `<think>`.
- `CloudGeneration("secondary")`: Groq `qwen/qwen3.8-27b` qua OpenAI compatible chat completions, JSON object mode và schema trong system prompt. Kiểm đúng model/finish `stop`, JSON object và không có nội dung thinking. Nội dung pháp lý/citation tiếp tục do pipeline hiện có kiểm sau khi adapter trả về.
- `post_json` chỉ cho ba provider và URL HTTPS cố định (Gemini, Groq, Voyage contextualized embedding/rerank), key env đúng provider. `RAG_ZIP_ALLOW_CLOUD=1` và key tương ứng bắt buộc trước I/O. Một request, không retry/redirect, timeout hữu hạn tối đa 600 giây, request tối đa 2 MiB, response tối đa 8 MiB, lỗi công khai chỉ là code an toàn. Không log key/body HTTP; redirect không chuyển credential sang host khác.
- `count_input_tokens` là **ước lượng bảo thủ offline** theo byte UTF-8 của messages+schema cộng overhead; `config().token_count_mode` ghi rõ đây không phải số token vendor đo. `generate` trả model identity thực, usage (Gemini `thoughts_tokens` riêng), elapsed, hash request, payload riêng cho audit; không có fallback/mô hình giả. Lỗi phản hồi giữ `raw_payload` cho audit nội bộ, riêng thông báo lỗi công khai chỉ có mã. Phần `thought:true` của Gemini không vào answer; modelVersion chỉ nhận đúng alias hoặc alias kèm hậu tố `-...`, usage nếu xuất hiện phải có số nguyên không âm.
- `config()` kiểm quyền/key trước bước lập kế hoạch sinh để thiếu cấu hình không bị ghi nhầm thành request mô hình; lỗi chỉ nêu tên biến môi trường cần thiết (`GEMINI_API_KEY`/`GROQ_API_KEY`), không nêu giá trị. `count_input_tokens()` độc lập vẫn tính offline khi thiếu quyền/key; `post_json()` kiểm lại trước I/O.

## Kiểm thử

`python3 -m unittest discover -s tests -p test_zip_cloud_client.py -v`: **6/6 PASS** bằng fake HTTPS transport. Có test thiếu quyền/key trước I/O, URL không được phép, redirect bị chặn, lỗi không lộ key, Gemini schema/finish/model/usage/thought parts, Groq JSON/model/finish/malformed và Voyage helper. **Không có request trả phí hoặc mạng thật.**

## Bàn giao/giới hạn

Root sẽ nối adapter vào lựa chọn backend CLI/pipeline và adapter Voyage vào index mới; QA độc lập kiểm toàn đường. Endpoint/model ID từ ZIP có thể không được nhà cung cấp chấp nhận; chưa xác minh live. Google `responseJsonSchema` nhận schema từ pipeline hiện có, cần thử tương thích với model thực khi người vận hành cấp quyền; nếu nhà cung cấp từ chối, adapter fail closed. Không được gọi đây là model đã chạy thật hoặc gán thứ hạng từ benchmark ZIP.
