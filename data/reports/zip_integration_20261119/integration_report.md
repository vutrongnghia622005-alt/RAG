# Tích hợp ứng dụng từ Group Project.zip — 19/11/2026

## Kết quả

Ứng dụng local chạy tại **http://127.0.0.1:8765** bằng `bash scripts/local_rag.sh web`. Dùng nguyên corpus `legal_f64d025715f6b133`: 13 văn bản, 6.405 chunk accepted và 6.415 vector. Lõi làm sạch/embedding/retrieval/Điều–Khoản/generation và các cổng nguồn hiện có không đổi.

Lấy cách tổ chức lớp dịch vụ/provider, API, giao diện khám phá căn cứ, đối chiếu hợp đồng và xem benchmark từ thiết kế ZIP. Không chép seed corpus, mock embedding, kết quả model giả danh fallback hoặc bộ luật cứng theo hợp đồng demo.

## Thành phần bàn giao

- `src/services/legal_service.py`: kiểm hash dữ liệu lúc mở; duyệt/lọc/phân trang corpus; tra tệp gốc bằng ID manifest và kiểm SHA; đọc benchmark đã lưu; adapter `LocalQwenRunner` gọi CLI hiện có trong subprocess. Không giữ encoder trong tiến trình web, không đổi provider ngầm khi lỗi.
- `scripts/serve_legal.py`: API JSON local và tài nguyên giao diện; jobs chạy tuần tự, tối đa bốn yêu cầu đang chờ/chạy, lưu 32 kết quả gần nhất. Kiểm Host/Origin, loại nội dung, kích thước và trường đầu vào; không công bố traceback hoặc raw draft bị từ chối. Chỉ cho đọc các route/tệp đã liệt kê.
- `src/web/`: bốn màn hình hỏi đáp, kho luật, đối chiếu hợp đồng và benchmark. Giao diện tiếng Việt, đáp ứng di động, phân màu chunk, liên kết PDF theo trang; hiển thị model/cấu hình và tiến độ. Nội dung người dùng/model/luật đều đi qua textContent. Không coi đủ citation là đúng nghĩa pháp lý.
- `compose.local-rag.yaml`, `scripts/local_rag.sh`: thêm web/profile và lệnh web/web-stop; khởi động chờ healthy. Chỉ web publish loopback. Web có thêm frontend bridge để Docker publish cổng; model và CLI giữ mạng nội bộ.
- `md/README_LOCAL_RAG.md`: lệnh chạy, API, giới hạn, lưu nhật ký và phân biệt hợp đồng web mới với benchmark/API helper cũ.

Đối chiếu hợp đồng giữ văn bản từng phần để người đọc kiểm, không gắn SAFE/HIGH hay áp số tiền/tỷ lệ viết sẵn. Số Điều mở đầu của hợp đồng được loại khỏi câu truy xuất để không bị hiểu thành Điều luật. Nếu bật sinh nhận xét, mỗi phần dùng lại pipeline hiện có; mặc định chỉ tra nguồn. Chưa coi đây là kiểm toán pháp lý đầy đủ.

## Bằng chứng

1. **Unit/regression:** QA độc lập chạy cả bộ 160 tests PASS trong 9,723 giây trước chỉnh cuối phần heading hợp đồng. Sau chỉnh đó, QA chạy lại module dịch vụ 6/6 PASS trong 1,461 giây, gồm test parse_filters không nhầm Điều hợp đồng với Điều luật và bảo toàn original_text. Bảy test HTTP/queue cũng đã PASS độc lập. Đây không phải tuyên bố đã chạy một lệnh full suite 161 tests sau cùng.
2. **API thật:** `api_smoke_summary.json` xác nhận counts 13/6.405/6.415; Điều 45 có chín phần gốc, Khoản 2 có một chunk; QA toàn Điều nhận một parent/chín thành viên; PDF tải về có SHA đúng manifest; benchmark đọc đủ 50 đáp án lịch sử. Câu hiệu lực bị chặn với 0 lượt sinh; đối chiếu hợp đồng chỉ lấy Khoản 2 Điều 45 và 0 lượt sinh khi tắt generate.
3. **Một lượt model thật:** qua POST /api/v1/qa, câu hỏi yêu cầu nêu hai luật bổ sung theo Khoản 2 Điều 45 được trả lời là Luật Kinh doanh bất động sản và Luật Nhà ở, với nguồn S1 nguyên văn. Một request, status needs_human_review, finish_reason stop; 362 input / 123 output token. Tra cứu 0,522 giây; sinh 34,132 giây; tổng 35,271 giây. Đây là một câu kiểm chứng, không phải benchmark tốc độ/độ đúng đại diện. `api_native_answer.json` lưu kết quả public; `native_audit.jsonl` lưu riêng hai bản ghi attempt/result của lượt này, không gói cả lịch sử người dùng.
4. **Trình duyệt thật:** Chrome headless/CDP chạy 11 kiểm tra, không lỗi JavaScript. Có counts/provider metadata; phân trang 20 chunk; lọc chín chunk Điều 45; link PDF; 50 thẻ benchmark; một nguồn toàn Điều; luồng đối chiếu hợp đồng; không tràn ngang trên màn 390 px. Các ca giấu draft lỗi, escape HTML và hiện checked partial là fixture cố ý đưa vào renderer, không phải inference thật. Không có request model từ các kiểm tra trình duyệt.
5. **Khởi chạy:** lệnh cuối `bash scripts/local_rag.sh web` trả exit 0, kiểm model health và web Healthy trước khi in URL. Docker Desktop được khởi động để kiểm chứng; không can thiệp container backend không thuộc dự án.
6. **Toàn vẹn:** `integrity.json` kiểm mười tệp baseline được bảo vệ không đổi, gồm lõi CLI/generation/retrieval và corpus/index/gold. Chỉ ba tệp baseline dự kiến đổi: launcher, compose, README. Hash 11 tệp mã/test/tài liệu bàn giao trong `source_hashes.json`.

Ảnh: `web_desktop.png`, `web_corpus.png`, `web_mobile.png`. Script kiểm chứng: `api_smoke.py`, `browser_smoke.mjs`. Các script này lưu bằng chứng của lượt kiểm, không được tự tính là bộ benchmark mới.

## Cách chạy

```bash
bash scripts/local_rag.sh web
# Mở http://127.0.0.1:8765

bash scripts/local_rag.sh web-stop  # Dừng riêng giao diện
bash scripts/local_rag.sh down      # Dừng web và model, giữ dữ liệu/cache
```

CLI `chat` và `ask` vẫn chạy như trước. Không cần cài thêm SDK cloud, FastAPI hoặc Streamlit cho bản này.

## Giới hạn

Model, embedding và thuật toán chọn nguồn chưa thay, vì vậy không tuyên bố chất lượng hoặc tốc độ model đã tăng nhờ thêm UI/API. Câu dài vẫn tốn CPU. Không chạy lại benchmark 50/TEST, không chọn LLM cloud mới, không gọi dịch vụ trả phí và chưa xác minh hiệu lực pháp lý hiện hành. Tình trạng provider trong `/health` là metadata, không phải phép gọi model.

Giao diện hỗ trợ duyệt bản nháp và nguồn; nguồn đúng/quote đúng chưa chứng minh suy luận hoặc bao phủ đầy đủ. Hợp đồng không nêu rõ phạm vi có thể tìm thiếu hoặc sai Điều liên quan; cần người duyệt. Nhật ký local lưu câu hỏi và nội dung phần hợp đồng được gửi vào pipeline. Job trong RAM mất khi khởi động lại web.
