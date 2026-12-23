# Trả lời theo giả định và đối chiếu nhiều căn cứ

Yêu cầu: cho câu hỏi cần làm rõ hoặc cần suy luận đi tới model khi đã có nguồn phù hợp; giữ từ chối khi không có thông tin. Ngày hoàn thiện: 20/11/2026. Mã nhiệm vụ giữ ngày khởi tạo `conditional_reasoning_20261119`.

## Thay đổi

- Đường trả lời có thể phục hồi câu thiếu tên văn bản hoặc thiếu Điều bằng nguồn ứng viên, kèm phạm vi giả định hiển thị trong CLI và web. Thiếu Điều cần có cụm từ liên quan trong đúng văn bản được nêu. Câu Khoản trống hoặc chủ đề không có thông tin không tự chọn một nguồn.
- Tên luật mâu thuẫn số hiệu phải giữ đủ cả hai nhánh. Nguồn, số hiệu, Điều/Khoản, phiên bản và nhãn giả định được đối chiếu với câu hỏi gốc. Bỏ một nhánh hoặc tự đổi văn bản không qua cổng nguồn.
- Câu đối chiếu nhiều Khoản/Điều lấy đúng từng cặp. Nếu nhiều văn bản, từng cặp phải gắn rõ văn bản của nó. Hai nguồn có cùng số Điều/Khoản ở hai luật không bị gộp. Thiếu một cặp vẫn bị chặn.
- Model nhận yêu cầu giải thích căn cứ, cách áp dụng, quan hệ giữa quy định, điều kiện và giới hạn. Không coi giả định là sự thật; không thêm tình tiết. Đây là chỉnh truy xuất/prompt, không huấn luyện lại trọng số.
- Hỏi toàn Điều vẫn dùng một parent chứa đủ các chunk con theo thứ tự; hỏi Khoản dùng các chunk của Khoản tương ứng. Không thay bằng giới hạn Top-5.
- Kiểm văn bản nguồn, SHA, ký tự nguyên văn, trích dẫn, giới hạn ngữ cảnh và hiệu lực chưa xác minh tiếp tục áp dụng. Câu “còn hiệu lực không/chưa” được nhận diện như yêu cầu thời điểm; câu hỏi định nghĩa điều kiện có hiệu lực của hợp đồng không tự bị coi là hỏi hiệu lực hiện hành của văn bản.

`search()` và `allow_conditional=False` giữ đường tra cứu nghiêm ngặt đối với phạm vi mơ hồ. Chính sách cache chi tiết là `all_selected_sources_v16_conditional_reasoning`, có ngữ cảnh giả định trong khóa; không tái dùng câu trả lời từ chính sách cũ.

## Kiểm chứng và phiên bản

Vòng QA đầu phát hiện lỗi ràng buộc phạm vi và chọn nhiều Khoản. Vòng sửa 2 qua 185 kiểm thử, nhưng native v15 lặp chỉ dẫn nội bộ sau đầu câu giả định. Kết quả v15 được giữ nguyên, không dùng để nghiệm thu chất lượng bản v16. Vòng 3 đưa chỉ dẫn ra trước danh sách đầu câu, thêm kiểm thử vị trí và sửa nhận diện hiệu lực nêu trên. Không sửa tiếp sau bản đóng băng `v16_freeze_hashes.json`.

- `repair_tests.log`: 54 kiểm thử tập trung, PASS.
- `full_tests.log`: 185 kiểm thử, PASS trước sửa vị trí prompt.
- `v16_full_tests.log`: 185 kiểm thử, PASS trước bổ sung mẫu “còn hiệu lực không”.
- `v16_temporal_tests.log`: 15 kiểm thử tập trung sau bổ sung mẫu thời điểm, PASS.
- `repair_retrieval_proof.json`: 10 câu chẩn đoán từng bị chặn đã có đủ nguồn để đi tiếp theo chính sách mới; không dùng nhãn chuẩn trong truy xuất hoặc prompt.
- `native_v16/`: lượt chạy thực, không cache câu trả lời, giữ output, retrieval, debug thô và audit. Kết quả và QA cuối được ghi khi hoàn tất.
- `source_snapshot_v16_final.tar.gz`: source đóng băng để tái hiện. `legal_pipeline_before.py.txt` bổ sung bản gốc còn thiếu trong snapshot đầu, khôi phục từ snapshot benchmark và kiểm SHA trước khi lưu.

Corpus, vector, manifest, nhãn chuẩn và kết quả benchmark 50 câu lịch sử giữ nguyên. Không diễn giải các lượt DEV này thành một benchmark 50 câu mới hoặc tỷ lệ chính xác pháp lý.

## Giới hạn

Phục hồi bằng từ khóa là heuristic, không chứng minh đã tìm đủ mọi cách hiểu. Trích dẫn đúng không chứng minh toàn bộ diễn giải đúng hoặc đủ. Model 4B có thể bỏ sót nội dung; bản nháp vẫn cần người đọc đối chiếu nguồn. Chưa huấn luyện trọng số và chưa xác nhận hiệu lực hiện hành từng Điều/Khoản. Không gọi dịch vụ trả phí hoặc thay model.
