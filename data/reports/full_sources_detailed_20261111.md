# Đủ nguồn theo Điều và diễn giải chi tiết — 11/11/2026

**Đã thay luồng mặc định `chat`/`ask`.** Luồng mới không lấy Top-5 hoặc cắt ngầm ở Top-20. Nó tìm các Điều liên quan rồi đọc toàn bộ các khoản của từng Điều được chọn, theo lựa chọn người dùng. Câu nêu Khoản cụ thể giữ đúng phạm vi đó.

## Phạm vi nguồn

`search_for_answer` dùng ranking không giới hạn số lượng, giữ các bộ lọc văn bản/phiên bản/phạm vi và hiệu lực hiện có. Câu chỉ rõ Điều/Khoản hợp lệ được lấy trực tiếp từ metadata mà không nạp encoder. Với câu ngữ nghĩa, ngưỡng chọn Điều là `max(0, median + 0,8 × (peak − median))`; sau đó mở rộng toàn bộ chunk hợp bộ lọc trong các Điều đã chọn. Đây là heuristic liên quan, không phải bằng chứng đã tìm mọi Điều/cross-reference pháp lý.

Không thay Top-5 bằng một Top-N cố định khác. Metadata giữ pool, median, peak, ngưỡng, Điều và chunk được chọn, `hard_cap=null` và `semantic_completeness_guaranteed=false`.

| Kiểm chứng với corpus thật | Nguồn được giữ | Phạm vi chứng minh |
|---|---:|---|
| Điều 45 Luật Đất đai | 9/9 chunk, S1–S9 | CLI truy xuất và kiểm nguồn; không gọi sinh |
| Điều 138 Luật Đất đai | 11/11 chunk, S1–S11 | CLI truy xuất và kiểm nguồn; không gọi sinh |
| Khoản 1 Điều 29 | 2/2 chunk | Lượt model thực tế và cache bên dưới |
| Câu cấp giấy không có giấy tờ đã cache vector | 1.490 ứng viên → 11 Điều → 74 chunk | Ranking/cache vector + kiểm nguồn, không sinh toàn bộ 74 chunk |

Ngưỡng cosine thô cũ kéo 1.437/1.490 chunk, gần cả bộ luật; đã thay bằng khoảng cách với nền điểm để giữ đúng ý định tìm Điều liên quan. Việc sửa này vẫn không đảm bảo mọi liên hệ pháp lý đều được tìm thấy.

[CLI Điều 45](full_sources_article45_readonly_20261111.json), [CLI Điều 138](full_sources_article138_readonly_20261111.json).

## Không bỏ nguồn khi vượt ngữ cảnh

Mã nguồn S6, S10, S12… được hỗ trợ trong schema chi tiết; không còn giới hạn năm nguồn hoặc ba claim ở chế độ này. Nguồn gốc, chữ nguồn và quote nguyên văn vẫn được kiểm.

Giữ context 4.096 token, dành 1.024 token đầu ra và 64 dự phòng mỗi lượt, còn 3.008 token đầu vào. Nguồn được đóng batch bằng bộ đếm token của server thật. Chunk quá dài được chia thành các đoạn liên tiếp có offset; phép kiểm nối lại phải khớp toàn bộ chữ nguồn. Không cắt bỏ chunk cuối để ép vừa.

Kế hoạch thật cho Điều 138 có **hai batch**, lần lượt **2.921 và 868 input token**, giữ nguyên đủ 11 chunk. Kế hoạch này chỉ gọi token counter, **0 generation request**; không ghi thành model đã giải thích đủ Điều 138. [Kế hoạch và offsets](full_sources_article138_plan_20261111.json).

Mỗi part chỉ được trích dẫn nguồn/đoạn thực sự đã gửi trong part đó, đồng thời phải khớp nguồn gốc. Nếu các ghi chú đã kiểm vừa ngữ cảnh, model tổng hợp từ toàn bộ ghi chú; nếu không vừa hoặc có part lỗi, hệ thống giữ các phần đã kiểm và báo chưa có bản tổng hợp hoàn chỉnh. Cache không lưu kết quả thiếu phần như một câu trả lời hoàn chỉnh. Coverage phân biệt selected/validated/planned/processed/failed/cited/uncited; xử lý đủ nguồn không chứng minh đủ nội dung hay suy luận pháp lý đúng.

## Câu trả lời dài và mạch lạc hơn

Chế độ chi tiết bỏ yêu cầu hai ý ngắn, viết câu đầy đủ, giải thích từng ý, giữ điều kiện/ngoại lệ và phạm vi. Timeout mỗi request chi tiết là 360 giây; không đổi timeout/ngân sách cũ của API/benchmark mặc định. Không cần thay model hoặc khởi động lại server.

Câu thử đúng nguyên câu người dùng về khoản 1 Điều 29 đã trả **năm đoạn văn**, gồm mở đầu, ba nhóm và nhu cầu cần thiết khác theo quy định pháp luật. Trường hợp model viết “Nhóm nhu cầu về…” thay vì nhãn ngắn, adapter chỉ thêm tiêu đề đúng yêu cầu; toàn bộ câu văn gốc và quote được giữ nguyên. Không tự phân nhóm một flatlist thiếu cấu trúc; nhóm thiếu/lặp/mơ hồ vẫn bị từ chối. Raw JSON provider được giữ trong audit.

| Lượt thực tế | Tổng CLI | Generation | Token |
|---|---:|---:|---|
| Bản chi tiết đã kiểm và hiển thị | 79,482 giây | 1 request | 472 input + 464 output |
| Tiến trình mới, cache bản chi tiết | 0,676 giây | 0 request, usage rỗng | Không sinh mới |

Cả hai lượt giữ 2/2 nguồn, đúng ba nhóm, quote hợp lệ và phần catch-all có giới hạn pháp luật. QA đối chiếu nội dung/coherence/format PASS cho câu này. Đây là số đo tại máy, không gồm Docker/model startup và không cam kết độ trễ cho mọi câu.

[Bản thực tế](full_sources_detailed_article29_final_20261111.json), [cache hit](full_sources_detailed_article29_cache_20261111.json), [audit model](full_sources_detailed_article29_final_20261111_audit.jsonl), [audit cache](full_sources_detailed_article29_cache_20261111_audit.jsonl).

## Kiểm chứng và giới hạn

QA độc lập: **106 tests PASS**. Kiểm retrieval không có count cap, source S12, toàn bộ byte/offset, part lỗi ở giữa không bỏ part sau, cache invalidation theo nguồn/schema/policy, quote ngoài part/ghi chú bị từ chối, usage mới được tổng hợp và cache không giả thêm generation. Legacy finite API/benchmark/request JSON/context được đối chiếu snapshot; chỉ CLI mặc định bật luồng mới.

Mẫu lớn hơn năm nguồn và nhiều batch được chứng minh bằng source validation, native token plan và tests provider giả; chưa chạy model thật giải thích toàn bộ Điều 138 hoặc toàn bộ 74 chunk. Chưa benchmark generation lại đủ 50 câu và chưa nghiệm thu suy luận/hiệu lực pháp lý toàn corpus.

## Dùng ngay

Nhập `thoát` ở phiên chat cũ rồi mở lại để nhận màn hình tiến độ, coverage và các part chưa hoàn chỉnh:

```bash
bash scripts/local_rag.sh chat
```

CLI mới giữ JSON trên stdout; tiến độ an toàn ở stderr. `--standard-answer` và `--standard-retrieval` là đường chẩn đoán cũ có giới hạn cũ; chúng không phải mặc định mới. API/benchmark mặc định vẫn giữ hành vi trước để không ghi lại kết quả đã đóng băng.

Lấy nhiều nguồn và trả lời dài có thể chậm đáng kể trên CPU. Đã giữ cache cho bản tổng hợp đã qua kiểm tra; cache vẫn kiểm lại nguồn/gate/citation/group hiện tại. [QA](full_sources_detailed_qa_20261111.md), [hash bàn giao](full_sources_detailed_hashes_20261111.json), [nhiệm vụ](full_sources_detailed_task_20261111.json). Snapshot trước sửa: `checkpoints/full_sources_detailed_before_20261111.tar.gz`.
