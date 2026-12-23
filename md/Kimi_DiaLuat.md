# Địa Luật với Kimi

## Chọn luồng

| Cấu hình | Sinh câu trả lời | Nguồn và kiểm tra |
| --- | --- | --- |
| A | Qwen3.5-4B trên máy | Đối chứng khi chọn A |
| B | Kimi K3.1 Pro qua NVIDIA Build | Dùng truy xuất, prompt, đếm token Qwen, chia lượt và kiểm tra như A |
| C | Kimi K3.1 Pro qua NVIDIA Build | Mặc định trên web. Tra chính xác, tìm theo nhóm, gộp căn cứ và kiểm tra từng nhận định |

A, B, C trong bảng là cấu hình thí nghiệm. Các chữ trong cột `branches` của CSV là nhánh truy xuất.

Chạy từ thư mục gốc. Dự án dùng lại Docker, dữ liệu đã duyệt, tên ảnh Docker trong `models/local_qwen35.env` và cache Hugging Face. Python 3.11 trở lên. C không khởi động Qwen và không cần lập chỉ mục lại.

## Mở web bằng Kimi miễn phí

[NVIDIA Build](https://build.nvidia.com/moonshotai/kimi-k3_1-pro/build) cung cấp API thử nghiệm miễn phí có hạn mức cho `moonshotai/kimi-k3.1-pro`. Đăng nhập rồi chọn **Generate API Key**. Mở Terminal ở thư mục gốc dự án và chạy

```bash
bash scripts/kimi_rag.sh web-free
```

Nếu chưa đặt `NVIDIA_API_KEY`, dán khóa NVIDIA vào lời nhắc ẩn và nhấn Enter. Lệnh truyền khóa vào môi trường container web. Người có quyền quản trị Docker có thể đọc biến này. Không lưu khóa vào mã nguồn, không gửi trong chat. Tải lại [Địa Luật](http://127.0.0.1:8765) và bật **Soạn câu trả lời**. Thử hỏi “Điều 10 Luật Nhà ở 27/2023/QH15 quy định gì?” để kiểm tra lượt sinh đầu tiên.

`web-free` luôn chọn C và NVIDIA. Web tìm nguồn trên máy rồi gửi câu hỏi công khai và các đoạn luật liên quan tới NVIDIA để soạn câu trả lời. Nếu đã đặt `KIMI_APPROVED_SHA256`, chỉ câu hỏi nằm trong danh sách được phép gửi. Không nhập dữ liệu cá nhân, hồ sơ hoặc hợp đồng vào ô hỏi đáp. Đối chiếu hợp đồng chạy trên máy. Tắt **Soạn câu trả lời** để chỉ tra cứu trên máy.

Khi thiếu khóa hoặc hết hạn mức, web vẫn cho đọc nguồn đã tìm được. Không có chuyển đổi tự động sang Moonshot trả phí hoặc Qwen. Để trích nguyên văn một Điều xác định mà không cần API, thử “Trích toàn bộ Điều 10 Luật Nhà ở 27/2023/QH15”.

### Kiểm tra kết nối

Docker `Healthy` cho biết web đang phản hồi. Xem `provider.connection` tại [trạng thái backend](http://127.0.0.1:8765/api/v1/health).

- `missing_key` nghĩa là backend chưa nhận khóa. Chạy lệnh `web-free` ở trên.
- `configured` nghĩa là backend đã nạp khóa NVIDIA. Khóa được kiểm tra trong lần gọi sinh câu trả lời đầu tiên.
- `authenticated` nghĩa là API đã chấp nhận khóa. Web còn kiểm tra câu trả lời và trích dẫn.
- `invalid_key` nghĩa là API từ chối khóa với HTTP 401. Tạo khóa NVIDIA mới, chạy `unset NVIDIA_API_KEY` rồi chạy lại `bash scripts/kimi_rag.sh web-free`.
- Khi gặp HTTP 429, chờ hạn mức được cấp lại rồi thử lại. Kiểm tra quyền tài khoản nếu gặp HTTP 403.

Để chỉ gửi câu đã duyệt, đặt khóa và danh sách như hướng dẫn bên dưới rồi chạy `bash scripts/kimi_rag.sh web` với `KIMI_WEB_PUBLIC_QA=0`. Lệnh `web-connect` chọn nhà cung cấp theo `KIMI_PROVIDER`, mặc định là NVIDIA.

### Cấu hình Moonshot riêng

Chỉ dùng `KIMI_PROVIDER=moonshot bash scripts/kimi_rag.sh web-connect` nếu chủ động chọn API có thể tính phí. Cấu hình này dùng `MOONSHOT_API_KEY` từ [Kimi Console](https://platform.kimi.ai/console/api-keys) và model `kimi-k3.1-pro-highspeed`. Backend kiểm tra khóa qua `GET /v1/models` khi khởi động. `not_checked` nghĩa là chưa xác thực được khóa.

## Kiểm tra nội bộ

```bash
bash scripts/kimi_rag.sh deps
python3 -m evaluation.benchmark_kimi
bash scripts/kimi_rag.sh benchmark --preflight --out data/reports/kimi_check_01
bash scripts/kimi_rag.sh ask 'Trích toàn bộ Điều 29 Luật Đất đai 2024'
PYTHONPATH=.cache/kimi-deps python3 -B -m unittest discover -s tests -q
```

Lệnh `deps` cài HTTPX vào `.cache/kimi-deps`, chỉ cần chạy khi thiếu thư viện. Thư mục kết quả phải mới. Chạy `--preflight` để kiểm tra C trên 50 câu mà không gọi API. Đổi tên thư mục cho lần sau. Các lệnh ví dụ dùng Bash hoặc zsh trên máy Mac.

Lệnh `benchmark` không có `--live` chỉ dùng mạng nội bộ Docker và không chuyển khóa API vào container. Để thử riêng câu có bốn mốc thanh toán và ba khoản luật, chạy lệnh dưới đây. Xem [báo cáo kiểm thử nội bộ](../data/reports/kimi_internal_multi_20261222/README.md) để phân biệt thời gian chuẩn bị nguồn và thời gian sinh.

```bash
bash scripts/kimi_rag.sh benchmark --preflight --cases evaluation/kimi_internal_multi.jsonl --out data/reports/kimi_multi_check_01
```

## Thử một câu đã duyệt

Chỉ dùng văn bản và câu hỏi được phép gửi tới NVIDIA. Khóa chỉ đặt trong môi trường backend. Trên zsh, nhập khóa ẩn trong phiên Terminal đang dùng.

```zsh
read -rs 'NVIDIA_API_KEY?Khóa NVIDIA: '
echo
export NVIDIA_API_KEY
export KIMI_PROVIDER=nvidia
unset KIMI_MODEL
export DIALUAT_ARM=C
question='Giải thích khoản 1 Điều 29 Luật Đất đai 2024'
export KIMI_APPROVED_SHA256="$(printf '%s' "$question" | shasum -a 256 | cut -d' ' -f1)"
bash scripts/kimi_rag.sh ask "$question"
```

Lệnh cuối dùng hạn mức thử nghiệm NVIDIA. `KIMI_APPROVED_SHA256` là danh sách mã SHA-256 cách nhau bằng khoảng trắng. Mỗi mã duyệt chính xác một câu hỏi UTF-8. Máy chủ tự kiểm tra mã. Trình duyệt không cấp quyền. Không duyệt câu có dữ liệu cá nhân, hợp đồng hay thông tin khách hàng. Bộ lọc mẫu chỉ là bước bổ sung. Chức năng đối chiếu hợp đồng của B và C chỉ tra nguồn trên máy.

Để hỏi trong terminal, chạy `bash scripts/kimi_rag.sh chat`. B cần Qwen nội bộ để đếm token giống A. C không cần dịch vụ Qwen. Phiên chat và web nạp encoder một lần. Lệnh `ask` là tiến trình dùng một lần.

## Thử nghiệm A/B/C

```bash
bash scripts/kimi_rag.sh benchmark --live --id benchmark50_037 --rounds 1 --out data/reports/kimi_q37_01
bash scripts/kimi_rag.sh benchmark --live --rounds 3 --out data/reports/kimi_full_01
```

Mỗi lệnh `--live` cho phép gửi các câu đã chọn và căn cứ công khai cho Kimi. Kiểm tra hạn mức NVIDIA trước khi chạy. Nếu chọn Moonshot, lượt gọi có thể phát sinh phí. Mỗi lần đo có một câu làm nóng ngoài tập cho từng cấu hình. Chạy riêng một câu trước. Ba vòng đủ 50 câu tạo 450 lượt xử lý, cộng bước làm nóng. Số lần gọi model phụ thuộc tình trạng nguồn và số phần. Tránh chạy nhiều phiên Docker cùng lúc trên máy ít RAM.

Muốn dùng câu riêng, tạo JSONL UTF-8 với các trường `id`, `group`, `question`. Chọn `article`, `clause`, `semantic`, `multi` hoặc `validity`. Truyền `--cases đường_dẫn.jsonl`. Chỉ bộ 50 mặc định có nhãn để chấm điểm tự động.

Để đo riêng bước sinh trên cùng prompt, xuất prompt, duyệt file rồi chạy lệnh thứ hai khi được phép. File xuất chứa câu hỏi công khai cùng trích đoạn, không chứa nhãn hay đáp án tham chiếu. Chỉ xuất các câu có thể gói trong một lượt.

```bash
python3 -m evaluation.benchmark_kimi --export-replay .cache/kimi_review_01.jsonl
bash scripts/kimi_rag.sh benchmark --replay .cache/kimi_review_01.jsonl --live --rounds 3 --out data/reports/kimi_replay_01
```

`generated` chỉ xác nhận model đã sinh xong. Replay bỏ qua truy xuất và kiểm tra. B và C ở mức replay đều gửi cùng messages tới Kimi. Chỉ dùng phép đo toàn luồng để so sánh chiến lược tìm nguồn.

### Đọc kết quả

- `timing.csv` lưu ID, nhóm, vòng, cấu hình, trạng thái, thời gian, token, nhánh tìm nguồn và liên kết nhóm. Không ghi câu hỏi, khóa, câu trả lời hay nội dung hồ sơ.
- `summary.json` tách nhóm `multi`, trả nguyên văn, chặn, lỗi và số cặp cùng ID, cùng vòng. P50 và P95 dùng thứ hạng gần nhất. Thống kê thời gian sinh hoàn chỉnh chỉ lấy `pass` hoặc `generated` có lượt gọi model.
- `ms` tính từ lúc bắt đầu xử lý đến khi có kết quả. `first_ms` tính từ yêu cầu Kimi đầu tiên đến nội dung đầu tiên, bỏ qua phần suy luận. Qwen hiện trả trọn gói nên trường này trống. `approved_ms` là mốc backend trả nội dung đã kiểm tra. `display_ms` trên web đo tới lúc chèn nội dung vào trang, gồm thời gian xếp hàng và thăm dò. Không cộng các khoảng thời gian chồng lấn.
- Điểm tự động dùng lại `evaluation/benchmark_current_50.py`. Mã nguồn, đoạn trích và độ phủ nhóm chỉ là kiểm tra cấu trúc. Người duyệt cần xác minh diễn giải đúng điều kiện, ngoại lệ và phạm vi hiệu lực.

## Xử lý nguồn và hiệu năng

### Thời gian chờ trên web

Địa Luật đã bỏ giới hạn 90 giây chờ dữ liệu và giới hạn 180 giây cho cả lượt sinh của Kimi. Kết nối, lấy kết nối từ nhóm và gửi dữ liệu vẫn có giới hạn 15 giây cho từng thao tác. Máy chủ NVIDIA hoặc đường truyền có thể ngắt kết nối. Trình duyệt hỏi trạng thái từng lượt riêng, không đặt hạn chót cho toàn bộ câu trả lời.

Khi có căn cứ đã kiểm tra, web hiển thị ngay các đoạn luật. Bạn có thể mở trang gốc trong lúc chờ Kimi. **Dừng soạn** ngắt lượt gọi từ ứng dụng, giữ lại căn cứ và cho phép nhập câu mới. **Dừng chờ** hủy câu đang xếp hàng. Khi rời trang, trình duyệt cũng gửi yêu cầu dừng lượt đang chờ. Web chỉ hiện phần diễn giải sau khi kiểm tra trích dẫn.

Với câu chỉ hỏi nội dung một khoản xác định, luồng C có thể trả nguyên văn trên máy. Cần đúng một khoản trực tiếp cùng tiêu đề Điều, cùng văn bản và phiên bản, không có yêu cầu về thời điểm. Nếu câu nêu chủ đề, chủ đề phải khớp toàn bộ tiêu đề Điều. Kết quả ghi `kimi_status=literal` và `generation_requests=0`. Khi cần diễn giải, thêm “Giải thích” vào đầu câu. Các yêu cầu giải thích, so sánh và vận dụng vẫn dùng Kimi nếu đủ căn cứ và được phép gửi.

### Kiểm tra dữ liệu và truy xuất

C kiểm tra 6.415 passage gắn với 6.405 chunk của 13 văn bản, 768 chiều, L2, checkpoint, tokenizer và truy vấn mẫu. Nếu encoder không vượt kiểm tra, xem `dense_ready` và `dense_error` trong `/api/v1/health`. Truy vấn metadata của C vẫn có thể hoạt động nếu dữ liệu và chỉ mục hợp lệ.

C chỉ trả nguyên văn khi xác định được nguồn và phiên bản. Giải thích toàn Điều dùng một nguồn cha cho Điều đó. Dẫn chiếu tường minh trong cùng văn bản được mở rộng một cấp. Câu không xác định được hiệu lực phải chờ kiểm chứng. Các nhóm ngữ nghĩa dựa trên quy tắc tiếng Việt nên vẫn có thể thiếu ý hoặc chọn dư căn cứ.

Bộ tìm nguồn dùng dense B, thêm BM25 A cho thuật ngữ và số hiệu, RRF C theo passage, Jina D cho kết quả sát nhau, chuẩn hóa E tối đa một lần cho nhóm thiếu. Mặc định hai nhóm song song. Trên Docker ít RAM, thử riêng `KIMI_PARALLEL_GROUPS=1` và `KIMI_JINA=0`. So lại căn cứ vì tắt Jina có thể đổi thứ hạng.

C giữ tất cả nguồn đã chọn. Ngân sách dùng độ dài UTF-8 của messages làm ước lượng bảo thủ. Có dự phòng đầu ra, suy luận và định dạng. Nếu vượt, C tách theo nhóm hoặc yêu cầu thu hẹp khi phải suy luận chéo. Token thực tế lấy từ usage của API khi có.

## Chọn cấu hình đối chứng

Để kiểm thử B hoặc C với danh sách câu đã duyệt, cấu hình khóa và danh sách trước. Cả hai dùng cổng cục bộ 8765 của dự án. B cần Qwen để đếm token. Chỉ chọn B khi đo đối chứng.

```bash
DIALUAT_ARM=B bash scripts/kimi_rag.sh web
DIALUAT_ARM=C bash scripts/kimi_rag.sh web
```

Chọn một lệnh mỗi lần. Xem [trạng thái backend](http://127.0.0.1:8765/api/v1/health). Khi cần quay lại A, chạy các lệnh sau.

```bash
bash scripts/kimi_rag.sh web-stop
unset NVIDIA_API_KEY MOONSHOT_API_KEY KIMI_PROVIDER KIMI_MODEL KIMI_APPROVED_SHA256 DIALUAT_ARM
DIALUAT_ARM=A bash scripts/local_rag.sh web
```

Xem [API Kimi trên NVIDIA Build](https://build.nvidia.com/moonshotai/kimi-k3_1-pro/apireference). Tài liệu cho cấu hình Moonshot gồm [cấu hình Kimi](https://platform.kimi.ai/docs/get-your-api-key), [mức suy luận](https://platform.kimi.ai/docs/guide/use-reasoning-effort) và [streaming cùng thống kê token](https://platform.kimi.ai/docs/api/chat).
