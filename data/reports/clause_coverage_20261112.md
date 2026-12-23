# Kiểm tra bao phủ từng khoản — 12/11/2026

## Kết luận hiện tại

**Chưa nghiệm thu câu trả lời đầy đủ toàn Điều 45.** Các bộ kiểm tra cấu trúc đã được bổ sung, nhưng thử nghiệm decoder ràng buộc từng claim thất bại ở câu thực tế. Director quyết định REJECT decoder thử nghiệm, giữ kiểm tra thiếu khoản và khôi phục schema trích dẫn thông thường. Nhiệm vụ toàn Điều ở trạng thái `BLOCKED` sau ba vòng sửa theo AGENTS §6. Không phục vụ/cache các bản sinh lỗi.

## Phần đã hoàn thành

- Câu nêu toàn Điều/căn cứ từng khoản xác định nguồn nội dung bắt buộc từ metadata; không gắn riêng số Điều 45. Đoạn mở đầu Điều không thay thế nguồn nội dung.
- Prompt yêu cầu giải thích theo từng phần nguồn. Postcheck kiểm tra đủ mã nguồn bắt buộc; với câu không chia nhóm riêng, kiểm tra đúng nhãn, thứ tự và đúng một nguồn tương ứng cho mỗi phần. Câu chia nhóm riêng giữ kiểm tra nhóm và bao phủ nguồn.
- Bản mới và cache đều qua postcheck. Bản chỉ giải thích khoản 1–3 không được coi là hoàn chỉnh, chỉ hiện như phần chưa đầy đủ và không được cache như đáp án đầy đủ.
- Terminal phân biệt số nguồn đã xử lý với số phần nguồn bắt buộc đã được dẫn, và nêu rõ timeout ở từng batch.
- Ngân sách đầu ra thích ứng 1.024–2.048, tổng input + output + 64 dự phòng không vượt 4.096. Detailed cho phép chờ 600 giây; luồng chuẩn giữ 120 giây, request đếm token giữ 10 giây. Tăng timeout không làm model sinh nhanh hơn.

## Bằng chứng thực tế

Mọi lượt Điều 45 đều chọn và kiểm đủ chín chunk, gồm mở đầu và khoản 1–8. Nguồn thiếu không phải nguyên nhân các lỗi dưới đây.

| Lượt | Kết quả | Thời gian tổng |
|---|---|---:|
| `output_budget_article45_20261112` | JSON hoàn chỉnh nhưng chỉ giải thích khoản 1–3; thiếu khoản 4–8. Cache đã cách ly. | 242,902 giây |
| `clause_coverage_article45_20261112` | Schema tuple: client timeout 360 giây; không có bản nháp hoàn chỉnh. | 362,024 giây |
| `clause_coverage_article45_retry_20261112` | Timeout đã là 600 giây; backend HTTP 500, không phải timeout client. | 359,990 giây |
| `clause_schema_smoke_20261112` | Mảng `items`/`oneOf`, hai nguồn giả: đúng nhãn, thứ tự, nguồn và quote ngắn; 120 input / 72 output, kết thúc `stop`. | 19,747 giây sinh |
| `clause_coverage_article45_v5_20261112` | Toàn Điều vẫn HTTP 500. Backend sinh 1.835 token rồi lỗi PEG-native; bản dang dở ở khoản 7. | 473,657 giây |

Hai log lỗi native ghi JSON có khóa `claims` lặp sai vị trí và quote toàn văn thay vì lựa chọn ngắn. Lượt v5 có 2.197 input + 1.835 output tối đa + 64 dự phòng = 4.096. Thành công của smoke nhỏ và unit test không chứng minh câu toàn Điều chạy được. Không có bản trả lời v5 hợp lệ để đánh giá đầy đủ ý nghĩa pháp lý.

## QA và quyết định

Bản thử v5: QA độc lập 122 tests PASS trong 6,822 giây, bảy hash khớp; native smoke nhỏ cũng được đối chiếu request hash. **Tích hợp toàn Điều: FAIL. Nội dung pháp lý: NOT_VERIFIED.**

Rollback an toàn v6: **QA độc lập PASS, 122 tests trong 4,116 giây**; bảy hash, gói checkpoint và SHA256 khớp. Đã bỏ API/schema thử nghiệm khỏi đường chạy, giữ schema trích dẫn thông thường và postcheck bao phủ. POST JSON giống luồng thường trước thử nghiệm khi cùng messages/quotes/budget. Director APPROVE riêng bản khôi phục an toàn; toàn Điều 45 vẫn BLOCKED, runtime và nội dung pháp lý của bản khôi phục chưa được kiểm chứng bằng lượt model mới. Không tiếp tục thử model dài hoặc tuning trong nhiệm vụ này. [QA độc lập](clause_coverage_qa_20261112.md), [hợp đồng nhiệm vụ](clause_coverage_task_20261112.json).

Các điểm pháp lý vẫn cần kiểm tra sau khi có bản hợp lệ: đủ năm nội dung phương án khoản 6; ngoại lệ hàng thừa kế khoản 7 không chuyển sang khoản 8(b); tập hoạt động nghĩa vụ tài chính khoản 5 không tự mở rộng sang thừa kế. Dẫn đủ nguồn không chứng minh các nội dung này đã được giải thích đúng.

## Tệp kiểm chứng và khả năng khôi phục

- Kết quả/audit giữ nguyên theo các mã lượt trong bảng. Log backend: `clause_coverage_native_failure_20261112.log`, `clause_coverage_v5_native_failure_20261112.log`.
- Script smoke là bản lưu của API v5 đã gỡ. Request HTTP tái hiện được lưu riêng ở `clause_schema_smoke_20261112_request.json`; SHA256 khớp request thực tế trong kết quả smoke. Không chạy script v5 trực tiếp với client v6.
- Replay bản ba khoản chứng minh kiểm tra mới phân biệt xử lý nguồn 9/9 và bao phủ nguồn bắt buộc 3/8; không lưu cache đầy đủ.
- Gói khôi phục đã QA: `checkpoints/clause_coverage_safe_20261112.tar.gz` và tệp `.sha256` tương ứng.
- Snapshot: `checkpoints/clause_coverage_before_20261112.tar.gz`, `checkpoints/clause_coverage_timeout_before_20261112.tar.gz`. Hash bản cuối: [clause_coverage_hashes_20261112.json](clause_coverage_hashes_20261112.json).
- Corpus, embedding, model và benchmark 50 câu đóng băng không được thay đổi. Không dừng model nền hoặc phiên chat của người dùng. Chưa chạy lại benchmark toàn bộ với thay đổi này.

Tra cứu thực tế v5 mất 0,800 giây; request model mất 472,653 giây. Nút thắt còn ở sinh/định dạng câu trả lời, không phải thiếu Top-5. Chưa chứng minh cải thiện tốc độ hoặc chất lượng chung. Cần giải quyết tương thích decoder cho câu dài trước khi nghiệm thu toàn Điều.
