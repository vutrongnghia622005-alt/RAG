# Advanced RAG pháp luật đất đai

**Tổng hợp tiến độ và kế hoạch tích hợp Qwen3.5-4B trên Mac Intel 2019**  
Ngày cập nhật 10/11/2026

### Kết quả thực thi ngày 10/11/2026

Đã chạy luồng cục bộ theo sơ đồ: kiểm SHA GGUF, nạp Qwen3.5-4B CPU trong Docker nội bộ, truy xuất B thật, đếm token server, sinh claims có quote và trả đoạn tra cứu khi lỗi. **28/28 kiểm thử kỹ thuật đạt.** Bộ sáu DEV trên bản khóa V2 có **3 bản nháp qua kiểm tra cấu trúc, 2 câu thiếu căn cứ, 1 câu cần xác minh hiệu lực**, đúng ba request sinh. Không dùng gold để mở cổng.

Các việc 1–4 và gói chạy ở việc 7 đã có bằng chứng. Việc 5–6 vẫn chờ duyệt nhãn DEV/TEST v2 và đối chiếu ý nghĩa từng claim; chưa nghiệm thu chất lượng. Hướng dẫn chạy: [README_LOCAL_RAG.md](README_LOCAL_RAG.md). Báo cáo: [local_qwen35_execution_20261110.md](../data/reports/local_qwen35_execution_20261110.md).

Đã bổ sung benchmark mới 50 câu theo yêu cầu: bộ câu hỏi và đáp án theo nguồn, script chạy, 50 dòng điểm tự động và AI độc lập. [Hồ sơ benchmark 50](BENCHMARK_50.md). Đây là phép chẩn đoán phát triển; nhãn và điểm chưa có người duyệt, không thay thế TEST v2 hay xác minh hiệu lực.

## 1. Phương án đã chọn

**Qwen3.5-4B GGUF Q4_K_M** là model sinh câu trả lời đã chọn cho dự án. Model gốc được Qwen phát hành ngày **02/03/2026**. Dùng bản lượng tử hóa của Unsloth và chạy văn bản bằng **llama.cpp trên CPU** trong Docker. Bản tích hợp đầu tiên dùng cấu hình truy xuất B, kho đoạn luật đã duyệt, chỉ mục EmbeddingGemma 2 và ánh xạ về nguồn gốc. [Lịch phát hành của Qwen](https://github.com/QwenLM/Qwen3.8#news) · [Tệp GGUF Q4_K_M](https://huggingface.co/unsloth/Qwen3.5-4B-GGUF/blob/16e0b78fbcd71f5624ada4b3b803c6302c1b8224/Qwen3.5-4B-Q4_K_M.gguf)

Máy mục tiêu là **Mac Intel 2019 RAM 16 GB** theo tài liệu dự án. Tệp GGUF khoảng **2,74 GB**. Bắt đầu với **một lượt sinh đồng thời, 4.096 token ngữ cảnh, tối đa 384 token đầu ra và tắt thinking**. Cần đo RAM và độ trễ khi bộ truy xuất và model cùng hoạt động trên Mac. [Model card Qwen3.5-4B](https://huggingface.co/Qwen/Qwen3.5-4B) · [llama.cpp cho Docker](https://github.com/ggml-org/llama.cpp/blob/master/docs/docker.md)

Trong giai đoạn thử, Qwen soạn **bản nháp kèm trích dẫn**. Nếu model lỗi hoặc phản hồi không đạt kiểm tra cấu trúc, ứng dụng hiển thị các đoạn nguồn đã duyệt dưới nhãn **Kết quả tra cứu**. Nếu thiếu căn cứ hoặc chưa xác minh hiệu lực cho mốc được hỏi, ứng dụng nêu phần thiếu trước khi gọi model.

Phạm vi hiện tại gồm văn bản về đất đai, nhà ở và kinh doanh bất động sản. Việc đối chiếu 50 bộ hồ sơ giả lập thuộc giai đoạn sau.

## 2. Sơ đồ Advanced RAG chạy cục bộ

```mermaid
flowchart TD
    DOC["PDF và DOC gốc"] --> CLEAN["Trích chữ hoặc OCR, làm sạch và duyệt"]
    CLEAN --> STORE[("Đoạn luật, trang nguồn và chỉ mục EmbeddingGemma 2")]
    USER["Câu hỏi tiếng Việt"] --> FILTER["Lọc văn bản, điều khoản và thời điểm"]
    FILTER --> SEARCH["Tìm tối đa 5 đoạn bằng cấu hình B"]
    STORE --> SEARCH
    SEARCH --> GATE{"Đủ căn cứ đã kiểm tra?"}
    GATE -->|Thiếu hoặc chưa rõ| HOLD["Nêu phần thiếu hoặc yêu cầu xác minh"]
    GATE -->|Đủ| CONTEXT["Gắn mã S1–S5 và đếm token"]
    CONTEXT -->|Vừa ngân sách| LOCAL["Qwen3.5-4B Q4_K_M qua llama.cpp trên CPU"]
    CONTEXT -->|Vượt ngân sách| EXCERPTS["Hiển thị các đoạn nguồn đã duyệt"]
    LOCAL --> CHECK{"Phản hồi và trích dẫn hợp lệ?"}
    CHECK -->|Đạt| DRAFT["Bản nháp kèm điều, khoản và trang nguồn"]
    CHECK -->|Lỗi hoặc quá hạn| EXCERPTS
```

**B là cấu hình để tích hợp và đo ban đầu.** BM25, RRF, Jina và biến thể E thuộc bộ so sánh truy xuất. Cấu hình bàn giao được chọn trên DEV, khóa lại rồi đánh giá trên TEST v2.

## 3. Công việc đã thực hiện

Trạng thái dưới đây dựa trên năm tài liệu cập nhật từ 22 đến 25/10/2026. Các số liệu thực thi được ghi theo báo cáo dự án. Kho mã, PDF/DOC gốc và log chạy được nhắc theo đường dẫn để nhóm đối chiếu khi mở dự án.

### 3.1. Khảo sát và chuẩn bị dữ liệu

| Hạng mục | Kết quả được ghi nhận |
|---|---|
| Kiểm kê | Bộ `Dataset Luật(1).zip` có **17 tệp** gồm 16 PDF và 1 DOC. Tổng **1.379 trang PDF**. SHA-256 của 17 tệp đều khác nhau. |
| Phân luồng đọc | **7 PDF, 481 trang** có lớp chữ sử dụng được để trích xuất. **9 PDF, 898 trang** được xác định cần luồng OCR. Tệp DOC nhị phân của Nghị quyết 254 đã thử chuyển sang TXT để khảo sát. |
| Nhận diện các phần | Đã xác định thứ tự ba phần Luật Đất đai, hai phần Luật Nhà ở và hai phần Bộ luật Dân sự. Đã nhận diện PDF phụ lục Nghị định 102 để lưu quan hệ `appendix_of` với văn bản chính. |
| Đặc tả xử lý | Đã quy định cách giữ nguyên văn luật, phân cấp chương/điều/khoản/điểm, giữ bảng và mẫu biểu, lưu phiên bản, quan hệ sửa đổi và `source_spans` để mở lại đúng tệp/trang. Có luồng rà tay cho trang OCR hoặc metadata còn nghi vấn. |
| Corpus đưa vào lập chỉ mục | Phiên bản `legal_f64d025715f6b133` có **6.405 chunk accepted**. README ghi Project Owner xác nhận chữ và ranh giới của **6.398 chunk mới**. Hiệu lực đến cấp điều, khoản còn chờ xác minh. |

Đối chiếu mức bao phủ theo `data/reports/cleaning_report.md`, manifest tệp và hàng chờ duyệt khi có kho mã gốc. Mốc **898 trang** là quy mô OCR dự kiến từ khảo sát. Báo cáo cần đối soát riêng trang đã chấp nhận, trang loại có lý do và trang chờ duyệt.

### 3.2. Truy xuất văn bản, CV01–CV10

| Mã | Việc đã làm | Kết quả hoặc tệp liên quan |
|---|---|---|
| CV01 | Kiểm schema, ID, chất lượng đoạn, nguồn trang và đóng băng corpus. | `scripts/validate_legal_corpus.py`, corpus manifest và snapshot nêu ở mục 3.1. |
| CV02 | Chạy EmbeddingGemma 2 với mẫu thật và kiểm tra vector. | `src/embedding/embeddinggemma2.py`, vector 768 chiều, `float32` và chuẩn hóa L2 theo cấu hình dự án. |
| CV03 | Lập chỉ mục toàn bộ corpus được chấp nhận. | **6.415 vector từ 6.405 chunk**, do hai chunk dài được chia thành các passage. Ba tệp chỉ mục là `embeddings.npy`, `metadata.jsonl` và `manifest.json`. |
| CV04 | Chạy tìm kiếm vector với truy vấn thật và trả đoạn có nguồn. | `src/retrieval/hybrid_retriever.py` và `src/retrieval/legal_retriever.py`. |
| CV05 | Xây nhánh BM25 và hợp nhất thứ hạng bằng RRF. | Có thể xem thứ hạng từng nhánh và kết quả hợp nhất. |
| CV06 | Kiểm bộ lọc số văn bản, điều, phiên bản và thời điểm. | `src/retrieval/legal_filters.py`. Câu hỏi cần hiệu lực cấp điều/khoản chưa xác minh trả `temporal_verification_required`. |
| CV07 | Nối và thử Jina Reranker v3.5 với trọng số thật trên DEV. | `src/retrieval/jina_reranker.py`. Có log độ trễ CPU và lỗi ngân sách ở cấu hình D. |
| CV08 | Tạo 100 câu có nhãn bằng chứng chuẩn và duyệt đối chiếu nguồn. | **60 DEV, 40 TEST** trong `evaluation/gold_questions_reviewed.jsonl`. |
| CV09 | So sánh A/B/C/D trên DEV, khóa B rồi đánh giá TEST v1. | **Recall@20 97,1%**, **Hit@5 30/34 câu có đáp án, tức 88,2%**, dưới mục tiêu **90%**. |
| CV10 | Đóng gói chỉ mục, cấu hình, hướng dẫn Docker và báo cáo. | Đã có gói kỹ thuật tại `data/processed/retrieval_package/legal_f64d025715f6b133/`. Nghiệm thu chất lượng còn mở. |

**Các cấu hình đã thử.** A dùng BM25. B tìm theo vector. C hợp nhất BM25 và vector bằng RRF. D bổ sung Jina vào C. E mở rộng B với hai cách diễn đạt pháp lý đã chuẩn hóa. Trên 51 câu DEV có đáp án, E đạt **49/51 Hit@5**, B đạt **47/51**. E còn là ứng viên. Bảng rà **9 nhãn DEV** và bảng **40 câu TEST v2** đã được chuẩn bị, còn chờ duyệt và chạy đánh giá mới.

**Hồ sơ đánh giá.** Dùng `evaluation/config_frozen.json` và `data/reports/retrieval_evaluation.md` để tái lập TEST v1. Quy trình v2 nằm trong `data/reports/retrieval_improvement_v2.md`, `evaluation/dev_intro_label_review.csv` và `evaluation/gold_review_sheet_test_v2.csv`.

### 3.3. Sinh câu trả lời, CV11–CV16

| Mã | Trạng thái theo tài liệu ngày 25/10/2026 |
|---|---|
| CV11 | Bộ bằng chứng đã được kiểm tra kỹ thuật, gồm ID đoạn, văn bản, phiên bản, điều/khoản và trang nguồn. |
| CV12 | Đã có cổng đủ căn cứ. Preflight cho **27/60 câu DEV** qua cổng bằng metadata và quy tắc của luồng cục bộ. Đây là số câu đủ điều kiện chuyển tiếp để gọi model. |
| CV13 | Đã đóng gói các đoạn có mã nguồn S1–S5 và kiểm ngân sách context cho cấu hình cũ. |
| CV14 | Đã viết client dành cho `Qwen/Qwen3.8-27B` và chuẩn bị cấu hình Hugging Face Endpoint riêng tư dùng vLLM với A100 80 GB. Tại mốc báo cáo, endpoint còn chờ triển khai và số request thật là **0**. |
| CV15 | Kiểm tra cấu trúc trích dẫn đã qua QA kỹ thuật. Phần đối chiếu nội dung từng nhận định với đoạn luật gốc còn chờ phản hồi thật và người duyệt. |
| CV16 | Có script đánh giá, preflight và kế hoạch gọi thử. Bộ sáu câu smoke có **3 câu đủ căn cứ, 2 câu thiếu căn cứ và 1 câu cần xác minh hiệu lực**. Đánh giá câu trả lời thật trên DEV/TEST còn chờ thực hiện. |

Luồng cục bộ đã có `src/generation/legal_answer.py`, `src/generation/qwen38_client.py`, `scripts/answer_legal_question.py` và `evaluation/evaluate_legal_answers.py`. Xem `data/reports/generation_evaluation.md` và `data/reports/generation_dev_smoke_plan_20261025/` để đối chiếu. Luồng cũ dùng B, còn đường nối Jina với khâu sinh chờ kiểm thử đầu cuối.

## 4. Chạy thử Qwen3.5-4B trên Mac Intel

Các lệnh dưới đây là **hướng dẫn thử**. Chạy từ thư mục gốc dự án với Docker Desktop đang hoạt động. Kiểm tra `uname -m` là `x86_64` và `docker version` trả thông tin cả client lẫn server. Để thử API bằng container Python ở bước 4.3, chuẩn bị image `legal-embeddinggemma2:cv02` theo README của dự án.

### 4.1. Tải đúng bản lượng tử hóa và kiểm tra tệp

```bash
mkdir -p models
legal_gguf='Qwen3.5-4B-Q4_K_M.gguf'
legal_gguf_revision='16e0b78fbcd71f5624ada4b3b803c6302c1b8224'
legal_gguf_sha='00fe7986ff5f6b463e62455821146049db6f9313603938a70800d1fb69ef11a4'

curl -fL --retry 2 -o "models/$legal_gguf.part" \
  "https://huggingface.co/unsloth/Qwen3.5-4B-GGUF/resolve/$legal_gguf_revision/$legal_gguf" \
  && printf '%s  %s\n' "$legal_gguf_sha" "models/$legal_gguf.part" | shasum -a 256 -c \
  && mv "models/$legal_gguf.part" "models/$legal_gguf"
```

Chỉ nạp tệp sau khi `shasum` báo `OK`. Tệp này dùng cho luồng hỏi đáp văn bản. [Bản GGUF cố định và SHA-256 công bố](https://huggingface.co/unsloth/Qwen3.5-4B-GGUF/blob/16e0b78fbcd71f5624ada4b3b803c6302c1b8224/Qwen3.5-4B-Q4_K_M.gguf)

### 4.2. Khởi động máy chủ CPU trong mạng Docker nội bộ

Tạo mạng Docker nội bộ một lần. Nếu `legal-rag-local` đã có, kiểm tra `docker network inspect legal-rag-local` có `Internal: true` rồi dùng lại. Container truy xuất và container model gọi nhau bằng tên. Tải image và chuẩn bị cache EmbeddingGemma 2 trước khi truy xuất trong mạng này. Nếu container model cũ còn chạy cùng tên, dừng phiên thử đó trước khi khởi động phiên Qwen3.5. [Tài liệu mạng Docker](https://docs.docker.com/engine/network/drivers/bridge/) · [Tham số llama-server](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md)

```bash
docker network create --driver bridge --internal legal-rag-local
docker pull --platform linux/amd64 ghcr.io/ggml-org/llama.cpp:server

docker run --rm -d --name legal-qwen-local \
  --platform linux/amd64 --network legal-rag-local \
  --mount "type=bind,source=$PWD/models,target=/models,readonly" \
  ghcr.io/ggml-org/llama.cpp:server \
  -m /models/Qwen3.5-4B-Q4_K_M.gguf \
  --alias legal-qwen35-4b-q4 --host 0.0.0.0 --port 8080 \
  -ngl 0 -c 4096 -np 1 -t 4 -tb 4 -b 256 -ub 128 \
  --jinja --reasoning off --cache-ram 0 --no-context-shift

docker logs --tail 40 legal-qwen-local
```

`-ngl 0` chạy trên CPU, `-np 1` giới hạn một lượt sinh đồng thời và `--reasoning off` chọn chế độ trả lời trực tiếp. `--cache-ram 0` tắt phần cache prompt giữ trong RAM của máy chủ. Khối trên dùng image CPU `linux/amd64`. Sau khi chạy thử, ghi digest bằng `docker image inspect ghcr.io/ggml-org/llama.cpp:server --format '{{index .RepoDigests 0}}'` và dùng image theo digest khi đánh giá.

### 4.3. Kiểm tra kết nối bằng dữ liệu giả lập

Chạy khi log cho thấy máy chủ đã sẵn sàng. Câu hỏi sau dùng dữ liệu giả lập để kiểm tra API, mã nguồn và khả năng sinh câu tiếng Việt.

```bash
docker run --rm -i --network legal-rag-local \
  legal-embeddinggemma2:cv02 python - <<'PY'
import json
from urllib.request import Request, urlopen

base = "http://legal-qwen-local:8080"
model = "legal-qwen35-4b-q4"

with urlopen(base + "/health", timeout=10) as response:
    print("Health:", json.load(response))
with urlopen(base + "/v1/models", timeout=10) as response:
    available_models = json.load(response)["data"]
assert any(row["id"] == model for row in available_models), available_models

body = {
    "model": model,
    "messages": [
        {"role": "system", "content": "Chỉ dùng đoạn nguồn. Giữ nguyên định dạng ngày, trả lời một câu và dẫn [S1]."},
        {"role": "user", "content": "Hạn nộp bản thử là ngày nào?\n[S1] Hạn nộp bản thử là ngày 15/12/2026."},
    ],
    "temperature": 0,
    "max_tokens": 64,
}


def post(path, timeout):
    request = Request(
        base + path,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urlopen(request, timeout=timeout) as response:
        return json.load(response)

token_count = post("/v1/chat/completions/input_tokens", 10)["input_tokens"]
assert 0 < token_count <= 3648, token_count
print("Token đầu vào:", token_count)

result = post("/v1/chat/completions", 120)
assert result["model"] == model, result["model"]
choice = result["choices"][0]
message = choice["message"]
answer = message["content"] or ""
assert choice["finish_reason"] == "stop", choice["finish_reason"]
assert not (message.get("reasoning_content") or "").strip() and "<think>" not in answer, message
assert "15/12/2026" in answer and "[S1]" in answer, answer
print(answer)
PY
```

Kỳ vọng nội dung có ngày **15/12/2026** và mã **[S1]**. Kiểm tra này xác nhận model, API, đếm token và chế độ trả lời trên dữ liệu giả lập. Đo bằng `docker stats` và Activity Monitor khi cả hai khâu cùng chạy, gồm RAM lúc nạp model, mức sử dụng cao nhất quan sát được trong lần thử, thời gian phản hồi, lỗi timeout và swap. Lưu log trước khi dừng bằng `docker stop legal-qwen-local`. [API của llama-server](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md)

## 5. Tích hợp vào mã dự án

| Phần | Thay đổi cần làm |
|---|---|
| Client sinh | Sửa kiểm tra model cố định trong `src/generation/qwen38_client.py` để cấu hình cục bộ xác nhận đúng alias `legal-qwen35-4b-q4` ở danh sách model và phản hồi. Kiểm SHA-256 GGUF và ghi digest image riêng. Alias nhận diện model trong API, còn SHA-256 nhận diện tệp trọng số. |
| Cấu hình | Chạy container ứng dụng trên `legal-rag-local`. Đặt `RAG_QWEN_BASE_URL=http://legal-qwen-local:8080/v1`, `RAG_QWEN_MODEL=legal-qwen35-4b-q4`, `RAG_QWEN_CONTEXT_TOKENS=4096` và `RAG_QWEN_TIMEOUT_SECONDS=120`. Cho phép gọi endpoint nội bộ bằng HTTP với header xác thực tùy cấu hình. |
| Đếm token | Đếm bằng `POST /v1/chat/completions/input_tokens` với cùng body dự kiến gửi sinh, sau khi áp chat template của model đang nạp. Ngân sách thử là **3.648 token đầu vào**, gồm prompt, câu hỏi và nguồn, với **384 token đầu ra** và **64 token dự phòng**. Nếu đếm lỗi, ghi lý do và trả kết quả tra cứu. |
| Cổng đủ căn cứ | Dùng `src/generation/legal_answer.py` và các trạng thái `answerable`, `insufficient_evidence`, `temporal_verification_required`, `needs_clarification`. Chỉ gửi sinh khi `answerable`. Khi vượt ngân sách, loại đoạn trùng trước, giữ đủ nhóm căn cứ bắt buộc và điều kiện, ngoại lệ. Nếu vẫn vượt, hiển thị đoạn nguồn theo trạng thái tra cứu. |
| Prompt và định dạng | Yêu cầu bản nháp tiếng Việt theo từng ý với danh sách `claims`. Mỗi ý có nội dung, ít nhất một mã trong S1–S5 và trích đoạn nguyên văn. Máy chủ áp chế độ trả lời trực tiếp cho Qwen3.5-4B. Hiển thị tên, số văn bản, điều, khoản và trang từ `source_spans` và metadata đã kiểm. [Model card và chế độ suy luận](https://huggingface.co/Qwen/Qwen3.5-4B) |
| Kiểm sau sinh | Kiểm phản hồi đọc được, đã kết thúc trọn vẹn, mã nguồn tồn tại trong bộ bằng chứng và trích đoạn xuất hiện trong văn bản đã duyệt. Gắn `needs_human_review` cho bản nháp chờ kiểm nội dung. Khi sai mã, sai trích đoạn, hết thời gian hoặc đầu ra bị cắt, trả kết quả tra cứu kèm lý do. |
| Nhật ký | Ghi question ID, corpus/index version, cấu hình truy xuất, model và SHA, ID nguồn, số token, trạng thái cổng, số request và độ trễ từng khâu. Nhãn gold chỉ dùng khi đánh giá. |

## 6. Danh sách việc cần làm

| Thứ tự | Việc cần làm | Kết quả cần có để chuyển bước |
|---|---|---|
| 1 | **Xác nhận môi trường và truy xuất B.** Kiểm Docker trên Mac Intel, cache EmbeddingGemma 2, corpus và manifest. Chạy một truy vấn B có nguồn và một truy vấn hỏi hiệu lực chưa xác minh theo README. | Truy vấn B mở được đúng PDF/DOC và trang gốc. Truy vấn thời điểm trả đúng trạng thái cần xác minh. Ghi corpus/index version và cấu hình đã chạy. |
| 2 | **Nạp Qwen3.5-4B và thử API.** Kiểm SHA-256, chạy máy chủ CPU trong mạng Docker nội bộ, thực hiện mục 4.3 rồi đo tài nguyên khi bộ truy xuất cùng chạy. | `/health` sẵn sàng, API trả đúng alias, đếm được token, trả đúng ngày và mã S1 trong câu giả lập. Ghi digest image, SHA, RAM, swap và thời gian phản hồi. |
| 3 | **Nối luồng trả lời cục bộ.** Sửa client và cấu hình theo mục 5, đưa cổng đủ căn cứ lên trước lời gọi sinh, đếm token và kiểm trích dẫn. | `scripts/answer_legal_question.py` trả bản nháp kèm trang nguồn với câu đủ căn cứ. Các nhánh sai trích dẫn, vượt token, phản hồi bị cắt và timeout trả đúng trạng thái hoặc đoạn nguồn đã duyệt. |
| 4 | **Chạy thử sáu câu DEV.** Dùng `evaluation/evaluate_legal_answers.py` và sáu ID ở mục 6.1. Kiểm riêng số lần gửi yêu cầu sinh và đối chiếu trích dẫn với nguồn gốc. | Tối đa ba yêu cầu sinh. Ba câu phải chặn có đúng trạng thái và **0 yêu cầu sinh**. Nếu câu dự kiến sinh vượt ngân sách, ghi lỗi và xử lý trên DEV. |
| 5 | **Nghiệm thu truy xuất v2.** Rà 9 nhãn DEV, duyệt 40 câu TEST v2 với PDF/DOC, chọn cấu hình trên DEV và khóa trước TEST. | Báo cáo TEST có **Hit@5 ≥ 90%**, **Recall@20 ≥ 90%** theo mục tiêu dự án. Báo riêng câu nhiều căn cứ và câu cần xác minh hiệu lực. Ghi lại lỗi nếu mục tiêu chưa đạt. |
| 6 | **Đánh giá câu trả lời thật.** Chốt cách chấm và ngưỡng chấp nhận trên DEV. Khóa model, prompt, chỉ mục và cấu hình truy xuất trước TEST. Người duyệt đối chiếu từng mệnh đề quan trọng với nguồn gốc. | Có số câu được trả lời, tỷ lệ đúng theo nguồn, số câu thiếu căn cứ được chặn, số câu thiếu căn cứ vẫn qua cổng, lỗi trích dẫn và độ bao phủ nhiều căn cứ. Có độ trễ p50/p95, token và RAM. |
| 7 | **Bàn giao.** Gom hướng dẫn chạy trên Mac, thông tin phiên bản và báo cáo kiểm thử. | Có lệnh tái lập, manifest của corpus, chỉ mục, GGUF và image, kết quả truy xuất và sinh tách riêng, log các câu được gọi và bị chặn, phạm vi dữ liệu và lỗi còn mở. |

Bước 5 có thể làm song song với bước 2–4. Bước 6 lấy cấu hình truy xuất đã khóa. Kết luận nghiệm thu dựa trên kết quả TEST truy xuất và đối chiếu câu trả lời thật.

### 6.1. Sáu câu DEV và các nhánh lỗi cần kiểm

Sau khi nối client và đặt biến môi trường ở mục 5, chạy lệnh dưới đây từ thư mục dự án trong container ứng dụng trên mạng `legal-rag-local`.

```bash
python3 -m evaluation.evaluate_legal_answers \
  --live --max-model-requests 3 \
  --question-ids legal_dev_001 legal_dev_013 legal_dev_012 \
    legal_dev_037 legal_dev_057 legal_dev_052 \
  --output-dir data/reports/generation_dev_local_qwen35_smoke_v1
```

| Nhóm | Câu hoặc tình huống | Kết quả mong đợi |
|---|---|---|
| Đủ căn cứ | `legal_dev_001`, `legal_dev_013`, `legal_dev_012` | Mỗi câu được gửi sinh một lần khi đủ bằng chứng và vừa ngân sách. Bản nháp có mã nguồn và trang mở được. |
| Thiếu căn cứ hoặc cần xác minh | `legal_dev_037`, `legal_dev_057`, `legal_dev_052` | Kết quả gồm hai trạng thái thiếu căn cứ và một trạng thái cần xác minh hiệu lực. Cả ba có 0 yêu cầu `POST /v1/chat/completions`. |
| Vượt ngân sách | Căn cứ bắt buộc và prompt vượt 3.648 token sau khi loại đoạn trùng. | Giữ nguyên các điều kiện, ngoại lệ trong đoạn nguồn. Trả kết quả tra cứu và ghi lý do. |
| Lỗi sau khi gọi model | Timeout, JSON hỏng, mã nguồn lạ, trích đoạn sai hoặc đầu ra bị cắt. | Bản nháp lỗi được giữ để kiểm thử. Người dùng nhận kết quả tra cứu đã duyệt và lý do phù hợp. |

## 7. Tài liệu dự án đã tổng hợp

- [Guide to Cleaning Legal Data.md](https://chatgpt.com/library?file_id=libfile_03cbe570b29481918eb45dd744b4e4bb&account_id=personal)
- [Legal Document Embedding.md](https://chatgpt.com/library?file_id=libfile_bbf460f74198819197861aeb89c407a2&account_id=personal)
- [README_LEGAL_RETRIEVAL.md](https://chatgpt.com/library?file_id=libfile_3cf843fe55108191adaa4756f8899d62&account_id=personal)
- [Land Law Source.md](https://chatgpt.com/library?file_id=libfile_59b95e566f5081918e3168ab5f144feb&account_id=personal)
- [HF_QWEN_ENDPOINT_SETUP.md](https://chatgpt.com/library?file_id=libfile_faa181b296e88191bc3b86e51731090b&account_id=personal)
