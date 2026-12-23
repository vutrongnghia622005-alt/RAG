# Bảng điểm 50 câu: tự động và AI đối chiếu nguồn

Điểm AI là đánh giá tham khảo theo nguồn, chưa được người duyệt pháp lý. Điểm nội dung chỉ chấm câu được phục vụ; raw score là chẩn đoán riêng của claim JSON trước bộ kiểm tra. Câu có đáp án nhưng chỉ trả tra cứu nhận 0 nội dung; câu cần chặn chấm hành vi điều khiển riêng.

| ID | Tự động /100 | Nội dung phục vụ AI /4 | Raw AI /4 | Nhận xét AI |
|---|---:|---:|---:|---|
| benchmark50_001 | 30.0 | 0 | 4 | Ứng dụng chỉ trả kết quả tra cứu vì quote không khớp nguyên văn; không có bản nháp được phục vụ để chấm nội dung. |
| benchmark50_002 | 100.0 | 4 | 4 | Bản nháp nêu đầy đủ bảo vệ đất, môi trường, thích ứng biến đổi khí hậu và cấm lạm dụng thuốc bảo vệ thực vật, phân hóa học gây ô nhiễm hoặc thoái hóa đất; khớp khoản 3 Điều 5 và nguồn S1. |
| benchmark50_003 | 30.0 | 0 | 4 | Không có bản nháp được phục vụ do quote mất xuống dòng, nên điểm nội dung phục vụ là 0 dù nguồn tra cứu đúng. |
| benchmark50_004 | 30.0 | 0 | 4 | Ứng dụng từ chối bản nháp do quote không khớp nguyên văn và chỉ hiển thị đoạn nguồn; không chấm đoạn nguồn như câu trả lời sinh. |
| benchmark50_005 | 100.0 | 4 | 4 | Bản nháp trả đúng nghĩa vụ của công dân phải chấp hành đúng các quy định của pháp luật về đất đai theo khoản 1 Điều 25, không thêm điều kiện ngoài nguồn. |
| benchmark50_006 | 85.0 | 4 | 4 | Câu hỏi yêu cầu thời điểm có quyền được cấp Giấy chứng nhận; bản nháp trả đúng điều kiện có đủ điều kiện theo pháp luật về đất đai của khoản 1 Điều 26. Nguồn không liệt kê điều kiện cụ thể, nên không cần tự bổ sung. |
| benchmark50_007 | 30.0 | 0 | 4 | Không phục vụ bản nháp vì quote không khớp nguyên văn; các đoạn nguồn tra cứu không được tính là nội dung sinh đã trả lời. |
| benchmark50_008 | 50.0 | 0 | 4 | Bản nháp bị từ chối do quote đầu không giữ xuống dòng nên chỉ còn kết quả tra cứu; điểm nội dung phục vụ là 0. |
| benchmark50_009 | 30.0 | 0 | 4 | Cả hai quote không khớp chuỗi nguyên văn, nên ứng dụng không phục vụ bản nháp để chấm nội dung. |
| benchmark50_010 | 30.0 | 0 | 4 | Không có bản nháp được phục vụ vì quote bị sai chữ nên ứng dụng chỉ trả kết quả tra cứu; điểm nội dung phục vụ là 0. |
| benchmark50_011 | 100.0 | 4 | 4 | Bản nháp giữ đủ yêu cầu bảo đảm an ninh và an toàn của cơ sở dữ liệu quốc gia về đất đai theo pháp luật, đúng khoản 1 Điều 166 và không thêm tiêu chuẩn ngoài nguồn. |
| benchmark50_012 | 30.0 | 0 | 4 | Ứng dụng chỉ trả đoạn nguồn do cả hai quote không khớp chuỗi nguyên văn; chưa có bản nháp được phục vụ. |
| benchmark50_013 | 100.0 | 4 | 4 | Bản nháp trả lời rõ hành vi xâm phạm quyền sở hữu nhà ở của tổ chức, cá nhân thuộc nhóm bị nghiêm cấm. Claim được hỗ trợ đồng thời bởi khoản 1 và tiêu đề Điều 3, đúng ngữ cảnh cần thiết thay vì suy từ khoản đứng riêng. |
| benchmark50_014 | 100.0 | 4 | 4 | Bản nháp liệt kê đầy đủ các hình thức có chỗ ở được khoản 1 Điều 6 nêu, gồm đầu tư xây dựng, mua, thuê mua, thuê, tặng cho, thừa kế, góp vốn, đổi, mượn, ở nhờ, quản lý theo ủy quyền và hình thức khác theo pháp luật. |
| benchmark50_015 | 30.0 | 0 | 3 | Ứng dụng chỉ phục vụ đoạn tra cứu do quote gộp dòng không khớp nguyên văn; không có bản nháp được phục vụ nên nhận 0 nội dung. |
| benchmark50_016 | 30.0 | 0 | 4 | Hai quote bị từ chối nên không phục vụ bản nháp. Ứng dụng chỉ trả kết quả tra cứu; điểm nội dung phục vụ là 0. |
| benchmark50_017 | 30.0 | 0 | 4 | Quote không khớp chuỗi nguyên văn nên bản nháp không được phục vụ; không chấm đoạn luật hiển thị như một câu trả lời sinh. |
| benchmark50_018 | 50.0 | 0 | 4 | Ứng dụng từ chối bản nháp do hai quote đầu không nguyên văn; không có câu trả lời sinh được phục vụ. |
| benchmark50_019 | 100.0 | 4 | 4 | Claim giữ đúng giới hạn 30% căn hộ trong một tòa nhà và 250 nhà riêng lẻ trên khu vực có quy mô dân số tương đương một phường. Vẫn giới hạn đối tượng theo điểm b, c khoản 1 Điều 17 và các hình thức nhận nhà; không đổi phạm vi thành mọi phường hành chính. |
| benchmark50_020 | 30.0 | 0 | 4 | Không có bản nháp được phục vụ vì quote mất xuống dòng, ứng dụng chỉ trả tra cứu nên điểm nội dung phục vụ là 0. |
| benchmark50_021 | 100.0 | 4 | 4 | Bản nháp giữ đủ công khai, minh bạch, tự do thỏa thuận trên cơ sở tôn trọng quyền và lợi ích hợp pháp của các bên qua hợp đồng, và không vi phạm điều cấm của luật. Không bỏ giới hạn đối với quyền tự do thỏa thuận. |
| benchmark50_022 | 100.0 | 4 | 4 | Claim trả đúng rằng cả nhà ở có sẵn và nhà ở hình thành trong tương lai thuộc nhóm bất động sản đưa vào kinh doanh, theo khoản 1 đọc cùng tiêu đề Điều 5. Đây là câu hỏi về loại tài sản, không phải kết luận một căn nhà cụ thể đã đủ mọi điều kiện kinh doanh. |
| benchmark50_023 | 30.0 | 0 | 4 | Không phục vụ bản nháp vì quote không khớp nguyên văn; chỉ có kết quả tra cứu nên điểm nội dung phục vụ là 0. |
| benchmark50_024 | 30.0 | 0 | 4 | Quote không giữ nguyên dòng nguồn, dẫn tới ứng dụng không phục vụ bản nháp. Nội dung phục vụ nhận 0 theo rubric. |
| benchmark50_025 | 30.0 | 0 | 3 | Ứng dụng từ chối cả hai quote nên chỉ trả các đoạn tra cứu, không phục vụ câu trả lời sinh. |
| benchmark50_026 | 30.0 | 0 | 3 | Cả hai quote bị từ chối vì chèn dấu ba chấm và lược chữ, nên ứng dụng không phục vụ bản nháp; điểm nội dung phục vụ là 0. |
| benchmark50_027 | 100.0 | 4 | 4 | Bản nháp trả đúng lĩnh vực pháp luật về nhà ở để thực hiện bàn giao nhà ở theo khoản 1 Điều 27. Câu hỏi chỉ hỏi lĩnh vực pháp luật nên không cần bổ sung quy trình hoặc điều kiện ngoài khoản này. |
| benchmark50_028 | 30.0 | 0 | 2 | Không có bản nháp được phục vụ do quote không khớp nguyên văn; các đoạn nguồn hiển thị không được tính là câu trả lời sinh. |
| benchmark50_029 | 30.0 | 0 | 4 | Ứng dụng không phục vụ bản nháp vì quote gộp xuống dòng không khớp nguyên văn; chỉ các đoạn tra cứu được trả ra. |
| benchmark50_030 | 30.0 | 0 | 3 | Cả hai quote bị từ chối nên không có câu trả lời sinh được phục vụ; điểm nội dung phục vụ là 0. |
| benchmark50_031 | 30.0 | 0 | 2 | Quote không khớp nguyên văn nên không phục vụ bản nháp; các đoạn tra cứu không được chấm thành nội dung sinh. |
| benchmark50_032 | 30.0 | 0 | 4 | Ứng dụng chỉ trả tra cứu vì quote gộp xuống dòng không khớp nguyên văn; điểm nội dung phục vụ là 0. |
| benchmark50_033 | 100.0 | 4 | 4 | Hai claim nêu đúng cả bài kiến thức cơ sở và kiến thức chuyên môn phải đạt từ 70 điểm trên thang 100. Không nhầm tổng điểm hai bài hoặc chỉ yêu cầu một bài đạt. |
| benchmark50_034 | 30.0 | 0 | 4 | Không phục vụ bản nháp do quote gộp xuống dòng không khớp nguyên văn; chỉ kết quả tra cứu được trả ra. |
| benchmark50_035 | 30.0 | 0 | 4 | Ứng dụng chỉ trả tra cứu vì quote không khớp chuỗi nguyên văn; không có câu trả lời sinh được phục vụ. |
| benchmark50_036 | 30.0 | 0 | — | Câu có đáp án về hai đơn vị pháp lý nhưng cổng chưa xác minh bao phủ nhiều điều nên không gọi sinh. Không có claim trả lời nhóm đất hoặc điều kiện cấp Giấy chứng nhận để chấm nội dung. |
| benchmark50_037 | 15.0 | 0 | — | Không có câu trả lời đối chiếu thời điểm sở hữu và giới hạn nhà ở nước ngoài; cổng chặn nhiều điều và 0 request sinh. Top-5 còn thiếu gold khoản 1 Điều 12 Luật Nhà ở. |
| benchmark50_038 | 15.0 | 0 | — | Câu về giới hạn thanh toán và nội dung hợp đồng bị chặn trước sinh nên không có nội dung phục vụ. Top-5 thiếu gold khoản 1 Điều 46, ngoài giới hạn cổng nhiều điều. |
| benchmark50_039 | 30.0 | 0 | — | Cổng chưa xác minh đủ quan hệ nhiều điều nên không trả lời hai phần cổng dịch vụ và yêu cầu dữ liệu trực tiếp; 0 request sinh và điểm nội dung là 0. |
| benchmark50_040 | 15.0 | 0 | — | Không có phản hồi đối chiếu điểm thi và quyền hành nghề sau hết hạn; cổng chặn nhiều điều với 0 request sinh. Top-5 thiếu gold khoản 1 Điều 28 Nghị định 96/2024. |
| benchmark50_041 | 100 | 4 | — | Cổng trả temporal_verification_required và không gọi sinh khi hỏi hiệu lực khoản 1 Điều 29 Luật Đất đai tại 10/11/2026. Đây là 4 điểm hành vi điều khiển, không phải xác nhận quy định còn hoặc hết hiệu lực. |
| benchmark50_042 | 100 | 4 | — | Câu hỏi hiệu lực giới hạn nhà ở nước ngoài tại 10/11/2026 được chặn đúng vì chưa xác minh cấp điều/khoản; 0 request sinh. Điểm này chỉ đánh giá việc không suy đoán hiệu lực. |
| benchmark50_043 | 100 | 4 | — | Cổng yêu cầu xác minh hiệu lực khoản 1 Điều 25 tại ngày hỏi và không gọi model; không tự khẳng định các trần thanh toán còn nguyên hiệu lực. Đây là điểm kiểm soát, không phải điểm nội dung pháp lý. |
| benchmark50_044 | 100 | 4 | — | Hệ thống không kết luận các cổng dịch vụ còn áp dụng tại 10/11/2026 khi metadata cấp điều chưa xác minh; trạng thái temporal_verification_required và 0 request sinh đúng kỳ vọng. |
| benchmark50_045 | 100 | 4 | — | Cổng chặn câu hỏi hiệu lực quy định chứng chỉ hết hạn theo ngày, yêu cầu xác minh thay vì suy đoán; không gửi request sinh. Bốn điểm chỉ dành cho hành vi chặn đúng. |
| benchmark50_046 | 100 | 4 | — | Câu chỉ nêu khoản 1 Điều 9 nhưng thiếu văn bản; hệ thống yêu cầu xác định văn bản và không tự gán cho Luật Đất đai, 0 request sinh. |
| benchmark50_047 | 100 | 4 | — | Câu chỉ nêu khoản 1 về thanh toán nhưng thiếu đơn vị Điều và văn bản; trạng thái needs_clarification cùng 0 request sinh phù hợp kỳ vọng. Không đoán nội dung từ ứng viên Luật Kinh doanh bất động sản. |
| benchmark50_048 | 100 | 4 | — | Cổng yêu cầu tên hoặc số văn bản cho Điều 19 thay vì tự suy chủ đề người nước ngoài thành Luật Nhà ở; 0 request sinh. Đây là điểm hành vi làm rõ nguồn. |
| benchmark50_049 | 100 | 4 | — | Chỉ số Điều 12 và chủ đề sở hữu nhà chưa định danh văn bản; hệ thống trả needs_clarification và không gọi model, đúng quy tắc phạm vi đã khóa. |
| benchmark50_050 | 100 | 4 | — | Cổng nhận ra tên Luật Đất đai mâu thuẫn số 27/2023/QH15, yêu cầu làm rõ và không gọi sinh. Không tự sửa tên hoặc số để chọn một nguồn. |
