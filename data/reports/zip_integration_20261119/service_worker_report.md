# Service worker handoff — zip_integration_20261119

## Đã làm

- Thêm `src/services/legal_service.py` và package init. `LegalService` nạp đúng corpus accepted, document/file manifest và embedding manifest hiện tại; cung cấp `health`, `documents`, `chunks`, `source`, `benchmarks`, `benchmark`, `answer`, `audit_contract`.
- `LocalQwenRunner` gọi `scripts/answer_legal_question.py` bằng argv subprocess, giữ stdout trong tempfile, chuyển tiếp trực tiếp các dòng tiến độ được nhận dạng và không công bố stderr khi lỗi. CLI hiện có tiếp tục chịu trách nhiệm retrieval, provenance gate, audit và `public_result`; web process không nạp encoder.
- Khi khởi tạo, dịch vụ kiểm SHA-256 của chunks/documents/files với corpus manifest và đối chiếu corpus version/hash/count với embedding index. Source lookup chỉ theo `file_id` trong manifest, bắt buộc đường dẫn nằm trong `data/raw` và SHA-256 khớp. Contract helper tách tối đa 8 phần, giữ nguyên văn bản gốc từng phần cho UI, bỏ riêng tiền tố `Điều N.` của hợp đồng khỏi câu truy xuất để không lọc nhầm Điều luật, phát tiến độ từng phần và từ chối dữ liệu quá dài trước khi gọi pipeline. Kết quả từng phần cần chuyên gia duyệt; không dùng luật/nhãn SAFE viết cứng.
- Thêm `tests/test_legal_service.py` kiểm corpus thật, nguồn/hash, path escape, benchmark, hợp đồng và lỗi subprocess an toàn.

## Bằng chứng kiểm tra

- `python3 -m compileall -q src/services tests/test_legal_service.py`: pass.
- `python3 -m unittest discover -s tests -p test_legal_service.py -v`: **6/6 PASS**. Gồm subprocess thật ở chế độ retrieval-only, trả `status=answerable`, 1 evidence, `generation_requests=0`, không gắn model; không gọi server sinh văn bản. Test `parse_filters` trên câu truy xuất hợp đồng có `Điều 1.` và viện dẫn `Khoản 2 Điều 45` chỉ nhận Điều 45/Khoản 2.
- Smoke read-only `LegalService(Path('.'))`: 13 documents, 6.405 chunks, 6.415 vectors, embedding `google/embeddinggemma-2`, model pin `legal-qwen35-4b-q4`; tìm nguồn PDF đầu tiên và xác nhận hash; một benchmark run với 50 answer records.
- Không dùng `pytest`; test dùng `unittest` sẵn có. Không gọi mô hình sinh văn bản hoặc mạng.

## Rủi ro và giới hạn

- Model descriptor trong `health` lấy từ `models/local_qwen35_manifest.json`; `provider.connection=not_checked` và `inference_performed=false`, không xác nhận server model đang chạy. Answer subprocess sẽ báo lỗi chung khi pipeline lỗi, không tự chuyển model.
- Mỗi lần đọc source tính SHA-256 toàn tệp. Phù hợp bảo toàn nguồn; PDF lớn có thể tăng độ trễ. Benchmark reader chỉ nhận thư mục `legal_benchmark_50_*` có report và answers hiện hữu.
- Kết quả contract là bản tra cứu nguồn theo từng phần, chưa phải kiểm toán pháp lý hoặc xác minh hiệu lực Điều/Khoản.
