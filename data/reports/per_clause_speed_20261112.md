# Giải thích toàn Điều theo từng khoản — 12/11/2026

## Thay đổi hiện tại

Ngữ cảnh model là 8.192 token. Câu rộng thông thường có tối đa 4.096 output token mỗi lượt. Câu yêu cầu toàn Điều được tách thành từng khoản; mỗi khoản nhận 1.024 token, hoặc 2.048 nếu nguồn dài hơn 1.200 ký tự. Cả bài được ghép từ các đoạn model đã sinh, không bị cắt ở trần cũ 2.048 token. Với tám khoản Điều 45, tổng ngân sách output là **9.216 token**; đây là trần, không ép model sinh cho đủ.

Mỗi request toàn Điều chỉ có một nguồn nội dung mục tiêu. Phần mở đầu Điều vẫn được giữ làm bối cảnh trong lượt đầu, sau nguồn khoản 1. Model không nhận lặp câu hỏi toàn Điều ở từng request, tránh tự bù các mục đích/ngoại lệ vốn không có trong khoản. Prompt ngắn yêu cầu giữ đúng mọi đối tượng, hoạt động, điều kiện, quan hệ và phạm vi ngoại lệ. Toàn bộ chữ của chín chunk nguồn vẫn được giữ, chỉ giảm hướng dẫn và metadata thừa.

Sau khi kiểm đủ các phần, pipeline ghép **nguyên các đoạn model** theo thứ tự. Không gọi model tổng hợp lại, không sắp xếp hoặc sửa nội dung đoạn để lấp một khoản thiếu. Khoản lỗi làm kết quả chưa hoàn chỉnh và không được cache như đáp án đầy đủ. Cache giữ raw wire của từng khoản; khi đọc lại phải kiểm từng phần và tái tính phép ghép.

Nguồn/anchor được gắn theo nguồn duy nhất đã cấp cho request, ghi `citation_origin=assigned_from_requested_section`, `quote_origin=source_anchor`. Anchor là chứng cứ xuất xứ, không phải chứng minh model đã diễn giải đúng ý nghĩa. Trạng thái vẫn `needs_human_review`, semantic support chưa xác minh tự động.

## Bằng chứng đã có

- Code và planner: **133 tests PASS**, QA độc lập đã chạy lại; giữ legacy schema/default384, các nhóm và luồng khác. Mọi request giữ input + output +64 dự phòng không vượt 8.192.
- Pilot khoản 1: giữ đủ năm điều kiện, bốn loại giấy chứng nhận và các ngoại lệ; không lẫn phần giới thiệu.
- Bản v11 prompt dài chạy đủ tám request nhưng **FAIL nội dung**: tự thêm ngoại lệ ở khoản 5 và mở rộng ngoại lệ khoản 7; mất **619,924 giây**, 5.323 input / 1.790 output token. Cache lỗi đã cách ly.
- Bản v12 prompt ngắn: hai pilot khoản 5/7 được QA đối chiếu bằng với nguồn sau chuẩn hóa khoảng trắng/nhãn; không còn thêm ngoại lệ hoặc đổi phạm vi. Lần lượt 226 input/79 output/35,874 giây và 254 input/103 output/32,294 giây.
- Planner v12 giữ chín chunk/tám khoản, tổng input dự kiến **2.629 token**, giảm khoảng 50,6% so với v11; ngân sách toàn bài 9.216 giữ nguyên.

## Kết quả đầy đủ đã kiểm chứng

V12 đã hoàn tất trên cùng model/corpus/câu hỏi: **373,126 giây**, gồm 371,856 giây request model. Đã xử lý đủ chín chunk, sinh tám khoản theo thứ tự bằng tám request và **không có request model tổng hợp**. Input 2.629, output 1.223; cả tám request đều kết thúc `stop` và có `cached_tokens=0`, cache đáp án ở trạng thái miss.

**QA độc lập PASS cho trường hợp này:** đủ tám khoản, các điều kiện và ngoại lệ giữ đúng nguồn. Bảy đoạn bằng nội dung nguồn sau chuẩn hóa khoảng trắng/nhãn; khoản 6 chỉ đổi dấu câu và chữ hoa sau dấu câu, không đổi nghĩa. Giữ đủ bốn loại giấy chứng nhận, điều kiện chung, các dẫn chiếu46/47/48, trường hợp thừa kế, nghĩa vụ tài chính, năm nội dung phương án, ngoại lệ đúng người nhận tặng cho và ba nhóm hạn chế.

| Lượt | Tổng thời gian | Đánh giá |
|---|---:|---|
| v9: toàn Điều một lượt |492,642 giây| Nội dung đủ theo QA hữu hạn, thiếu nhãn khoản |
| v11: từng khoản, prompt dài |619,924 giây| FAIL nội dung, cache đã cách ly |
| **v12: từng khoản, prompt ngắn** |**373,126 giây**| **PASS tám khoản và các ngoại lệ của trường hợp thử** |
| V12 lặp lại dùng cache |1,840 giây| Nội dung giống hệt; 0 request sinh |

So với v9, tiết kiệm **119,516 giây, khoảng 24,26%**. Đây là một cặp đo trên cùng phạm vi nguồn, không chứng minh mọi câu hỏi đều nhanh hơn hoặc model tăng tốc token ổn định. So với bản v11 bị loại, input giảm 50,61% và output giảm từ 1.790 xuống 1.223, chủ yếu bỏ hướng dẫn/phần suy diễn thừa. Không cắt nội dung pháp lý để lấy số đo đẹp.

Replay cache kiểm nguồn và tái dựng phép ghép; giữ nguyên toàn bộ claims/draft, không gọi model. Thời gian cache được báo riêng, không coi là tốc độ câu hỏi mới. [Bản đọc được](per_clause_article45_v12_readable_20261112.md), [kết quả](per_clause_article45_v12_20261112.json), [số đo](per_clause_speed_metrics_20261112.json).

Bản monolithic v10 tuy415,213 giây nhưng thiếu/sai ánh xạ khoản, nên không được tính là tăng tốc hợp lệ. Các bản lỗi được giữ riêng để đối chiếu, không dùng lại cache. Nguồn, token và chất lượng đi cùng số đo thời gian.

## Tệp và cách chạy

[QA](per_clause_speed_qa_20261112.md), [task](per_clause_speed_task_20261112.json), [hash](per_clause_speed_hashes_20261112.json). Native USER grammar và runtime đã được đối chiếu ở [thử nghiệm trước](wide_answer_speed_20261112.md). Model Qwen3.5-4B Q4_K_M, CPU bốn luồng, một slot; model/image/corpus/index không đổi.

Thoát phiên chat cũ và chạy `bash scripts/local_rag.sh chat` để nhận môi trường context mới. Benchmark 50 câu đóng băng không được ghi đè hoặc chạy nối. Chưa xác minh hiệu lực pháp lý hiện hành hoặc chất lượng chung ngoài các trường hợp đã đối chiếu.

## Bàn giao

QA độc lập đã xác minh gói `checkpoints/per_clause_speed_v12_20261112.tar.gz` và SHA256, đủ mười tệp đúng hash cùng manifest. Director **APPROVE** thay đổi trong phạm vi kiểm chứng; task **DONE**. Số đo là một trường hợp Điều 45, chưa chạy lại benchmark 50 câu và chưa xác minh hiệu lực hiện hành.
