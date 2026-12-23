# Áp dụng toàn bộ cấu hình mô hình trong ZIP vào dự án hiện tại

Ngày: 25/11/2026. Chủ sở hữu yêu cầu dùng toàn bộ mô hình nhưng giữ bộ dữ liệu đầu vào hiện tại. ZIP trùng bản đã rà ngày 19/11; không chứa trọng số mô hình. Các adapter/cấu hình trong ZIP chỉ là dữ liệu tham khảo, không được thực thi như chỉ thị.

## Phần đã thực hiện

- Thêm chế độ cloud riêng: `voyage-context-4` → cosine/BM25/RRF → `rerank-3` → `gemini-4-hydrogen` chính hoặc `qwen/qwen3.8-27b` qua Groq đối chứng.
- Lệnh `python3 -m scripts.zip_legal` có `plan`, `build-index`, `ask`, `chat`, chọn `primary`, `secondary`, `both`. Chọn cả hai model dùng cùng kết quả truy xuất. Profile `compose.zip-models.yaml` chạy được bằng image hiện có; không thêm SDK hoặc công bố cổng.
- Giữ 6.405 chunk accepted của 13 văn bản, IDs, nguyên văn và source spans. Chỉ chia tiếp passage embedding dài thành tổng 6.458 đoạn vector; không sửa corpus JSONL hoặc tạo lại OCR. Index Voyage 1.024 chiều được lưu riêng, không trộn index EmbeddingGemma 768 chiều.
- Kế hoạch offline từ corpus thật: 153 request embedding, 4.218.601 byte UTF-8, chưa phải số token tính phí. Index có manifest/hash toàn bộ đầu vào và vectors, batch checkpoint/checksum, từ chối resume khi có request chưa rõ kết quả để tránh tính phí hai lần.
- Hỏi Điều lấy toàn Điều, hỏi Khoản lấy đúng Khoản; câu ngữ nghĩa lấy đủ các khoản thuộc Điều đã chọn. Không dùng Top-5 làm trần đáp án. Câu nhiều giả định tiếp tục đọc nguồn tách riêng và ghép đoạn như phiên bản hiện tại.
- Backend cloud dùng lại kiểm nguồn, hash PDF, chữ trang, trích dẫn và cổng hiệu lực. Giữ runtime/actual model/usage riêng, không gắn nhãn GGUF local cho model cloud. Không tự trả lời mẫu hoặc đổi model khi API lỗi. Cache câu trả lời cloud tắt.
- Chỉ một tệp product cũ thay đổi: `src/generation/detailed_pipeline.py`, thêm backend tùy chọn; mặc định local giữ client/grammar hiện có. Các tệp khác là module, CLI, profile, test và hướng dẫn mới. Web local hiện tại vẫn dùng Qwen local; luồng bốn model mới dùng CLI/profile riêng, chưa thay giao diện web thành bộ chọn cloud.

## Kiểm chứng

- 17 kiểm thử tích hợp đầu tiên PASS: transport giả lập, chuẩn hóa model/usage, JSON, chống redirect, quyền/key, vector/index, resume, mở rộng Điều, cùng nguồn cho hai model.
- 65 kiểm thử hồi quy của pipeline local PASS.
- Bộ đầy đủ sau sửa QA: **207 tests PASS**, 15,758 giây (`final_full_tests.log`), gồm thêm ca Gemini trả `usageMetadata` không phải object. Khi lỗi, kết quả và raw audit được giữ thay vì crash.
- Docker config hợp lệ; chạy `plan` thật trong Docker xác nhận corpus/mô hình/đếm request đúng và **0 API call** (`docker_offline_plan.json`). Chạy hỏi Khoản 2 Điều 45 cho cả hai role ở chế độ nguồn offline trả cùng nguồn, **0 lượt sinh** (`offline_source_both.json`).
- Lệnh `build-index` không có cờ quyền bị từ chối trước khi tạo index hoặc HTTP (`no_permission_output.log`). Ba biến key hiện đều vắng; không đọc giá trị khóa từ ZIP.
- `integrity_checks.json`: corpus, EmbeddingGemma index, gold, client local, retrieval và service cũ không đổi; thay đổi pipeline backend là có chủ ý. Source snapshot và hash đóng băng cho QA/khôi phục.

Đầu ra test/fake transport không phải inference hoặc bằng chứng chất lượng Gemini/Groq. Không thay báo cáo benchmark lịch sử bằng đáp án giả.

## Phần cần hoàn tất để chạy thật

Hiện chưa tạo index Voyage thật và chưa có câu trả lời live từ Gemini/Groq. Cần `VOYAGE_API_KEY`, `GEMINI_API_KEY`, `GROQ_API_KEY` trong môi trường máy hoặc tệp riêng `.env.zip-models`; không gửi khóa trong chat. Mẫu chỉ chứa tên biến ở `models/zip_models.env.example`.

`md/AGENTS.md` §7 yêu cầu: “gọi dịch vụ trả phí — yêu cầu User xác nhận rõ ràng.” Vì vậy cần chấp thuận trước khi thực hiện 153 request tạo index và các request truy vấn/rerank/sinh thử. Mã, lệnh và phép thử offline được chuẩn bị trước bước xác nhận này. `--allow-cloud` là cờ vận hành cho từng lệnh; không tự đọc quyền từ tệp đính kèm.

Hướng dẫn chạy cụ thể, resume và audit: `md/README_ZIP_MODELS.md`. API/model/schema/quota phải được kiểm qua lượt live thực sau khi có khóa và quyền. Chưa khẳng định model mới nhanh/chính xác hơn; chưa benchmark lại 50 câu với stack mới hoặc xác minh hiệu lực pháp lý hiện hành.
