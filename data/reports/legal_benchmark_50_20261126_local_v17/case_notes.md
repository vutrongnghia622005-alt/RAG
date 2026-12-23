# Ghi nhận nội dung và lỗi — benchmark ngày 26/11/2026

Đây là đối chiếu của AI theo corpus và log, không phải chấm điểm pháp lý của người duyệt. Không thay model, corpus, gold, prompt hoặc gate trong lượt chạy.

Cả 50 câu có cùng trạng thái, bản nháp, claims và phần trả lời được phục vụ như lượt `20261120_v17_awake_v2`. Các hạn chế dưới đây vẫn tái hiện; đây không phải bằng chứng chất lượng được cải thiện. Thời gian là số đo mới.

- **Q003 và Q019:** request bị cắt tại 1.024 output token (`response_incomplete`), không phục vụ raw chưa hoàn chỉnh. Lỗi lặp lại trong lượt giữ máy thức; giữ riêng với timeout do ngủ máy ở lượt trước.
- **Q009:** đã nêu đủ các cấp hành chính và phần hồ sơ về thành lập, nhập, chia, điều chỉnh, mốc và đường địa giới; phần này từng thiếu trong lượt detailed ngày 19/11.
- **Q045:** có ngày 10/11/2026 rõ ràng nhưng mẫu “còn hiệu lực không” bị hiểu thành hiện nay, tạo mâu thuẫn ngày và gate `needs_clarification`. Đây là hạn chế xử lý thời điểm, không phải thay đổi có chủ ý cho năm câu giả định.

- **Q026:** chỉ trả lời mức 30% cho lần thanh toán đầu. Thiếu mức 70% trước bàn giao, mức 50% cho bên bán có vốn đầu tư nước ngoài và điều kiện tiến độ xây dựng trong nguồn. Các mức trước bàn giao/FDI được câu hỏi yêu cầu rõ; qua kiểm trích dẫn không đồng nghĩa đủ nội dung.

- **Điều kiện đo cache:** không dùng cache đáp án hoặc vector truy vấn của ứng dụng. llama.cpp vẫn tái sử dụng KV của tiền tố prompt chung giữa các câu; không coi đây là phép đo mọi prompt ở trạng thái nguội. Số token/usage giữ đúng phản hồi server.

- **Q037:** model ghép nội dung của hai khoản nhưng chỉ dẫn S1; thiếu S2 cho giới hạn sở hữu nhà ở của người nước ngoài. Pipeline trả `partial_review`, chưa có bản tổng hợp hợp lệ. Không tự thêm trích dẫn hoặc đổi thành câu thành công trong benchmark.

- **Q016:** ghi sai số luật thành `27/2014/QH12` thay vì `27/2023/QH15`, đồng thời thiếu điều kiện nhà ở có sẵn được hỏi rõ. Điểm proxy vẫn 90/100 vì công thức không chấm mọi sai số hiệu hoặc ý nghĩa; không coi là 90% chính xác.
- **Q039:** chỉ trả lời các cổng dịch vụ trực tuyến, thiếu phần Điều 60 về phiếu Mẫu số 13/ĐK hoặc văn bản/hợp đồng yêu cầu và giới hạn sử dụng đúng mục đích. Pipeline trả bản một phần, thiếu S2.
- **Bộ đếm phần nguồn trong câu so sánh:** trường `missing_requested_section_count` dựa vào đầu đoạn nên vẫn có thể ghi 2 khi các mã nguồn S1/S2 đều đã được dẫn. Câu 36/38/40 có sai lệch chẩn đoán này. Điểm benchmark dùng tập citation thực, không dùng bộ đếm này; giữ nguyên public output để tái hiện lỗi.

- **Q047:** nhánh S1 theo Điều 89 khoản 1 Luật Nhà ở chỉ nêu tiền đề bán nhà ở xã hội hình thành trong tương lai, bỏ phần thanh toán có tiến độ và các mức 30%/70%/95% trực tiếp liên quan câu hỏi. Nhánh S2 giữ được 30%/70%/50% và tiến độ, khác với câu 26; không suy ra mọi nhánh giả định đều đầy đủ từ PASS kiểm soát nguồn.

- **Q017:** sau phần đầu đúng về thời điểm hoàn thành xây dựng, model suy ra rằng thuê đơn vị xây dựng sẽ không thuộc trường hợp trực tiếp đầu tư. Khoản được cung cấp không thiết lập sự loại trừ này. Bản nháp còn lộ metadata `điểm None, đoạn chữ [0:175]`. Trích dẫn đúng chuỗi không bảo đảm mọi suy diễn đều được nguồn hỗ trợ.
- **Q040:** phần khẳng định áp dụng cho mọi lý do hoặc thời gian hết hạn vượt quá nội dung cấm hành nghề được cung cấp; cần đối chiếu thêm trước khi sử dụng.
- **Q050:** nhánh Luật Nhà ở trả lời ngắn đúng phần nhà ở có sẵn, nhưng chưa giải thích rõ sự không khớp giữa tên luật/số hiệu và nội dung câu hỏi.

Không gán lại nhãn, tự sửa câu trả lời, thêm citation hoặc chạy lại riêng các câu lỗi để nâng điểm. Năm câu trả lời theo giả định chưa có gold nội dung mới được người duyệt xác nhận.
