# Sửa trích dẫn câu hỏi Khoản cụ thể — 11/11/2026

**Triển khai QA PASS; câu thử đã trả bản nháp hợp lệ.** Worker `local_generation_worker`, QA độc lập `answer_speed_qa`, Leader/Director `root`.

## Nguyên nhân

Audit `local_e6bcbb6713e3` tìm đúng khoản 1 Điều 29 và qua cổng đủ căn cứ. Model diễn giải đủ các nhu cầu trong khoản, nhưng tự viết lại quote: đổi `quyền` thành `Quyền` và gộp các dòng. Kiểm nguyên văn trả `claim_1_quote_not_in_source`; tổng 49,634 giây, không hiển thị bản nháp.

Phần decoder trích dẫn trước đây chỉ bật cho câu rộng. Câu hỏi Khoản cụ thể còn dùng schema tự do nên vẫn có lỗi này. Đây là phạm vi sửa bị thiếu, không phải nguồn luật không có câu trả lời.

## Sửa tối thiểu

Đổi điều kiện tạo source quote schema từ `compact_context and broad_scope` sang `compact_context`. Mọi câu CLI tối ưu đều chọn quote ngắn nguyên văn gắn đúng nguồn. Chỉ dẫn, ngân sách token, chữ nguồn và checker không đổi. API/benchmark không dùng compact vẫn giữ hành vi cũ. Schema được fingerprint vào cache; cache cụ thể cũ có thể miss một lần rồi dùng bản mới qua kiểm tra.

## Kiểm chứng

QA độc lập chạy full suite: **76 tests PASS**; snapshot diff đúng một điều kiện. Revalidate metadata và PDF nguồn của chính câu trong ảnh; source bytes/ID, prompt và default noncompact không đổi. Count và generate dùng cùng body/schema.

| Lượt đúng nguyên câu trong ảnh | Tổng CLI | Gọi model | Kết quả |
|---|---:|---:|---|
| Trước sửa | 49,634 giây | 1 | Quote sai, không có bản nháp |
| Sau sửa | 18,827 giây | 1 | Quote đúng, 77 output token, bản nháp hiển thị |
| Tiến trình mới hỏi lại | 1,483 giây | 0 | Cache hit, cùng bản nháp/nguồn, citation kiểm lại |

Lượt sau sửa có 476/480 input token trong KV cache; không quy mọi chênh lệch thời gian cho thay đổi code hoặc cam kết cold-start. Tổng CLI không gồm thời gian tạo Docker container/model startup.

QA đối chiếu nội dung PASS trong phạm vi khoản 1 Điều 29: đủ lối đi, cấp/thoát nước, tưới/tiêu nước trong canh tác, khí ga, đường dây tải điện, thông tin liên lạc và các nhu cầu cần thiết khác **theo quy định của pháp luật**. Model hiện trả một danh sách liền, **chưa tách đúng ba nhóm** như yêu cầu trình bày. Không nâng kết quả một câu thành nghiệm thu độ chính xác pháp lý toàn hệ thống.

[Trả lời lần đầu](specific_quote_fix_20261111.json), [cache hit](specific_quote_fix_cache_20261111.json), [audit lần đầu](specific_quote_fix_20261111_audit.jsonl), [audit cache](specific_quote_fix_cache_20261111_audit.jsonl), [hash code](specific_quote_fix_hashes_20261111.json).

## Dùng ngay

Nhập lại nguyên câu trong phiên terminal đang mở. Mỗi câu chạy một tiến trình con nên nhận code mới, không cần khởi động lại model. Nếu muốn mở phiên mới: `bash scripts/local_rag.sh chat`.

Director APPROVE sửa kỹ thuật sau QA; chấp nhận bản nháp mẫu theo chữ nguồn, ghi rõ giới hạn định dạng. Snapshot trước sửa: `checkpoints/specific_quote_fix_before_20261111.tar.gz`.
