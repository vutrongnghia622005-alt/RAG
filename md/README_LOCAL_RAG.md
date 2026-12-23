# Chạy RAG pháp luật cục bộ trên Mac Intel

Web mặc định dùng Kimi C qua [NVIDIA Build](https://build.nvidia.com/moonshotai/kimi-k3_1-pro/build). Chạy `bash scripts/kimi_rag.sh web-free` để nhập khóa ẩn và mở chế độ hỏi đáp công khai. Xem [hướng dẫn Kimi](Kimi_DiaLuat.md). Các bước dưới đây dành cho cấu hình đối chứng A dùng **Qwen3.5-4B Q4_K_M** trên CPU, truy xuất B và corpus `legal_f64d025715f6b133`.

## Ứng dụng web và API local

Tích hợp ngày 19/11/2026 giữ corpus 6.405 chunk accepted / 6.415 vector, model Qwen local và cổng kiểm nguồn hiện tại. Tham khảo cách tổ chức UI/API/provider của `Group Project.zip`; không nhập seed corpus, mock embedding, đáp án dự phòng gắn tên model hoặc quy tắc hợp đồng mẫu của ZIP.

```bash
DIALUAT_ARM=A bash scripts/local_rag.sh web
```

Mở **http://127.0.0.1:8765**. Lệnh khởi động model đã pin, kiểm kết nối, chờ web healthy rồi in địa chỉ. Dùng Docker image hiện có và thư viện chuẩn Python; không cần cài FastAPI/Streamlit hoặc dựng lại image cho giao diện này.

Ứng dụng có bốn màn hình:

- **Hỏi đáp:** cùng pipeline chi tiết của CLI; hỏi Điều lấy toàn Điều, hỏi Khoản lấy đúng Khoản. Có thể tắt “Soạn câu trả lời” để chỉ xem căn cứ. Hiện tiến độ, thời gian, trạng thái kiểm tra và các trang nguồn. Câu lỗi giữ nguồn để đọc, không thay bằng một đáp án mẫu dưới tên model.
- **Kho luật:** lọc văn bản, Điều, Khoản và cụm từ; phân trang, hiển thị riêng từng đoạn và mở PDF theo trang. Chỉ công bố tệp nguồn thuộc manifest, nằm trong `data/raw` và khớp SHA-256. Chất lượng accepted và trạng thái hiệu lực được hiển thị riêng.
- **Đối chiếu hợp đồng:** dán văn bản để tách tối đa tám phần, tra căn cứ cho từng phần; mặc định chưa gọi model. Bật soạn nhận xét để dùng cùng pipeline đã kiểm nguồn. Số Điều của hợp đồng không được dùng như số Điều luật. Giữ văn bản gốc trong từng phần; không tự gắn SAFE/HIGH hoặc áp số tiền/tỷ lệ từ hợp đồng demo. Đây là hỗ trợ đọc căn cứ, chưa phải nghiệm thu hợp đồng hợp pháp hoặc đầy đủ.
- **Benchmark:** đọc báo cáo và 50 kết quả đã lưu, phân biệt bản nháp với kết quả chỉ tra cứu và các câu bị chặn. Chọn báo cáo không chạy benchmark mới hoặc gọi model.

Lớp `LegalService` quản lý corpus và danh sách nguồn; `LocalQwenRunner` là adapter cho model/pipeline hiện có. Mỗi yêu cầu chạy trong subprocess để giải phóng encoder, hàng đợi chỉ chạy một pipeline tại một thời điểm, tối đa bốn tác vụ chờ/chạy và giữ 32 bản ghi gần nhất trong RAM. Trang không tự cắt thời gian chờ ở 60 giây; timeout và giới hạn token của pipeline vẫn áp dụng. Mã tác vụ mất sau khi khởi động lại web; lịch sử pipeline nằm trong `data/reports/local_rag_queries.jsonl`. Câu hỏi và phần hợp đồng gửi để đối chiếu được ghi trong nhật ký local này.

Provider đang hỗ trợ là model Qwen local đã pin. `/health` cho biết cấu hình và số lượng dữ liệu, `connection=not_checked`; nó không gọi model hoặc chứng nhận model đang kết nối. Chỉ kết quả inference và audit thực mới xác nhận lượt chạy. Không tự đổi sang cloud khi lỗi. CLI `chat`/`ask` vẫn giữ cách chạy trước đây.

| API | Chức năng |
|---|---|
| `GET /api/v1/health` | Phiên bản corpus, số chunk/vector, cấu hình provider |
| `GET /api/v1/documents` | Các văn bản trong corpus |
| `GET /api/v1/chunks?document_id=land_law_2024&article=45&clause=2` | Tra chunk; thêm `q`, `page`, `page_size` để lọc/phân trang |
| `GET /api/v1/sources/{file_id}` | Mở nguồn đã kiểm hash; PDF hỗ trợ `#page=25` ở trình duyệt |
| `POST /api/v1/qa` | JSON `question`, `generate` (mặc định true), `as_of_date` (ISO hoặc null); trả HTTP 202 và `job_id` |
| `POST /api/v1/audit-contract` | JSON `contract_text`, `title`, `generate` (mặc định false); trả job |
| `GET /api/v1/jobs/{job_id}` | `queued/running/done/failed`, progress và result khi hoàn tất |
| `GET /api/v1/benchmarks` | Danh sách báo cáo thật đã lưu |
| `GET /api/v1/benchmarks/{run_id}` | Báo cáo văn bản và từng câu trả lời lịch sử |

HTTP API mới dùng hợp đồng chi tiết của CLI. Các hàm API/evaluation cũ và benchmark lịch sử vẫn giữ hợp đồng cũ; không coi số đo ngày 10/11 là chất lượng của ứng dụng mới. Câu hỏi giới hạn 12.000 ký tự; hợp đồng 24.000 ký tự, tối đa tám phần. Hàng đợi đầy trả HTTP 429; JSON sai hoặc bộ lọc không hợp lệ bị từ chối. Không nhận URL model, đường dẫn tệp hoặc API key từ biểu mẫu.

Chỉ cổng web được publish ở loopback `127.0.0.1:8765`; model vẫn chỉ ở mạng nội bộ Docker. Web dùng thêm frontend bridge để Docker publish cổng, trong khi CLI/model giữ mạng nội bộ hiện có. UI dùng tài nguyên cùng origin, không CDN; API kiểm Host/Origin local và không phục vụ đường dẫn tùy ý.

```bash
# Dừng riêng giao diện, giữ model đang chạy.
bash scripts/local_rag.sh web-stop

# Dừng web và model, giữ dữ liệu, trọng số và cache.
bash scripts/local_rag.sh down
```

Bằng chứng tích hợp: `data/reports/zip_integration_20261119/`. Chưa thay model, chưa đo lại toàn bộ benchmark hoặc xác minh hiệu lực pháp lý hiện hành.

## Giao diện web Địa Luật

Chạy `DIALUAT_ARM=A bash scripts/local_rag.sh web` cho bản đối chứng rồi mở **http://127.0.0.1:8765**. Giao diện có nền sáng và bố cục riêng cho điện thoại và desktop.

Bốn màn hình dùng chung token tại `src/web/tokens/theme.json`. Tạo lại CSS sau khi chỉnh token:

```bash
node ux-ui-agent-skills-main/scripts/build_tokens.mjs --in src/web/tokens/theme.json --out src/web/theme.css --check
```

- **Hỏi đáp pháp luật:** nhập câu hỏi hoặc chọn gợi ý, bật “Soạn câu trả lời” để nhận diễn giải; tắt để chỉ đọc nguồn. “Chọn thời điểm” mở bộ chọn ngày. Dùng Cmd/Ctrl+Enter để gửi, Cmd/Ctrl+K để bắt đầu câu hỏi mới. Tác vụ có tiến độ thực từ API, giữ trạng thái chờ khi tạm mất kết nối.
- **Kết quả và trích dẫn:** đoạn trả lời có định dạng dễ đọc. Bấm [S1], [S2] để mở và đưa căn cứ tương ứng vào màn hình; chọn “Mở trang” để xem PDF. Có nút sao chép hoặc tải bản TXT kèm nguồn và lưu ý đối chiếu. Trạng thái chỉ trả lời một phần, lỗi hoặc chưa xác minh hiệu lực được giữ rõ ràng.
- **Tra cứu gần đây:** lưu tối đa 12 câu hỏi hoàn tất cùng kết quả bằng localStorage trên trình duyệt hiện tại. Mở lại lịch sử không gọi model. Nút thùng rác mở hộp xác nhận xóa riêng lịch sử của Địa Luật. Hợp đồng không được đưa vào lịch sử trình duyệt này. Việc xóa lịch sử không xóa nhật ký máy chủ hoặc tài liệu nguồn.
- **Kho văn bản:** chọn nhanh ba luật chính, lọc theo văn bản, điều, khoản hoặc cụm từ. Dùng phím mũi tên, Home, End và gõ tên để tìm lựa chọn trong danh sách. Enter xác nhận lựa chọn, Escape đóng danh sách.
- **Đối chiếu hợp đồng** và **Kết quả đánh giá** tiếp tục dùng API đang có. Màn hình đánh giá mặc định chọn lần chạy mới nhất; có thể lọc bản trả lời một phần và đọc báo cáo gốc.

Không thay model, corpus, cổng bằng chứng hoặc chính sách sinh câu trả lời. Các lỗi diễn giải của model vẫn có thể xuất hiện dù trích dẫn qua kiểm cấu trúc; đổi giao diện không phải cải thiện hoặc nghiệm thu độ chính xác pháp lý.

Kiểm tra nhanh API/dịch vụ: `python3 -B -m unittest tests.test_web_api tests.test_legal_service -q`. Kiểm thử trình duyệt nằm ở `tests/test_web_ui.mjs`, dùng Chrome riêng có cổng DevTools 9225 và web thật ở 8765. Ví dụ khởi động Chrome để kiểm thử (một terminal riêng):

```bash
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless --disable-gpu --remote-debugging-address=127.0.0.1 --remote-debugging-port=9225 --user-data-dir=/private/tmp/dia-luat-browser-qa --no-first-run --no-default-browser-check --disable-background-networking about:blank
```

Sau đó chạy `node tests/test_web_ui.mjs` từ thư mục gốc. Test ghi bằng chứng vào thư mục mới dưới `data/reports/web_ui_qa_*`, gửi một câu hỏi qua pipeline thật (có thể dùng cache hợp lệ sẵn có), kiểm luồng nguồn/lịch sử/tải file và giao diện 1440/390/320 px. Các ca lỗi hàng đợi, XSS và bản một phần dùng fixture chỉ trong trình duyệt kiểm thử; không thay phản hồi máy chủ hoặc ghi đáp án mẫu vào ứng dụng. Không chạy test trong hồ sơ Chrome cá nhân, vì nó xóa lịch sử Địa Luật của chính hồ sơ kiểm thử. Dừng Chrome kiểm thử sau khi xong; giữ web/model chạy nếu còn sử dụng.

## Chạy từ thư mục gốc dự án

Docker Desktop phải hoạt động. Image `legal-embeddinggemma2:cv02` và cache EmbeddingGemma 2 đã được dùng cho các lần chạy thật. Nếu cần dựng lại image, xem `README_LEGAL_RETRIEVAL.md`.

Để nhập câu hỏi liên tục ngay trong terminal, chạy một lệnh từ thư mục gốc:

```bash
bash scripts/local_rag.sh chat
```

Lệnh tự khởi động model, chờ sẵn sàng rồi hiện dấu nhắc `Bạn:`. Nhập câu hỏi và nhấn Enter. Kết quả là bản nháp kèm Điều/Khoản, tệp và trang nguồn; khi không tạo được bản nháp hợp lệ, terminal hiện nguyên văn đoạn tra cứu. Nhập `thoát`, `exit` hoặc nhấn Ctrl+D để kết thúc phiên. Model vẫn chạy nền; dùng `bash scripts/local_rag.sh down` để giải phóng RAM.

Mỗi câu hỏi độc lập, chưa có ghi nhớ hội thoại; cần ghi rõ văn bản hoặc Điều/Khoản thay vì dùng “điều đó”. Trên CPU, mỗi câu có thể mất một đến vài phút tùy tài nguyên máy. Chế độ terminal dùng cùng cổng bằng chứng, kiểm tra trích dẫn và nhật ký với lệnh `ask`.

### Câu hỏi rộng

Từ 20/11/2026, CLI và web cho câu hỏi cần làm rõ đi tiếp khi tìm được nguồn phù hợp. Nếu thiếu tên văn bản hoặc Điều, câu trả lời hiển thị **phạm vi giả định** và diễn giải theo từng nguồn ứng viên. Khi tên luật mâu thuẫn số hiệu, hệ thống giữ cả hai nhánh, ghi rõ “Nếu bạn đang hỏi theo văn bản…”; không tự chọn một nhánh làm sự thật. Khi thiếu Điều, nguồn phải có cụm từ liên quan và vẫn thuộc văn bản đã nêu. Xếp hạng từ khóa là heuristic, chưa bảo đảm đã tìm đủ mọi cách hiểu.

Mỗi nhánh giả định dùng một request riêng: model chỉ đọc đủ nguồn của nhánh đó cùng câu hỏi đã gắn đúng số hiệu, Điều/Khoản. Câu hỏi gốc vẫn có trong kết quả và audit. Các đoạn do model viết được ghép theo thứ tự nguồn, không gọi một lượt tổng hợp chung làm trộn nhánh. Đầu câu giả định khác hoặc số hiệu/tên luật không có trong phạm vi nguồn bị từ chối; dẫn chiếu thật trong nguyên văn được giữ. Nhánh lỗi không được tính hoàn thành hoặc lưu thành câu trả lời đầy đủ. Đường gọi ngắn cũng dùng pipeline này khi nhận kết quả có giả định. Câu so sánh các căn cứ đã xác định rõ vẫn có thể đọc nhiều nguồn cùng lúc. Chính sách cache hiện tại là `all_selected_sources_v17_isolated_assumptions`.

Câu đối chiếu nhiều Khoản/Điều lấy đúng từng cặp tham chiếu. Nếu hỏi qua nhiều văn bản, mỗi cặp phải gắn rõ văn bản tương ứng. Model được yêu cầu giải thích căn cứ, quan hệ giữa quy định và giới hạn áp dụng; giữ số liệu, điều kiện, ngoại lệ. Đây là cải thiện truy xuất và prompt, không huấn luyện lại trọng số. Câu không có nguồn, nguồn sai, thiếu một cặp tham chiếu hoặc yêu cầu hiệu lực chưa xác minh vẫn bị chặn. `search()` và `search_for_answer(..., allow_conditional=False)` giữ cách tra cứu nghiêm ngặt cho phạm vi mơ hồ. Báo cáo benchmark cũ giữ nguyên nhãn và kết quả lịch sử.

Từ 11/11/2026, `chat` và `ask` cho phép câu hỏi rộng không chỉ rõ Khoản/Điểm đi tiếp tới model khi nguồn hợp lệ. Chỉ điều kiện yêu cầu xác nhận bao phủ toàn bộ câu hỏi được bỏ qua. Câu chỉ rõ Khoản/Điểm vẫn giữ kiểm tra căn cứ tương ứng; nguồn lỗi, thiếu tham chiếu được yêu cầu, phạm vi mơ hồ, hiệu lực chưa xác minh, vượt ngữ cảnh và trích dẫn sai vẫn có thể chặn trả lời.

CLI tìm các Điều liên quan rồi lấy đủ các khoản trong những Điều đã chọn, không dùng số lượng Top-5 cố định. Việc nhận diện Điều liên quan vẫn là heuristic, không bảo đảm đã tìm mọi căn cứ pháp lý; terminal và nhật ký phân biệt nguồn đã chọn với nguồn đã xử lý. Có thể hỏi: `Theo Luật Đất đai 2024, cá nhân muốn chuyển nhượng quyền sử dụng đất phải đáp ứng những điều kiện nào, và trường hợp nào bị hạn chế hoặc không được chuyển nhượng?`

Các hàm API/evaluation và script benchmark cũ giữ luồng cũ; HTTP API web mới dùng chế độ chi tiết của CLI. CLI bật câu rộng và chế độ diễn giải chi tiết: ngữ cảnh 8.192 token, ngân sách đầu ra theo phạm vi: câu ngắn 1.024, câu một nguồn cần chia nhóm 2.048, câu rộng thông thường tối đa 4.096 token mỗi lượt; câu chỉ nêu Điều dùng một chunk toàn Điều và tối đa 4.096 output token trong một request nếu vừa ngữ cảnh. Thời gian chờ là 600 giây cho mỗi request sinh. Nếu nguồn vượt ngữ cảnh, hệ thống chia lượt thay vì tự cắt danh sách chunk. Thoát phiên `chat` cũ rồi mở lại để nhận màn hình tiến độ và phần hiển thị mới.

### Tăng tốc truy xuất từ 11/11/2026

`chat` và `ask` dùng tra cứu định danh khi xác định được Điều/Khoản cụ thể trong một văn bản và không cần suy đoán hiệu lực. Đường này lấy đầy đủ các chunk khớp sau bộ lọc, không cần nạp EmbeddingGemma. Câu tìm theo nội dung xếp hạng toàn bộ ứng viên hợp bộ lọc, chọn Điều theo độ tách biệt điểm với nền rồi mở rộng đủ các khoản của những Điều được chọn.

Vector của các câu tìm kiếm ngữ nghĩa được lưu ở `.cache/legal_query_vectors`, khóa theo model/revision/prefix và nguyên câu hỏi. Câu lặp lại có thể dùng vector đã kiểm thay cho nạp encoder. Cache chỉ chứa vector truy vấn; bộ lọc thời điểm và kiểm nguồn vẫn chạy cho từng câu. Vector lỗi được tạo lại.

Terminal hiện riêng thời gian **Tra cứu**, **Soạn trả lời** và **Tổng**. Thời gian soạn phản hồi trên Qwen CPU vẫn phụ thuộc độ dài nguồn và đầu ra. Thoát phiên `chat` cũ rồi mở lại để nhận màn hình thời gian mới.

Số đo của phiên bản trước ngày 11/11: cùng câu Điều 5 khoản 1, tra cứu giảm từ **93,39 xuống 1,22 giây**; lượt trả lời đầy đủ mới mất **38,81 giây**. Đối chiếu 50 câu trong phiên bản đó giữ cùng tập nguồn và trạng thái, nhưng thứ tự nguồn có thể đổi. Xem [báo cáo tốc độ cũ](../data/reports/retrieval_speed_20261111.md). Luồng đầy đủ nguồn hiện tại lấy số lượng chunk khác và có thể chạy nhiều lượt; xem [kiểm chứng đầy đủ nguồn và diễn giải chi tiết](../data/reports/full_sources_detailed_20261111.md).

### Giảm tải khi soạn câu trả lời

`chat` và `ask` dùng prompt gọn: giữ nguyên toàn bộ chữ của các nguồn đã chọn, mã `[S#]`, số văn bản và Điều/Khoản/Điểm; phần đường dẫn, offsets và metadata dài nằm trong kết quả tra cứu và nhật ký. Không cắt đoạn luật hoặc giảm số nguồn để tiết kiệm token.

Bản nháp chỉ được lưu tại `.cache/legal_answers` sau khi các phần nguồn cần thiết được xử lý thành công, có bản tổng hợp hợp lệ và qua kiểm tra citation/quote/định dạng. Trước khi dùng lại, pipeline kiểm nguồn của lần tra cứu hiện tại, kiểm cổng và giới hạn token, đối chiếu khóa ngữ cảnh/model/index rồi kiểm lại trích dẫn của bản nháp. Nguồn hoặc model thay đổi sẽ không dùng khóa cũ. Tệp cache lỗi được bỏ qua; câu thất bại không được lưu làm đáp án.

Trong luồng sinh claims thông thường, decoder chỉ cho phép chọn các trích đoạn ngắn nguyên văn từ đúng nguồn, cho cả câu rộng và câu nêu Điều/Khoản cụ thể. Phần diễn giải vẫn do model viết và cần kiểm nội dung. Nếu model chỉ dẫn đoạn mở đầu Điều ở câu rộng, terminal ghi rõ chưa đủ căn cứ kết luận điều kiện được hưởng quyền và hiện cả các nguồn đã tìm được để đối chiếu. Bản nháp dạng này không được lưu cache; nguồn chỉ có tiêu đề không chứng minh đủ điều kiện pháp lý.

Cache phân biệt schema trích dẫn. Khi mở rộng decoder cho câu cụ thể, cache cũ có thể miss một lần; chỉ bản nháp qua kiểm tra với schema mới được dùng lại.

Nếu câu hỏi ghi rõ `theo ba nhóm: tên nhóm 1; tên nhóm 2; tên nhóm 3`, hoặc yêu cầu hai nhóm tương tự, prompt tối ưu ưu tiên đúng các nhóm thay cho giới hạn hai ý ngắn. Mỗi nhóm phải bắt đầu trên một dòng riêng, có đúng nhãn đã yêu cầu; nội dung khác trong câu hỏi vẫn phải được nêu. Cổng sau sinh và cache kiểm đủ nhãn, không lặp và đúng thứ tự. Đây là cách trình bày do người hỏi yêu cầu, không tự coi các nhóm đó là phân loại nguyên văn của luật.

Để so với prompt ban đầu, dùng `--standard-answer`; tùy chọn này tắt chế độ chi tiết và cache bản nháp. Dùng thêm `--standard-retrieval` nếu cần cả đường truy xuất cũ để chẩn đoán:

```bash
docker compose --env-file models/local_qwen35.env -f compose.local-rag.yaml run --rm --no-deps app \
  -m scripts.answer_legal_question --standard-answer --generate \
  'Khoản 1 Điều 5 Luật Đất đai 31/2024/QH15 quy định gì?'
```

Các hàm API/evaluation và benchmark cũ giữ prompt ban đầu, không dùng cache câu trả lời; HTTP API web mới dùng cache đã kiểm của CLI. Cache không xác nhận hiệu lực pháp lý hoặc bảo đảm suy luận đúng; bản nháp vẫn cần đối chiếu nguồn. Chế độ chi tiết của CLI cần nhiều thời gian CPU hơn khi có nhiều nguồn hoặc câu trả lời dài. Luồng cũ qua `--standard-answer` vẫn dùng ngân sách 384 token/timeout cũ.

Để đo lại đường dense B ban đầu, không dùng tra cứu định danh hoặc cache:

```bash
docker compose --env-file models/local_qwen35.env -f compose.local-rag.yaml run --rm --no-deps app \
  -m scripts.answer_legal_question --standard-retrieval --generate \
  'Khoản 1 Điều 5 Luật Đất đai 31/2024/QH15 quy định gì?'
```

```bash
# Chỉ cần chuẩn bị khi cài mới hoặc muốn cập nhật image đã khóa.
bash scripts/local_rag.sh prepare

# Kiểm SHA trọng số, nạp model CPU và chờ API sẵn sàng.
bash scripts/local_rag.sh up

# Truy xuất thật và sinh bản nháp.
bash scripts/local_rag.sh ask 'Khoản 1 Điều 5 Luật Đất đai 31/2024/QH15 quy định gì?'

# Câu hỏi hiệu lực chưa xác minh: cổng chặn trước khi gọi model.
bash scripts/local_rag.sh ask 'Hiện nay khoản 1 Điều 5 Luật Đất đai còn hiệu lực không?'

# Sáu DEV, tối đa ba request sinh; dùng thư mục kết quả mới mỗi lần.
bash scripts/local_rag.sh smoke data/reports/generation_dev_local_qwen35_my_run

# Giải phóng RAM sau khi dùng; giữ nguyên trọng số, cache và dữ liệu.
bash scripts/local_rag.sh down
```

`prepare` tải GGUF khoảng 2,74 GB nếu chưa có, kiểm SHA, lấy image llama.cpp CPU và khóa digest/ID image trong `models/local_qwen35_manifest.json` cùng `models/local_qwen35.env`. Nếu image truy xuất chưa có, dựng trước theo README truy xuất. Chạy các lệnh từ cùng thư mục dự án, không sửa manifest corpus, nhãn gold hoặc GGUF để làm cổng qua kiểm tra.

## Luồng và kết quả

- Luồng CLI chọn Điều liên quan và toàn bộ chunk hợp bộ lọc trong các Điều đó. Không đặt Top-5/Top-20 trên luồng này; nguồn gốc và trạng thái dữ liệu được kiểm trước khi liên hệ model. Câu nêu rõ Khoản chỉ lấy đúng phạm vi đã yêu cầu.
- Prompt giữ chữ nguồn đã chọn. Server đếm token bằng cùng body/schema của request sinh. Mỗi lượt chi tiết giữ ngữ cảnh 8.192 token và 64 token dự phòng. Lượt ngắn giữ 1.024 token đầu ra; lượt nhiều nội dung được cấp tối đa 4.096 token trong phần ngữ cảnh còn trống. Đóng batch xét cả input và lượng output ước tính, không chỉ việc input vừa chỗ. Body cuối được đếm lại trước khi sinh; tổng input, output và dự phòng không vượt ngữ cảnh. Chunk quá lớn vẫn chia liên tiếp có offsets và coverage, không bỏ đoạn cuối; mã nguồn có thể vượt S5.
- Mỗi claim có `text` và `sources` gồm `citation_id`/`quote`. Kiểm tra mã nguồn và trích đoạn nguyên văn thành công mới hiển thị `review_draft` với trạng thái `needs_human_review`. Việc này chưa chứng minh suy luận đúng hoặc hiệu lực hiện hành.
- Timeout, JSON hỏng, sai model/citation/quote hoặc đầu ra bị cắt không được coi là câu trả lời hoàn chỉnh. Khi chỉ một số lượt thành công, terminal có thể hiện các phần đã kiểm tra và ghi rõ chưa có bản tổng hợp đầy đủ; nguồn chưa xử lý và các lượt lỗi được lưu trong coverage. Không cache kết quả chưa đầy đủ.
- CLI ghi `data/reports/local_rag_queries.jsonl`. Lần đánh giá ghi `run_manifest.json`, `request_attempts.jsonl`, `answers.jsonl`, `generation_debug.jsonl` và `summary.json`. `_diagnostics`/debug là dữ liệu phục vụ rà lỗi, không dùng làm câu trả lời đã duyệt.


### Lấy đủ nguồn và diễn giải chi tiết

Câu chỉ nêu Điều lấy một chunk toàn Điều: Điều 45 Luật Đất đai ghép đủ chín phần gốc; Điều 138 ghép đủ mười một phần. Chunk cha được dựng từ các phần accepted, giữ nguyên chữ, thứ tự và nguồn; không tạo lại embedding. Câu chỉ rõ Khoản trong Điều chỉ lấy chunk của Khoản đó. Khi không nêu số Điều, ngưỡng liên quan dùng `median + 0,8 × (peak − median)` trên điểm ứng viên, sau đó lấy toàn bộ các khoản của từng Điều đạt ngưỡng. Đây là cách chọn theo nội dung, không phải bằng chứng bao phủ pháp lý đầy đủ. Nhật ký giữ điểm nền, đỉnh, ngưỡng và danh sách Điều/chunk đã chọn.

Nếu không thể đưa tất cả nguồn vào một prompt, từng lượt xử lý giữ provenance và kiểm trích dẫn. Với câu chỉ nêu Điều, model nhận toàn văn Điều trong một nguồn và một request khi vừa ngữ cảnh. Chỉ tách nguồn khi giới hạn ngữ cảnh yêu cầu; không mặc định gọi riêng từng khoản. Khi câu hỏi yêu cầu toàn Điều, đầu ra vẫn phải có đủ các đoạn theo khoản. Câu hỏi tập trung vào một chủ đề trong Điều giữ nguyên trọng tâm đó. Với luồng nhiều nguồn khác, bản tổng hợp chỉ dùng toàn bộ ghi chú đã kiểm khi vừa ngữ cảnh; nếu không vừa hoặc có lượt lỗi, kết quả được ghi rõ chưa hoàn chỉnh. Đã xử lý mọi nguồn không đồng nghĩa model đã diễn giải đúng hoặc nêu đủ mọi điều kiện.

Terminal hiện tiến độ qua từng lượt, số đoạn đã xử lý và lý do khi kết quả chưa đầy đủ. Câu hỏi ngữ nghĩa có thể chọn nhiều Điều, nên lần hỏi đầu trên CPU có thể kéo dài đáng kể. Có thể nêu rõ văn bản/Điều để giới hạn đúng phạm vi cần đọc.

## Tài nguyên và phiên bản

`compose.local-rag.yaml` tạo mạng bridge nội bộ `legal-rag-local`, không publish cổng host. Server dùng alias `legal-qwen35-4b-q4`, một slot, bốn CPU threads, context 8.192, thinking tắt và `--skip-chat-parsing`. Thư mục models được mount chỉ đọc. Container ứng dụng không truy cập Internet; cache embedding phải chuẩn bị trước.

SHA-256 GGUF được kiểm khi chuẩn bị và trước `up`: `00fe7986ff5f6b463e62455821146049db6f9313603938a70800d1fb69ef11a4`. GGUF revision `16e0b78fbcd71f5624ada4b3b803c6302c1b8224`. Image server và image ứng dụng được khóa bằng digest/ID, không dựa vào tag lúc chạy. API alias nhận diện dịch vụ; SHA xác định trọng số được nạp lúc khởi động.

Mac thử có 16 GB RAM; Docker được cấp khoảng 4 GB. Câu đầu cuối đầu tiên mất khoảng 116 giây, trong đó sinh 99 giây; thời gian có thể tăng khi hệ thống đang dùng swap nhiều. Xem số đo và giới hạn tại `data/reports/local_qwen35_execution_20261110.md`.

## Phần nghiệm thu còn chờ

Luồng chạy kỹ thuật không thay thế nghiệm thu chất lượng. Chín nhãn DEV và 40 nhãn TEST v2 vẫn chưa có `reviewer_decision`. Chưa công bố chất lượng TEST generation hoặc hiệu lực cấp điều/khoản. Dùng phiếu `data/reports/local_qwen35_semantic_review_20261110.csv` để người duyệt đối chiếu từng claim với trang nguồn.

## Lịch sử ngân sách đầu ra 4.096 ngữ cảnh ngày 12/11/2026

Lượt Điều 45 từng tìm và kiểm đủ chín chunk nhưng bị cắt ở 1.024 output token dù chỉ dùng 2.033 input token. Đó là `response_incomplete/finish_reason=length`, không phải thiếu nguồn hoặc timeout. Luồng mới cấp output theo chỗ còn lại, tính cả lượng trả lời dự kiến khi chia batch và lưu ngân sách từng lượt trong audit/cache contract.

Ví dụ với 2.033 input token và 64 dự phòng, output có thể đạt 1.999 token mà tổng vẫn là 4.096. Prompt mới nhắc giữ đúng đối tượng, hoạt động và ngoại lệ của từng khoản; điều này không thay thế rà nội dung. API/benchmark cũ vẫn giữ 384 output token. Cache policy mới không tái dùng câu trả lời của ngân sách cũ. Xem [báo cáo kiểm chứng ngày 12/11](../data/reports/output_budget_20261112.md).

Với câu yêu cầu toàn bộ một Điều hoặc căn cứ từng khoản, hệ thống xác định các nguồn nội dung bắt buộc từ metadata và yêu cầu trình bày theo từng khoản. Sau khi sinh hoặc đọc cache, postcheck yêu cầu mỗi nguồn có đúng một phần giải thích, theo thứ tự metadata và gắn đúng mã nguồn. Bản thiếu nguồn bắt buộc không được coi là hoàn chỉnh hoặc lưu cache như đáp án đầy đủ. Terminal hiển thị riêng số nguồn đã xử lý và số phần nguồn bắt buộc đã được dẫn. Đủ mã trích dẫn không chứng minh diễn giải đã đủ mọi điều kiện, ngoại lệ hoặc đúng hiệu lực hiện hành.

**Giới hạn đã xác nhận ngày 12/11:** thử nghiệm schema ràng buộc từng claim đã vượt smoke nhỏ nhưng thất bại ở câu toàn Điều 45: backend PEG-native trả HTTP 500 sau khi sinh JSON sai định dạng. Schema thử nghiệm đã được gỡ khỏi đường chạy; giữ schema nguồn/trích đoạn thông thường cùng postcheck đầy đủ. Đây là trạng thái của thử nghiệm cũ; bản theo từng khoản v12 đã được đối chiếu đủ Điều 45, xem [kết quả v12](../data/reports/per_clause_speed_20261112.md). [Kết quả và bằng chứng](../data/reports/clause_coverage_20261112.md).

Lượt kiểm chứng hợp đồng từng khoản ngày 12/11 đã chạm giới hạn cũ 360 giây ở tốc độ khoảng 5 token/giây. Giới hạn detailed tăng lên 600 giây để cho phép hoàn tất đầu ra dài; thay đổi này không làm model sinh nhanh hơn. Request đếm token vẫn tối đa 10 giây và luồng chuẩn giữ timeout cũ. Xem [báo cáo từng khoản](../data/reports/clause_coverage_20261112.md).

## Tăng dung lượng trả lời câu rộng và giảm lỗi định dạng

Cấu hình hiện tại mở rộng context từ 4.096 lên 8.192 và trần detailed từ 2.048 lên 4.096 token. Câu toàn Điều lấy đủ các khoản; không áp dụng Top-5 và không cắt chữ nguồn để nhường output. Đây là mức trần, model không cần sinh cho đủ số token. Nếu toàn bộ nguồn chưa vừa, pipeline vẫn chia lượt và kiểm coverage thay vì âm thầm bỏ nguồn.

Server dùng parser nội dung trực tiếp; client gửi `grammar` GBNF trực tiếp để sampler ràng buộc cấu trúc JSON trước khi sinh. Grammar chỉ biểu diễn định dạng pháp lý hiện có và giữ đúng các lựa chọn nguồn/trích đoạn; không cần bộ chuyển schema tổng quát. Cách này tránh đường PEG-native từng sinh khóa `claims` lặp và quote toàn văn ở câu dài. Cả detailed và standard dùng cùng đường truyền grammar mới; schema/384 output token của standard được giữ. Mọi kết quả vẫn qua kiểm tra nguồn, trích dẫn, từng khoản và cache. Thinking tiếp tục tắt.

Planner đếm theo budget đích, chỉ đếm lại một lần khi cần hạ budget theo chỗ còn lại. Hiện tại, hỏi Điều dùng một chunk toàn Điều; hỏi Khoản dùng chunk Khoản. Xem [kiểm chứng định tuyến Điều/Khoản](../data/reports/article_scope_routing_20261112.md).

**Lịch sử v12, đã thay mặc định theo yêu cầu người dùng:** câu toàn Điều từng dùng mỗi lượt model cho một khoản đã xác định; grammar giữ đúng nhãn khoản. Mỗi khoản ngắn có 1.024 output token, khoản dài hơn 1.200 ký tự có 2.048. Sau khi kiểm đủ các khoản, hệ thống ghép nguyên các đoạn theo thứ tự, không có bước model viết lại toàn bài và không cắt toàn bài ở 2.048 hoặc 4.096 token. `answer_output_token_budget` ghi tổng ngân sách các khoản; Điều 45 ở bản v12 có 9.216 token ngân sách toàn bài; bản một chunk toàn Điều hiện dùng trần 4.096 token cho một request. Mã nguồn cùng anchor ngắn được gắn từ nguồn của chính lượt đó. Kết quả công khai vẫn có claims/citations và ghi rõ `citation_origin=assigned_from_requested_section`, `quote_origin=source_anchor`. Anchor do hệ thống gắn không phải trích đoạn model tự chọn và không chứng minh diễn giải đúng ý nghĩa. Postcheck áp dụng giống nhau cho kết quả mới, cache và tổng hợp. Tối ưu nhắm giảm JSON/quote lặp, lượt tổng hợp thừa và token lãng phí; tăng token tối đa không tự làm thời gian sinh ngắn hơn.

Luồng v12 giải thích riêng từng khoản với prompt ngắn, giữ nguyên toàn văn nguồn và không lặp câu hỏi toàn Điều ở mỗi lượt. Kiểm chứng Điều 45: đủ tám khoản theo QA nguồn, tổng 373,1 giây so với 492,6 giây của bản v9; đây là một trường hợp đo, không phải cam kết tốc độ chung. Lặp lại đúng câu dùng cache đã kiểm mất 1,84 giây, không gọi model. Bộ 133 tests và QA độc lập đạt. Xem [báo cáo v12](../data/reports/per_clause_speed_20261112.md) và [lịch sử thử nghiệm](../data/reports/wide_answer_speed_20261112.md). Thoát phiên `chat` cũ rồi chạy lại `bash scripts/local_rag.sh chat` để container ứng dụng nhận context mới.
