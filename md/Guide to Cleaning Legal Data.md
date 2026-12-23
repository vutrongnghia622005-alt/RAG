# Đặc tả xử lý và làm sạch dữ liệu pháp luật đầu vào cho Advanced RAG

Ngày lập: 22/10/2026. Nguồn đầu vào: `Dataset Luật(1).zip`.

## 1. Mục tiêu và phạm vi

Xây dựng bộ văn bản sạch, có cấu trúc và có thể truy ngược về tài liệu gốc để phục vụ tìm kiếm pháp luật về đất đai, nhà ở và kinh doanh bất động sản. Giai đoạn này xử lý văn bản pháp luật; chưa đối chiếu hồ sơ khách hàng, chưa tạo vector và chưa huấn luyện mô hình.

File Markdown này là đặc tả để triển khai pipeline xử lý dữ liệu. Việc khảo sát tệp đã được thực hiện; OCR toàn bộ, làm sạch toàn bộ và nghiệm thu corpus chưa được thực hiện trong bước viết tài liệu này.

**Nguyên tắc bắt buộc:** giữ nguyên ý nghĩa và câu chữ của quy định. Không dùng LLM để diễn giải lại, bổ sung nội dung không đọc được hoặc tự sửa điều luật. Mọi nội dung đi vào corpus phải có nguồn và trạng thái kiểm tra.

## 2. Kết quả khảo sát thực tế bộ ZIP

- Có **17 tệp tài liệu: 16 PDF và 1 DOC**; tổng **1.379 trang PDF**.
- Có **9 PDF, tổng 898 trang**, mà trích xuất thông thường chỉ trả về rất ít chữ hoặc chữ ký số. Cần đưa các PDF này vào luồng OCR và kiểm tra kết quả theo từng trang.
- Có **7 PDF, tổng 481 trang**, trích xuất được nội dung đáng kể. Vẫn cần kiểm tra trang trắng, thứ tự đọc, bảng và chân trang.
- Tệp `.doc` là định dạng Word nhị phân OLE, đã thử chuyển sang TXT để đọc được nội dung. Đây không phải DOCX và không xử lý bằng cách đổi đuôi tệp.
- SHA-256 của 17 tài liệu đều khác nhau. **Chưa có bản trùng byte** trong nhóm tài liệu. Điều này chưa chứng minh không có trang hoặc nội dung trùng.
- Một số tên trong ZIP bị hiển thị sai tiếng Việt do giải mã tên tệp. Cần khôi phục tên khi đọc ZIP, giữ lại tên lưu trữ nguyên bản để đối chiếu.

### 2.1. Danh mục và hướng xử lý

| STT | Tệp trong bộ dữ liệu (đã phục hồi mã hóa tên) | Trang PDF | Hướng xử lý |
|---|---|---:|---|
| 1 | `Nghị định 50:2026:NĐ-CP.pdf` | 30 | OCR; xác minh metadata từ nội dung |
| 2 | `nghị định 101:2024:NĐ-CP.pdf` | 137 | OCR; giữ bảng và mẫu biểu |
| 3 | `nghị định 96:2024:NĐ-CP.pdf` | 294 | OCR; giữ phụ lục và mẫu hợp đồng |
| 4 | `Luật sửa đổi và bổ sung(43:2024:QH15).pdf` | 2 | Trích xuất chữ; bảo toàn cấu trúc sửa đổi |
| 5 | `Luật kinh doanh bất động sản.pdf` | 69 | Trích xuất chữ; Điều 1–83 nhận diện được |
| 6 | `Nghị định 49:2026:NĐ-CP.pdf` | 37 | OCR; xác minh metadata từ nội dung |
| 7 | `Nghi định số 226:2025:NĐ-CP(bổ sung).pdf` | 41 | OCR; giữ quan hệ sửa đổi |
| 8 | `Nghị quyết 254:2025.doc` | — | Chuyển DOC; nhận diện số 254/2025/QH15 từ nội dung |
| 9 | `luật đất đai năm 2024/Luật đất đai 2024-2.pdf` | 95 | Trích xuất chữ; phần nối tiếp Điều 91–170 |
| 10 | `luật đất đai năm 2024/Luật đất đái 2024-3.pdf` | 66 | Trích xuất chữ; phần nối tiếp Điều 171–260 |
| 11 | `luật đất đai năm 2024/Luật đất đai 2024.pdf` | 94 | Trích xuất chữ; phần đầu Điều 1–90 |
| 12 | `Luật nhà ở năm 2024 /luat nhà ơ(08-01-2024).pdf` | 94 | Trích xuất chữ; phần đầu Điều 1–117 |
| 13 | `Luật nhà ở năm 2024 /luat nha ở(08-01-2024).pdf` | 61 | Trích xuất chữ; phần nối tiếp Điều 118–198 |
| 14 | `nghị định 102:2024:NĐ-CP/Signed Document Oct 28 2025.pdf` | 140 | OCR; phần văn bản Nghị định 102 |
| 15 | `nghị định 102:2024:NĐ-CP/Report Oct 28 2025.pdf` | 47 | OCR; phụ lục kèm Nghị định 102 |
| 16 | `Bộ Luật Dân sự/91 Signed.pdf` | 94 | OCR; phần đầu Bộ luật Dân sự, Điều 1–365 theo ảnh đầu/cuối |
| 17 | `Bộ Luật Dân sự/91.pdf` | 78 | OCR; phần tiếp Bộ luật Dân sự, Điều 366–689 theo ảnh đầu/cuối |

Số trang ở bảng là số trang vật lý trong từng PDF. Phạm vi điều được nhận diện từ văn bản trích xuất hoặc xem ảnh đầu/cuối, dùng để lập kế hoạch ghép; không thay thế kiểm tra độ đầy đủ của từng trang.

### 2.2. Các trường hợp không được nhận nhầm là bản trùng

1. **Luật Đất đai:** ba PDF nối tiếp, tương ứng các Điều 1–90, 91–170 và 171–260 được nhận diện ở các phần. Ghép theo thứ tự nội dung, không ghép theo thứ tự tên trong ZIP.
2. **Luật Nhà ở:** hai PDF nối tiếp, nhận diện các Điều 1–117 và 118–198. Tên thư mục ghi “năm 2024”, nhưng nội dung đầu tài liệu ghi số **27/2023/QH15**. Lưu tên gốc, dùng số văn bản trong nội dung để định danh.
3. **Bộ luật Dân sự:** `91 Signed.pdf` bắt đầu từ Điều 1 và kết thúc tại Điều 365; `91.pdf` bắt đầu tại Điều 366 và kết thúc tại Điều 689, theo ảnh đầu/cuối đã kiểm tra. Cần giữ cả hai và OCR trước khi nghiệm thu chuỗi điều.
4. **Nghị định 102:** `Signed Document Oct 28 2025.pdf` là phần văn bản nghị định; `Report Oct 28 2025.pdf` có trang đầu ghi phụ lục kèm Nghị định 102/2024/NĐ-CP. Phụ lục phải được giữ riêng với quan hệ `appendix_of`, không xóa vì tưởng là báo cáo thừa.
5. Tên tệp có “Signed”, thời gian tải hoặc tên “Report” không đủ để xác định loại văn bản, ngày ban hành hay bản sao trùng.

## 3. Sản phẩm đầu ra cần tạo khi triển khai

| Vị trí đầu ra | Nội dung |
|---|---|
| `data/raw/` | Tệp gốc được giữ nguyên byte |
| `data/manifests/files.jsonl` | Danh mục tệp, hash, tên gốc, tên chuẩn hóa và phương pháp đọc |
| `data/interim/pages_raw.jsonl` | Văn bản trích xuất hoặc OCR theo từng trang, chưa làm sạch |
| `data/interim/pages_clean.jsonl` | Văn bản đã làm sạch, liên kết về trang gốc |
| `data/processed/documents.jsonl` | Metadata của văn bản pháp luật và các phần/phụ lục |
| `data/processed/units.jsonl` | Đơn vị chương, điều, khoản, điểm, bảng, mẫu biểu, chú thích |
| `data/processed/chunks_legal.jsonl` | Các đoạn đạt kiểm tra để đưa sang embedding |
| `data/review/review_queue.jsonl` | Trang, điều, bảng hoặc metadata cần kiểm tra thủ công |
| `data/reports/cleaning_report.md` | Thống kê xử lý, lỗi, phần chưa hoàn tất và tiêu chí nghiệm thu |

Không coi các đường dẫn trên là tệp đã có sẵn. Đây là cấu trúc đầu ra yêu cầu cho bước triển khai tiếp theo.

## 4. Luồng xử lý

```mermaid
flowchart TD
    A["ZIP đầu vào"] --> B["Kiểm kê và bảo toàn tệp gốc"]
    B --> C{"Loại tài liệu"}
    C -->|PDF có chữ| D["Trích xuất theo trang và khối"]
    C -->|PDF scan| E["Render trang và OCR"]
    C -->|DOC| F["Chuyển đổi Word có kiểm tra"]
    D --> G["Kiểm tra chất lượng nội dung"]
    E --> G
    F --> G
    G --> H["Làm sạch và nhận diện cấu trúc"]
    H --> I["Liên kết các phần, phụ lục và phiên bản"]
    I --> J["Tạo đoạn có nguồn"]
    J --> K{"Đạt kiểm tra?"}
    K -->|Có| L["Xuất JSONL cho embedding"]
    K -->|Chưa| M["Đưa vào hàng chờ kiểm tra"]
```

## 5. Bước 1 — Kiểm kê, giải nén và định danh

### 5.1. Giải nén an toàn

- Kiểm tra đường dẫn sau chuẩn hóa nằm trong thư mục đích; từ chối đường dẫn tuyệt đối, `..` vượt thư mục và liên kết bất thường.
- Bỏ qua mục metadata hệ điều hành và thư mục rỗng trong corpus; ghi số mục bỏ qua vào báo cáo.
- Không thực thi nội dung nhúng hoặc macro trong tài liệu.
- Đặt giới hạn dung lượng giải nén và số lượng tệp; báo lỗi khi vượt giới hạn thay vì tiếp tục vô hạn.

### 5.2. Chuẩn hóa tên và giữ nguồn

- Đọc cờ mã hóa tên ZIP. Chỉ thử khôi phục CP437 → UTF-8 khi cờ UTF-8 không được đặt và phép chuyển hợp lệ; không áp dụng lại cho tên đã đúng.
- Chuẩn hóa tên tiếng Việt về Unicode NFC.
- Tên nội bộ nên dùng ký tự an toàn, ví dụ `nd_102_2024_part_01.pdf`; giữ tên gốc ở `original_filename` và tên lưu trữ ở `archive_entry_name`.
- Dấu `:` trong tên tệp không tự động trở thành dấu `/` trong số hiệu pháp luật. Số văn bản phải lấy từ nội dung hoặc nguồn đã kiểm chứng.
- Không dùng tên file làm căn cứ duy nhất cho số hiệu, ngày ban hành, hiệu lực hay thứ tự phần.

### 5.3. ID cần phân biệt

| Trường | Ý nghĩa |
|---|---|
| `file_id` | Một tệp vật lý, gắn với SHA-256 |
| `document_id` | Văn bản pháp luật về mặt logic, có thể gồm nhiều tệp |
| `version_id` | Phiên bản cụ thể của nội dung văn bản |
| `part_id` | Phần của một văn bản được tách thành nhiều tệp |
| `unit_id` | Một đơn vị nội dung: điều, khoản, bảng hoặc mẫu |
| `chunk_id` | Một đoạn dùng cho tìm kiếm, duy nhất trong corpus |

Hai phần của cùng luật chia sẻ `document_id` và phiên bản tương ứng, nhưng có `file_id`, `part_id` khác nhau. Văn bản sửa đổi có `document_id` riêng.

## 6. Bước 2 — Đọc đúng nội dung tài liệu

### 6.1. PDF có lớp chữ

- Dùng PyMuPDF để lấy chữ theo trang và khối tọa độ; giữ `page_index`, `page_number`, `bbox` và thứ tự khối.
- Kiểm tra thứ tự đọc với trang có bảng, nhiều cột, chú thích hoặc dấu đóng chồng chữ.
- Lưu nguyên văn kết quả vào lớp `raw`; không làm sạch ngay trên chuỗi duy nhất rồi mất nguồn.
- Các trang ít chữ được đánh cờ để xem ảnh. Không kết luận trang trắng chỉ từ `get_text()` trả chuỗi rỗng.

### 6.2. PDF scan hoặc lớp chữ không đủ

Trong bộ này, nhiều PDF chỉ có khoảng 149 ký tự trích xuất là thông tin chữ ký số. **Có chữ trích xuất không đồng nghĩa có nội dung quy phạm pháp luật.**

Quy tắc định tuyến:

1. Đánh giá từng trang bằng số ký tự nội dung, độ phủ chữ, tỷ lệ ký tự lỗi và dấu hiệu chỉ có chữ ký số.
2. Có thể dùng ngưỡng ban đầu dưới 80 ký tự để đánh cờ; đây chỉ là ngưỡng rà soát, không phải tiêu chí chấp nhận duy nhất.
3. Nếu ảnh trang có nội dung mà lớp chữ thiếu, đưa vào OCR, kể cả trang có hơn 80 ký tự chữ ký số.
4. Render khoảng 250–300 DPI; xoay đúng chiều và chỉnh nghiêng nhẹ khi cần. Giữ ảnh trước và sau xử lý nếu có thay đổi.
5. OCR từng trang bằng công cụ được cấu hình, ví dụ Jina OCR v1 trong kiến trúc đã chọn. Chạy thử các trang có chữ nhỏ, bảng và dấu đóng trước khi chạy toàn bộ 898 trang dự kiến cần OCR.
6. Yêu cầu chép đúng nội dung; không tóm tắt, hoàn thành câu, tự đoán số hoặc tự sửa từ pháp lý.
7. Trang không đọc được phải lưu lỗi và chuyển kiểm tra thủ công. Không chèn chữ đoán vào corpus.

Giới hạn kích thước hình, timeout, số lần thử lại và lưu checkpoint theo trang để tiếp tục sau lỗi. Khi kết hợp OCR với lớp chữ có sẵn, đối chiếu vùng chữ và tránh nối hai bản chép trùng của cùng một trang.

### 6.3. Word `.doc`

- Dùng LibreOffice headless hoặc bộ đọc DOC phù hợp; lưu phiên bản công cụ và kết quả chuyển đổi.
- Đã xác nhận tệp Nghị quyết 254 đọc được sau chuyển sang TXT, nhưng TXT chỉ dùng khảo sát. Nên chuyển thêm sang DOCX để bảo toàn bảng và cấu trúc khi triển khai.
- So sánh đoạn đầu, đoạn cuối, tiêu đề điều và các bảng với tệp gốc sau chuyển đổi.
- Nếu cần trích dẫn trang, render bản chuyển đổi thành PDF và ghi rõ đây là trang của bản render, không giả làm số trang gốc.

## 7. Bước 3 — Làm sạch nhưng bảo toàn nội dung pháp lý

### 7.1. Các biến đổi được phép tự động

| Vấn đề | Cách xử lý |
|---|---|
| Unicode tổ hợp | Chuẩn hóa NFC |
| Ký tự BOM ở đầu văn bản | Loại khỏi lớp clean, ghi phép biến đổi |
| Xuống dòng CRLF/CR | Chuẩn về LF |
| Khoảng trắng không ngắt | Đổi thành khoảng trắng thường ở lớp clean |
| Nhiều khoảng trắng trong câu | Thu gọn khi không nằm trong bảng hoặc phần cần căn cột |
| Chữ bị xuống dòng theo chiều rộng trang | Nối bằng khoảng trắng khi xác định chắc là cùng đoạn |
| Dòng trống thừa | Giảm nhưng giữ ranh giới đoạn và đơn vị cấu trúc |
| Tiêu đề/chân trang lặp lại | Loại ở lớp clean sau khi nhận diện theo vị trí, nội dung và sự lặp |

Không dùng `re.sub(r"\s+", " ", text)` trên toàn tài liệu vì làm mất ranh giới điều, khoản, điểm và bảng.

### 7.2. Nội dung phải giữ nguyên

- Từ phủ định và giới hạn: “không”, “chưa”, “trừ”, “chỉ”, “ít nhất”, “không quá”.
- Số điều, khoản, điểm; số hiệu văn bản; số tiền; tỷ lệ; thời hạn; diện tích; đơn vị đo.
- Dấu câu, dấu ngoặc và dấu ngoặc kép khi có ý nghĩa về phạm vi câu hoặc trích nội dung sửa đổi.
- Các điểm `a)`, `b)`, `đ)`; không tự đổi `đ` thành `d`.
- Chú thích, phụ lục, mẫu biểu và quan hệ tham chiếu.
- Tiêu đề “Chương”, “Mục”, “Tiểu mục”, “Điều” và thứ tự xuất hiện.

Không chuyển toàn bộ corpus sang chữ thường hoặc bỏ dấu tiếng Việt. Nếu BM25 cần bản chuẩn hóa riêng, tạo trường phụ, giữ nguyên `text` để hiển thị và trích dẫn.

### 7.3. Header, footer, chữ ký số và watermark

- Nhận diện dòng “CÔNG BÁO/Số …”, số trang đơn lẻ và thông tin chữ ký số theo vùng đầu/cuối trang cùng mẫu lặp.
- Có thể bắt đầu rà soát vùng 10% phía trên/dưới; vùng này chỉ khoanh ứng viên, không tự xóa toàn bộ.
- Không xóa mọi dòng chứa “Chính phủ”, “Quốc hội”, số hoặc ngày vì chúng có thể thuộc nội dung thật.
- Giữ thông tin xuất bản, chữ ký số và trang in trong metadata nguồn khi tách khỏi văn bản tìm kiếm.
- Dấu đóng hoặc watermark che nội dung phải được đưa vào kiểm tra ảnh; không được đoán chữ bị che.

### 7.4. Lỗi OCR

Các cặp dễ nhầm như `1/l/I`, `0/O`, `đ/d`, dấu chấm/phẩy, năm và số điều phải được kiểm tra theo ảnh. Từ điển chỉ gợi ý, không tự sửa các từ có thể làm thay đổi điều kiện áp dụng.

Mỗi sửa nội dung OCR cần ghi `before`, `after`, `source_page`, `reason`, `review_status` và người/công cụ thực hiện. Khi chưa chắc, đánh `needs_review` thay vì xuất bản như văn bản đã đúng.

## 8. Bước 4 — Nhận diện cấu trúc pháp luật

Phân tích theo thứ bậc: phần → chương → mục → tiểu mục → điều → khoản → điểm. Không bắt buộc văn bản nào cũng có đủ các cấp.

- Dùng biểu thức nhận diện đầu dòng, bố cục và ngữ cảnh để tìm tiêu đề điều.
- Phân biệt tiêu đề `Điều 45.` với câu tham chiếu “theo Điều 45”.
- Giữ chương/mục hiện tại khi một điều nối qua trang tiếp theo.
- Không xem mọi dòng bắt đầu bằng số là khoản mới: đó có thể là dòng trong bảng, ngày tháng hoặc số thứ tự mẫu.
- Luật sửa đổi có thể trích nguyên văn điều/khoản bên trong dấu ngoặc kép. Các điều được trích phải là đơn vị con của nội dung sửa đổi, không trở thành điều cấp cao của văn bản sửa đổi.
- Tách chú thích và liên kết bằng `footnote_id`; không xóa mặc định.
- Phân biệt số trang vật lý của PDF với số trang Công báo và số viết tay trên bản scan.

Lưu phần khó phân tích ở `unparsed_segments` với nguồn đầy đủ để kiểm tra. Không bỏ im lặng vì regex không khớp.

## 9. Bước 5 — Ghép phần, xử lý bảng và phát hiện trùng

### 9.1. Ghép các phần

Ghép logic dựa trên số văn bản, tiêu đề, phạm vi điều và dấu “Tiếp theo”. Giữ nguyên các PDF vật lý và liên kết mỗi đơn vị về đúng tệp/trang. Kiểm tra khoảng trống điều, điều lặp, câu bị cắt ở điểm nối và thứ tự chương.

Không coi số thứ tự liên tục là bằng chứng duy nhất về tính đầy đủ: một khoản hoặc điểm giữa trang vẫn có thể bị thiếu.

### 9.2. Phụ lục, bảng và mẫu biểu

- Mỗi phụ lục/mẫu biểu có ID riêng và quan hệ với văn bản mẹ.
- Bảng đơn giản lưu thành Markdown cùng cấu trúc hàng/cột. Bảng gộp ô dùng HTML hoặc JSON có `rowspan`/`colspan`.
- Bảng nối qua nhiều trang phải giữ tên bảng, cột và danh sách nguồn trang.
- Không trải bảng thành một chuỗi chữ làm mất liên hệ giữa số thứ tự, tên mẫu và nội dung.
- Khoảng trống trong mẫu biểu được giữ hoặc biểu diễn là trường trống; không tự điền dữ liệu giả lập.

### 9.3. Phát hiện trùng theo ba mức

1. **Trùng byte:** so SHA-256. Trong corpus chỉ cần một bản nội dung, nhưng giữ danh sách mọi nguồn gốc.
2. **Trùng nội dung chuẩn hóa:** so hash sau các phép chuẩn hóa an toàn; kiểm tra văn bản và phiên bản trước khi hợp nhất.
3. **Gần trùng:** dùng so sánh văn bản hoặc ảnh để đưa vào hàng chờ duyệt, không tự xóa.

Hai văn bản có cùng câu chữ nhưng khác số hiệu hoặc thời gian áp dụng không được hợp nhất thành một quy định duy nhất. Các bản sửa đổi, bản hợp nhất và bản gốc cần được phân biệt.

## 10. Bước 6 — Metadata, thời gian và quan hệ sửa đổi

Các trường chưa xác định phải để `null` kèm trạng thái `unverified`, không điền giá trị đoán.

| Nhóm | Trường cần lưu |
|---|---|
| Định danh | `document_id`, `version_id`, `document_number`, `title`, `document_type` |
| Ban hành | `issuing_authority`, `issued_date` |
| Hiệu lực | `effective_from`, `effective_to`, `legal_status`, `verification_status` |
| Quan hệ | `amends`, `amended_by`, `replaces`, `replaced_by`, `appendix_of` |
| Nguồn | `source_url`, `downloaded_at`, `original_filename`, `sha256` |
| Trích xuất | `extraction_method`, `tool_version`, `ocr_model`, `quality_status` |

Ngày ký số, ngày Công báo, ngày tải và ngày ban hành là các trường riêng. Không lấy ngày trong tên `Oct 28 2025` làm ngày ban hành Nghị định 102.

Ở giai đoạn làm sạch, giữ bản gốc và văn bản sửa đổi như các tài liệu riêng, liên kết chúng. Không tự chèn nội dung sửa đổi vào luật gốc rồi ghi là bản hợp nhất chính thức. Chưa đủ dữ liệu thì ghi nhận quan hệ chờ xác minh. Việc xác định quy định có hiệu lực tại một thời điểm là công đoạn tiếp theo, có kiểm chứng nguồn.

## 11. Bước 7 — Chuẩn bị chunk cho embedding

- Ưu tiên một khoản hoặc một điều ngắn cho một chunk; điều dài chia theo khoản/điểm.
- Giữ tiêu đề điều và đường dẫn cấu trúc trong trường ngữ cảnh. Tách rõ tiêu đề được lặp để tìm kiếm với thân quy định nguyên văn.
- Thử nghiệm ban đầu khoảng 400–800 token/chunk, sau đó điều chỉnh theo đánh giá truy xuất. Đây là cấu hình khởi đầu, không phải yêu cầu cố định của luật hay mô hình.
- Đếm token bằng tokenizer của mô hình embedding được cấu hình, cộng cả instruction/prefix. Vượt giới hạn phải chia tiếp hoặc đưa vào review, không cắt mất đoạn âm thầm.
- Không ghép các điều không liên quan chỉ để đủ độ dài. Không cắt tách điều kiện với ngoại lệ ngay sau nó.
- Nếu cần overlap, ghi rõ đoạn lặp và nguồn; không làm trùng ID.
- `text` lưu nội dung sạch; prefix cho EmbeddingGemma được thêm ở bước mã hóa, tránh chèn lặp prefix vào corpus.

### Ví dụ schema chunk

Đây là ví dụ định dạng; nội dung và ID mang tính minh họa, không phải bản ghi đã nghiệm thu:

```json
{
  "chunk_id": "law_29_2023_qh15_original_a1_c1_001",
  "document_id": "law_29_2023_qh15",
  "version_id": "original",
  "document_number": "29/2023/QH15",
  "document_type": "law",
  "title": "Luật Kinh doanh bất động sản",
  "chapter": "I",
  "article_number": "1",
  "article_title": "Phạm vi điều chỉnh",
  "clause": "1",
  "point": null,
  "text": "Nội dung nguyên văn sau khi làm sạch và kiểm tra.",
  "effective_from": null,
  "effective_to": null,
  "verification_status": "unverified",
  "source_spans": [
    {
      "file_id": "file_05",
      "original_filename": "Luật kinh doanh bất động sản.pdf",
      "page_number": 1,
      "unit_id": "law_29_2023_qh15_original_a1_c1",
      "clean_char_start": 0,
      "clean_char_end": 51
    }
  ],
  "quality_status": "needs_review"
}
```

Offset là chỉ số ký tự trên đơn vị clean xác định bởi `unit_id`, theo khoảng nửa mở `[start, end)`. Khi triển khai phải tính lại từ chuỗi thật, không sao chép số minh họa. Offset này không phải tọa độ ảnh hay chỉ số ký tự trên raw text. Cần giữ ánh xạ riêng giữa clean segment, raw block và ảnh trang.

`page_start`/`page_end` có thể bổ sung để tương thích mã hiện tại, nhưng chunk qua nhiều tệp phải dùng `source_spans`; không tạo một dải trang giả xuyên qua hai PDF khác nhau.

## 12. Cổng kiểm tra trước khi xuất corpus

### Kiểm tra tự động

- Đếm được mọi tệp đầu vào và mọi trang PDF; mỗi trang có kết quả hoặc lỗi được ghi rõ.
- Tổng trang vật lý của bộ đầu vào khảo sát là **1.379**. Số trang chấp nhận + loại có lý do + chờ review phải đối soát được với tổng này.
- Đọc được từng dòng JSONL; ID không trùng; mọi đoạn có nguồn tồn tại và số trang hợp lệ.
- Không đưa văn bản chỉ có chữ ký số vào làm thân quy định.
- Kiểm tra chuỗi điều trong từng phần; báo thiếu/lặp, không tự sinh điều bị thiếu.
- Các số tiền, ngày tháng, tỷ lệ, điều/khoản và từ phủ định không được thay đổi bởi bước clean nếu chưa có sửa OCR được duyệt.
- Mỗi nội dung bị loại phải có log. Không dùng một tỷ lệ ký tự bị xóa chung cho mọi tài liệu; phụ lục và scan có cấu trúc khác nhau.
- Mỗi chunk hợp lệ theo tokenizer và giới hạn cấu hình; không có vector được tạo từ chunk lỗi.

### Kiểm tra thủ công

- Xem ảnh các trang đầu/cuối, điểm nối phần, bảng phức tạp và mọi trang bị đánh lỗi.
- Đối chiếu tất cả metadata dùng để định danh và trích dẫn văn bản trước khi duyệt.
- Lấy mẫu ngẫu nhiên có seed cố định, ban đầu tối thiểu 10% trang OCR của từng tệp; đây là mức kiểm tra khởi đầu, không bảo đảm toàn bộ OCR đúng.
- Các đoạn chứa điều kiện, ngoại lệ, số tiền, thời hạn, hiệu lực và số điều dùng trong bộ câu hỏi kiểm thử phải được đối chiếu trực tiếp với ảnh.
- Khi phát hiện lỗi có hệ thống, mở rộng kiểm tra sang toàn bộ nhóm trang bị ảnh hưởng hoặc chạy lại OCR.

Chỉ xuất sang `chunks_legal.jsonl` các đoạn có `quality_status=accepted`. Các đoạn chưa duyệt vẫn được bảo toàn trong lớp interim và hàng chờ; báo rõ mức độ bao phủ để người dùng không hiểu nhầm corpus đã đầy đủ.

## 13. Nhật ký và khả năng chạy lại

- Giữ hash tệp nguồn, cấu hình clean, phiên bản công cụ, OCR model/revision, thời điểm chạy và người duyệt.
- Checkpoint theo `file_id` và trang để tiếp tục sau lỗi.
- Chạy lại cùng đầu vào/cấu hình phải cho ID ổn định; OCR không tất định cần cache kết quả và lưu hash đầu ra.
- Không ghi đè âm thầm bản đã duyệt. Tạo phiên bản xử lý mới khi thay OCR hoặc quy tắc clean.
- Tách báo cáo khảo sát khỏi báo cáo nghiệm thu. Chưa chạy OCR toàn bộ thì không báo “đã làm sạch 1.379 trang”.

## 14. Thứ tự triển khai đề xuất cho chính bộ dữ liệu này

1. Hoàn thiện manifest và phục hồi tên tệp.
2. Dùng Luật 43/2024/QH15 và Luật Kinh doanh bất động sản để kiểm tra pipeline trích xuất có chữ và nhận diện nội dung sửa đổi.
3. Kiểm tra ghép các phần Luật Đất đai và Luật Nhà ở.
4. Chuyển DOC Nghị quyết 254 sang định dạng giữ cấu trúc và đối chiếu nội dung.
5. Chạy OCR mẫu có đại diện cho 9 PDF scan; kiểm tra chất lượng rồi xử lý toàn bộ theo checkpoint.
6. Ghép Bộ luật Dân sự và liên kết phụ lục Nghị định 102 sau OCR.
7. Kiểm tra metadata, số liệu, bảng, nguồn và các đoạn cần review.
8. Xuất corpus đạt kiểm tra, báo cáo mức bao phủ và danh sách lỗi còn lại.
9. Chỉ sau đó tạo vector bằng EmbeddingGemma và đánh giá truy xuất trên câu hỏi pháp luật.

Điều kiện hoàn thành bước làm sạch là có dữ liệu đối soát được về nguồn và chất lượng. Tính mới của công nghệ không thay thế kiểm tra độ đúng của văn bản pháp luật.
