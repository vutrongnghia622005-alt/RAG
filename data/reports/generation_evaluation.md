# Bước 03 — kiểm thử cục bộ sinh câu trả lời pháp luật

> Cập nhật 10/11/2026: luồng Qwen3.5-4B GGUF CPU đã chạy thật, 28 tests kỹ thuật đạt và sáu DEV có ba bản nháp qua cấu trúc. Xem [báo cáo thực thi](local_qwen35_execution_20261110.md). Nội dung bên dưới giữ hồ sơ preflight ngày 25/10 của phương án Qwen3.8-27B cũ; số **0 request** bên dưới chỉ áp dụng mốc lịch sử đó. Nghiệm thu ngữ nghĩa và TEST v2 vẫn còn mở.

Ngày: 25/10/2026. Corpus: `legal_f64d025715f6b133`. Truy xuất mặc định: cấu hình B đã đóng băng sau DEV. Đây là bản thử trước khi có endpoint `Qwen/Qwen3.8-27B`; **không phải nghiệm thu chất lượng câu trả lời**.

## Đã kiểm tra

- CV11: bộ bằng chứng giữ nguyên chữ của chunk, đối chiếu `source_spans` với `pages_clean.jsonl`, kiểm SHA tệp nguồn, metadata lọc và liên kết PDF. Chunk trùng/chồng lấn không được tính thành căn cứ độc lập. Với 60 câu DEV ở lần chạy hiện tại, 179 nguồn được chọn sau khi câu tìm tiêu đề điều chỉ giữ một nguồn; 0 nguồn bị loại do sai chữ hoặc liên kết.
- CV12: cổng trả `answerable`, `insufficient_evidence`, `temporal_verification_required`, `needs_clarification`. Câu nhiều khoản/điểm, cả điều, thiếu nhóm nguồn hoặc cần hiệu lực chưa xác minh bị chặn. Điểm truy xuất không được dùng như kết luận đủ căn cứ.
- CV13: context có `[S1]…[S5]`, chữ nguồn đầy đủ, SHA-256 và kiểm ngân sách bằng tokenizer Qwen revision `1d4bf0f2ff6012fd82039f2fa52739d0dd7c60c0`. Smoke trên `legal_dev_001`: 356 token đầu vào, hai chunk Điều 5 khoản 1; ngưỡng thử 8.192 token gồm 768 token dành cho đầu ra. Đây là **ngưỡng thử**, không phải giới hạn endpoint đã xác minh.
- CV15 cấu trúc: mã trích dẫn lạ hoặc câu thiếu mã bị từ chối; câu bị từ chối không hiển thị nội dung. Câu qua cấu trúc vẫn mang trạng thái `needs_human_review`, vì mã đúng chưa chứng minh mệnh đề được nguồn hỗ trợ.
- Kiểm thử độc lập QA: PASS kỹ thuật cục bộ; kiểm tra sửa tệp nguồn sau lần đọc đầu, nhiều khoản, cả điều, citation sai. Không có endpoint thật trong phép thử.

## DEV preflight và kiểm tra cổng hiện tại

Phiên bản đầu dùng nhóm bằng chứng gold để mở cổng, nên kết quả **47/8/5** trong `generation_dev_preflight_frozen_20261025` chỉ là chẩn đoán có oracle. Mã hiện tại không đưa gold vào cổng; gold chỉ dùng để đối chiếu sau quyết định. SHA của gold, báo cáo DEV, kết quả B, index metadata, documents, files và pages được kiểm trước khi chạy.

Chạy `python3 -m evaluation.evaluate_legal_answers --output-dir data/reports/generation_dev_gate_exact_locator_20261025` với 60 câu DEV và retrieval B đóng băng:

| Cổng | Số câu |
|---|---:|
| `answerable` | 27 |
| `insufficient_evidence` | 28 |
| `temporal_verification_required` | 5 |

Trong 27 câu được mở: 12 câu chỉ rõ một khoản và 15 câu tìm tiêu đề điều khớp nguyên văn, có văn bản xác định. Cả 27 đều có nhóm gold trong Top-5. 24/51 câu gold `answerable` còn bị chặn, chủ yếu vì câu nhiều điều hoặc câu hỏi nội dung chung chưa có quy tắc đủ căn cứ độc lập. Bốn câu ngoài corpus bị chặn; năm câu hiệu lực bị chặn. [Kết quả từng câu](generation_dev_gate_exact_locator_20261025/answers.jsonl). Đây là **khả năng qua cổng cục bộ**, chưa phải độ đúng của câu trả lời.

## Chưa nghiệm thu

- CV11 toàn luồng Jina: sơ đồ kế hoạch dùng Jina Top-5; smoke này dùng B theo cấu hình đã đóng băng ở bước 02. Bản TEST truy xuất cũ đạt 30/34 Hit@5, dưới mục tiêu 90%; CV10 vẫn mở.
- CV14: có client khóa đúng model ID và kiểm phản hồi, nhưng **0 request thật** do chưa có endpoint. Chưa xác minh revision, engine, chế độ thinking hoặc giới hạn context của dịch vụ thật. Quyền cho vài request smoke/DEV đã được User cấp khi có endpoint.
- CV15 ngữ nghĩa: chưa có câu trả lời thật để người đối chiếu từng mệnh đề, điều kiện, ngoại lệ và hiệu lực. `needs_human_review` không phải PASS pháp lý.
- CV16: chưa có số liệu generation DEV/TEST, độ trễ hoặc chi phí. TEST generation chưa chạy; không mở TEST mới trước khi DEV và nhãn TEST v2 được khóa theo quy trình.

User đã duyệt tạo Hugging Face Inference Endpoint trả phí; cấu hình và lệnh smoke sáu tình huống ở `md/HF_QWEN_ENDPOINT_SETUP.md`. Hiện chưa có token/endpoint, nên chưa thể triển khai. Khi có endpoint, kiểm phản hồi model/revision/engine và duyệt `review_draft` theo nguồn trước khi tính chỉ số chất lượng. Không lưu khóa trong repo.
