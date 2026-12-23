# QA độc lập — local_qwen35_20261110

Reviewer: agent `local_rag_qa`, chỉ đọc, độc lập với Worker. Ngày 10/11/2026.

**PASS phần chạy kỹ thuật và gói bàn giao.** 28/28 unittest đạt. Đã hash độc lập GGUF 2.740.937.888 byte; khớp SHA cố định. Corpus, tài liệu, manifest nguồn, trang OCR sạch, metadata và vector index vẫn khớp hash đã khóa.

Đã đối chiếu sáu câu smoke V2: chỉ `legal_dev_001`, `legal_dev_013`, `legal_dev_012` có request sinh, ba bản nháp đều có citation và quote nguyên văn đúng nguồn. `legal_dev_037`, `legal_dev_057`, `legal_dev_052` bị chặn với 0 request sinh. Input token 481/407/654 khớp usage server. Tổng 1.542 input + 393 output = 1.935 token. Gold chỉ dùng đối chiếu sau cổng.

Snapshot source khớp SHA và bốn code hash trong `run_manifest.json`. Phiếu semantic review có năm dòng nguồn, bốn claim, quyết định còn trống. README và báo cáo thực thi khớp artifacts V2 cùng 40 mẫu tài nguyên. Log server xác nhận tổng tám request sinh cục bộ của cả phiên, gồm synthetic, CLI, DEV V1 và DEV V2.

**NOT_VERIFIED:** độ đúng pháp lý theo ý nghĩa từng claim, hiệu lực hiện hành và chất lượng TEST v2. p50 32,303 giây/p95 57,3679 giây chỉ dựa trên ba câu generation. PASS này không phải nghiệm thu pháp lý hoặc production.
