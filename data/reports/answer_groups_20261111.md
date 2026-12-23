# Trả lời đúng các nhóm người hỏi yêu cầu — 11/11/2026

## Vấn đề và cách sửa

Bản cũ có đủ các nhu cầu ở khoản 1 Điều 29 nhưng chỉ trả một danh sách liền. Prompt còn yêu cầu “Tối đa hai ý ngắn”, trái với yêu cầu trình bày ba nhóm; cache coi bản phẳng qua citation là hợp lệ và tiếp tục dùng lại.

Ở chế độ compact, câu có yêu cầu rõ `theo/thành hai/2/ba/3 nhóm: nhãn 1; nhãn 2; ...` được nhận diện thành yêu cầu trình bày. Prompt bỏ giới hạn hai ý cho đúng câu đó, yêu cầu các nhãn trên dòng riêng và giữ phần khác của câu hỏi. Không tự coi nhóm do người hỏi đặt là cách phân loại nguyên văn của luật.

Checker kiểm đủ nhãn một lần, đúng thứ tự và mỗi nhóm bắt đầu ở dòng riêng. Chấp nhận số, bullet, chữ đậm, body cùng dòng hoặc dòng kế tiếp. Bản phẳng/mất nhóm/lặp/sai thứ tự không được phục vụ hoặc cache dưới hợp đồng mới. Context hash mới loại cache phẳng cũ; cache vẫn được kiểm format khi đọc. Lỗi format có lý do `answer_format_failed`, phân biệt với trích dẫn lỗi.

Không đổi nguồn, bộ lọc, enum quote, schema client, ngân sách token hoặc API noncompact/compact không yêu cầu nhóm.

## Lượt thực tế đúng câu người dùng

Đã chạy lại nguyên câu hỏi về khoản 1 Điều 29, Luật Đất đai 31/2024/QH15. Model trả:

1. Đi lại: quyền về lối đi.
2. Cấp thoát nước và canh tác: quyền về cấp nước, thoát nước; tưới nước, tiêu nước trong canh tác.
3. Hạ tầng kỹ thuật: quyền về cấp khí ga; lắp đường dây tải điện, thông tin liên lạc.

Nhu cầu cần thiết khác: theo quy định của pháp luật. Nguồn của cả phần này là S2, khoản 1 Điều 29, trang PDF 25.

Lần model: **48,306 giây tổng**, 574 input token, 105 output token; quote hợp lệ. Lượt mới đọc cache: **3,348 giây**, 0 generation request và usage rỗng, giữ nguyên ba nhóm và phần nhu cầu khác. Đây là tổng trong CLI, chưa tính Docker/model startup; tải máy có thể làm thời gian thay đổi.

[Model trả lần đầu](answer_groups_actual_20261111.json), [cache hit](answer_groups_cache_20261111.json), [audit model](answer_groups_actual_20261111_audit.jsonl), [audit cache](answer_groups_cache_20261111_audit.jsonl).

## QA và giới hạn

QA độc lập `answer_speed_qa`: **82 tests PASS**; default noncompact và compact không yêu cầu nhóm khớp snapshot, source/gate/quote rules giữ nguyên. Offline replay bản phẳng cũ bị từ chối khi sinh và khi nằm trong cache hiện tại; bản đúng nhóm được dùng lại không gọi model.

QA đối chiếu thực tế: **nội dung và trình bày PASS cho đúng câu này**. Đủ các nhu cầu trong khoản, đúng ba nhóm người hỏi yêu cầu và có dòng riêng giữ phạm vi nhu cầu khác theo quy định pháp luật. Kết quả hữu hạn này không phải nghiệm thu mọi câu hỏi pháp lý hoặc hiệu lực hiện hành.

Snapshot trước sửa: `checkpoints/answer_groups_before_20261111.tar.gz`. [Hash bàn giao](answer_groups_hashes_20261111.json), [nhiệm vụ](answer_groups_task_20261111.json).

Nhập lại nguyên câu trong phiên terminal đang mở để nhận bản mới; mỗi câu được chạy bằng tiến trình con đọc code hiện tại. Không cần dừng model.
