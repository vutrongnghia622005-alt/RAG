# QA tốc độ truy xuất — 11/11/2026

**PASS kỹ thuật.** Worker: `local_generation_worker`; QA độc lập: `local_rag_qa`; Leader/Director: `root`.

## Bằng chứng

- QA chạy độc lập `python3 -m unittest discover -s tests -q`: 50/50 tests PASS.
- 50/50 câu giữ trạng thái và tập nguồn Top-5 so với baseline đã đóng băng.
- Cache vector thực có 768 chiều, float32, norm 1; cache hit không nạp Torch/SentenceTransformers và giữ nguyên thứ tự Top-5 trong phép đo semantic.
- Corpus, index, model manifest và các artifact benchmark cũ giữ nguyên hash. Snapshot cũ giữ mã chạy baseline.
- QA xác minh báo cáo tốc độ và README khớp số đo: 35 exact, 5 dense thực, 10 blocked trước encoder.

## Phạm vi và giới hạn

Thứ tự nguồn thay đổi ở 19/50 câu khi dùng tra cứu định danh. Chưa chạy lại chất lượng sinh đủ 50 câu; không tuyên bố chất lượng generation giữ nguyên từ phép so tập nguồn. Qwen CPU và câu semantic mới chưa cache vẫn có độ trễ.

## Quyết định bàn giao

Leader nhận bàn giao. Director `APPROVE` tối ưu tốc độ local trong phạm vi người dùng yêu cầu. Quyết định này không nghiệm thu nội dung pháp lý hoặc triển khai production. Xem [báo cáo đo](retrieval_speed_20261111.md) và [lịch sử nhiệm vụ](retrieval_speed_task_20261111.json).
