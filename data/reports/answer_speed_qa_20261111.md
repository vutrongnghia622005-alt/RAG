# QA tối ưu trả lời — 11/11/2026

**Triển khai PASS; chất lượng câu rộng chưa đạt.** Worker `local_generation_worker`; QA độc lập cuối `answer_speed_qa`; Leader/Director `root`.

## Kiểm chứng độc lập

- Full suite: `.venv-embedding/bin/python -m unittest discover -s tests -v`: **75 tests PASS**.
- Default/specific request bodies, prompt, cache key và source/gate/citation tương thích snapshot; broad thay chỉ dẫn và decoder có kiểm soát.
- Enum quote là substring nguyên bản ngắn trên một dòng, gắn đúng citation ID; count/generate cùng body; schema/policy khác làm broad cache miss.
- Cache hit kiểm nguồn/context/citation hiện tại; 0 request sinh, usage rỗng. Cache lỗi JSON sâu/UTF8 hoặc lỗi ghi không biến bản nháp lỗi thành hợp lệ.
- Actual exact Article5Clause1: nội dung được nguồn hỗ trợ, quote hợp lệ; 27,678 giây cache miss, 2,599 giây tiến trình mới cache hit.
- Actual broad certificate decoder: 53,356 giây, quote hợp lệ nhưng nội dung suy quá đoạn mở đầu; **FAIL nếu dùng làm đáp án đủ điều kiện**.
- Replay OFFLINE payload thật với metadata và PDF nguồn đã kiểm lại: đủ năm evidence khớp, encoder không nạp; intro-only warning trước bản nháp, đầy đủ năm nguồn hiển thị, không ghi cache. Không gọi model/network trong QA.
- Cache broad cũ bị đổi policy; tệp không đạt đã chuyển sang artifact loại; cache câu cụ thể vẫn có cùng key và được dùng lại bởi code cuối.

## Quyết định

Leader nhận bàn giao kỹ thuật; Director APPROVE tối ưu local, có giới hạn chất lượng công bố. Bản nháp câu rộng vẫn cần người đối chiếu, không được ghi là đúng pháp lý hoặc đạt nghiệm thu. Không chạy generation toàn bộ 50 câu sau thay đổi. Xem [báo cáo đo](answer_speed_20261111.md) và [hash bàn giao](answer_speed_code_hashes_20261111.json).
