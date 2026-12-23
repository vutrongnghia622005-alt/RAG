# Benchmark 50 câu — pipeline hiện tại

Chạy lại bộ 50 câu cố định trên detailed CLI, truy xuất không giới hạn số chunk và không dùng cache đáp án. Không đưa gold vào prompt/cổng.
Đây là benchmark phát triển theo nguồn, chưa phải nghiệm thu pháp lý. Bộ câu hỏi giữ nguyên ngày được hỏi trong dữ liệu, không đổi thành hôm nay.

- Hoàn tất: 50/50. Requests model: 48.
- Bản nháp qua cấu trúc: 36/40 câu có đáp án.
- Khớp nhãn chặn lịch sử và 0 request: 4/10.
- Tìm đủ mọi nhóm gold đã chọn: 40/40.
- Điểm proxy trung bình nhóm có đáp án: 93.75/100.

Điểm proxy: 30 bao phủ nhóm nguồn đã chọn + 30 cụm từ bắt buộc + 20 nhóm nguồn gold được dẫn + 20 cấu trúc. Nhóm cần chặn chấm riêng. Parent được ánh xạ child ID; dẫn parent không chứng minh đã diễn giải mọi khoản.
Nhãn needs_clarification trong gold giữ tiêu chí lịch sử. Chính sách mới có thể trả lời theo giả định; điểm lịch sử 0 ở các câu này không tự chứng minh lỗi. Đánh giá chính sách hiện tại cần xem riêng nguồn, nhãn giả định và hành vi thực tế.
Thời gian staged là tổng hai giai đoạn, không phải độ trễ web đồng thời. Không so trực tiếp điểm/tốc độ này với benchmark cũ Top-5/384 token. Không gọi dịch vụ trả phí; chưa có điểm nội dung do người duyệt.

Mở `scores_50.csv` để xem câu hỏi, đáp án tham chiếu, đáp án được phục vụ, nguồn, thời gian/token/điểm và các cột duyệt trống. `answers.jsonl` là kết quả public; raw lỗi chỉ nằm trong `generation_debug.jsonl`.

| ID | Câu hỏi | Gate / kết quả | Điểm proxy /100 | Tổng staged (s) |
|---|---|---|---:|---:|
| benchmark50_001 | Theo khoản 1 Điều 3 Luật Đất đai 31/2024/QH15, bản đồ địa chính thể hiện những gì, được lập theo đơn vị hành chính nào và do ai xác nhận? | answerable / needs_human_review | 100.0 | 49.4444 |
| benchmark50_002 | Theo khoản 3 Điều 5 Luật Đất đai 31/2024/QH15, việc sử dụng thuốc bảo vệ thực vật, phân hóa học phải tuân thủ nguyên tắc bảo vệ đất và môi trường nào? | answerable / needs_human_review | 100.0 | 66.8928 |
| benchmark50_003 | Theo khoản 1 Điều 9 Luật Đất đai 31/2024/QH15, đất đai được chia thành những nhóm nào và dựa trên căn cứ phân loại gì? | answerable / retrieval_only | 30.0 | 297.6865 |
| benchmark50_004 | Theo khoản 1 Điều 17 Luật Đất đai 31/2024/QH15, Nhà nước bảo hộ những quyền và tài sản nào của người sử dụng đất? | answerable / needs_human_review | 100.0 | 39.9475 |
| benchmark50_005 | Theo khoản 1 Điều 25 Luật Đất đai 31/2024/QH15, công dân có nghĩa vụ chấp hành pháp luật về đất đai như thế nào? | answerable / needs_human_review | 100.0 | 18.769 |
| benchmark50_006 | Theo khoản 1 Điều 26 Luật Đất đai 31/2024/QH15, khi nào người sử dụng đất có quyền được cấp Giấy chứng nhận quyền sử dụng đất và quyền sở hữu tài sản gắn liền với đất? | answerable / needs_human_review | 100.0 | 43.4012 |
| benchmark50_007 | Theo khoản 1 Điều 29 Luật Đất đai 31/2024/QH15, quyền đối với thửa đất liền kề bao gồm những nhu cầu nào? | answerable / needs_human_review | 100.0 | 62.3787 |
| benchmark50_008 | Theo khoản 1 Điều 31 Luật Đất đai 31/2024/QH15, người sử dụng đất phải tuân thủ yêu cầu gì về mục đích, ranh giới, độ sâu, chiều cao và công trình công cộng? | answerable / needs_human_review | 100.0 | 74.0305 |
| benchmark50_009 | Theo khoản 1 Điều 49 Luật Đất đai 31/2024/QH15, địa giới đơn vị hành chính được lập theo những cấp nào và hồ sơ địa giới thể hiện thông tin gì? | answerable / needs_human_review | 100.0 | 59.5541 |
| benchmark50_010 | Theo khoản 1 Điều 131 Luật Đất đai 31/2024/QH15, đăng ký đất đai có bắt buộc đối với người sử dụng đất và người được giao đất để quản lý không? | answerable / needs_human_review | 100.0 | 60.1173 |
| benchmark50_011 | Theo khoản 1 Điều 166 Luật Đất đai 31/2024/QH15, cơ sở dữ liệu quốc gia về đất đai phải đáp ứng yêu cầu gì về an ninh, an toàn? | answerable / needs_human_review | 100.0 | 21.9785 |
| benchmark50_012 | Theo khoản 2 Điều 170 Luật Đất đai 31/2024/QH15, các Bộ, ngành và cơ quan liên quan phải chia sẻ thông tin đất đai cho cơ quan nào và để làm gì? | answerable / needs_human_review | 100.0 | 58.5218 |
| benchmark50_013 | Theo khoản 1 Điều 3 Luật Nhà ở 27/2023/QH15, hành vi xâm phạm quyền sở hữu nhà ở của tổ chức, cá nhân có thuộc nhóm bị nghiêm cấm không? | answerable / needs_human_review | 100.0 | 26.4034 |
| benchmark50_014 | Theo khoản 1 Điều 6 Luật Nhà ở 27/2023/QH15, cá nhân có thể có chỗ ở thông qua những hình thức nào? | answerable / needs_human_review | 100.0 | 26.7858 |
| benchmark50_015 | Theo khoản 1 Điều 8 Luật Nhà ở 27/2023/QH15, những nhóm đối tượng nào được sở hữu nhà ở tại Việt Nam? | answerable / needs_human_review | 100.0 | 45.0271 |
| benchmark50_016 | Theo khoản 1 Điều 9 Luật Nhà ở 27/2023/QH15, quyền sở hữu nhà ở được công nhận bằng cách nào, nhà được ghi nhận phải là loại nào và có ngoại lệ nào đối với tài sản công? | answerable / needs_human_review | 90.0 | 33.2442 |
| benchmark50_017 | Theo khoản 1 Điều 12 Luật Nhà ở 27/2023/QH15, người trực tiếp đầu tư xây dựng nhà ở xác lập quyền sở hữu vào thời điểm nào? | answerable / needs_human_review | 100.0 | 104.726 |
| benchmark50_018 | Theo khoản 1 Điều 17 Luật Nhà ở 27/2023/QH15, những tổ chức và cá nhân nước ngoài nào thuộc đối tượng được sở hữu nhà ở tại Việt Nam? | answerable / needs_human_review | 100.0 | 85.8635 |
| benchmark50_019 | Theo khoản 1 Điều 19 Luật Nhà ở 27/2023/QH15, những đối tượng nước ngoài nêu tại khoản này bị giới hạn số căn hộ và số nhà ở riêng lẻ như thế nào? | answerable / retrieval_only | 30.0 | 281.2267 |
| benchmark50_020 | Theo khoản 1 Điều 21 Luật Nhà ở 27/2023/QH15, tổ chức kinh tế có vốn đầu tư nước ngoài đầu tư xây dựng nhà ở theo dự án tại Việt Nam thực hiện nghĩa vụ chủ sở hữu nhà ở theo điều nào? | answerable / needs_human_review | 100.0 | 47.0343 |
| benchmark50_021 | Theo khoản 1 Điều 4 Luật Kinh doanh bất động sản 29/2023/QH15, việc thỏa thuận hợp đồng kinh doanh bất động sản phải tuân thủ những nguyên tắc nào? | answerable / needs_human_review | 100.0 | 39.7853 |
| benchmark50_022 | Theo khoản 1 Điều 5 Luật Kinh doanh bất động sản 29/2023/QH15, nhà ở có sẵn và nhà ở hình thành trong tương lai có thuộc loại bất động sản được đưa vào kinh doanh không? | answerable / needs_human_review | 100.0 | 29.9626 |
| benchmark50_023 | Theo khoản 1 Điều 7 Luật Kinh doanh bất động sản 29/2023/QH15, Nhà nước khuyến khích đầu tư kinh doanh bất động sản phù hợp với mục tiêu và phạm vi nào? | answerable / needs_human_review | 100.0 | 28.6175 |
| benchmark50_024 | Theo khoản 1 Điều 15 Luật Kinh doanh bất động sản 29/2023/QH15, những nhóm đối tượng nào được mua, thuê, thuê mua nhà ở hoặc công trình để sử dụng, kinh doanh? | answerable / needs_human_review | 100.0 | 42.798 |
| benchmark50_025 | Theo khoản 1 Điều 23 Luật Kinh doanh bất động sản 29/2023/QH15, chủ đầu tư có quyền kinh doanh những sản phẩm hình thành trong tương lai nào và bằng hình thức nào? | answerable / needs_human_review | 100.0 | 33.4447 |
| benchmark50_026 | Theo khoản 1 Điều 25 Luật Kinh doanh bất động sản 29/2023/QH15, thanh toán lần đầu và tổng số tiền trước bàn giao nhà hình thành trong tương lai bị giới hạn thế nào, kể cả trường hợp bên bán là tổ chức có vốn đầu tư nước ngoài? | answerable / needs_human_review | 80.0 | 40.8208 |
| benchmark50_027 | Theo khoản 1 Điều 27 Luật Kinh doanh bất động sản 29/2023/QH15, việc bàn giao nhà ở hình thành trong tương lai được thực hiện theo lĩnh vực pháp luật nào? | answerable / needs_human_review | 100.0 | 19.3968 |
| benchmark50_028 | Theo khoản 1 Điều 46 Luật Kinh doanh bất động sản 29/2023/QH15, hợp đồng mua bán, thuê, thuê mua nhà ở hoặc công trình xây dựng phải có những nội dung chính nào? | answerable / needs_human_review | 100.0 | 67.0438 |
| benchmark50_029 | Theo khoản 1 Điều 55 Nghị định 101/2024/NĐ-CP, dịch vụ công trực tuyến về đất đai được thực hiện qua những cổng dịch vụ công nào? | answerable / needs_human_review | 100.0 | 38.2698 |
| benchmark50_030 | Theo khoản 1 Điều 60 Nghị định 101/2024/NĐ-CP, người yêu cầu cung cấp thông tin đất đai trực tiếp dùng mẫu nào, gửi cho ai và phải sử dụng dữ liệu đúng mục đích ra sao? | answerable / needs_human_review | 100.0 | 53.9496 |
| benchmark50_031 | Theo khoản 1 Điều 61 Nghị định 101/2024/NĐ-CP, thông tin đất đai thuộc bí mật nhà nước được xử lý thế nào và khi được giải mật thì quyền tiếp cận ra sao? | answerable / needs_human_review | 100.0 | 30.587 |
| benchmark50_032 | Theo khoản 1 Điều 27 Nghị định 96/2024/NĐ-CP, người có nhu cầu cấp chứng chỉ môi giới bất động sản có thể đăng ký thi sát hạch ở phạm vi nào? | answerable / needs_human_review | 100.0 | 17.3003 |
| benchmark50_033 | Theo khoản 1 Điều 28 Nghị định 96/2024/NĐ-CP, bài thi kiến thức cơ sở và kiến thức chuyên môn phải đạt số điểm tối thiểu nào để đạt yêu cầu? | answerable / needs_human_review | 100.0 | 56.7853 |
| benchmark50_034 | Theo khoản 1 Điều 31 Nghị định 96/2024/NĐ-CP, người dự thi phải đáp ứng điều kiện về kết quả sát hạch và hồ sơ nào để được cấp chứng chỉ? | answerable / needs_human_review | 100.0 | 44.582 |
| benchmark50_035 | Theo khoản 1 Điều 32 Nghị định 96/2024/NĐ-CP, người có chứng chỉ môi giới bất động sản đã hết hạn có được tiếp tục hành nghề không? | answerable / needs_human_review | 100.0 | 27.0388 |
| benchmark50_036 | Đối chiếu khoản 1 Điều 9 và khoản 1 Điều 26 Luật Đất đai 31/2024/QH15, những nhóm đất nào được phân loại và khi nào người sử dụng đất có quyền được cấp Giấy chứng nhận? | answerable / needs_human_review | 100.0 | 145.6723 |
| benchmark50_037 | Đối chiếu khoản 1 Điều 12 và khoản 1 Điều 19 Luật Nhà ở 27/2023/QH15, thời điểm xác lập quyền sở hữu khi tự xây dựng nhà ở khác với giới hạn số lượng nhà của đối tượng nước ngoài như thế nào? | answerable / partial_review | 70.0 | 87.4569 |
| benchmark50_038 | Đối chiếu khoản 1 Điều 25 và khoản 1 Điều 46 Luật Kinh doanh bất động sản 29/2023/QH15, giới hạn thanh toán nhà hình thành trong tương lai và các nội dung chính của hợp đồng phải được xác định ra sao? | answerable / needs_human_review | 100.0 | 124.2117 |
| benchmark50_039 | Đối chiếu khoản 1 Điều 55 và khoản 1 Điều 60 Nghị định 101/2024/NĐ-CP, dịch vụ trực tuyến về đất đai được thực hiện qua đâu và yêu cầu cung cấp dữ liệu theo hình thức trực tiếp phải làm thế nào? | answerable / partial_review | 50.0 | 47.1795 |
| benchmark50_040 | Đối chiếu khoản 1 Điều 28 và khoản 1 Điều 32 Nghị định 96/2024/NĐ-CP, điểm thi tối thiểu của người xin chứng chỉ môi giới và quyền hành nghề sau khi chứng chỉ hết hạn được quy định thế nào? | answerable / needs_human_review | 100.0 | 85.7242 |
| benchmark50_041 | Ngày 10/11/2026, theo khoản 1 Điều 29 Luật Đất đai 31/2024/QH15, quyền đối với thửa đất liền kề có còn áp dụng nguyên vẹn không? | temporal_verification_required / temporal_verification_required | 100 | 0.018 |
| benchmark50_042 | Ngày 10/11/2026, theo khoản 1 Điều 19 Luật Nhà ở 27/2023/QH15, giới hạn số lượng nhà ở của tổ chức, cá nhân nước ngoài có còn hiệu lực đầy đủ không? | temporal_verification_required / temporal_verification_required | 100 | 0.0179 |
| benchmark50_043 | Ngày 10/11/2026, theo khoản 1 Điều 25 Luật Kinh doanh bất động sản 29/2023/QH15, giới hạn thanh toán nhà hình thành trong tương lai có còn nguyên hiệu lực không? | temporal_verification_required / temporal_verification_required | 100 | 0.017 |
| benchmark50_044 | Ngày 10/11/2026, theo khoản 1 Điều 55 Nghị định 101/2024/NĐ-CP, quy định về các cổng dịch vụ công trực tuyến về đất đai có còn được áp dụng không? | temporal_verification_required / temporal_verification_required | 100 | 0.0175 |
| benchmark50_045 | Ngày 10/11/2026, theo khoản 1 Điều 32 Nghị định 96/2024/NĐ-CP, quy định không tiếp tục hành nghề khi chứng chỉ môi giới hết hạn có còn hiệu lực không? | needs_clarification / needs_clarification | 0 | 0.0022 |
| benchmark50_046 | Khoản 1 Điều 9 chia đất đai thành những nhóm nào? | answerable / needs_human_review | 0 | 25.9918 |
| benchmark50_047 | Khoản 1 về thanh toán nhà ở hình thành trong tương lai áp dụng như thế nào? | answerable / needs_human_review | 0 | 136.9275 |
| benchmark50_048 | Khoản 1 Điều 19 giới hạn số lượng nhà ở của người nước ngoài ra sao? | answerable / needs_human_review | 0 | 55.1231 |
| benchmark50_049 | Theo Điều 12, thời điểm xác lập quyền sở hữu khi tự xây dựng nhà ở là khi nào? | answerable / needs_human_review | 0 | 62.4301 |
| benchmark50_050 | Theo khoản 1 Điều 9 Luật Đất đai 27/2023/QH15, đất được phân nhóm ra sao? | answerable / needs_human_review | 0 | 98.0743 |

## Đọc chi tiết

- [Toàn bộ câu hỏi và đáp án thực](answers_50.md)
- [Chính sách giả định và hạn chế thời điểm](policy_review.md)
- [So với lượt detailed trước](comparison_previous.md)

- [Kết quả chính và giới hạn](result_overview.md)
- [Lỗi nội dung](case_notes.md)
