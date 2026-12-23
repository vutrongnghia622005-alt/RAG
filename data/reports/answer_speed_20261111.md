# Tối ưu thời gian soạn câu trả lời — 11/11/2026

## Phương án giữ model diễn giải

Theo lựa chọn của người dùng, hệ thống tiếp tục dùng model để diễn giải. `chat` và `ask` bật prompt gọn và cache bản nháp đã qua kiểm tra; không chuyển sang chỉ trả nguyên văn.

Prompt gọn giữ đầy đủ chữ của tất cả nguồn đã chọn, ID và thứ tự, số văn bản và Điều/Khoản/Điểm. Chỉ metadata đường dẫn, offsets, phiên bản và nhãn dài được chuyển khỏi prompt; kết quả và nhật ký vẫn giữ chúng. Câu rộng có chỉ dẫn riêng về điều kiện, ngoại lệ và giới hạn phạm vi nguồn. Prompt mặc định của API/benchmark và prompt compact của câu cụ thể được kiểm tra để không thay đổi ngoài phạm vi đã công bố.

Không giảm số nguồn, cắt câu luật hoặc nới kiểm citation. Trích dẫn gộp dòng vẫn bị từ chối. Không tự sửa trích dẫn lỗi rồi xuất bản một diễn giải thiếu điều kiện.

## Đo token cấu hình cuối

Đã kiểm 52 mẫu gồm 50 câu benchmark đã lưu và hai câu rộng trong audit. Có 37 mẫu qua cổng để đo prompt: tổng **25.297 còn 18.650 token**, giảm **26,28%**. Cả 37 prompt giữ nguyên toàn bộ chữ nguồn. 15 mẫu còn lại bị các kiểm tra căn cứ/phạm vi chặn trước khi tạo prompt.

Câu cấp giấy chứng nhận không có giấy tờ: **1.774 còn 1.047 token**. Câu chuyển nhượng: **2.491 còn 1.606 token**. Đây là đo token bằng server thực, chưa phải điểm chất lượng sinh hoặc cam kết độ trễ.

[Summary](answer_context_profile_decoder_20261111/summary.json), [từng mẫu](answer_context_profile_decoder_20261111/measurements.jsonl), [script chạy lại](../../scripts/profile_answer_context.py).

## Lượt câu cụ thể đã kiểm nội dung

Câu: `Khoản 1 Điều 5 Luật Đất đai 31/2024/QH15 quy định gì?`

| Lượt | Tổng CLI | Gọi sinh | Kết quả |
|---|---:|---:|---|
| Prompt compact, cache miss | 27,678 giây | 1 | Bản nháp qua quote/citation; QA đối chiếu nội dung PASS |
| Tiến trình CLI mới, cache hit | 2,599 giây | 0 | Cùng bản nháp, nguồn và citation được kiểm lại |

Bản nháp: `Quy định phải đúng mục đích sử dụng đất. [S2]`, được hỗ trợ bởi khoản 1 Điều 5 trong dữ liệu nguồn. Lượt cũ của cùng câu từng mất 38,808 giây; trạng thái CPU/cache khác nhau nên không quy toàn bộ chênh lệch cho prompt. Lượt hit ghi `usage={}` và không có sự kiện request attempt; không ghi lại token sinh như một lần gọi mới.

[Cache miss](answer_speed_exact_20261111.json), [cache hit](answer_speed_exact_cache_20261111.json).

## Cache và kiểm tra chính xác

Cache chỉ lưu raw answer sau khi qua citation/quote. Trước mỗi lượt hit, pipeline chạy lại kiểm nguồn, gate, context và token; khóa gồm SHA ngữ cảnh, model/runtime, index, policy và ngân sách. Citation được kiểm lại với evidence hiện tại. Cache lỗi, JSON lồng sâu hoặc lỗi ghi không làm một bản nháp lỗi được phục vụ; cache miss mới gọi model. Nội dung và metadata kết quả được tạo từ lần tra cứu hiện tại.

QA độc lập xác nhận **75/75 tests PASS**, default/specific prompt tương thích snapshot, nguồn đổi bị chặn trước cache, cache hit không gọi model, cache sai bị bỏ qua. Đây là kiểm chứng kỹ thuật; không chứng minh độ đúng pháp lý cho mọi câu.

## Giới hạn câu rộng đã quan sát

Các lượt thử câu cấp giấy chứng nhận cho thấy model 4B vẫn có thể lược mất điều kiện cư trú, vùng khó khăn và xác nhận không tranh chấp, hoặc trích dẫn sai xuống dòng. Các bản nháp đó không được hiển thị hoặc lưu cache. Một lượt prompt gọn hoàn tất trong 69,138 giây nhưng không qua kiểm trích dẫn; không tính là trả lời thành công. Lượt prompt cuối ở timeout 120 giây vẫn bị ngắt khi đang sinh.

Lượt cùng prompt với thời gian chờ 180 giây hoàn tất HTTP trong 82,803 giây tổng, nhưng bị cắt ở 384 token (`response_incomplete`). Model đã dùng nhiều token để chép trích dẫn dài; không có bản nháp được phục vụ. [Kết quả](answer_speed_certificate_20261111_v3_180.json). Không tăng ngân sách token để che vấn đề này.

Decoder cuối gắn từng citation ID với các trích đoạn nguyên văn ngắn của đúng nguồn (tối đa 8 từ, 80 ký tự). Count và generate dùng cùng schema; cache câu rộng phân biệt schema/policy. Nguồn đầy đủ và prompt được giữ nguyên.

Lượt thật với decoder hoàn tất trong **53,356 giây tổng**, **51,135 giây generation**, 1.047 input và **199 output token**, qua kiểm citation. Lượt thử này dùng timeout 180 giây và có 1.043 token prompt trong KV cache; cấu hình mặc định vẫn là 120 giây. Không dùng số đo này để cam kết thời gian câu mới/cold cache. [Kết quả thật](answer_speed_certificate_decoder_20261111.json).

**Nội dung mẫu câu rộng vẫn FAIL khi xem như đáp án đủ điều kiện cấp giấy.** Model chỉ dẫn đoạn mở đầu Điều 138 rồi suy thành kết luận được cấp giấy; quote đúng không chứng minh suy luận này. Theo lựa chọn người dùng, bản diễn giải vẫn là bản nháp để duyệt, không được gọi là đáp án chính xác hoặc đã nghiệm thu.

Code cuối gắn `coverage_warning=article_intro_only`, nêu giới hạn trước bản nháp và hiện toàn bộ năm nguồn để đối chiếu. Bản nháp dạng này không được cache; bản cache không đạt đã được chuyển sang [tệp loại để rà](rejected_answer_cache_20261111.json). QA replay offline đúng payload và nguồn thật xác nhận cảnh báo/hiển thị/no-cache, không gọi model thêm. Cache câu cụ thể vẫn hoạt động. [Nhiệm vụ decoder](decoder_quotes_task_20261111.json), [QA cuối](answer_speed_qa_20261111.md).

## Cách dùng và khôi phục

```bash
bash scripts/local_rag.sh chat
```

Mỗi câu trong terminal chạy một tiến trình con nên nhận code mới; không cần dừng model. `--standard-answer` trên one-question CLI tắt prompt gọn và cache câu trả lời để so với phương án cũ, vẫn giữ chính sách câu hỏi rộng. API/benchmark không tự bật hai tùy chọn tối ưu này.

Snapshot trước sửa: `checkpoints/answer_speed_before_20261111.tar.gz`. [Hash code](answer_speed_code_hashes_20261111.json), [hợp đồng và trạng thái](answer_speed_task_20261111.json).

## Quyết định kỹ thuật

QA triển khai PASS 75 kiểm thử. Director APPROVE tối ưu local trong phạm vi prompt/decoder/cache/render đã kiểm chứng. Đây không phải nghiệm thu độ chính xác pháp lý của câu rộng; kết luận nội dung mẫu câu rộng vẫn chưa đạt. Chưa chạy lại generation đủ 50 câu và chưa có số đo cold-start cho mọi kiểu câu. Số tổng CLI không gồm thời gian khởi động Docker/model.
