# Benchmark 50 câu pháp lý — 10/11/2026

**Đã chạy đủ 50 câu và xuất bảng điểm.** Đây là benchmark phát triển theo chữ nguồn, không phải nghiệm thu pháp lý hoặc TEST v2. Đáp án tham chiếu và điểm nội dung được AI đối chiếu độc lập; chưa có người duyệt.

## Tệp để đọc

- [50 câu và đáp án Điều/Khoản](../../../evaluation/legal_benchmark_50.md).
- [Bảng điểm 50 câu CSV, gồm điểm tự động và AI](scores_50_with_ai_review.csv).
- [Bảng điểm AI bản Markdown](scores_50_with_ai_review.md), [điểm tự động và câu hỏi](scores_50.md).
- [Phiếu duyệt đáp án chuẩn](../../review/legal_benchmark_50_gold_review.csv).
- [Hướng dẫn và cách chấm](../../../md/BENCHMARK_50.md).

## Bộ tham chiếu và cấu hình

50 câu mới gồm 35 câu một khoản, 5 câu nhiều nhóm căn cứ, 5 câu hiệu lực tại ngày 10/11/2026 và 5 câu chưa rõ phạm vi. Câu chưa rõ phạm vi có nguồn ứng viên chưa phân giải, không gán một Điều/Khoản giả làm đáp án. Bộ tham chiếu đối chiếu 50 trích dẫn gold và 6 nguồn ứng viên với chữ trang, offsets và SHA của 6 PDF gốc. Xem [QA nguồn](../benchmark50_gold_qa.json).

Dataset được tạo và khóa trước khi xem kết quả truy xuất. SHA-256: `a62f1f294967d2f8f753ff838ab5dfe0b3661bcd731939147ed33e34e36ddec3`. Nhãn `source_checked_draft` chỉ phản ánh đối chiếu chữ nguồn; hiệu lực cấp Điều/Khoản vẫn chưa xác minh.

Corpus `legal_f64d025715f6b133`, 6.405 chunk accepted; cấu hình B tìm mới Top-20 cho cả 50 câu. Sau khi tiến trình embedding kết thúc, Qwen3.5-4B Q4_K_M CPU nhận tối đa năm nguồn qua cổng đủ căn cứ. Gold answer/ID/nhóm nguồn và cụm từ chấm không được đưa vào prompt hoặc cổng. Model và prompt giữ nguyên trong toàn bộ lần chạy.

Alias `legal-qwen35-4b-q4`, GGUF SHA `00fe7986ff5f6b463e62455821146049db6f9313603938a70800d1fb69ef11a4`; một slot, bốn threads, context 4.096, đầu ra tối đa 384, dự phòng 64, timeout 120 giây. Image/model/code/input hashes có trong [run manifest](run_manifest.json), [snapshot mã](source_snapshot.tar.gz) và [runtime inspect](runtime_inspect.json).

## Kết quả tự động

| Chỉ số | Kết quả | Mẫu số/phạm vi |
|---|---:|---|
| Hit@5 | 40/40 = 100% | 40 câu có đáp án, ít nhất một gold chunk |
| Recall@20 trung bình | 100% | 40 câu có đáp án |
| Đủ mọi nhóm căn cứ Top-5 | 37/40 = 92,5% | Khác Hit@5; 3 câu thiếu một nhóm |
| Model đã gọi | 35 | 35 câu một khoản qua cổng |
| Bản nháp qua citation/quote | 11/35 = 31,4% | Các lần gọi model; 11/40 nếu tính cả 5 câu nhiều căn cứ |
| Fallback sau sinh | 24 | Quote không khớp nguyên văn |
| Câu nhiều căn cứ bị chặn | 5 | Cổng chưa có quy tắc xác minh đủ nhiều Điều độc lập |
| Hiệu lực/phạm vi được chặn đúng | 10/10 | 5 temporal, 5 clarification; cả 10 không gọi sinh |
| Điểm tự động trung bình nhóm có đáp án | 48,75/100 | Proxy kỹ thuật, không phải độ đúng pháp lý |

Ba câu thiếu một nhóm Top-5 là `benchmark50_037`, `038`, `040`; nguồn còn thiếu vẫn xuất hiện trong Top-20. Cả năm câu nhiều Điều bị cổng bảo thủ chặn, kể cả hai câu đã có đủ nhóm trong Top-5; không dùng gold để ép cổng mở.

Mỗi dòng CSV có đáp án chuẩn, Điều/Khoản, nguồn trang, câu trả lời được phục vụ, điểm theo thành phần, token, độ trễ và nguyên nhân lỗi. Nhóm có đáp án: 30 điểm bao phủ nhóm Top-5 + 30 điểm cụm từ bắt buộc trong claim + 20 điểm gold được dẫn + 20 điểm cấu trúc citation/quote. Nhóm cần chặn: 100 nếu đúng trạng thái và 0 request, ngược lại 0. Điểm nhóm âm tính không dùng làm độ đúng của câu trả lời pháp luật.

## Đối chiếu nội dung AI độc lập

| Phạm vi | Điểm tham khảo theo nguồn |
|---|---|
| Nội dung được phục vụ, 40 câu có đáp án | Trung bình 1,10/4: 11 câu đạt 4; 29 câu không có bản nháp được phục vụ nên 0 |
| Raw claim trước kiểm citation, 35 lần model có phản hồi | Trung bình 3,77/4: 29 câu đạt 4, 4 câu đạt 3, 2 câu đạt 2 |
| Nhóm âm tính | 10/10 đạt 4 điểm hành vi điều khiển |

Raw score chỉ giúp phân biệt nội dung model với bộ kiểm tra sau sinh; bản nháp lỗi không được xuất làm câu trả lời đã duyệt. Các câu bị chặn trước sinh không có raw score. Reviewer chỉ xét `claim.text` theo câu hỏi; quote đầy đủ không tự bù ý bị thiếu trong claim. Rubric 0–4 được chốt trước khi chấm: 4 đủ các ý chính và điều kiện; 3 thiếu ý nhỏ; 2 thiếu nội dung đáng kể; 1 sai nhiều/rời rạc; 0 sai hoặc không có câu trả lời cho câu có đáp án.

Nguồn lỗi nổi bật:

- 24 phản hồi bị từ chối quote; cả 24 có `claim_1_quote_not_in_source`, trong đó 7 còn có lỗi quote của claim 2. Nhiều quote bị gộp dòng; một số sai chữ hoặc chèn dấu ba chấm. Không gộp toàn bộ nhóm này thành lỗi hiểu luật.
- Raw câu `015`, `025`, `026`, `030` được chấm 3 do lược giới hạn hoặc điều kiện theo câu hỏi.
- Raw câu `028`, `031` được chấm 2: thiếu các mục hợp đồng/giới hạn bảo lãnh, hoặc chưa nêu xử lý khi dữ liệu còn thuộc bí mật nhà nước.

Mọi review có hash của bản ghi trả lời tương ứng. [Ledger AI độc lập](independent_ai_content_review.jsonl), [tổng hợp AI](ai_review_summary.json). Các cột người duyệt vẫn trống; chưa xác minh hiệu lực hiện hành hay dùng điểm AI làm quyết định pháp lý.

## Thời gian và tài nguyên

- Tổng từ manifest tới kết quả cuối: **1.692,32 giây**, khoảng **28,2 phút**. Không tính thời gian soạn bộ tham chiếu hoặc chấm AI độc lập.
- Truy xuất mới p50 **0,1704 giây**, p95 **0,2365 giây**, n=50; khởi tạo toàn bộ model/index ở ngoài vòng đo từng câu.
- Generation p50 **44,9353 giây**, p95 **69,8658 giây**, n=35.
- Tổng từng câu theo giai đoạn p50 **35,2454 giây**, p95 **71,033 giây**, n=50. Không phải phép đo phục vụ đồng thời vì retrieval và generation được chạy thành hai giai đoạn.
- 21.032 input token + 3.978 output token = **25.010 token**. Cả 35 phản hồi đều hoàn tất; không có timeout/JSON cắt trong lần này.
- 124 mẫu trong giai đoạn generation/report: app cao nhất quan sát được **53,6 MiB**, model **3.088,4 MiB**, tổng đồng thời **3.140,3 MiB**. Không dùng số này làm peak RAM của giai đoạn embedding; số đo là cgroup theo mẫu, không phải peak RSS chính xác toàn host.
- Không gọi inference trả phí; không tính điện/phần cứng. Model đã dừng sau benchmark.

[Runtime summary](runtime_summary.json), [resource samples](resource_samples.jsonl), [console](../legal_benchmark_50_20261110_console.log), [server log](server.log).

## Tái lập và giới hạn

```bash
bash scripts/run_benchmark_50.sh data/reports/legal_benchmark_50_new_run
```

Để ghép một ledger AI độc lập đã đối chiếu và có đủ 50 answer hashes:

```bash
python3 -m evaluation.merge_benchmark_50_review \
  --run-dir data/reports/legal_benchmark_50_new_run \
  --review data/reports/legal_benchmark_50_new_run/independent_ai_content_review.jsonl
```

35/35 kiểm thử mã đạt. QA độc lập xác nhận dữ liệu, hashes, số request, từng dòng điểm và nguồn. Các câu chỉ rõ Điều/Khoản có độ khó tìm nguồn thấp hơn câu hỏi tình huống tự nhiên; benchmark này không thay thế TEST v2 và không nâng trạng thái CV10 thành đạt nghiệm thu. Việc duyệt chuyên môn pháp lý và hiệu lực Điều/Khoản còn mở.
