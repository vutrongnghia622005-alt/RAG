# Bước 02 — Tạo embedding, lập chỉ mục và kiểm thử truy xuất văn bản pháp luật

Ngày lập: 22/10/2026.

**Cập nhật thực thi 24/10/2026:** CV01–CV07 đã chạy trên corpus `legal_f64d025715f6b133` và qua QA kỹ thuật. 6.405 chunk tạo 6.415 vector vì hai chunk dài được chia thành passage không mất chữ. CV08 có 100 nhãn được Project Owner xác nhận đối chiếu nguồn, QA đã kiểm tính nhất quán. CV09 đã chạy 60 DEV trên A/B/C/D, khóa B rồi chạy 40 TEST. TEST đạt Recall@20 97,1% nhưng Hit@5 30/34 = 88,2%, dưới mục tiêu 90%; **chưa đạt nghiệm thu chất lượng**. Sau đó đã thử E trên DEV (49/51 Hit@5), chuẩn bị bảng rà 9 nhãn DEV và 40 câu TEST mới **chưa duyệt**; chưa chạy TEST mới. CV10 có gói kỹ thuật và hướng dẫn, chưa nghiệm thu cuối. Xem `md/README_LEGAL_RETRIEVAL.md`, `data/reports/retrieval_evaluation.md` và `data/reports/retrieval_improvement_v2.md`. Những đoạn bên dưới mô tả yêu cầu gốc và ví dụ, không phải báo cáo hoàn thành.

Tài liệu tiếp nối: `HUONG_DAN_LAM_SACH_DU_LIEU_PHAP_LUAT.md`.

## 1. Kết quả cần đạt của bước này

Sau khi dữ liệu đã được làm sạch và chia chunk, công việc tiếp theo là **chuyển các chunk thành vector và xây dựng bộ truy xuất trả về đúng các đoạn luật liên quan đến câu hỏi**.

Đầu ra người kiểm thử cần nhìn thấy là danh sách kết quả có tên văn bản, số điều/khoản, nội dung và nguồn trang. Chưa dùng câu trả lời của LLM làm bằng chứng rằng truy xuất đã tốt.

Phạm vi hiện tại: văn bản pháp luật về đất đai, nhà ở và kinh doanh bất động sản. Phần đối chiếu 50 bộ hồ sơ khách hàng thuộc giai đoạn sau.

Tài liệu này là danh sách công việc để triển khai sau khi chunking được nghiệm thu. Nó không xác nhận dữ liệu đã clean xong hoặc embedding thật đã chạy thành công.

## 2. Đầu vào bắt buộc và điều kiện bắt đầu

| Đầu vào | Nội dung cần có | Điều kiện chấp nhận |
|---|---|---|
| `data/processed/chunks_legal.jsonl` | Các chunk sạch, một JSON trên một dòng | Mọi chunk dùng để lập chỉ mục có `quality_status=accepted` |
| `data/processed/documents.jsonl` | Định danh văn bản, phiên bản và metadata | Mỗi chunk liên kết đến một bản ghi hợp lệ |
| Tệp nguồn và ánh xạ trang | PDF/DOC, thông tin trích xuất, `source_spans` | Mở được đúng tệp và trang chứa nội dung |
| Báo cáo làm sạch | Phần đã xử lý, phần lỗi, phạm vi còn thiếu | Có thống kê độ bao phủ; không che giấu phần chưa đọc được |
| Mã nguồn cập nhật | Adapter embedding, hybrid retrieval và Jina reranker | Phân biệt rõ module đã có và module cần viết thêm |

Các trường tối thiểu cần kiểm tra trong chunk: `chunk_id`, `document_id`, `version_id`, `text`, `quality_status`, `source_spans`. Giữ thêm số văn bản, chương, điều, khoản, điểm và trạng thái xác minh hiệu lực.

**Không thể suy ra số chunk từ 1.379 trang PDF đã khảo sát.** Số chunk chỉ được ghi sau khi đọc tệp JSONL thực tế. Bộ dữ liệu nhiều phần cũng không có nghĩa mỗi tệp là một văn bản pháp luật khác nhau.

## 3. Trình tự thực hiện

| Mã việc | Công việc | Phụ thuộc | Sản phẩm phải bàn giao |
|---|---|---|---|
| CV01 | Kiểm tra và đóng băng corpus | Dữ liệu sau chunking | Báo cáo đầu vào và hash corpus |
| CV02 | Cấu hình, tải và thử embedding thật | CV01 | Cấu hình mô hình và log smoke test |
| CV03 | Tạo vector toàn bộ corpus | CV02 | Vector, metadata và manifest |
| CV04 | Xây truy xuất vector | CV03 | Hàm tìm kiếm và kết quả có nguồn |
| CV05 | Xây BM25 và hợp nhất RRF | CV01, CV04 | Bộ truy xuất hybrid |
| CV06 | Bổ sung bộ lọc pháp luật | CV04, CV05 | Lọc văn bản/phiên bản có kiểm chứng |
| CV07 | Nối Jina Reranker v3.5 | CV05, CV06 | Top kết quả đã xếp hạng lại |
| CV08 | Gán nhãn câu hỏi DEV/TEST | CV01; làm song song CV02–CV07 | Bộ câu hỏi và bằng chứng chuẩn |
| CV09 | Đánh giá, sửa lỗi, chọn cấu hình | CV07, CV08 | Báo cáo so sánh và nhật ký lỗi |
| CV10 | Đóng gói bản truy xuất đã nghiệm thu | CV09 | Chỉ mục, cấu hình, hướng dẫn chạy |

## 4. CV01 — Kiểm tra và đóng băng corpus

### Công việc cụ thể

1. Đọc toàn bộ JSONL; báo số dòng hợp lệ, lỗi JSON, chunk rỗng và ID trùng.
2. Kiểm tra các trường bắt buộc, kiểu dữ liệu và quan hệ với `documents.jsonl`.
3. Chỉ đưa chunk `accepted` vào tập lập chỉ mục. Nếu tệp đầu vào còn trạng thái khác, xuất danh sách loại và số lượng; không bỏ âm thầm.
4. Kiểm tra `source_spans`: nguồn tồn tại, số trang không vượt tệp, offset đúng đơn vị văn bản đã quy định ở bước clean.
5. Đếm chunk theo văn bản, phiên bản, loại đơn vị và phương pháp trích xuất.
6. Đánh cờ chunk còn chữ lỗi, chỉ chứa header/chữ ký số hoặc chỉ có số trang. Đưa về công đoạn clean để duyệt lại.
7. Tính SHA-256 cho corpus và metadata văn bản. Tạo `corpus_version` ổn định cho lần chạy.
8. Khóa thứ tự chunk trong phiên bản này; gán `vector_index` theo đúng thứ tự lập chỉ mục.

### Đầu ra

- `data/reports/input_validation.md`.
- `data/manifests/corpus_manifest.json`.
- `data/review/rejected_chunks.jsonl` nếu có.

### Hoàn thành khi

Không còn lỗi ID, nguồn hoặc JSON trong tập được chấp nhận; số chunk theo manifest khớp tập thực tế. Có thể giải thích vì sao từng chunk bị loại khỏi chỉ mục.

## 5. CV02 — Cấu hình và thử EmbeddingGemma 2

### Cấu hình ban đầu

| Thuộc tính | Giá trị khởi đầu |
|---|---|
| Model ID | `google/embeddinggemma-2` |
| Dữ liệu dùng | Văn bản đã OCR/trích xuất; nhánh text-only |
| Chiều vector | 768 |
| Kiểu vector lưu | `float32` |
| Chuẩn hóa | L2 cho cả tài liệu và câu hỏi |
| Batch size | Bắt đầu 4; điều chỉnh sau khi đo bộ nhớ |
| Thiết bị | CPU hoặc GPU có sẵn; ghi cấu hình thật |
| Chế độ inference | Dùng float32; không dùng float16 cho embedding này |

Nguồn thông số: model card chính thức ở cuối tài liệu. Cấu hình lựa chọn cho dự án cần được đo lại trên máy của nhóm.

### Công việc cụ thể

1. Tạo môi trường Python riêng; cài bộ phụ thuộc trong mã cập nhật.
2. Ghi phiên bản Python, Torch, Transformers, SentenceTransformers, hệ điều hành, CPU/GPU và bộ nhớ.
3. Tải mô hình, ghi model revision/commit thực tế và đường dẫn cache để tái lập.
4. Thử 20 chunk `accepted` có đại diện: văn xuôi, nhiều khoản, bảng, mẫu biểu, nội dung sửa đổi, đoạn dài và đoạn ngắn.
5. Thử 5 câu hỏi để chắc chắn dùng đúng định dạng query và document.
6. Kiểm tra shape, NaN/Inf, chuẩn L2, thời gian và mức sử dụng bộ nhớ.
7. Lưu log kết quả thật. Kết quả từ mock/API giả lập không được ghi là đã chạy mô hình.

### Instruction phải nhất quán

Adapter hiện có dùng:

```text
Query:    task: search result | query: {question}
Document: title: none | text: {chunk_text}
```

Không thêm lại prefix vào `text` rồi để adapter thêm lần thứ hai. Nếu chuyển sang định dạng có tiêu đề, thay cấu hình có phiên bản, tạo lại vector và đánh giá lại; không thay âm thầm một phía.

Đếm token sau khi thêm prefix; không cắt bỏ phần vượt giới hạn. Chunk quá dài được trả về bước chia đoạn.

### Hoàn thành khi

Đã chạy được inference thật trên mẫu; mọi vector đủ 768 chiều, hữu hạn và chuẩn hóa đúng. Có log phần cứng, thời gian và model revision. Nếu không tải/chạy được, ghi lỗi cụ thể trước khi chuyển sang tạo toàn bộ vector.

## 6. CV03 — Tạo vector toàn bộ corpus và kiểm tra ánh xạ

### Lệnh đã có trong mã nguồn cập nhật

Chạy tại thư mục gốc dự án sau khi đã tạo `chunks_legal.jsonl`:

```bash
python -m pip install --upgrade -r requirements-embeddinggemma2.txt
export RAG_INDEX_DIR=data/processed/embeddinggemma2/legal_v1
python -m src.embedding.embeddinggemma2 \
  --input data/processed/chunks_legal.jsonl \
  --output-dir "$RAG_INDEX_DIR" \
  --device cpu \
  --batch-size 4
```

Đổi `--device` theo thiết bị đã thử thành công. Module hiện tại nhận `--input`, `--output-dir`, `--device`, `--batch-size`; không giả định có các cờ khác.

### Tệp đầu ra

| Tệp | Nội dung |
|---|---|
| `embeddings.npy` | Ma trận N × 768 |
| `metadata.jsonl` | N bản ghi, cùng thứ tự hàng vector |
| `manifest.json` | Model, prefix, số chiều, số lượng và hash tệp |

Đường chạy hiện tại đã tạo ba tệp này, nhưng mới kiểm tra schema tối thiểu. CV01 phải kiểm tra chất lượng và nguồn trước khi gọi builder.

### Công việc bổ sung

- Bổ sung `corpus_version`, model revision và phiên bản thư viện vào manifest để tái lập đầy đủ.
- Giữ quan hệ `vector_index → chunk_id → source_spans`.
- Với corpus lớn, thêm checkpoint theo batch trước khi chạy dài. Builder hiện tại tạo chỉ mục mới theo lần chạy, chưa có resume theo batch.
- Không ghi đè chỉ mục đã nghiệm thu. Khi đổi corpus, model, chiều vector hoặc prefix, tạo thư mục phiên bản mới.

### Tiêu chí kiểm tra

- Số vector = số metadata = số chunk được lập chỉ mục.
- Shape chính xác `(N, 768)` và dtype `float32`.
- Không có NaN/Inf; chuẩn L2 mỗi hàng gần 1, dùng dung sai khởi đầu `1e-4`.
- `vector_index` là dãy từ 0 đến N−1, không thiếu hoặc trùng.
- Hash corpus, metadata và vectors khớp manifest.
- Kiểm tra ngẫu nhiên ít nhất 20 ánh xạ hàng vector–chunk–nguồn, dùng seed cố định.

**Không dùng vector BGE-M3 cũ trong cùng chỉ mục với EmbeddingGemma.**

## 7. CV04 — Xây bộ truy xuất vector

Giai đoạn đầu dùng tìm kiếm chính xác bằng NumPy đang có để kiểm chứng kết quả. Đo N và độ trễ trước khi quyết định thêm cơ sở dữ liệu vector hoặc tìm kiếm xấp xỉ.

### Công việc cụ thể

1. Nạp đúng bộ vectors, metadata và manifest của corpus pháp luật.
2. Kiểm tra cấu hình và hash trước khi phục vụ truy vấn.
3. Mã hóa câu hỏi bằng cùng model và chiều vector với tài liệu, dùng query instruction.
4. Tính tích vô hướng trên các vector đã chuẩn hóa để xếp hạng cosine similarity.
5. Lấy Top-20 ứng viên ban đầu; trả cả score và ID để kiểm tra.
6. Mỗi kết quả phải đi kèm nội dung, tên/số văn bản, điều/khoản và `source_spans`.
7. Xử lý câu hỏi rỗng, không có ứng viên hợp lệ hoặc lỗi mô hình bằng thông báo rõ; không tạo kết quả giả.

### Ví dụ gọi phần đã có

Sau khi đặt `RAG_INDEX_DIR` trước khi khởi động Python:

```python
from src.retrieval.hybrid_retriever import HybridRetriever

retriever = HybridRetriever()
query_vector = retriever.encode_query("Điều kiện chuyển nhượng quyền sử dụng đất được quy định ở đâu?")
results, elapsed = retriever.dense_search(query_vector, top_k=20)

for item in results:
    metadata = item["metadata"]
    print(item["chunk_id"], item["score"])
    print(metadata.get("document_number"), metadata.get("article_number"))
    print(metadata.get("source_spans"))
```

Đây là lệnh kiểm tra truy xuất, chưa phải câu trả lời pháp lý hay xác nhận các kết quả đầu tiên đều đúng.

### Hoàn thành khi

Trả được kết quả từ corpus pháp luật thực tế, mở được nguồn và đo được thời gian truy xuất trên máy của nhóm.

## 8. CV05 — Tìm từ khóa BM25 và hợp nhất RRF

### Công việc cụ thể

1. Tạo trường tìm kiếm từ số văn bản, tiêu đề, điều/khoản và thân chunk; giữ `text` nguyên văn riêng.
2. Chuẩn hóa Unicode và chữ thường trên trường tìm kiếm; không bỏ dấu tiếng Việt trong bản hiển thị.
3. Kiểm tra tokenizer với `31/2024/QH15`, `NĐ-CP`, `Điều 45`, `khoản 1`, `đ)` và tên pháp luật.
4. Trích số văn bản/điều được người dùng nêu rõ để hỗ trợ bộ lọc cấu trúc; không chỉ trông chờ tokenizer tách dấu `/`.
5. Tìm Top-20 BM25 và Top-20 vector trên cùng phạm vi được phép.
6. Hợp nhất theo `chunk_id`, ghi cả thứ hạng của từng nhánh và điểm RRF.
7. Giữ Top-20 kết quả sau hợp nhất để rerank.

RRF dùng thứ hạng thay vì cộng trực tiếp score BM25 với cosine. Cấu hình khởi đầu `rrf_k=60`, tham số cần được chọn trên DEV.

```text
RRF(chunk) = tổng 1 / (rrf_k + rank)
```

Chunk không xuất hiện ở nhánh nào thì không nhận đóng góp từ nhánh đó. Chunk xuất hiện ở cả hai chỉ có một bản kết quả, nhưng giữ thông tin cả hai thứ hạng.

### Tiêu chí hoàn thành

- Có thể xem riêng kết quả BM25, vector và kết quả hợp nhất.
- Truy vấn chỉ rõ số văn bản không bị đưa sang một luật khác chỉ vì có cùng số điều.
- Nếu một nhánh không có kết quả, kết quả hợp nhất vẫn hợp lệ.
- Log gồm ID chỉ mục và cấu hình để chạy lại cùng truy vấn.

## 9. CV06 — Bộ lọc văn bản, phiên bản và thời gian

Đây là công việc phải bổ sung cho miền pháp luật. Bộ định tuyến trong mã gốc vẫn chứa quy tắc giao thông; không dùng nó làm bộ định tuyến đã hoàn thiện cho dữ liệu mới.

### Công việc cụ thể

1. Nhận diện các tham số được nêu rõ: số văn bản, điều, khoản, loại văn bản và thời điểm cần tra cứu.
2. Lọc theo `document_id`/số văn bản cùng với số điều; không lọc chỉ theo số điều trên toàn corpus.
3. Áp dụng điều kiện phạm vi trước khi chọn Top-K của cả hai nhánh, tránh lấy nhiều kết quả sai rồi mới lọc hết.
4. Khi hỏi nội dung một văn bản gốc: cho phép tìm trong bản gốc và hiển thị rõ phiên bản.
5. Khi hỏi quy định áp dụng tại một ngày: chỉ dùng dữ liệu hiệu lực đã xác minh. Giá trị chưa xác minh được giữ trong nhóm chờ kiểm tra, không mặc định coi đang có hiệu lực.
6. Quản lý sửa đổi ở mức điều/khoản khi cần; ngày hiệu lực của văn bản mẹ không đủ để xác định mọi điều vẫn áp dụng nguyên vẹn.
7. Với câu hỏi “hiện nay”, ghi ngày tra cứu và trạng thái bao phủ của corpus; không gắn nhãn “quy định mới nhất” chỉ từ năm trong số hiệu.
8. Nếu ngày/phiên bản thiếu hoặc mâu thuẫn, trả `needs_clarification` hoặc `temporal_verification_required` theo trường hợp, kèm lý do.

Không thay đổi thân văn bản gốc để giả lập bản hợp nhất. Liên kết nguồn sửa đổi để người kiểm thử nhìn thấy đủ bằng chứng.

### Hoàn thành khi

Các truy vấn rõ số văn bản, cùng số điều ở nhiều luật, có ngày áp dụng và metadata thiếu đều có kết quả kiểm thử. Mọi bộ lọc được ghi vào log, bao gồm lý do loại ứng viên.

## 10. CV07 — Xếp hạng lại bằng Jina Reranker v3.5

### Công việc cụ thể

1. Nạp model `jinaai/jina-reranker-v3.5`; ghi revision và môi trường chạy.
2. Chạy thử danh sách 5–10 ứng viên trước khi dùng danh sách Top-20.
3. Đưa câu hỏi và danh sách ứng viên vào reranker; giữ thứ tự/ID đầu vào.
4. Ánh xạ score trả về theo `index` của mô hình, không gắn score với chunk chỉ bằng vị trí trên danh sách đã sắp xếp.
5. Sắp xếp lại theo relevance score; chọn Top-5 ban đầu cho giao diện kiểm thử.
6. Đo độ trễ và tổng token của toàn danh sách. Nếu danh sách quá dài, điều chỉnh ngân sách trên DEV; không cắt mất thân điều luật âm thầm.
7. Lưu cả thứ hạng trước và sau reranking để giải thích kết quả thay đổi.

### Phần đã có và phần cần làm

Adapter `src/retrieval/jina_reranker.py` đã xử lý việc ánh xạ lại chỉ số và kiểm tra kết quả thiếu/trùng. Đã chạy trọng số thật trên 60 câu DEV đã duyệt; xem kết quả D và lỗi ngân sách trong `data/reports/retrieval_evaluation.md`.

Điểm reranker là mức liên quan, không phải xác suất câu trả lời đúng. Không tái sử dụng ngưỡng BGE `0.7690`. Điểm cao của một đoạn cũng chưa chứng minh đủ mọi bằng chứng cho câu hỏi cần nhiều quy định.

Ngưỡng từ chối trả lời được hiệu chỉnh riêng trên DEV ở bước chuẩn bị generation. Không gán nhãn “đủ căn cứ pháp lý” cho Top-5 chỉ vì đã rerank.

## 11. CV08 — Bộ câu hỏi và bằng chứng chuẩn

### Kế hoạch gán nhãn khởi đầu

Kế hoạch gốc là **100 câu hỏi**, chia 60 DEV và 40 TEST theo nhóm câu hỏi. Bộ này đã được tạo và Project Owner xác nhận đối chiếu nguồn; xem `evaluation/gold_questions_reviewed.jsonl`.

| Nhóm câu hỏi | Số lượng khởi đầu | Mục đích |
|---|---:|---|
| Nêu rõ văn bản, điều/khoản | 20 | Kiểm tra lọc và định danh |
| Hỏi theo chủ đề, không nêu điều | 25 | Kiểm tra tìm ngữ nghĩa |
| Diễn đạt đời thường hoặc biến thể | 15 | Kiểm tra câu hỏi khác câu chữ văn bản |
| Cần nhiều đoạn bằng chứng | 15 | Kiểm tra độ bao phủ bằng chứng |
| Bảng, mẫu biểu, phụ lục | 10 | Kiểm tra phần ngoài thân điều luật |
| Thiếu trong corpus hoặc thiếu thông tin để xác định | 15 | Kiểm tra trường hợp không nên trả lời |

### Quy tắc gán nhãn

- Người gán nhãn đọc nguồn để xác định bằng chứng; không coi Top-K của hệ thống là đáp án chuẩn.
- Lưu cả `gold_unit_ids` và `gold_chunk_ids` theo đúng corpus snapshot; chunk thay đổi thì cập nhật nhãn.
- Câu cần nhiều căn cứ phải có nhóm bằng chứng bắt buộc. Các chunk overlap có cùng nội dung là lựa chọn thay thế, không phải nhiều căn cứ độc lập.
- Giữ các cách diễn đạt lại của cùng câu hỏi trong cùng split; không để DEV/TEST trùng ý gần như nguyên văn.
- Tách riêng `answerable`, `unanswerable_in_corpus` và `temporal_verification_required` khi cần. “Không tìm thấy trong corpus” không có nghĩa ngoài thực tế không có quy định.
- Văn bản trong corpus vẫn được lập chỉ mục đầy đủ cho cả DEV và TEST. Tách tập câu hỏi/nhãn để đánh giá RAG, không tự loại tài liệu chứa đáp án TEST khỏi kho tìm kiếm.
- DEV dùng chọn cấu hình. TEST chỉ dùng đánh giá cuối sau khi đóng băng cấu hình.

### Schema ví dụ

Các ID dưới đây chỉ minh họa, phải thay bằng ID tồn tại trong corpus đã nghiệm thu:

```json
{
  "question_id": "legal_dev_001",
  "question_group_id": "group_001",
  "split": "dev",
  "question": "Nội dung của Điều 1 Luật Kinh doanh bất động sản 29/2023/QH15 là gì?",
  "query_type": "explicit_reference",
  "as_of_date": null,
  "answerability": "answerable",
  "gold_unit_ids": ["law_29_2023_qh15_original_a1"],
  "gold_chunk_ids": ["replace_with_verified_chunk_id"],
  "gold_evidence_groups": [["replace_with_verified_chunk_id"]],
  "corpus_version": "legal_v1",
  "review_status": "needs_review"
}
```

## 12. CV09 — Đánh giá và chọn cấu hình

### Bốn cấu hình cần so sánh

| Cấu hình | Thành phần | Câu hỏi đánh giá |
|---|---|---|
| A | BM25 | Từ khóa tìm đúng đến đâu? |
| B | EmbeddingGemma + vector | Tìm ngữ nghĩa giúp gì? |
| C | BM25 + vector + RRF | Hợp nhất có tăng độ bao phủ? |
| D | C + Jina Reranker | Xếp hạng lại có đưa bằng chứng đúng lên đầu? |

So sánh cùng corpus, cùng câu hỏi, cùng bộ lọc metadata và cùng định nghĩa nhãn. Ghi rõ cấu hình Top-K, model revision, thời gian và phần cứng.

### Chỉ số phải báo cáo

| Chỉ số | Cách hiểu/đo |
|---|---|
| Hit@5 | Tỷ lệ câu trả lời được có ít nhất một chunk liên quan trong 5 kết quả đầu |
| Recall@20 | Tỷ lệ bằng chứng chuẩn truy xuất được trong 20 kết quả; công bố tính theo unit hay chunk |
| MRR@10 | Trung bình nghịch đảo vị trí bằng chứng đúng đầu tiên, tính 0 nếu không có trong Top-10 |
| Evidence Coverage@5 | Tỷ lệ nhóm bằng chứng bắt buộc được phủ trong Top-5; một chunk thay thế trong nhóm là đủ |
| All-evidence Hit@5 | Tỷ lệ câu nhiều căn cứ có đủ mọi nhóm bằng chứng bắt buộc trong Top-5 |
| Source validity | Tỷ lệ kết quả trỏ được tới đúng tệp/trang và đơn vị nội dung |
| Độ trễ | Median và p95; tách embedding câu hỏi, tìm vector, BM25, RRF, reranking |

Chỉ tính các metric có gold evidence trên tập câu `answerable`. Báo riêng số câu âm tính, câu thiếu xác minh thời gian, câu bị bộ lọc loại hết và khả năng của cổng từ chối; không trộn chúng thành Recall bằng 0 rồi che mất nguyên nhân.

Nếu số TEST ít, ghi số đếm đúng/tổng cạnh phần trăm; không khẳng định một chênh lệch nhỏ là cải thiện chắc chắn.

### Ngưỡng nghiệm thu đề xuất để nhóm thống nhất trước khi xem TEST

- 100% vector/metadata hợp lệ và nguồn có thể truy ngược.
- Không có kết quả vi phạm bộ lọc văn bản được nêu rõ.
- Có thể đặt mục tiêu khởi đầu Hit@5 ≥ 90% và Recall@20 ≥ 90% trên các câu trả lời được; đây là mục tiêu nội bộ đề xuất, không phải kết quả đã đạt hay tiêu chuẩn pháp lý.
- Báo riêng nhóm nhiều căn cứ và metadata thời gian. Không chỉ đạt trung bình chung rồi bỏ qua lỗi nghiêm trọng ở các nhóm này.
- Cấu hình có reranker phải được cân nhắc bằng số liệu chất lượng và độ trễ; không tự kết luận D tốt nhất vì có nhiều thành phần nhất.

### Nhật ký phân tích lỗi

Phân loại từng câu sai thành: OCR/clean, chunking, thiếu văn bản, sai metadata, sai bộ lọc, BM25, embedding, fusion, reranker hoặc nhãn chuẩn chưa đúng. Ghi hành động sửa và người phụ trách.

Khi sửa corpus/embedding, tạo phiên bản chỉ mục mới và chạy lại các đánh giá liên quan. Khi chỉ sửa ngưỡng reranker hoặc tham số RRF, không tạo lại vector nếu corpus và cách mã hóa không thay đổi.

## 13. CV10 — Gói kết quả và tiêu chí hoàn thành bước 02

### Sản phẩm cuối cần có

| Sản phẩm | Nội dung |
|---|---|
| Corpus snapshot | Hash và danh sách chunk dùng thật |
| Index package | Vectors, metadata, manifest |
| Retrieval config | Model, revision, prefix, bộ lọc, Top-K, tham số BM25/RRF |
| DEV/TEST gold | Câu hỏi, nhãn, bằng chứng, thông tin duyệt |
| `retrieval_results.jsonl` | Top-K, source, điểm/thứ hạng từng bước và thời gian |
| `retrieval_evaluation.md` | So sánh A/B/C/D, lỗi còn lại, phạm vi áp dụng |
| Hướng dẫn chạy | Cài đặt, tạo chỉ mục, tra cứu một câu hỏi và tái lập đánh giá |

### Checklist nghiệm thu

- [x] CV01: dữ liệu sau chunking được kiểm tra và đóng băng.
- [x] CV02: embedding đã chạy thật, có log cấu hình và phần cứng.
- [x] CV03: số vector và metadata khớp hoàn toàn; 6.405 chunk → 6.415 passage/vector.
- [x] CV04: tìm vector trả kết quả có nguồn.
- [x] CV05: BM25 và RRF hoạt động, xem được kết quả riêng từng nhánh.
- [x] CV06: lọc văn bản/phiên bản, tình huống thiếu metadata được kiểm thử; truy vấn hiệu lực cấp điều chưa xác minh bị chặn.
- [x] CV07: Jina reranker chạy thật, gắn đúng score với đúng chunk; độ trễ CPU và giấy phép phi thương mại được ghi riêng.
- [x] CV08: 100 nhãn DEV/TEST được Project Owner xác nhận đối chiếu nguồn; QA kiểm ID, nhóm và nguồn.
- [x] CV09: đã so A/B/C/D trên DEV, khóa B trước TEST và báo cáo số thật; TEST trượt mục tiêu Hit@5.
- [ ] CV10: gói kỹ thuật và hướng dẫn đã có, nhưng chưa nghiệm thu chất lượng vì TEST Hit@5 < 90%.

## 14. Danh sách phần mã cần viết thêm

Các module dưới đây đã được tạo; xem báo cáo kiểm thử và trạng thái nghiệm thu ở đầu tài liệu:

| Module đề xuất | Nhiệm vụ | Yêu cầu nhận đầu vào |
|---|---|---|
| `scripts/validate_legal_corpus.py` | CV01: schema, nguồn, chất lượng và thống kê | Corpus, documents, source manifest |
| `src/retrieval/legal_filters.py` | CV06: bộ lọc số văn bản, phiên bản, ngày | Query filters và metadata đã xác minh |
| `src/retrieval/legal_retriever.py` | CV04–CV07: điều phối hybrid + reranker | Question, index path, filters, Top-K |
| `evaluation/evaluate_legal_retrieval.py` | CV09: chạy A/B/C/D và tính metric | Gold DEV/TEST, corpus/index version, config |

Tái sử dụng `src/embedding/embeddinggemma2.py`, `src/retrieval/hybrid_retriever.py` và `src/retrieval/jina_reranker.py` từ bản mã cập nhật. Không đổi mỗi đường dẫn dữ liệu rồi coi quy tắc giao thông cũ đã phù hợp với pháp luật đất đai.

## 15. Sau khi nghiệm thu bước 02

Bước kế tiếp mới là chuẩn bị context và nối Qwen để trả lời dựa trên nguồn: gắn nhãn nguồn, giới hạn token, kiểm tra mức đủ bằng chứng, hiệu chỉnh ngưỡng DEV, sinh câu trả lời và đánh giá trích dẫn/nội dung.

Kiểm tra mã `[S1]` tồn tại chỉ xác nhận liên kết nguồn. Cần đánh giá thêm nội dung câu trả lời có được nguồn hỗ trợ và có đủ căn cứ cho yêu cầu hay không. Đây là cổng nghiệm thu khác với kiểm thử truy xuất.

## 16. Nguồn kỹ thuật và ghi chú tái lập

- [EmbeddingGemma 2 — model card chính thức](https://huggingface.co/google/embeddinggemma-2).
- [EmbeddingGemma 2 — tài liệu Google](https://ai.google.dev/gemma/docs/embeddinggemma/model_card_2).
- [Jina Reranker v3.5 — model card chính thức](https://huggingface.co/jinaai/jina-reranker-v3.5).
- Mã nguồn dự án cập nhật: các module được nêu ở mục 14.

Nguồn được kiểm tra khi viết tài liệu ngày 22/10/2026. Ghi revision cụ thể lúc triển khai để không phụ thuộc nhánh model thay đổi về sau. Bản trọng số Jina Reranker v3.5 có giấy phép CC BY-NC 4.0; kiểm tra điều kiện tương ứng khi dùng ngoài phạm vi nghiên cứu phi thương mại.
