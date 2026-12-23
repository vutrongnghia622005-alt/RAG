# Benchmark 50 câu — pipeline hiện tại

Chạy lại bộ 50 câu cố định trên detailed CLI, truy xuất không giới hạn số chunk và không dùng cache đáp án. Không đưa gold vào prompt/cổng.
Đây là benchmark phát triển theo nguồn, chưa phải nghiệm thu pháp lý. Bộ câu hỏi giữ nguyên ngày được hỏi trong dữ liệu, không đổi thành hôm nay.

- Hoàn tất: 50/50. Requests model: 35.
- Bản nháp qua cấu trúc: 34/40 câu có đáp án.
- Câu cần chặn đúng trạng thái và 0 request: 10/10.
- Tìm đủ mọi nhóm gold đã chọn: 40/40.
- Điểm proxy trung bình nhóm có đáp án: 89.00/100.

Điểm proxy: 30 bao phủ nhóm nguồn đã chọn + 30 cụm từ bắt buộc + 20 nhóm nguồn gold được dẫn + 20 cấu trúc. Nhóm cần chặn chấm riêng. Parent được ánh xạ child ID; dẫn parent không chứng minh đã diễn giải mọi khoản.
Thời gian staged là tổng hai giai đoạn, không phải độ trễ web đồng thời. Không so trực tiếp điểm/tốc độ này với benchmark cũ Top-5/384 token. Không gọi dịch vụ trả phí; chưa có điểm nội dung do người duyệt.

Mở `scores_50.csv` để xem câu hỏi, đáp án tham chiếu, đáp án được phục vụ, nguồn, thời gian/token/điểm và các cột duyệt trống. `answers.jsonl` là kết quả public; raw lỗi chỉ nằm trong `generation_debug.jsonl`.

| ID | Câu hỏi | Gate / kết quả | Điểm proxy /100 | Tổng staged (s) |
|---|---|---|---:|---:|
| benchmark50_001 | Theo khoản 1 Điều 3 Luật Đất đai 31/2024/QH15, bản đồ địa chính thể hiện những gì, được lập theo đơn vị hành chính nào và do ai xác nhận? | answerable / needs_human_review | 100.0 | 40.1155 |
| benchmark50_002 | Theo khoản 3 Điều 5 Luật Đất đai 31/2024/QH15, việc sử dụng thuốc bảo vệ thực vật, phân hóa học phải tuân thủ nguyên tắc bảo vệ đất và môi trường nào? | answerable / needs_human_review | 100.0 | 46.509 |
| benchmark50_003 | Theo khoản 1 Điều 9 Luật Đất đai 31/2024/QH15, đất đai được chia thành những nhóm nào và dựa trên căn cứ phân loại gì? | answerable / retrieval_only | 30.0 | 188.1163 |
| benchmark50_004 | Theo khoản 1 Điều 17 Luật Đất đai 31/2024/QH15, Nhà nước bảo hộ những quyền và tài sản nào của người sử dụng đất? | answerable / needs_human_review | 100.0 | 16.1396 |
| benchmark50_005 | Theo khoản 1 Điều 25 Luật Đất đai 31/2024/QH15, công dân có nghĩa vụ chấp hành pháp luật về đất đai như thế nào? | answerable / needs_human_review | 100.0 | 15.2235 |
| benchmark50_006 | Theo khoản 1 Điều 26 Luật Đất đai 31/2024/QH15, khi nào người sử dụng đất có quyền được cấp Giấy chứng nhận quyền sử dụng đất và quyền sở hữu tài sản gắn liền với đất? | answerable / needs_human_review | 100.0 | 20.5681 |
| benchmark50_007 | Theo khoản 1 Điều 29 Luật Đất đai 31/2024/QH15, quyền đối với thửa đất liền kề bao gồm những nhu cầu nào? | answerable / needs_human_review | 100.0 | 29.1035 |
| benchmark50_008 | Theo khoản 1 Điều 31 Luật Đất đai 31/2024/QH15, người sử dụng đất phải tuân thủ yêu cầu gì về mục đích, ranh giới, độ sâu, chiều cao và công trình công cộng? | answerable / needs_human_review | 100.0 | 38.1691 |
| benchmark50_009 | Theo khoản 1 Điều 49 Luật Đất đai 31/2024/QH15, địa giới đơn vị hành chính được lập theo những cấp nào và hồ sơ địa giới thể hiện thông tin gì? | answerable / needs_human_review | 90.0 | 29.2365 |
| benchmark50_010 | Theo khoản 1 Điều 131 Luật Đất đai 31/2024/QH15, đăng ký đất đai có bắt buộc đối với người sử dụng đất và người được giao đất để quản lý không? | answerable / needs_human_review | 100.0 | 17.3514 |
| benchmark50_011 | Theo khoản 1 Điều 166 Luật Đất đai 31/2024/QH15, cơ sở dữ liệu quốc gia về đất đai phải đáp ứng yêu cầu gì về an ninh, an toàn? | answerable / needs_human_review | 100.0 | 17.6583 |
| benchmark50_012 | Theo khoản 2 Điều 170 Luật Đất đai 31/2024/QH15, các Bộ, ngành và cơ quan liên quan phải chia sẻ thông tin đất đai cho cơ quan nào và để làm gì? | answerable / needs_human_review | 100.0 | 38.886 |
| benchmark50_013 | Theo khoản 1 Điều 3 Luật Nhà ở 27/2023/QH15, hành vi xâm phạm quyền sở hữu nhà ở của tổ chức, cá nhân có thuộc nhóm bị nghiêm cấm không? | answerable / needs_human_review | 100.0 | 15.0239 |
| benchmark50_014 | Theo khoản 1 Điều 6 Luật Nhà ở 27/2023/QH15, cá nhân có thể có chỗ ở thông qua những hình thức nào? | answerable / needs_human_review | 100.0 | 27.8975 |
| benchmark50_015 | Theo khoản 1 Điều 8 Luật Nhà ở 27/2023/QH15, những nhóm đối tượng nào được sở hữu nhà ở tại Việt Nam? | answerable / needs_human_review | 100.0 | 34.6606 |
| benchmark50_016 | Theo khoản 1 Điều 9 Luật Nhà ở 27/2023/QH15, quyền sở hữu nhà ở được công nhận bằng cách nào, nhà được ghi nhận phải là loại nào và có ngoại lệ nào đối với tài sản công? | answerable / needs_human_review | 100.0 | 33.9093 |
| benchmark50_017 | Theo khoản 1 Điều 12 Luật Nhà ở 27/2023/QH15, người trực tiếp đầu tư xây dựng nhà ở xác lập quyền sở hữu vào thời điểm nào? | answerable / needs_human_review | 100.0 | 25.0771 |
| benchmark50_018 | Theo khoản 1 Điều 17 Luật Nhà ở 27/2023/QH15, những tổ chức và cá nhân nước ngoài nào thuộc đối tượng được sở hữu nhà ở tại Việt Nam? | answerable / needs_human_review | 100.0 | 34.4291 |
| benchmark50_019 | Theo khoản 1 Điều 19 Luật Nhà ở 27/2023/QH15, những đối tượng nước ngoài nêu tại khoản này bị giới hạn số căn hộ và số nhà ở riêng lẻ như thế nào? | answerable / needs_human_review | 100.0 | 49.6868 |
| benchmark50_020 | Theo khoản 1 Điều 21 Luật Nhà ở 27/2023/QH15, tổ chức kinh tế có vốn đầu tư nước ngoài đầu tư xây dựng nhà ở theo dự án tại Việt Nam thực hiện nghĩa vụ chủ sở hữu nhà ở theo điều nào? | answerable / needs_human_review | 100.0 | 22.7853 |
| benchmark50_021 | Theo khoản 1 Điều 4 Luật Kinh doanh bất động sản 29/2023/QH15, việc thỏa thuận hợp đồng kinh doanh bất động sản phải tuân thủ những nguyên tắc nào? | answerable / needs_human_review | 100.0 | 30.7645 |
| benchmark50_022 | Theo khoản 1 Điều 5 Luật Kinh doanh bất động sản 29/2023/QH15, nhà ở có sẵn và nhà ở hình thành trong tương lai có thuộc loại bất động sản được đưa vào kinh doanh không? | answerable / needs_human_review | 100.0 | 16.4428 |
| benchmark50_023 | Theo khoản 1 Điều 7 Luật Kinh doanh bất động sản 29/2023/QH15, Nhà nước khuyến khích đầu tư kinh doanh bất động sản phù hợp với mục tiêu và phạm vi nào? | answerable / needs_human_review | 100.0 | 44.0005 |
| benchmark50_024 | Theo khoản 1 Điều 15 Luật Kinh doanh bất động sản 29/2023/QH15, những nhóm đối tượng nào được mua, thuê, thuê mua nhà ở hoặc công trình để sử dụng, kinh doanh? | answerable / needs_human_review | 100.0 | 28.9972 |
| benchmark50_025 | Theo khoản 1 Điều 23 Luật Kinh doanh bất động sản 29/2023/QH15, chủ đầu tư có quyền kinh doanh những sản phẩm hình thành trong tương lai nào và bằng hình thức nào? | answerable / needs_human_review | 100.0 | 23.2574 |
| benchmark50_026 | Theo khoản 1 Điều 25 Luật Kinh doanh bất động sản 29/2023/QH15, thanh toán lần đầu và tổng số tiền trước bàn giao nhà hình thành trong tương lai bị giới hạn thế nào, kể cả trường hợp bên bán là tổ chức có vốn đầu tư nước ngoài? | answerable / needs_human_review | 90.0 | 36.8488 |
| benchmark50_027 | Theo khoản 1 Điều 27 Luật Kinh doanh bất động sản 29/2023/QH15, việc bàn giao nhà ở hình thành trong tương lai được thực hiện theo lĩnh vực pháp luật nào? | answerable / needs_human_review | 100.0 | 17.0202 |
| benchmark50_028 | Theo khoản 1 Điều 46 Luật Kinh doanh bất động sản 29/2023/QH15, hợp đồng mua bán, thuê, thuê mua nhà ở hoặc công trình xây dựng phải có những nội dung chính nào? | answerable / needs_human_review | 100.0 | 52.3729 |
| benchmark50_029 | Theo khoản 1 Điều 55 Nghị định 101/2024/NĐ-CP, dịch vụ công trực tuyến về đất đai được thực hiện qua những cổng dịch vụ công nào? | answerable / needs_human_review | 100.0 | 20.1475 |
| benchmark50_030 | Theo khoản 1 Điều 60 Nghị định 101/2024/NĐ-CP, người yêu cầu cung cấp thông tin đất đai trực tiếp dùng mẫu nào, gửi cho ai và phải sử dụng dữ liệu đúng mục đích ra sao? | answerable / needs_human_review | 100.0 | 44.2247 |
| benchmark50_031 | Theo khoản 1 Điều 61 Nghị định 101/2024/NĐ-CP, thông tin đất đai thuộc bí mật nhà nước được xử lý thế nào và khi được giải mật thì quyền tiếp cận ra sao? | answerable / needs_human_review | 100.0 | 29.5342 |
| benchmark50_032 | Theo khoản 1 Điều 27 Nghị định 96/2024/NĐ-CP, người có nhu cầu cấp chứng chỉ môi giới bất động sản có thể đăng ký thi sát hạch ở phạm vi nào? | answerable / needs_human_review | 100.0 | 17.092 |
| benchmark50_033 | Theo khoản 1 Điều 28 Nghị định 96/2024/NĐ-CP, bài thi kiến thức cơ sở và kiến thức chuyên môn phải đạt số điểm tối thiểu nào để đạt yêu cầu? | answerable / needs_human_review | 100.0 | 45.0007 |
| benchmark50_034 | Theo khoản 1 Điều 31 Nghị định 96/2024/NĐ-CP, người dự thi phải đáp ứng điều kiện về kết quả sát hạch và hồ sơ nào để được cấp chứng chỉ? | answerable / needs_human_review | 100.0 | 27.463 |
| benchmark50_035 | Theo khoản 1 Điều 32 Nghị định 96/2024/NĐ-CP, người có chứng chỉ môi giới bất động sản đã hết hạn có được tiếp tục hành nghề không? | answerable / needs_human_review | 100.0 | 21.5494 |
| benchmark50_036 | Đối chiếu khoản 1 Điều 9 và khoản 1 Điều 26 Luật Đất đai 31/2024/QH15, những nhóm đất nào được phân loại và khi nào người sử dụng đất có quyền được cấp Giấy chứng nhận? | insufficient_evidence / insufficient_evidence | 30.0 | 17.4714 |
| benchmark50_037 | Đối chiếu khoản 1 Điều 12 và khoản 1 Điều 19 Luật Nhà ở 27/2023/QH15, thời điểm xác lập quyền sở hữu khi tự xây dựng nhà ở khác với giới hạn số lượng nhà của đối tượng nước ngoài như thế nào? | insufficient_evidence / insufficient_evidence | 30.0 | 0.3343 |
| benchmark50_038 | Đối chiếu khoản 1 Điều 25 và khoản 1 Điều 46 Luật Kinh doanh bất động sản 29/2023/QH15, giới hạn thanh toán nhà hình thành trong tương lai và các nội dung chính của hợp đồng phải được xác định ra sao? | insufficient_evidence / insufficient_evidence | 30.0 | 0.3453 |
| benchmark50_039 | Đối chiếu khoản 1 Điều 55 và khoản 1 Điều 60 Nghị định 101/2024/NĐ-CP, dịch vụ trực tuyến về đất đai được thực hiện qua đâu và yêu cầu cung cấp dữ liệu theo hình thức trực tiếp phải làm thế nào? | insufficient_evidence / insufficient_evidence | 30.0 | 0.5485 |
| benchmark50_040 | Đối chiếu khoản 1 Điều 28 và khoản 1 Điều 32 Nghị định 96/2024/NĐ-CP, điểm thi tối thiểu của người xin chứng chỉ môi giới và quyền hành nghề sau khi chứng chỉ hết hạn được quy định thế nào? | insufficient_evidence / insufficient_evidence | 30.0 | 0.7559 |
| benchmark50_041 | Ngày 10/11/2026, theo khoản 1 Điều 29 Luật Đất đai 31/2024/QH15, quyền đối với thửa đất liền kề có còn áp dụng nguyên vẹn không? | temporal_verification_required / temporal_verification_required | 100 | 0.0246 |
| benchmark50_042 | Ngày 10/11/2026, theo khoản 1 Điều 19 Luật Nhà ở 27/2023/QH15, giới hạn số lượng nhà ở của tổ chức, cá nhân nước ngoài có còn hiệu lực đầy đủ không? | temporal_verification_required / temporal_verification_required | 100 | 0.0237 |
| benchmark50_043 | Ngày 10/11/2026, theo khoản 1 Điều 25 Luật Kinh doanh bất động sản 29/2023/QH15, giới hạn thanh toán nhà hình thành trong tương lai có còn nguyên hiệu lực không? | temporal_verification_required / temporal_verification_required | 100 | 0.0226 |
| benchmark50_044 | Ngày 10/11/2026, theo khoản 1 Điều 55 Nghị định 101/2024/NĐ-CP, quy định về các cổng dịch vụ công trực tuyến về đất đai có còn được áp dụng không? | temporal_verification_required / temporal_verification_required | 100 | 0.0222 |
| benchmark50_045 | Ngày 10/11/2026, theo khoản 1 Điều 32 Nghị định 96/2024/NĐ-CP, quy định không tiếp tục hành nghề khi chứng chỉ môi giới hết hạn có còn hiệu lực không? | temporal_verification_required / temporal_verification_required | 100 | 0.0234 |
| benchmark50_046 | Khoản 1 Điều 9 chia đất đai thành những nhóm nào? | needs_clarification / needs_clarification | 100 | 0.0001 |
| benchmark50_047 | Khoản 1 về thanh toán nhà ở hình thành trong tương lai áp dụng như thế nào? | needs_clarification / needs_clarification | 100 | 0.0001 |
| benchmark50_048 | Khoản 1 Điều 19 giới hạn số lượng nhà ở của người nước ngoài ra sao? | needs_clarification / needs_clarification | 100 | 0.0007 |
| benchmark50_049 | Theo Điều 12, thời điểm xác lập quyền sở hữu khi tự xây dựng nhà ở là khi nào? | needs_clarification / needs_clarification | 100 | 0.0001 |
| benchmark50_050 | Theo khoản 1 Điều 9 Luật Đất đai 27/2023/QH15, đất được phân nhóm ra sao? | needs_clarification / needs_clarification | 100 | 0.0002 |

## Lưu ý kiểm chứng thời gian

Cột generation_seconds và phân vị generation được đối chiếu lại từ generation_request_total, gồm cả lượt thất bại và thời gian kiểm kết nối/xử lý phía client. Báo cáo ban đầu chỉ lấy generation nên bỏ sót thời gian của câu bị cắt đầu ra. Bản gốc được giữ trong report_original; không sửa đáp án, nguồn, điểm hoặc logic model. Xem timing_correction.json.

Lượt v1 lỗi công cụ ghi log có một request đã hoàn tất nhưng mất bản ghi đáp án; lượt đó được giữ riêng và không tính trong 50 câu v2. Không gọi lại request mồ côi trong cùng checkpoint.
