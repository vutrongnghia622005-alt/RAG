# Chọn chunk theo Điều / Khoản — 12/11/2026

## Quy tắc mới

- Chỉ nêu Điều: lấy **một chunk toàn Điều** từ các phần đã accepted, đưa nguyên toàn văn vào **một ngữ cảnh/một request model** nếu vừa giới hạn8.192 token.
- Nêu Khoản trong Điều: chỉ lấy chunk của Khoản đó, không thêm phần mở đầu hoặc các khoản khác.
- Câu không nêu Điều/Khoản giữ luồng tìm theo nội dung hiện tại. Các cổng nguồn, ngày hiệu lực, tên/số văn bản và giới hạn ngữ cảnh vẫn áp dụng.

Ví dụ thực dữ liệu: Điều45 Luật Đất đai là một parent chứa chín phần gốc, gồm tiêu đề và tám khoản. Khoản2 Điều45 chỉ có một chunk khoản2. Điều1 Luật Nhà ở là một parent chứa ba phần gốc; Khoản2 Điều1 chỉ trả đúng khoản2.

## Dữ liệu và provenance

Chunk toàn Điều là view ghép đúng các text accepted theo document/version/article/source-unit. Không dùng bản unit còn extracted_unverified, không sửa corpus/embedding/index đóng băng. ID parent ổn định và không có vector_index; child IDs, offsets và source spans/files được giữ. 1.791 parent thực trong corpus được đối chiếu: không có lỗi tái dựng từ pages_clean; 6.405 child và6.415 embedding passages không bị nhân đôi nội dung.

`build_evidence` tiếp tục kiểm raw source SHA và chữ theo source spans; parent còn phải có danh sách thành viên đủ, offsets liên tục, quality accepted và spans tương ứng. Member bị sửa, thiếu hoặc trùng bị từ chối. Khi model trả cả Điều, các paragraph có thể dùng chung nguồn S1, nhưng anchor mỗi khoản được lấy từ đúng offsets của khoản bên trong parent. Anchor xác minh xuất xứ, chưa chứng minh suy luận pháp lý.

Câu hỏi vẫn được giữ khi đưa cả Điều vào model; hỏi thừa kế trong Điều45 không bị đổi thành nhiệm vụ trả lời tất cả khoản nếu câu hỏi không yêu cầu toàn Điều. Yêu cầu toàn Điều có nhãn từng Khoản theo metadata. Nếu Điều quá dài, chỉ tách ngữ cảnh để không vượt giới hạn; không âm thầm bỏ phần nguồn.

## Kiểm chứng

148 tests PASS; QA độc lập đã chạy lại và đối chiếu toàn bộ parent. Test kiểm tra một model call cho một Điều, riêng Khoản, shared-source anchors, cache, rejected member trace, giữ trọng tâm câu hỏi và bộ đếm đoạn không nhầm một nguồn với tám khoản.

Lượt native v14 đã hoàn tất: một chunk toàn Điều 45, chín thành viên gốc, một ngữ cảnh, một request model và tám đoạn cho tám khoản. Toàn văn nguồn 5.030 ký tự nằm liên tục trong prompt. Input 1.879 token, output thực tế 1.180 token, ngân sách output 4.096 và 64 token dự phòng; tổng trần 6.039 nằm dưới context 8.192. Tra cứu 0,584 giây; sinh 266,700 giây; tổng 267,496 giây. Không timeout, không cắt đầu ra, không có lượt tổng hợp hoặc ghép tám request riêng. Đây là một lần đo trên CPU, không phải cam kết tốc độ chung.

Bản v13 trước đó đã đúng định tuyến nhưng rút gọn danh sách giấy chứng nhận ở khoản 1 và 4. Cache v13 được chuyển riêng để rà; v14 thêm chỉ dẫn chung giữ đủ danh sách lựa chọn, đổi khóa policy và chạy mới. Bản v14 nêu đủ bốn loại giấy chứng nhận, giữ các khoản và ngoại lệ; QA độc lập đã PASS với giới hạn: kiểm chứng câu đã ghi, không bảo đảm mọi câu tương lai hoặc hiệu lực hiện hành. Kiểm trích dẫn/định dạng không tự chứng minh suy luận hoặc hiệu lực hiện hành.

Kết quả: [native v14](article_scope_article45_v14_20261112.json), [audit](article_scope_article45_v14_20261112_audit.jsonl), [metrics](article_scope_routing_metrics_20261112.json). Bộ 148 tests đạt trong 7,954 giây sau thay đổi v14. Dòng thống kê 50 câu từ test fixture không phải benchmark 50 câu chạy mới.

Nguồn cấu hình/test: [hash](article_scope_routing_hashes_20261112.json), [task](article_scope_routing_task_20261112.json). Snapshot trước đổi: `checkpoints/article_scope_before_20261112.tar.gz`. Các báo cáo chia riêng từng khoản v12 là lịch sử, không còn là mặc định cho câu chỉ hỏi Điều.

## Phạm vi bàn giao

Không sửa corpus, embedding, index hoặc benchmark đóng băng. Không chạy dịch vụ trả phí. Mở lại terminal bằng `bash scripts/local_rag.sh chat` để phiên mới nhận mã hiện tại. Bản nháp vẫn cần người dùng duyệt nội dung; chưa nghiệm thu hiệu lực pháp lý hiện hành.

Cache replay cùng câu: hit, không gọi model, claims giống hệt, tổng 2.166 giây; nguồn và trích dẫn vẫn được kiểm lại.

QA cuối: [báo cáo độc lập](article_scope_routing_qa_20261112.md). QA chạy riêng 36 tests đạt, kiểm toàn bộ tám đoạn với nguồn và xác nhận một context/request. Snapshot bàn giao chỉ chứa mã và bằng chứng của thay đổi này; cần corpus/model/runtime sẵn có để chạy.
