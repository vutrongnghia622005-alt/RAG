# Địa Luật

Ứng dụng hỏi đáp và tra cứu văn bản đất đai, nhà ở, bất động sản. Kho chứa mã nguồn web/backend, pipeline làm sạch và chia Điều/Khoản, 6.405 chunk đã accepted theo quy trình của dự án, chỉ mục embedding, bộ đánh giá và các tệp mô hình local.

Web có agent dùng Gemini Helium (`gemini-helium`) để chọn tìm thêm căn cứ, đọc toàn Điều và tổng hợp theo tình huống. Xem [cấu hình Gemini](md/GEMINI_HELIUM.md) và [luồng agent](md/AGENTIC_RAG.md).

## Dữ liệu và mô hình

- `data/raw/` lưu văn bản luật nguồn. `data/interim/chunks_by_document/` lưu chunk theo 13 văn bản.
- `data/processed/chunks_legal.jsonl` lưu corpus accepted. `data/processed/embeddinggemma2/` lưu vector và metadata của chỉ mục.
- `models/artifacts/` lưu trọng số, tokenizer và cấu hình đã đóng gói. `models/artifacts_manifest.json` ghi phiên bản, kích thước và SHA-256 từng tệp.
- EmbeddingGemma 2 tạo embedding. Jina Reranker v3.5 xếp hạng nguồn. Qwen3.5-4B Q4_K_M phục vụ luồng sinh local.
- Kimi sử dụng API NVIDIA Build hoặc Moonshot qua `src/generation/kimi_client.py`. Người chạy cấu hình khóa riêng trong môi trường.
- Qwen3.8-27B có tokenizer và cấu hình của luồng endpoint cũ. Danh mục mô hình ghi `weights_available=false` cho mô hình này.

Các tệp trọng số lớn được chia thành phần tối đa 1.000.000.000 byte và quản lý bằng Git LFS. Các phần được nối lại và kiểm SHA-256 trước khi sử dụng. Nguồn gốc và giấy phép xem trong [danh mục mô hình](models/README.md).

## Khôi phục sau khi clone

Cài Git LFS và Docker Desktop trước, rồi chạy tại thư mục gốc kho.

```bash
git lfs install
git lfs pull
python3 -m scripts.git_models verify
python3 -m scripts.git_models restore
docker build --platform linux/amd64 -f Dockerfile.embeddinggemma2 -t legal-embeddinggemma2:cv02 .
export APPLICATION_IMAGE=legal-embeddinggemma2:cv02
bash scripts/gemini_rag.sh deps
bash scripts/gemini_rag.sh web
```

Python dùng cho script khôi phục cần phiên bản 3.11 trở lên. Lệnh `restore` khôi phục GGUF vào `models/` và các snapshot Hugging Face vào `.cache/huggingface/`, đúng vị trí pipeline đọc offline. Lệnh `web` hỏi `GEMINI_API_KEY` trong Terminal và mở dịch vụ tại `http://127.0.0.1:8765`. Gemini API sử dụng hạn mức của tài khoản Google.

Biến `APPLICATION_IMAGE` ở trên chọn image vừa dựng trên máy mới. Tệp `models/local_qwen35.env` lưu định danh image của máy gốc để phục vụ đối chứng lịch sử. Xem [hướng dẫn Gemini](md/GEMINI_HELIUM.md) và [hướng dẫn chạy local](md/README_LOCAL_RAG.md) cho các chế độ còn lại.

Để dùng Qwen trên máy, sau khi khôi phục mô hình và dựng image ở trên, giữ biến `APPLICATION_IMAGE` đã export rồi chạy:

```bash
bash scripts/qwen_local_web.sh start
```

Web Qwen cũng mở tại `http://127.0.0.1:8765` và không cần API key. Lần đầu Docker cần tải image llama.cpp được ghim trong `models/local_qwen35.env`.

## Kiểm tra

```bash
PYTHONPATH=.cache/kimi-deps python3 -B -m unittest discover -s tests -q
python3 scripts/validate_chunks.py
```

Bộ 50 câu và các script benchmark nằm trong `evaluation/` và `scripts/run_benchmark_50.sh`. Báo cáo được lưu trong `data/reports/`.

`.gitignore` loại trừ khóa, hồ sơ riêng tư, môi trường Python, cache chạy và checkpoint sinh trên máy. Trạng thái accepted của chunk xác nhận nội dung và ranh giới theo hồ sơ duyệt của dự án. Metadata hiệu lực Điều/Khoản được xử lý theo dữ liệu xác minh hiện có.
