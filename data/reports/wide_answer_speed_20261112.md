# Tăng dung lượng câu rộng và tối ưu sinh — 12/11/2026

## Bản thay đổi đang kiểm chứng

- Context tăng 4.096 → 8.192. Trần output detailed tăng 2.048 → 4.096; câu ngắn 1.024, câu một nguồn chia nhóm 2.048. Phần còn lại được tính bằng bộ đếm thật, có 64 token dự phòng. Đây là trần, không ép model viết cho đủ.
- Whole-Article yêu cầu đúng số claim bằng số nguồn nội dung và đúng một nguồn cho mỗi claim. Các nguồn đầu vào vẫn giữ nguyên; bài Điều 45 giữ chín chunk, trong đó tám khoản là nguồn nội dung bắt buộc. Trích dẫn của đoạn mở đầu không thay thế nội dung khoản.
- Lượt cũ ba claim chứa 13 nguồn trích dẫn lặp (5/4/4). Giới hạn đúng một nguồn/claim ở whole-Article phù hợp postcheck và tránh lặp quote. Câu chia nhóm hoặc câu detailed khác vẫn có thể dùng nhiều nguồn khi cần.
- Client gửi grammar USER cho định dạng JSON pháp lý hiện có, kết hợp parser nội dung trực tiếp. Điều này tránh hai đường lỗi đã tái hiện: PEG-native sinh sai cấu trúc và OUTPUT_FORMAT prefill cả phần mở đầu assistant vào grammar JSON.
- Planner đếm theo budget đích, chỉ đếm lại một lần nếu budget phải hạ theo dung lượng thật. Cache khóa cả schema, grammar, nguồn, budget, model và policy mới; bản thiếu khoản hoặc sai định dạng không được coi là hoàn chỉnh.
- Schema và budget chuẩn 384 vẫn giữ. Transport của cả standard/detailed chuyển sang USER grammar vì parser server áp dụng toàn cục. Thinking tắt; một slot; model/image/corpus/index giữ nguyên.

## CPU: chọn bằng số đo

Hai probe dùng cùng prompt 120 token, cùng 72 output token, cùng request body/SHA và không có token prompt cache:

| CPU threads | Thời gian request | Tốc độ decode |
|---|---:|---:|
| 8 | 80,629 giây | 0,971 token/giây |
| 4 | 23,905 giây | 4,119 token/giây |

Đã giữ bốn luồng. Tăng luồng không tạo cải thiện trên máy này. Đây là một cặp probe, chưa phải đo độ ổn định dài hạn. Docker vẫn có tám vCPU và khoảng 3,82 GiB RAM được cấp; không tăng cấp phát hoặc tạo dịch vụ tính phí. Model dùng khoảng 3,07 GiB trong probe.

## QA hiện có

QA độc lập: **126 tests PASS**, tám hash khớp. Kiểm tra GBNF độc lập bao phủ Unicode, dấu ngoặc kép/backslash, chuỗi JSON, nguồn/quote tương ứng, số claim/source, budget đếm lại và cache. Draft giả dài 2.501 từ được giữ qua bước public/render; đây chỉ là kiểm chứng không cắt nội dung, không phải chứng minh ý nghĩa pháp lý.

Probe nhỏ USER grammar đã PASS. Thử top-level JSON schema trước đó bị 400 ngay khi khởi tạo sampler; lỗi được giữ tại `wide_answer_native_8cpu_startup_20261112.log`. Không dùng smoke nhỏ để tuyên bố toàn Điều đã chạy được.

## Lượt toàn Điều v9 đã chạy

`wide_answer_article45_v9_20261112`: cùng câu hỏi trong các lượt lỗi trước, giữ cả chữ đầu `heo`; lỗi gõ này không cản nhận diện Điều 45. Một batch, 4.096 output token, tám claim, đủ chín chunk đầu vào. Kết quả hợp lệ về JSON và quote: 2.197 input, 1.268 output, kết thúc `stop`, đủ tám nguồn S2–S9 theo thứ tự. Tổng CLI **492,642 giây**, generation **490,490 giây**. Model bỏ nhãn `Khoản n:` nên trạng thái `partial_review/requested_section_format_failed`, không lưu cache hoàn chỉnh.

QA độc lập đối chiếu nội dung: **PASS riêng bản diễn giải này**, đủ tám khoản và các ngoại lệ quan trọng. Tên các biến thể Giấy chứng nhận được rút gọn; vẫn là bản nháp theo nguồn gốc, chưa xác minh hiệu lực hiện hành. Thời gian cao hơn 473,657 giây khoảng 4%; chưa đạt mục tiêu tốc độ.

Vòng sửa cuối đang chuyển riêng câu toàn Điều sang wire gồm các đoạn văn theo thứ tự, có nhãn metadata ràng buộc bởi grammar. Model chỉ sinh diễn giải; mã nguồn và anchor ngắn được gắn từ các nguồn đã kiểm. Phải ghi `citation_origin=assigned_from_requested_section` và `quote_origin=source_anchor`; không coi anchor là bằng chứng model đã kiểm đúng ý nghĩa. Chưa nghiệm thu tối ưu này trước lượt model và QA cuối.

Mốc đối chiếu: lượt trước lỗi HTTP 500 sau 473,657 giây với ngân sách 1.835 output token. So với lượt lỗi không phải phép so sánh hai đáp án có chất lượng tương đương. Cần ghi đủ thời gian mới, token, prefill/decode, độ đầy đủ và cache warmth.

## Căn cứ kỹ thuật được đối chiếu đúng phiên bản

Server b12242, commit `3b4d6ab3f79651935fba1dd93732f29022a7f5f5`:

- [`--skip-chat-parsing`](https://github.com/ggml-org/llama.cpp/blob/3b4d6ab3f79651935fba1dd93732f29022a7f5f5/common/arg.cpp#L3810) và [parser nội dung trực tiếp](https://github.com/ggml-org/llama.cpp/blob/3b4d6ab3f79651935fba1dd93732f29022a7f5f5/common/chat.cpp#L1558).
- [Phân biệt USER và OUTPUT_FORMAT khi prefill grammar](https://github.com/ggml-org/llama.cpp/blob/3b4d6ab3f79651935fba1dd93732f29022a7f5f5/common/sampling.cpp#L282): USER grammar không nhận phần mở đầu assistant.
- [Chọn grammar của request](https://github.com/ggml-org/llama.cpp/blob/3b4d6ab3f79651935fba1dd93732f29022a7f5f5/tools/server/server-schema.cpp#L270).

## Tệp và giới hạn

[QA](wide_answer_speed_qa_20261112.md), [task](wide_answer_speed_task_20261112.json), [hash](wide_answer_speed_hashes_20261112.json). Snapshot trước thay đổi: `checkpoints/wide_answer_speed_before_20261112.tar.gz`. Benchmark 50 câu đóng băng không được ghi đè hoặc chạy nối bằng code mới.

Thoát phiên chat cũ và chạy `bash scripts/local_rag.sh chat` để container ứng dụng nhận context mới. Model vẫn chạy local. Câu rất rộng có thể cần nhiều lượt hoặc chạm timeout 600 giây mỗi lượt; token tối đa lớn hơn không tự làm model nhanh hơn. Trích dẫn hợp lệ không xác minh suy luận hay hiệu lực hiện hành.
