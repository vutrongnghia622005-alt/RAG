# Embedding CV02/CV03 — 2026-10-24

**Báo cáo lịch sử cho chỉ mục 7 chunk đầu tiên.** Chỉ mục toàn corpus dùng phiên bản `legal_f64d025715f6b133` sau đợt accepted tiếp theo.

- Task: `CV02-CV03`; phạm vi: 7 chunk `accepted` trong `data/processed/chunks_legal.jsonl`.
- Corpus version: `legal_acd6b575ce557380`; CV01: `READY_FOR_CV02`, 7/7 accepted hợp lệ.
- Đầu ra: `data/processed/embeddinggemma2/legal_acd6b575ce557380/` gồm `embeddings.npy`, `metadata.jsonl`, `manifest.json`.
- Model: `google/embeddinggemma-2`, revision `914f7f89142e33e77833254d9c9b90c3cef7303b`; text-only, CPU, batch 4, float32; cache tại `.cache/huggingface`.
- Môi trường: Docker Linux x86_64, Python 3.12.15, PyTorch 2.9.1+cpu, Transformers 5.20.2, SentenceTransformers 6.2.0. Tạo lại image bằng `docker build -f Dockerfile.embeddinggemma2 -t legal-embeddinggemma2:cv02 .`.
- Lệnh chạy: `docker run --rm --user "$(id -u):$(id -g)" -v "$PWD":/work -w /work -e HOME=/work -e HF_HOME=/work/.cache/huggingface legal-embeddinggemma2:cv02 python -m src.embedding.embeddinggemma2 --input data/processed/chunks_legal.jsonl --output-dir data/processed/embeddinggemma2/legal_acd6b575ce557380 --device cpu --batch-size 4`.
- Kết quả thực: 7 document vectors và 5 query vectors thử; 768 chiều; thời gian tải 6.17 s, document inference 4.34 s, tổng 11.22 s; peak RSS 2,022,652 KiB. Số token document tối đa 379/8,192.
- QA độc lập: **PASS cho chỉ mục 7 chunk**. Ma trận `(7, 768)` `float32`, hữu hạn, norm min 0.99999994 và max 1.00000012. 7/7 `vector_index → chunk_id → source_spans` đúng thứ tự; SHA-256 của corpus, vector và metadata khớp manifest. Cả 7 vector khác nhau.
- Giới hạn: CV02 yêu cầu mẫu 20 chunk nhưng chỉ có 7 chunk accepted; đã kiểm toàn bộ 7. 6,398 candidate còn lại chưa vào chỉ mục. Hiệu lực pháp lý từng điều/khoản vẫn `unverified`; chưa đánh giá chất lượng truy xuất thực tế.
