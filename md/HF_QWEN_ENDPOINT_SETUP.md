# Hugging Face Endpoint cho bước 03

> Phương án lịch sử, đang dừng. Yêu cầu ngày 10/11/2026 chọn Qwen3.5-4B CPU cục bộ; xem `README_LOCAL_RAG.md`. Không cần token HF hoặc GPU trả phí để chạy cấu hình mới.

Trạng thái 25/10/2026: **đã chuẩn bị, chưa triển khai, chưa gọi model**. Chủ dự án đã duyệt tạo Hugging Face Inference Endpoint trả phí theo cấu hình dưới đây. Máy hiện chưa có `HF_TOKEN`, `RAG_QWEN_API_KEY` hoặc endpoint URL; chờ đăng nhập Hugging Face trên máy.

## Cấu hình cần duyệt trước khi tạo

| Trường | Giá trị dự kiến |
|---|---|
| Model | `Qwen/Qwen3.8-27B` |
| Commit revision | `1d4bf0f2ff6012fd82039f2fa52739d0dd7c60c0` — trùng tokenizer đã đo cục bộ |
| Recipe | vLLM, 1 × NVIDIA A100 80 GB, vùng `us-east-1` |
| Quyền truy cập | Private, xác thực bằng Hugging Face token |
| Số replica | Tối đa 1, bật Automatic Scale-to-Zero |
| Tham số request | `temperature=0`, `chat_template_kwargs.enable_thinking=false`, tối đa 768 token đầu ra; cần smoke xác nhận engine hỗ trợ |

[Catalog chính thức](https://endpoints.huggingface.co/new/Qwen/Qwen3.8-27B?recipe=custom) có recipe A100/vLLM và ô **Commit Revision**. [Giá hiện niêm yết](https://huggingface.co/docs/inference-endpoints/en/pricing) là **2,50 USD/giờ cho một A100**, tính theo phút khi khởi tạo/đang chạy. [Tài liệu autoscaling](https://huggingface.co/docs/inference-endpoints/autoscaling) ghi giảm về 0 sau hơn 15 phút không có request nếu bật tính năng; có thể trả 502 trong lúc khởi động lại. Tài khoản cần phương thức thanh toán hợp lệ theo [Quick Start](https://huggingface.co/docs/inference-endpoints/quick_start).

Tạo endpoint làm phát sinh chi phí duy trì GPU; chủ dự án đã xác nhận khoản chi trong cuộc hội thoại ngày 25/10/2026. Sau smoke hãy **pause endpoint** để tránh tiếp tục tính phí. Nếu tự tạo trên UI, chọn đúng cấu hình trên và lấy URL từ Overview.

## Kết nối và smoke khi endpoint sẵn sàng

1. Đặt `RAG_QWEN_BASE_URL` thành URL endpoint riêng tư **cộng `/v1`**. Đặt `RAG_QWEN_API_KEY` bằng token HF trong môi trường máy. Không ghi token vào repo hoặc chat.
2. Xác nhận `GET $RAG_QWEN_BASE_URL/models` trả `Qwen/Qwen3.8-27B`. Đối chiếu **Commit Revision** và engine vLLM trong trang Settings/Overview. API chat chỉ trả model ID, không tự chứng minh revision weights.
3. Đọc `max_model_len` thực tế từ cấu hình hoặc log endpoint, rồi đặt `RAG_QWEN_CONTEXT_TOKENS` không vượt giới hạn đó. Không suy từ context tối đa ghi trên model card. Client đã gửi `chat_template_kwargs.enable_thinking=false` theo [model card Qwen](https://huggingface.co/Qwen/Qwen3.8-27B); tokenizer cục bộ dùng cùng chế độ.
4. Chạy đúng sáu câu DEV dưới đây. Ba câu đầu đủ điều kiện gọi model; ba câu sau phải bị chặn **trước request**. Lệnh giới hạn tối đa ba model request và ghi `request_attempts.jsonl` trước mỗi lần gửi.

```bash
python3 -m evaluation.evaluate_legal_answers \
  --live --max-model-requests 3 \
  --question-ids legal_dev_001 legal_dev_013 legal_dev_012 legal_dev_037 legal_dev_057 legal_dev_052 \
  --output-dir data/reports/generation_dev_hf_smoke_v1
```

Preflight cục bộ của chính sáu câu: **3 `answerable`, 2 `insufficient_evidence`, 1 `temporal_verification_required`, 0 request** tại `data/reports/generation_dev_smoke_plan_20261025`. Sau smoke, người duyệt đối chiếu `review_draft` với PDF/DOC, kiểm từng mệnh đề và citation; chưa có nhãn ngữ nghĩa thì chỉ ghi `needs_human_review`. TEST generation vẫn khóa cho tới khi DEV và TEST v2 được nghiệm thu.
