# Trả lời câu cần làm rõ và câu đối chiếu nhiều căn cứ

Phiên bản hiện tại: `all_selected_sources_v17_isolated_assumptions`. Đây là cải thiện pipeline RAG trên dữ liệu hiện có; không huấn luyện lại trọng số hoặc đổi model.

## Hành vi

Câu thiếu tên văn bản hoặc thiếu Điều có thể được trả lời theo giả định khi tìm được nguồn phù hợp. Câu tên luật mâu thuẫn số hiệu giữ các nhánh tương ứng. CLI và web hiển thị rõ phạm vi giả định; câu hỏi gốc vẫn nằm trong kết quả và audit. Không tự coi một nguồn ứng viên là ý định chắc chắn của người hỏi.

Mỗi nhánh giả định có request riêng chứa đủ nguồn của nhánh đó và câu hỏi đã gắn đúng số hiệu, Điều/Khoản. Tên và số hiệu mâu thuẫn ban đầu không đi vào ngữ cảnh này; dẫn chiếu trong nguyên văn nguồn được giữ. Các đoạn do model viết được ghép theo thứ tự nguồn, không gọi một lượt tổng hợp chung cho các giả định khác nhau. Đoạn chứa đầu câu giả định khác, số hiệu hoặc tên luật đã biết nằm ngoài phạm vi nguồn bị loại. Nhánh lỗi không được tính là bản trả lời đầy đủ hoặc lưu vào cache đầy đủ.

Câu đối chiếu nhiều Điều/Khoản đã xác định rõ vẫn đọc các căn cứ cùng lúc, giải thích quan hệ giữa chúng và dẫn nguồn. Từng cặp Điều/Khoản phải có đủ nguồn; qua nhiều văn bản thì từng cặp phải gắn rõ văn bản tương ứng. Hỏi toàn Điều vẫn dùng một parent chứa đủ các chunk con; hỏi Khoản dùng chunk của Khoản. Không khôi phục giới hạn Top-5.

Câu không có nguồn, thiếu tham chiếu, văn bản sai, nguồn không khớp chữ/SHA hoặc hiệu lực tại thời điểm chưa xác minh vẫn bị chặn. Mẫu “còn hiệu lực không/chưa” được nhận diện. Câu hỏi định nghĩa điều kiện có hiệu lực của hợp đồng không mặc nhiên bị coi là hỏi hiệu lực hiện hành văn bản.

## Vì sao đổi cách xử lý

Kiểm thử native v16 phát hiện hai nguồn nằm cùng ngữ cảnh có thể bị model trộn vào một đoạn dù trích dẫn qua kiểm tra cấu trúc. Vì vậy, v16 không được nghiệm thu. Sau ba vòng sửa, Director ghi `REVISE`, tách nhiệm vụ giới hạn này và đổi sang cô lập từng nguồn thay vì tiếp tục thử prompt chung. Toàn bộ kết quả v15/v16 và báo cáo thất bại được giữ ở `../conditional_reasoning_20261119/`.

## Bằng chứng

- `full_tests.log`: 188 kiểm thử PASS; đầu ra benchmark fixture trong log không phải một lượt benchmark model mới.
- `ten_question_context_proof.json`: 10 câu chẩn đoán có nguồn đi tiếp; năm câu đối chiếu dùng ngữ cảnh chung, năm câu mơ hồ tách theo số nguồn ứng viên. Không dùng đáp án chuẩn trong prompt.
- `freeze_hashes.json`, `source_snapshot.tar.gz`: mã nguồn đóng băng và snapshot để tái hiện.
- `native_*.json`, `native_*_debug.json`, `native_*_retrieval.json`, `native_audit.jsonl`: kết quả thực, nguồn, raw model và lượt request; không dùng cache câu trả lời.
- `native_results.md`: cả ba câu hỏi và câu trả lời thực để đọc; `native_summary.json`: số liệu từ kết quả và audit, tổng bốn request, 1.648 input token, 594 output token.

| Câu DEV | Request model | Tổng thời gian | Quan sát |
|---|---:|---:|---|
| Tên luật mâu thuẫn số hiệu | 2 | 43,84 giây | Mỗi nhánh chỉ có nội dung thuộc nguồn của mình; không đặt sai tên luật hoặc lồng nhánh khác. |
| Thiếu tên luật, hỏi giới hạn nhà ở | 1 | 45,59 giây | Giữ 30%, 250 căn, các hoạt động và loại nhà; không thêm điều kiện như bản v16. |
| Đối chiếu hai Điều về chứng chỉ môi giới | 1 | 64,60 giây | Đủ hai ngưỡng 70/100 và việc không được tiếp tục hành nghề khi hết hạn. |

Đây là ba câu DEV, không phải thống kê hiệu năng chung. Nhánh phụ của câu mâu thuẫn số hiệu còn ngắn: chỉ nêu điều kiện nhà ở có sẵn, chưa nói thẳng nguồn đó không trả lời việc phân nhóm đất. Câu chứng chỉ còn có diễn giải khái quát về mọi lý do/thời gian hết hạn; cần người đọc đối chiếu. Tách nguồn đã sửa lỗi trộn nhánh quan sát được, chưa giải quyết mọi vấn đề về tính đầy đủ và suy luận.

Corpus 6.405 chunk, 6.415 vector, manifest, bộ nhãn và kết quả benchmark lịch sử giữ nguyên. Không chạy lại toàn bộ 50 câu trong nhiệm vụ này; không công bố điểm chính xác mới từ vài câu DEV.

## Sử dụng và giới hạn

Web đang phục vụ ở `http://127.0.0.1:8765`; tải lại trang để nhận nhãn giả định. Terminal dùng `bash scripts/local_rag.sh chat`; mở lại phiên chat cũ để nhận phần hiển thị mới.

Phục hồi từ khóa vẫn là heuristic, có thể thiếu cách hiểu. Guard số hiệu/tên luật và kiểm trích dẫn không chứng minh mọi diễn giải đều đúng; suy luận không thể kiểm hết bằng quy tắc này. Model 4B trên CPU còn chậm và bản nháp cần đối chiếu nội dung. Chưa xác nhận hiệu lực hiện hành từng Điều/Khoản, chưa fine-tune và chưa gọi dịch vụ trả phí.

## Nghiệm thu trong phạm vi

QA độc lập: **PASS có giới hạn**, 188 kiểm thử và ba câu native/bốn request đã được đối chiếu nguồn, context, raw response và audit. Xem `final_qa.md`. Director **APPROVE** phần kiểm nguồn, tách giả định, ghép đoạn và các lượt DEV đã kiểm; không chứng nhận mọi diễn giải pháp lý hoặc hiệu lực hiện hành. Web/model được giữ chạy; model đã rảnh sau các lượt thử.
