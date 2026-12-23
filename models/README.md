# Mô hình và tệp khôi phục

`artifacts_manifest.json` ghi SHA-256 của toàn bộ tệp đã đóng gói. `python3 -m scripts.git_models restore` khôi phục đúng các tệp runtime từ `artifacts/`. Các tệp có đuôi `.part001`, `.part002`, … được quản lý bằng Git LFS.

## Qwen3.5-4B Q4_K_M

- Tác giả mô hình gốc là Qwen. Bản GGUF được phân phối bởi Unsloth.
- Nguồn là `unsloth/Qwen3.5-4B-GGUF`, revision `16e0b78fbcd71f5624ada4b3b803c6302c1b8224`.
- Tệp runtime là `models/Qwen3.5-4B-Q4_K_M.gguf`.
- SHA-256 là `00fe7986ff5f6b463e62455821146049db6f9313603938a70800d1fb69ef11a4`.
- Thông tin và giấy phép gốc được lưu trong `licenses/`.

[Nguồn bản GGUF](https://huggingface.co/unsloth/Qwen3.5-4B-GGUF/tree/16e0b78fbcd71f5624ada4b3b803c6302c1b8224).

## EmbeddingGemma 2

- Tác giả là Google DeepMind.
- Nguồn là `google/embeddinggemma-2`, revision `914f7f89142e33e77833254d9c9b90c3cef7303b`.
- Gói bao gồm trọng số, tokenizer, cấu hình và README gốc của snapshot đang dùng.
- Model card snapshot công bố giấy phép Apache 2.0.

[Nguồn snapshot](https://huggingface.co/google/embeddinggemma-2/tree/914f7f89142e33e77833254d9c9b90c3cef7303b).

## Jina Reranker v3.5

- Tác giả là Jina AI.
- Nguồn là `jinaai/jina-reranker-v3.5`, revision `e8a93f33f0b22108f8c2364f8484ce3422552fbc`.
- Gói bao gồm trọng số, tokenizer, cấu hình, mã remote và README gốc. Những tệp được đóng gói giữ nguyên nội dung.
- Giấy phép được model card công bố là CC BY-NC 4.0. Việc sử dụng thương mại cần thỏa thuận với bên cấp phép.

[Nguồn snapshot](https://huggingface.co/jinaai/jina-reranker-v3.5/tree/e8a93f33f0b22108f8c2364f8484ce3422552fbc).

## Qwen3.8-27B và Kimi

Snapshot Qwen3.8-27B tại revision `1d4bf0f2ff6012fd82039f2fa52739d0dd7c60c0` chỉ có tokenizer và cấu hình trên máy nguồn. Các tệp này được lưu để khôi phục luồng endpoint trước đây.

Kimi `moonshotai/kimi-k3.1-pro` chạy qua nhà cung cấp API. Kho chứa client, pipeline, cấu hình Compose và hướng dẫn kết nối. Khóa API được cấu hình riêng khi chạy.

[Hướng dẫn vận hành Kimi](../md/Kimi_DiaLuat.md).
