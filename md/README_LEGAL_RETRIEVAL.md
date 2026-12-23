# Chạy bộ truy xuất pháp luật

Luồng mới có sinh bản nháp bằng Qwen3.5-4B CPU cục bộ: xem [README_LOCAL_RAG.md](README_LOCAL_RAG.md). README này giữ hướng dẫn chạy riêng bộ truy xuất.

## Phạm vi và trạng thái

Corpus `legal_f64d025715f6b133` chứa 6.405 chunk accepted; chỉ mục có 6.415 vector. Quyết định accepted 6.398 chunk mới là xác nhận của Project Owner về chữ và ranh giới. Hiệu lực cấp điều/khoản vẫn chưa xác minh. Bộ truy xuất trả đoạn nguồn, không sinh tư vấn pháp lý.

`data/processed/retrieval_package/legal_f64d025715f6b133/config.json` ghi cấu hình và phiên bản. `data/reports/retrieval_evaluation.md` ghi DEV/TEST đã duyệt. B được chọn trên DEV nhưng TEST đạt Hit@5 30/34 (88,2%), dưới mục tiêu 90%; gói này **chưa đạt nghiệm thu chất lượng**. Mọi truy vấn nêu thời điểm hoặc “hiện nay” trả `temporal_verification_required` khi hiệu lực điều/khoản chưa đủ bằng chứng. Câu chỉ nêu Điều mà không xác định văn bản trả `needs_clarification`.

## Chạy trên macOS Intel bằng Docker

Từ thư mục gốc dự án:

```bash
docker build -f Dockerfile.embeddinggemma2 -t legal-embeddinggemma2:cv02 .
docker run --rm --user "$(id -u):$(id -g)" -v "$PWD":/work -w /work \
  -e HOME=/work -e HF_HOME=/work/.cache/huggingface -e OMP_NUM_THREADS=4 \
  legal-embeddinggemma2:cv02 python -m src.retrieval.legal_retriever \
  'Điều 45 Luật Đất đai 31/2024/QH15 quy định gì?' --configuration B --top-k 5
```

Lệnh trả tên/số văn bản, Điều/khoản, nội dung passage, `source_spans`, đường dẫn tệp gốc và điểm. `--full-json` xuất Top-20 từng nhánh, hạng RRF, lý do lọc và thời gian. `--configuration A|B|C|D` lần lượt là BM25, vector, RRF, Jina; D dùng giấy phép `CC BY-NC 4.0` và có thể mất vài phút trên CPU cho câu hỏi rộng. `--configuration E` là ứng viên thử nghiệm B với hai cách diễn đạt pháp lý được chuẩn hóa; chưa nghiệm thu trên TEST mới. Lần đầu cần mạng để tải model, sau đó có thể thêm `-e HF_HUB_OFFLINE=1` khi cache đã đủ.

Không dùng lệnh cài Python trực tiếp trên macOS Intel trong tài liệu cũ: PyTorch mới cho Jina/EmbeddingGemma không có wheel phù hợp trên máy này. Image Docker cố định môi trường Linux CPU. Module kiểm SHA corpus, vector, metadata, documents, file manifest và tệp nguồn trước khi phục vụ.

## Duyệt gold và đánh giá

`evaluation/gold_questions_draft.jsonl` có 100 câu: 60 DEV, 40 TEST. [Bảng duyệt](../evaluation/gold_review_sheet_20261024.csv) chứa câu hỏi, ID chunk, đường dẫn nguồn/trang và chữ mẫu. Mở PDF/DOC gốc để đối chiếu nội dung, ID và sự đầy đủ của từng nhóm bằng chứng. Ghi `approved` vào `reviewer_decision` và tên người duyệt vào `reviewer_name` cho từng câu đạt; câu sai cần sửa trong bản nháp và tạo lại bảng. Sau khi duyệt đủ 100 dòng, chạy `python3 scripts/gold_review.py apply` để tạo `evaluation/gold_questions_reviewed.jsonl`. Công cụ từ chối bảng thiếu quyết định/người duyệt hoặc bị sửa ngoài các cột duyệt/ghi chú; bản nháp giữ nguyên.

Để chạy chẩn đoán trên nhãn nháp:

```bash
docker run --rm --user "$(id -u):$(id -g)" -v "$PWD":/work -w /work \
  -e HOME=/work -e HF_HOME=/work/.cache/huggingface -e OMP_NUM_THREADS=4 \
  legal-embeddinggemma2:cv02 python -m evaluation.evaluate_legal_retrieval \
  --diagnostic-draft --split dev --configurations ABC \
  --output-dir data/reports/evaluation_dev_new_version
```

Với gold đã duyệt, chạy đủ 60 câu DEV trên A/B/C/D:

```bash
docker run --rm --user "$(id -u):$(id -g)" -v "$PWD":/work -w /work \
  -e HOME=/work -e HF_HOME=/work/.cache/huggingface -e OMP_NUM_THREADS=4 \
  legal-embeddinggemma2:cv02 python -m evaluation.evaluate_legal_retrieval \
  --gold evaluation/gold_questions_reviewed.jsonl --split dev --configurations ABCD \
  --output-dir data/reports/evaluation_dev_reviewed_v1
```

Xem `retrieval_results.jsonl`, `retrieval_evaluation.json`, chọn cấu hình và ghi lý do vào báo cáo. D có thể chậm; không giảm số đoạn hoặc cắt thân luật âm thầm. Lần chạy 24/10/2026 đã chọn B trên DEV và khóa trước TEST:

```bash
python3 scripts/freeze_legal_retrieval.py \
  --gold evaluation/gold_questions_reviewed.jsonl \
  --dev-report data/reports/evaluation_dev_reviewed_v1/retrieval_evaluation.json \
  --configuration B \
  --output evaluation/config_frozen.json
```

Chạy TEST một lần với đúng cấu hình đã khóa. Lần chạy 24/10/2026 đã thực hiện lệnh này; không chạy lại để chọn tham số theo TEST:

```bash
docker run --rm --user "$(id -u):$(id -g)" -v "$PWD":/work -w /work \
  -e HOME=/work -e HF_HOME=/work/.cache/huggingface -e OMP_NUM_THREADS=4 \
  legal-embeddinggemma2:cv02 python -m evaluation.evaluate_legal_retrieval \
  --gold evaluation/gold_questions_reviewed.jsonl --split test --configurations B \
  --frozen-config evaluation/config_frozen.json \
  --output-dir data/reports/evaluation_test_reviewed_v1
```

Chương trình từ chối TEST nếu nhãn chưa được duyệt, DEV không so đủ A/B/C/D trên 60 câu, gold/báo cáo bị đổi, hoặc cấu hình không khớp. `evaluation/config_freeze_template.json` chỉ là mẫu, không mở TEST.

Nhãn dự thảo và kết quả chẩn đoán không đủ để công bố chất lượng cuối hay tuyên bố pháp luật đang có hiệu lực. Bốn câu DEV ngoài corpus hiện vẫn nhận kết quả gợi ý; hệ thống chưa có ngưỡng từ chối đã hiệu chỉnh.

## Ứng viên cải thiện sau TEST v1

[Báo cáo cải thiện](../data/reports/retrieval_improvement_v2.md) ghi E đạt Hit@5 49/51 trên DEV, so với B 47/51; E vẫn chỉ là ứng viên. [Bảng rà 9 nhãn DEV](../evaluation/dev_intro_label_review.csv) nêu các câu hỏi nội dung đang gắn gold chỉ có tiêu đề Điều. [Bảng duyệt 40 TEST mới](../evaluation/gold_review_sheet_test_v2.csv) có ID, nguồn và chữ mẫu; toàn bộ quyết định còn trống. `evaluation/config_candidate_E.json` chỉ ghi lựa chọn thử nghiệm, không mở cổng TEST. Giữ `evaluation/config_frozen.json` và TEST v1 làm bằng chứng lịch sử; không dùng lại TEST v1 để chọn tham số.
