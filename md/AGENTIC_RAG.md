# Agent pháp luật Địa Luật

Web dùng Gemini Helium để chọn hành động tra cứu và tổng hợp câu trả lời theo tình huống. EmbeddingGemma 2, Jina, corpus accepted và kiểm tra nguồn tiếp tục cung cấp căn cứ cho agent. Xem [cấu hình Gemini](GEMINI_HELIUM.md). Những kết quả Kimi được ghi ở phần kiểm chứng cuối tài liệu thuộc lần chạy trước khi đổi provider.

## Luồng xử lý

1. Tìm căn cứ ban đầu bằng pipeline hiện có và kiểm tra nguồn PDF/OCR, phạm vi văn bản, phiên bản và yêu cầu thời điểm.
2. Với câu hỏi cần diễn giải và được phép gửi lên API, mô hình chọn tìm kiếm bổ sung, đọc toàn Điều hoặc chuyển sang tổng hợp.
3. Công cụ tìm kiếm chạy trên corpus local. Công cụ đọc Điều lấy đủ các khoản của đúng văn bản. Mọi nguồn bổ sung phải qua kiểm tra nguồn trước khi được dùng.
4. Mô hình nhận đầy đủ nguồn đã kiểm tra để diễn giải quy định, áp dụng vào dữ kiện và đưa kết luận có điều kiện. Khi thiếu tình tiết quyết định, prompt yêu cầu nêu các khả năng và dữ kiện cần bổ sung.
5. Backend kiểm trích dẫn, câu trích nguyên văn và độ phủ các nhóm/khoản. Nếu thiếu hoặc sai, agent được thử lại phần tổng hợp một lần. Kết quả không đạt được hiển thị theo trạng thái thiếu căn cứ hoặc trả lời một phần.

## Công cụ và giới hạn

- `search` nhận câu tìm kiếm có tên hoặc số văn bản. Kết quả phải thuộc phạm vi văn bản, phiên bản và ngày áp dụng của câu hỏi gốc.
- `read_article` nhận `document_number` và `article`. Công cụ đọc toàn Điều trong phạm vi đã cho phép.
- `finish` dừng tìm bổ sung và chuyển sang tổng hợp.

Mặc định có tối đa hai lượt quyết định công cụ. Hai lượt này có thể dẫn đến hai lần tìm hoặc đọc. Agent dừng sớm khi chọn `finish`, gọi lặp hoặc trả hành động sai schema. Công cụ lỗi hoặc không có căn cứ hợp lệ được ghi nhận, sau đó agent dùng tập nguồn đã kiểm tra hiện có.

Nếu phản hồi planner bị cắt hoặc sai định dạng stream, agent ghi mã lỗi vào `agent.planning_error` và chuyển sang tổng hợp từ các nguồn đã qua cổng kiểm tra. Lỗi xác thực, quota, hủy tác vụ và lỗi dịch vụ sau khi thử lại vẫn được xử lý theo trạng thái tương ứng. Planner Gemini dùng mức `minimal` để ưu tiên chọn công cụ ngắn, còn phần áp dụng tình huống dùng mức `high`.

Một câu có thể dùng hai request lập kế hoạch, một lượt tổng hợp và một lượt sửa. Nếu nguồn cần chia thành nhiều batch do giới hạn context, mỗi lượt tổng hợp có nhiều request. Câu phức tạp vì vậy có thể chậm hơn luồng một lượt. Câu chỉ yêu cầu nguyên văn vẫn dùng đường trích xuất local. Chế độ chỉ tra cứu và benchmark preflight không gọi agent.

Agent chỉ bắt đầu khi nguồn ban đầu qua cổng kiểm tra. Các trường hợp chưa rõ văn bản, chưa xác minh hiệu lực, thiếu căn cứ hoặc không được phép gửi API giữ trạng thái do backend xác định. Agent chưa thực hiện hành động ghi dữ liệu, chạy shell, truy cập web hoặc đọc hồ sơ riêng.

## Cấu hình

Web, `ask` và `chat` bật agent mặc định ở cấu hình C. Đặt `DIALUAT_AGENTIC=0` để dùng luồng C trước đó. Khi dùng Docker Compose cho Gemini, biến này được truyền qua `compose.gemini.yaml`.

```bash
bash scripts/gemini_rag.sh web
```

Để chạy luồng cũ trên web, dùng lệnh sau.

```bash
DIALUAT_AGENTIC=0 bash scripts/gemini_rag.sh web
```

Các đối tượng `KimiRunner()` dùng trực tiếp bởi benchmark vẫn giữ mặc định `agentic=False`, giúp bảo toàn phép đối chứng cũ. Muốn đo agent, khởi tạo `KimiRunner(agentic=True)` trong bộ đo riêng. Cần giữ cùng bộ câu hỏi và chấm cả độ đúng, đủ căn cứ, số request và độ trễ.

Kết quả API có trường `agent` chứa các hành động công cụ, trạng thái nguồn, lý do dừng và số lần sửa. Trường này chỉ lưu thông tin thao tác công khai. Nội dung suy nghĩ nội bộ của model không được đưa vào kết quả.

## Kiểm chứng

### Phân tích tình huống

Với câu có dữ kiện thực tế như “tôi đã thanh toán nhưng chưa nhận bàn giao”, lượt tổng hợp Gemini dùng schema bổ sung cho tình huống. Backend tách nguyên văn lời kể thành các mã `F1`, `F2`, … và yêu cầu mỗi nhận định áp dụng liên kết với ít nhất một mã dữ kiện có thật trong câu hỏi. Các trường phủ định, số tiền và thời điểm trong lời kể được giữ nguyên. Schema phân biệt nhận định về quy định, áp dụng vào tình huống và bước tiếp theo. Các nhận định vẫn cần trích dẫn từ nguồn đã kiểm tra.

Kết quả có `case_analysis` chứa các đoạn lời kể, nhận định áp dụng và tối đa 3 câu hỏi bổ sung. Web hiện phần “Thông tin cần làm rõ” và nút “Bổ sung thông tin”. Nút này giữ nguyên câu hỏi gốc trong ô soạn để người dùng điền bổ sung trước khi gửi. Terminal và bản sao/tải xuống cũng hiện câu hỏi bổ sung. Mỗi lượt bổ sung được kiểm tra quyền gửi và nguồn lại như một câu hỏi đầy đủ.

Liên kết mã dữ kiện chỉ xác nhận nhận định đang tham chiếu lời kể nào. Nó chưa chứng minh lời kể đúng hoặc phép áp dụng pháp luật hoàn toàn chính xác. Hiệu lực pháp lý tiếp tục theo cổng kiểm tra hiện có. Các trường hợp thiếu thời điểm, điều kiện giao dịch hay văn bản liên quan cần kết luận có điều kiện và làm rõ thông tin trước khi áp dụng.

Nguồn được công cụ đọc thêm, sau khi qua kiểm tra phạm vi và nguồn gốc, được nối vào phạm vi trích dẫn của các nhóm câu hỏi ban đầu. Với câu hỏi rộng, nguồn đó có thể trở thành căn cứ trực tiếp cho nhóm liên quan. Với câu nêu Điều/Khoản cụ thể, căn cứ trực tiếp gốc vẫn bắt buộc; nguồn đọc thêm chỉ bổ sung ngữ cảnh. Các nhóm do công cụ tự tạo có `required_for_answer=false`: chúng không tự biến thành yêu cầu mới của người hỏi.

`coverage_article_keys` giữ các Điều được người hỏi yêu cầu đọc đầy đủ. Việc agent đọc thêm một Điều để kiểm tra ngoại lệ không bắt buộc đáp án kể lại mọi khoản của Điều đó. Câu hỏi toàn Điều vẫn phải có trích dẫn cho đủ các khoản đã yêu cầu. Mọi luồng tiếp tục kiểm mã nguồn, nguyên văn, số văn bản, Điều/Khoản và giới hạn tỷ lệ; kiểm tra nội dung suy luận vẫn cần người đánh giá.

Ở nhánh luật chung, truy xuất bỏ qua các `article_candidate` trong nghị định/phụ lục có dấu hiệu mẫu hợp đồng chưa điền: cùng có cụm tự dẫn chiếu “hợp đồng này” và chỗ trống bằng dấu chấm. Đây là lọc khi truy xuất, không sửa hoặc xóa corpus. Câu hỏi nêu mẫu hợp đồng, biểu mẫu hoặc phụ lục vẫn có thể truy xuất các mẫu đó. Không loại toàn bộ `article_candidate`, vì nhiều Điều luật hợp lệ cũng có kiểu chunk này.

`tests/test_legal_agent.py` chạy trên corpus thật với model giả lập, kiểm đường đọc toàn Điều, phạm vi văn bản, công cụ không hợp lệ, hành động lặp, sửa trích dẫn và các trường hợp không được gọi API.

`tests/test_legal_case.py` kiểm giữ nguyên dữ kiện phủ định, liên kết nhận định với mã dữ kiện hợp lệ, câu hỏi bổ sung, số tiền trong tình huống và giới hạn gửi thông tin định danh. Kiểm thử Chrome headless với API giả lập đã xác nhận phần hỏi bổ sung hiển thị, nút bổ sung giữ câu hỏi gốc và bản tải xuống có đủ câu hỏi làm rõ. Ngày 30/12/2026, toàn bộ 247 unit test đạt. Các kiểm thử giả lập xác nhận hành vi phần mềm, chưa chứng minh chất lượng suy luận pháp lý trên mọi tình huống.

Lượt thử thật với tình huống mua nhà từ cá nhân, đã trả đủ tiền nhưng chưa nhận bàn giao, tìm được căn cứ trong Luật Nhà ở và Bộ luật Dân sự mà không có số Điều trong câu hỏi. Các lượt đầu gặp HTTP 503 và phản hồi bị cắt khi lập kế hoạch hoặc tổng hợp. Đã chuyển planner sang mức `minimal`, tăng ngân sách tổng hợp phức tạp lên 32.768 token, gồm phần dự phòng suy luận và đầu ra. Lượt xác minh sau thay đổi ngân sách gặp HTTP 429 từ Google. Chưa có đáp án tình huống thật hoàn chỉnh để chấm chất lượng suy luận cho bản cập nhật này. Cần chạy lại cùng tình huống khi quota cho phép.

Kiểm tra trích dẫn chỉ xác nhận mối liên hệ kỹ thuật với nguồn. Trường `semantic_support=not_verified` vẫn được giữ vì độ đúng của suy luận pháp lý cần đánh giá nội dung. Nâng cấp này bổ sung vòng điều phối bằng mô hình API. Trọng số mô hình chưa được huấn luyện lại.

Kiểm tra ngày 29/12/2026 đạt 226/226 unit test, gồm 6 test agent trên corpus thật với model giả lập. Web local báo `agentic=true`, `dense_ready=true`. Một lượt thử tình huống công khai qua NVIDIA nhận HTTP 504 sau khoảng 5 phút ngay ở lượt lập kế hoạch. Chưa có câu trả lời live để chấm chất lượng suy luận hoặc đo thời gian hoàn thành agent. Các điểm benchmark lịch sử thuộc luồng trước đó.
