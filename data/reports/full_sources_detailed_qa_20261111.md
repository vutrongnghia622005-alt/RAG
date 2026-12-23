# QA đủ nguồn và câu trả lời chi tiết — 11/11/2026

**PASS triển khai và mẫu Article29; không nghiệm thu mọi câu pháp lý.** Workers `coverage_retrieval_worker` và `local_generation_worker`; QA độc lập `answer_speed_qa`; Leader/Director `root`.

- Full suite: `.venv-embedding/bin/python -m unittest discover -s tests -v`: **106 tests PASS**.
- Retrieval thực tế: Article45 đủ9/9, Article138 đủ11/11, Clause29(1) đủ2/2; encoder không nạp ở đường explicit. Cached semantic query ranking đủ1.490, chọn11Điều, mở rộng đúng74chunk; tất cả74 qua kiểm nguồn, không hardcap.
- Source/effect/scope checks giữ nguyên; detailed sourcebuilder không cắt ở5. Noncompact/default finite API/request/context/checker đối chiếu snapshot.
- Batch planning giữ byte/offset; source S12 và schema chi tiết qua test; fake middle timeout vẫn đọc part sau và báo failed/unprocessed chính xác, không ghi cache fullsuccess. Ghi chú không vừa thì giữ toàn bộ parts với trạng thái chưa tổng hợp.
- Mỗi part chỉ được cite excerpt của part; synthesis chỉ dùng quote có trong tất cả ghi chú đã kiểm và vẫn khớp nguồn gốc. Known fresh usage tổng hợp; cache không tạo request/token sinh giả.
- Adapter chỉ thêm ba heading cho đoạn mở đầu nhóm rõ ràng; mọi ký tự đoạn văn và toàn bộ quote của raw provider giữ nguyên. Flat/missing/duplicate/ambiguous vẫn bị từ chối.
- Actual model Article29: năm đoạn đầy đủ, ba nhóm đúng thứ tự, mọi quyền và giới hạn pháp luật có nguồn hỗ trợ. 79,482 giây; quote hợp lệ; finite content/coherence/format PASS.
- Cache actual: 0,676 giây, cùng năm đoạn/nhóm/catch-all, 0 request, usage rỗng, audit chỉ một final record; renderer hiện citation/pages và coverage2/2.

Mẫu >5 và multi-batch chưa có whole-Article138 model-answer test; bằng chứng hiện là kiểm nguồn, bộ đếm token thật và kiểm thử với provider giả. Xử lý đủ nguồn là thuộc tính kỹ thuật, không chứng minh diễn giải đủ và đúng mọi điều kiện pháp lý.
