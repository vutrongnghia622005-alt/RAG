# Sửa ngân sách đầu ra cho Điều 45 — 12/11/2026

## Nguyên nhân có bằng chứng

Lượt `local_bb618828aa7a` tìm và kiểm đủ cả chín chunk của Điều 45 Luật Đất đai. Đầu vào 2.033 token vẫn vừa ngữ cảnh; model sinh đúng 1.024 output token rồi trả `finish_reason=length`. JSON dang dở nên client báo `response_incomplete`, không phục vụ/cache bản nháp. Thời gian generation 247,432 giây, tổng CLI 248,513 giây. Đây không phải lỗi Top-5 hoặc timeout.

Planner cũ chỉ giữ chỗ cố định 1.024 token đầu ra, nên gộp cả chín nguồn vào một request dù câu hỏi đòi giải thích nhiều trường hợp và ngoại lệ.

## Sửa kỹ thuật

- Chế độ chi tiết giữ baseline 1.024 và cho phép tối đa 2.048 output token, theo chỗ còn lại trong context 4.096, có 64 token dự phòng. Request ít nội dung giữ 1.024.
- Context được đếm lại bằng chính body/budget cuối dùng để sinh. Với 2.033 input token, có thể cấp 1.999 output token: tổng 4.096 gồm dự phòng.
- Khi đóng batch, ngoài budget thực còn xét lượng output ước tính `max(1024, min(2048, ceil(0.8 × input)))`; nguồn nhiều nội dung có thể được chia dù input đơn thuần vẫn vừa. Giữ mọi nguồn, chữ và offsets.
- Batch, callback và cache contract ghi output budget từng lượt; policy v3 tránh dùng nhầm cache cũ. Client mặc định/benchmark vẫn giữ giới hạn 384, chỉ detailed cho phép tới 2.048.
- Output bị cắt vẫn không được coi là hoàn chỉnh hoặc lưu cache. Usage có trong payload lỗi được tổng hợp, không làm mất số token đã sinh; raw draft lỗi không xuất công khai.
- Prompt nhắc giữ đúng đối tượng, hoạt động và ngoại lệ ở từng khoản, không chuyển sang khoản khác. Đây không phải bộ xác minh suy luận pháp lý.

## Kiểm chứng kỹ thuật

QA độc lập `answer_speed_qa`: **109 tests PASS**. Replay source giữ nguyên đủ chín chunk; bộ đếm và generate dùng cùng body ở budget lớn hơn. Có tests cho đóng batch theo workload đầu ra, biên ngữ cảnh, lossless offsets, cache invalidation, lỗi cuối bị cắt và legacy request không đổi.

## Lượt thực tế đã kiểm tra

Đã chạy lại đúng câu trong audit, gồm cả chữ đầu `heo` bị thiếu T. Lỗi gõ này không cản việc xác định Điều 45, không phải nguyên nhân lần thất bại. Request mới chọn đủ chín nguồn, một batch, cấp **1.977 output token** sau phần chỉ dẫn giữ phạm vi từng khoản; ngân sách vẫn trong context.

Lượt thực tế đã hoàn tất JSON với `finish_reason=stop`: 2.055 input token, ngân sách 1.977 output token, thực sinh 847 token, tổng CLI 242,902 giây. Quote hợp lệ nhưng **chỉ có khoản 1–3**, thiếu khoản 4–8. QA đánh giá **FAIL độ đầy đủ theo câu hỏi**, dù cờ xử lý nguồn cũ báo 9/9. Không được coi đó là đáp án đầy đủ. Cache này đã được chuyển sang `rejected_clause_coverage_cache_20261112.json`; đã bổ sung hợp đồng bao phủ từng khoản trong nhiệm vụ `clause_coverage_20261112`. [Kết quả](output_budget_article45_20261112.json), [audit](output_budget_article45_20261112_audit.jsonl), [hash code](output_budget_hashes_20261112.json), [nhiệm vụ](output_budget_task_20261112.json).

Các điểm cần đối chiếu riêng: ngoại lệ người thuộc hàng thừa kế ở khoản 7 không tự áp dụng cho khoản 8(b); khoản 5 có tập hoạt động riêng, không được gộp thừa kế vào nghĩa vụ đó. JSON hoàn chỉnh và trích dẫn đúng chưa chứng minh những diễn giải này đúng.

Snapshot trước sửa: `checkpoints/output_budget_before_20261112.tar.gz`. Giới hạn detailed của phiên bản v3 này là 360 giây. Bản kế tiếp tăng lên 600 giây sau một lượt thực tế chạm timeout; xem [báo cáo từng khoản](clause_coverage_20261112.md). Câu trả lời dài trên CPU vẫn có thể mất nhiều phút.
