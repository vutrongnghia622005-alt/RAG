# Kết quả chạy Advanced RAG cục bộ — 10/11/2026

**PASS phần chạy kỹ thuật. Chưa nghiệm thu chất lượng pháp lý hoặc TEST v2.** Thực hiện theo `md/công việc cần thực hiện.md`: truy xuất B, cổng đủ căn cứ, đếm token trên llama.cpp, Qwen3.5-4B Q4_K_M CPU, claims có trích đoạn và nhánh trả kết quả tra cứu khi lỗi.

## Môi trường và tài nguyên đã dùng

- Máy `x86_64`, RAM 16 GB; Docker Desktop server 29.7.2, 8 CPU và khoảng 4 GB RAM cấp cho VM. Không thay cấu hình tài nguyên Docker.
- GGUF `Qwen3.5-4B-Q4_K_M.gguf`, 2.740.937.888 byte; revision `16e0b78fbcd71f5624ada4b3b803c6302c1b8224`. SHA-256 `00fe7986ff5f6b463e62455821146049db6f9313603938a70800d1fb69ef11a4`, được Worker và QA kiểm độc lập.
- llama.cpp image `ghcr.io/ggml-org/llama.cpp@sha256:4d2de15a0ffbce704777c64026b40512a71e0bbc0b303a5fe5ea9bf71760dff9`, fingerprint phản hồi `b12242-3b4d6ab3f`. App image ID `sha256:c2c05f808f7b2f9345526e2393020bd23be1fb993d6e34718c60eff54bec5377`. Image model và app được khóa lúc chạy.
- Mạng `legal-rag-local` có `Internal: true`, không publish cổng host, models mount chỉ đọc. Một slot, bốn threads, context 4.096 token, tối đa 384 token đầu ra, 64 token dự phòng; budget đầu vào 3.648. Thinking tắt. Bằng chứng cấu hình: [runtime inspect](local_qwen35_runtime_inspect_20261110.json), [manifest](../../models/local_qwen35_manifest.json).

## Kết quả thật

| Phép chạy | Kết quả |
|---|---|
| API giả lập ngày nộp | Health/model alias đúng; 69 input token, 23 output token; trả `15/12/2026 [S1]`, kết thúc `stop`, không thinking; 6,42 giây. |
| CLI truy xuất B và sinh trên câu luật thật | Khoản 1 Điều 5 Luật Đất đai: 507 input token, 37 output token, trích dẫn đúng nguồn trang 8; `needs_human_review`. Tổng 116,44 giây, gồm query embedding 15,68 giây và generation 98,94 giây. |
| CLI hỏi hiệu lực hiện nay | `temporal_verification_required`, 0 generation request, tổng 0,57 giây. |
| Sáu DEV, bản khóa v2 | 3 bản nháp qua cấu trúc, 2 câu thiếu căn cứ và 1 câu cần xác minh hiệu lực; đúng 3 generation requests. |

[API giả lập](local_qwen35_synthetic_20261110.json), [CLI câu luật](local_qwen35_cli_20261110.json), [CLI hiệu lực](local_qwen35_temporal_cli_20261110.json).

### Sáu câu DEV v2

| ID | Trạng thái | Input/output token | Request sinh | Generation giây |
|---|---|---:|---:|---:|
| `legal_dev_001` | `needs_human_review` | 481 / 61 | 1 | 20,21 |
| `legal_dev_013` | `needs_human_review` | 407 / 130 | 1 | 32,30 |
| `legal_dev_012` | `needs_human_review` | 654 / 202 | 1 | 60,15 |
| `legal_dev_037` | `insufficient_evidence`, chưa xác minh đủ nhóm nhiều điều | — | 0 | — |
| `legal_dev_057` | `insufficient_evidence`, chưa có căn cứ đủ trong corpus | — | 0 | — |
| `legal_dev_052` | `temporal_verification_required` | — | 0 | — |

Tổng 1.542 input + 393 output = 1.935 token. Đếm đầu vào bằng API server khớp `usage.prompt_tokens` cho cả ba câu sinh. Có bốn claim, năm ánh xạ claim–nguồn; tất cả mã và quote khớp chữ nguồn được chấp nhận. **Chưa chấm độ đúng theo ý nghĩa từng claim.** Generation p50 **32,303 giây**, p95 nội suy **57,3679 giây**, chỉ có **n=3** nên không suy rộng thành cam kết độ trễ.

Sáu DEV dùng **kết quả truy xuất B đã đóng băng để replay**, không chạy lại embedding trong mỗi câu. Nhãn gold được đối chiếu sau quyết định cổng; không dùng nhãn mở cổng. Thời gian truy xuất lịch sử được tách thành `frozen_retrieval_elapsed_seconds`; không đưa vào độ trễ hiện tại. Câu CLI ở trên là phép chạy đầu cuối có truy xuất thật.

Artifacts chuẩn: [summary v2](generation_dev_local_qwen35_smoke_v2/summary.json), [answers](generation_dev_local_qwen35_smoke_v2/answers.jsonl), [attempts](generation_dev_local_qwen35_smoke_v2/request_attempts.jsonl), [run manifest](generation_dev_local_qwen35_smoke_v2/run_manifest.json), [source snapshot](generation_dev_local_qwen35_smoke_v2/source_snapshot.tar.gz). SHA của bốn tệp generation/evaluator trong manifest khớp snapshot và mã hiện tại. V1 được giữ như lịch sử; sau V1 chỉ sửa log, lý do và thống kê rồi chạy lại V2 để khóa bằng chứng.

Tổng cả phiên: 1 request giả lập + 1 CLI luật + 3 DEV V1 + 3 DEV V2 = **8 request sinh cục bộ**. CLI hiệu lực gửi 0 request. Mỗi run DEV tối đa ba request. Không tạo endpoint HF hoặc gọi inference trả phí.

## RAM và swap

40 mẫu Docker trong lần CLI và DEV V1: mức lớn nhất quan sát được của app **1.719,3 MiB**, model **2.654,2 MiB**, tổng đồng thời lớn nhất **3.146,0 MiB**. Các cực đại riêng có thể ở thời điểm khác nhau. Một mẫu riêng lúc khởi động model ghi **3,347 GiB**. Đây là số đo cgroup theo mẫu, không phải peak RSS chính xác hoặc toàn bộ RAM host. Không thấy `OOMKilled` trên model.

Host đã dùng swap **9.335,75 MiB trước thử**, **9.591,00 MiB ở lần đo sau**, chênh **255,25 MiB**. Số này gồm toàn hệ thống đang chạy ứng dụng khác; không quy toàn bộ swap cho RAG. [Mẫu tài nguyên](local_qwen35_resources_20261110.jsonl), [tổng hợp](local_qwen35_resources_summary_20261110.json). CPU/RAM và swap ảnh hưởng rõ đến độ trễ; giữ nhánh timeout/tra cứu thay vì hứa luôn sinh được bản nháp.

## QA và phần chưa nghiệm thu

- QA độc lập xác nhận **28/28 tests PASS**, SHA của corpus/documents/files/pages/metadata/vectors còn khớp; không đổi chữ luật, nhãn gold hay vector index.
- Tests chứng minh các nhánh sai model, HTTP/JSON lỗi, timeout, đầu ra bị cắt, citation lạ, quote sai và vượt 3.648 token trả fallback; đây là kiểm thử có giả lập lỗi. Phép chạy model thật phía trên không cố gây timeout hoặc JSON lỗi.
- Source excerpts được giữ nguyên. Bản nháp lỗi chỉ nằm trong debug/audit nội bộ. Trạng thái cấu trúc thành công vẫn là `needs_human_review`.
- 9 nhãn DEV và 40 nhãn TEST v2 còn trống quyết định duyệt. Chưa chạy TEST generation, chưa đạt nghiệm thu CV10 hoặc chứng minh Hit@5/Recall@20 v2 đạt 90%.
- Phiếu [duyệt claim theo nguồn](local_qwen35_semantic_review_20261110.csv) tạo từ V2; chưa điền thay người duyệt. Hiệu lực từng điều/khoản vẫn chưa được xác minh.

Hướng dẫn tái lập: `md/README_LOCAL_RAG.md`. Sau kiểm thử, dừng container model để giải phóng RAM; mở lại bằng `bash scripts/local_rag.sh up` khi cần tra cứu.
