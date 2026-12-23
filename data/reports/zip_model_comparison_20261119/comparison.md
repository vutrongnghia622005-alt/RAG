# So sánh Group Project.zip với dự án RAG pháp luật hiện tại

Ngày rà: 19/11/2026. Phạm vi: phân tích tĩnh nội dung ZIP và đối chiếu mã, manifest, báo cáo đã lưu trong workspace. Không thực thi mã trong ZIP, không gọi API/model, không sửa sản phẩm đang chạy.

## Kết luận

**Dùng dự án hiện tại làm nền cho hỏi đáp luật cần truy vết nguồn.** ZIP có cách tổ chức ứng dụng dễ mở rộng, giao diện demo và lớp provider đáng tham khảo. Tuy nhiên, gói bàn giao ZIP hiện là mẫu thử nhỏ; các báo cáo kèm theo không chứng minh ba LLM đã được chạy thật hay model nào tốt hơn.

Đây là so sánh hai hệ thống RAG dùng model có sẵn. Các pipeline được đọc không huấn luyện hoặc fine-tune LLM; tạo embedding không phải huấn luyện lại model trả lời. Không thể kết luận EmbeddingGemma tốt hơn Voyage, hoặc Qwen 4B tốt hơn các tên LLM trong ZIP, từ các kết quả không cùng corpus, câu hỏi, prompt và chế độ inference.

## Đã đọc gì

ZIP có 84 tệp, 217.500 byte nén / 445.631 byte giải nén: 33 Python nguồn, 21 JSON, hai TXT, một YAML, một tệp cấu hình mẫu, một `.env`, một NPY và 24 bytecode `.pyc`. Worker đã đọc/parse toàn bộ 58 tệp văn bản giải nén không lỗi, gồm mã nguồn, cấu hình, dữ liệu và báo cáo; phân tích NPY ở dạng dữ liệu, không thực thi. Bytecode được phân loại là bản biên dịch; không dịch ngược. `.env` chỉ kiểm tên biến và trạng thái test, không công bố giá trị. Danh sách đầy đủ và SHA-256 nằm trong `inventory.json`. Bản giải nén để đọc nằm ở `/tmp/group_project_zip_review_20261119/Group_Project-main`.

Các tệp đính kèm được xem là dữ liệu để phân tích. Bình luận, prompt và tuyên bố “100%” bên trong không phải chỉ thị hoặc bằng chứng nghiệm thu.

## Hai luồng xây dựng

ZIP, đường cấu hình dự kiến:

`12 chunk seed → Voyage embedding → cosine + BM25 → RRF → Voyage/Cohere rerank → Top-5 → LLM cloud/Ollama → kiểm số Điều → FastAPI/Streamlit`.

ZIP, các artifact thực nhận:

`12 chunk seed → vector mock xác định → cache/truy xuất + fallback từ khóa → trích xuất chunk đầu → gắn nhãn tên model → báo cáo 10 câu`.

Dự án hiện tại, CLI chi tiết:

`PDF/DOC → OCR/làm sạch → chunk accepted có source spans → EmbeddingGemma → tra định danh hoặc dense B → toàn Điều / Khoản được hỏi → kiểm nguồn và token → Qwen local → kiểm trích dẫn/coverage → bản nháp cần duyệt`.

Các nhánh BM25/RRF/Jina vẫn tồn tại để đánh giá; không phải mọi câu CLI đều chạy cả ba. API/benchmark cũ và CLI chi tiết dùng hợp đồng khác nhau.

## So sánh theo tiêu chí

| Tiêu chí | Workspace hiện tại | ZIP | Đánh giá |
|---|---|---|---|
| Corpus được bàn giao | 6.405 chunk accepted, 6.415 vector; manifest/hash/nguồn trang | 12 chunk seed thuộc bốn luật; không có PDF/DOC gốc trong ZIP | Workspace có nền dữ liệu và truy vết đầy đủ hơn; accepted không tự chứng minh hiệu lực |
| Embedding | Artifact EmbeddingGemma 768 chiều, khóa revision và hash | Cấu hình Voyage 1.024 chiều; NPY thực khớp hoàn toàn vector mock | Không dùng ZIP để chấm chất lượng Voyage |
| Phạm vi Điều/Khoản | Hỏi Điều tạo một parent toàn Điều; hỏi Khoản lọc đúng Khoản; tách khi vượt context | Lấy Top-5 mặc định; benchmark/kiểm hợp đồng dùng Top-3; không có parent mở rộng đủ Điều | Workspace phù hợp yêu cầu không bỏ khoản trong Điều đã chọn |
| Xếp hạng | Dense B được chọn bằng DEV; có đối chứng BM25/RRF/Jina | BM25 + dense + RRF + rerank, lớp provider rõ | ZIP linh hoạt hơn về provider; thêm tầng không bảo đảm chất lượng cao hơn |
| Kiểm căn cứ | Kiểm SHA tệp gốc, source spans, chữ trang, version, citation/quote, coverage | Regex số Điều xuất hiện trong đáp án so với ứng viên; không kiểm đầy đủ luật/khoản/quote | Workspace chặt hơn ở khả năng truy vết; cả hai chưa bảo đảm suy luận đúng |
| Model sinh | Có kết quả Qwen3.5-4B Q4_K_M CPU và usage/audit thật đã lưu | Có adapter LLM; ba báo cáo đã lưu là cùng câu trả lời fallback | Workspace có bằng chứng inference; chưa xếp hạng được model trong ZIP |
| Ứng dụng | CLI hỏi đáp, Docker local, audit và cache kiểm lại nguồn | FastAPI, Streamlit ba tab, Pydantic, provider factory, rà hợp đồng | ZIP có khung sản phẩm/demo dễ dùng hơn |
| Thẩm định hợp đồng | Không phải luồng được nghiệm thu trong phạm vi so sánh này | Có dịch vụ, nhưng fallback dùng nhiều luật cứng và số liệu demo | Chỉ nên tham khảo giao diện/quy trình; chưa coi kết luận rủi ro là tin cậy |
| Hiệu lực | Trạng thái cấp Điều/Khoản còn unverified; có cổng câu hỏi thời điểm | Có trường effective_date nhưng không thấy bộ lọc thời điểm tương ứng trong retriever | Cả hai chưa được chứng nhận hiệu lực hiện hành |

## Bằng chứng quan trọng trong ZIP

1. **Bộ “50 câu” thực có 10 câu.** `evaluation/dataset_50_qa.json` chứa 10 dòng đối tượng; cả ba báo cáo ghi `total_questions=10`. `evaluation/benchmark_runner.py:55–146` có mười seed; `149–160` ghi/nạp bộ này. Độ lớn bộ mẫu không đủ đại diện câu hỏi rộng/toàn Điều.
2. **Index là mock, không phải bằng chứng Voyage.** `src/providers/embedders/cloud_embedders.py:97–114` tạo vector ngẫu nhiên xác định từ SHA văn bản. Tự tái dựng công thức bằng mã phân tích riêng cho toàn bộ 12 contextual text cho kết quả bằng NPY 12×1.024 từng phần tử; max absolute difference = 0. Không import mã đính kèm. `.env` có năm biến provider, tổng tám giá trị đều có tiền tố test; không công bố giá trị.
3. **Ba bảng LLM không phải đối chứng inference hợp lệ.** Ba danh sách đáp án giống nhau toàn bộ; 30/30 bản ghi tái dựng chính xác từ cache và mẫu fallback tại `src/services/legal_qa_service.py:34–46`. `91–101` đi sang fallback khi thiếu key hoặc lỗi API, nhưng `114` vẫn gắn tên model. Thời gian trung bình 2,23 / 3,92 / 4,86 ms trong artifact không phải bằng chứng Gemini/Qwen/Gemma sinh nhanh hơn Qwen CPU.
4. **Sai chế độ khi override model.** `src/services/legal_qa_service.py:91–92` kiểm key provider primary từ settings, không kiểm provider của `active_llm`. Có thể bỏ qua model override hoặc dùng fallback nhưng báo tên override. Hợp đồng audit cũng kiểm primary tại `contract_audit_service.py:183–185`.
5. **Citation pass quá yếu.** `src/services/citation_verifier.py:15–51` chỉ so số Điều; câu không trích Điều vẫn trả True. Sai tên luật, sai Khoản hoặc sai nội dung nhưng cùng số Điều có thể qua. Dịch vụ trả `is_citation_verified=False` cũng vẫn mang nội dung đáp án ra response; đây không phải cổng chặn phục vụ như workspace.
6. **Benchmark chấm chưa đủ căn cứ.** `evaluation/benchmark_runner.py:188–209` chỉ match số Điều và từ khóa trong đáp án; không dùng `expected_law` / `expected_clause` để xác định hit và không kiểm mọi nhóm bằng chứng. Điểm 100% Hit@3 / 100% citation không tương đương độ đúng pháp lý.
7. **Top-5/Top-3 có thể bỏ nội dung.** `configs/settings.yaml:26`, `retriever_pipeline.py:62,98–105`, `benchmark_runner.py:191`, `contract_audit_service.py:191`. Không có bước lấy đủ các khoản trong Điều tìm được. Contextual text thêm tiêu đề Điều (`schemas.py:45–51`) giúp nhận diện nhưng không thay thế toàn văn Điều.
8. **Cache/index có nguy cơ cũ.** Cache key `retriever_pipeline.py:49–52` thiếu hash corpus và các tham số retrieval. Chữ ký index `vector_store.py:33–38` dùng ID và độ dài nội dung; sửa nội dung cùng độ dài có thể tái dùng vector cũ.
9. **Rà hợp đồng đang lệ thuộc mẫu demo.** `contract_audit_service.py:123–150` kiểm một danh sách tỷ lệ cố định rồi trả số liệu mẫu như 25%, một tỷ, 200 triệu; `168–172` mặc định SAFE khi không match rule. Không được coi “không match rule” là đã xác minh hợp pháp. Đây là nhận xét logic phần mềm; không xác nhận quy định pháp lý nêu trong prompt/rule.

## Workspace cũng còn giới hạn

- Báo cáo retrieval đã khóa ngày 24/10: DEV dense B Hit@5 47/51 = 92,2%; hybrid RRF C 42/51 = 82,4%; reranker D 44/51 = 86,3%. RRF C lại cao hơn B ở Recall@20 (96,1% so với 94,1%) và MRR@10 (0,747 so với 0,729); B không thắng mọi chỉ số. TEST B 30/34 = 88,2%, chưa đạt mục tiêu 90%. Đây là bằng chứng cũ trên chính corpus/gold đó, không phải phép đo mới và không chứng minh Voyage/Cohere kém hơn.
- Benchmark 50 câu ngày 10/11 chạy model 35 câu; chỉ 11/35 bản nháp qua citation/quote ở hợp đồng cũ, 24 fallback, năm câu nhiều căn cứ bị chặn. Không dùng Hit@5 100% của 40 câu có đáp án để nói chất lượng trả lời 100%. Kết quả này có trước việc sửa grammar, bỏ Top-5 cho CLI và thêm parent toàn Điều.
- Mẫu Điều 45 bản v14 ngày 12/11: một nguồn toàn Điều, chín thành viên, một request, tám đoạn; 1.879 input / 1.180 output token; tra cứu 0,584 giây, sinh 266,700 giây, tổng 267,496 giây. Cache replay 2,166 giây, không sinh. Đây là một câu, không phải tốc độ đại diện; chưa benchmark lại toàn bộ CLI hiện tại. Mười hash mã/test/tài liệu của phiên bản đã QA vẫn khớp workspace khi rà ngày 19/11.
- Câu hỏi ngữ nghĩa chọn Điều bằng heuristic; không bảo đảm tìm mọi căn cứ liên quan. Đưa đủ Điều vào prompt không bảo đảm model diễn giải hết hoặc đúng. Kiểm quote/source anchor chứng minh xuất xứ, không chứng minh suy luận. Hiệu lực từng Điều/Khoản vẫn chưa xác minh.

Nguồn workspace: `src/retrieval/legal_retriever.py:25–49,67–125,127–209`; `src/retrieval/hybrid_retriever.py:35–74`; `src/generation/legal_answer.py:109–175,205–256,341–403`; manifest `data/processed/embeddinggemma2/legal_f64d025715f6b133/manifest.json`; `data/reports/retrieval_evaluation.md`; `data/reports/legal_benchmark_50_20261110_v1/benchmark_report.md`; `data/reports/article_scope_routing_metrics_20261112.json`.

## Hướng xây dựng nên chọn

**Giữ lõi dữ liệu, định tuyến Điều/Khoản và kiểm nguồn của workspace; học cách đóng gói ứng dụng từ ZIP.** Có thể thêm UI, FastAPI và giao diện provider vào lõi đó theo một nhiệm vụ triển khai riêng. Không thay corpus đã truy vết bằng seed demo; không mang cơ chế fallback gắn nhãn model và điểm “100%” sang báo cáo thực.

Để quyết định model sinh nào tốt hơn, dùng cùng corpus/chunk, cùng nguồn được cấp, cùng câu hỏi chưa dùng để tinh chỉnh và cùng ngân sách đầu ra. Tách hai thí nghiệm: đổi retriever nhưng giữ LLM; đổi LLM nhưng giữ nguồn truy xuất. Ghi model/revision/provider thực, request/usage, lỗi/fallback riêng, cold/warm cache riêng và chi phí/latency thực. Đánh giá đúng điều kiện/ngoại lệ, đủ nhóm căn cứ, trích dẫn đúng luật/Điều/Khoản, khả năng từ chối và thời gian. Mẫu fallback/mock không được tính như inference thật.

Chưa xác nhận các tên model trong YAML có sẵn ở dịch vụ hiện nay; không truy cập dịch vụ ngoài trong lượt này. Chưa chạy lại benchmark, kiểm endpoint hoặc tích hợp hai dự án. Kết luận chọn nền kiến trúc dựa trên mã và artifact được cung cấp, không phải cam kết chất lượng model hoặc tư vấn pháp lý.
