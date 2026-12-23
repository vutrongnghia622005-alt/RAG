# Đọc câu hỏi và đáp án thực của 50 câu benchmark

Pipeline v17; không dùng cache đáp án. Điểm là proxy lịch sử, không phải tỷ lệ chính xác pháp lý. Năm nhãn cần làm rõ cũ được phân tích riêng trong policy_review.md. Bản nháp vẫn cần người đọc đối chiếu.

## benchmark50_001 — single_clause

Theo khoản 1 Điều 3 Luật Đất đai 31/2024/QH15, bản đồ địa chính thể hiện những gì, được lập theo đơn vị hành chính nào và do ai xác nhận?

- Nhãn lịch sử: `answerable`. Gate / kết quả: `answerable` / `needs_human_review`.
- Điểm proxy lịch sử: 100.0/100; request: 1; thời gian staged: 37.661 giây.
- Input/output token đã được server trả về: 456 / 114.

**Bản nháp được phục vụ:**

Theo khoản 1 Điều 3 Luật Đất đai 31/2024/QH15, bản đồ địa chính là bản đồ thể hiện các thửa đất và các đối tượng địa lý có liên quan, được lập theo đơn vị hành chính cấp xã hoặc theo đơn vị hành chính cấp huyện nơi không thành lập đơn vị hành chính cấp xã, và được cơ quan nhà nước có thẩm quyền xác nhận. [S1]

**Đáp án tham chiếu theo corpus:**

Khoản 1 Điều 3 (31/2024/QH15): Bản đồ địa chính là bản đồ thể hiện các thửa đất và các đối tượng địa lý có liên quan, lập theo đơn vị hành chính cấp xã hoặc theo đơn vị hành chính cấp huyện nơi không thành lập đơn vị hành chính cấp xã, được cơ quan nhà nước có thẩm quyền xác nhận.

**Nguồn đã kiểm:**

- [S1] 31/2024/QH15, Điều 3, khoản 1; `land_law_2024_article_3_1__clause_1`. data/raw/luật đất đai năm 2024/Luật đất đai 2024.pdf — trang 1

## benchmark50_002 — single_clause

Theo khoản 3 Điều 5 Luật Đất đai 31/2024/QH15, việc sử dụng thuốc bảo vệ thực vật, phân hóa học phải tuân thủ nguyên tắc bảo vệ đất và môi trường nào?

- Nhãn lịch sử: `answerable`. Gate / kết quả: `answerable` / `needs_human_review`.
- Điểm proxy lịch sử: 100.0/100; request: 1; thời gian staged: 52.1835 giây.
- Input/output token đã được server trả về: 433 / 217.

**Bản nháp được phục vụ:**

Theo khoản 3 Điều 5 Luật Đất đai 2024, việc sử dụng thuốc bảo vệ thực vật và phân hóa học phải tuân thủ các nguyên tắc: bảo vệ đất, bảo vệ môi trường, thích ứng với biến đổi khí hậu, đồng thời không được lạm dụng các loại này để gây ô nhiễm hay làm thoái hóa đất. [S1]
Cụ thể, quy định yêu cầu không được lạm dụng thuốc bảo vệ thực vật và phân hóa học với mục đích làm ô nhiễm đất hoặc gây thoái hóa đất. [S1]
Ngoài ra, việc sử dụng các hóa chất này còn phải đảm bảo nguyên tắc thích ứng với biến đổi khí hậu. [S1]

**Đáp án tham chiếu theo corpus:**

Khoản 3 Điều 5 (31/2024/QH15): Bảo vệ đất, bảo vệ môi trường, thích ứng với biến đổi khí hậu, không được lạm dụng thuốc bảo vệ thực vật, phân hóa học làm ô nhiễm, thoái hóa đất.

**Nguồn đã kiểm:**

- [S1] 31/2024/QH15, Điều 5, khoản 3; `land_law_2024_article_5_1__clause_3`. data/raw/luật đất đai năm 2024/Luật đất đai 2024.pdf — trang 8

## benchmark50_003 — single_clause

Theo khoản 1 Điều 9 Luật Đất đai 31/2024/QH15, đất đai được chia thành những nhóm nào và dựa trên căn cứ phân loại gì?

- Nhãn lịch sử: `answerable`. Gate / kết quả: `answerable` / `retrieval_only`.
- Điểm proxy lịch sử: 30.0/100; request: 1; thời gian staged: 200.059 giây.
- Input/output token đã được server trả về: 419 / 1024.

**Chưa có bản nháp hợp lệ.** Lý do: detailed_answer_incomplete

**Lỗi từng lượt:** batch_1: response_incomplete

**Đáp án tham chiếu theo corpus:**

Khoản 1 Điều 9 (31/2024/QH15): Căn cứ vào mục đích sử dụng, đất đai được phân loại bao gồm nhóm đất nông nghiệp, nhóm đất phi nông nghiệp, nhóm đất chưa sử dụng.

**Nguồn đã kiểm:**

- [S1] 31/2024/QH15, Điều 9, khoản 1; `land_law_2024_article_9_1__clause_1`. data/raw/luật đất đai năm 2024/Luật đất đai 2024.pdf — trang 10

## benchmark50_004 — single_clause

Theo khoản 1 Điều 17 Luật Đất đai 31/2024/QH15, Nhà nước bảo hộ những quyền và tài sản nào của người sử dụng đất?

- Nhãn lịch sử: `answerable`. Gate / kết quả: `answerable` / `needs_human_review`.
- Điểm proxy lịch sử: 100.0/100; request: 1; thời gian staged: 26.5059 giây.
- Input/output token đã được server trả về: 409 / 134.

**Bản nháp được phục vụ:**

Theo khoản 1 Điều 17 Luật Đất đai 2024, Nhà nước bảo hộ quyền sử dụng đất và tài sản gắn liền với đất hợp pháp của người sử dụng đất. Căn cứ là văn bản 31/2024/QH15, Điều 17, khoản 1, điểm None, đoạn chữ [0:97] ghi rõ: 'Nhà nước bảo hộ quyền sử dụng đất và tài sản gắn liền với đất hợp pháp của người sử dụng đất.' [S1]

**Đáp án tham chiếu theo corpus:**

Khoản 1 Điều 17 (31/2024/QH15): Nhà nước bảo hộ quyền sử dụng đất và tài sản gắn liền với đất hợp pháp của người sử dụng đất.

**Nguồn đã kiểm:**

- [S1] 31/2024/QH15, Điều 17, khoản 1; `land_law_2024_article_17_1__clause_1`. data/raw/luật đất đai năm 2024/Luật đất đai 2024.pdf — trang 16

## benchmark50_005 — single_clause

Theo khoản 1 Điều 25 Luật Đất đai 31/2024/QH15, công dân có nghĩa vụ chấp hành pháp luật về đất đai như thế nào?

- Nhãn lịch sử: `answerable`. Gate / kết quả: `answerable` / `needs_human_review`.
- Điểm proxy lịch sử: 100.0/100; request: 1; thời gian staged: 15.571 giây.
- Input/output token đã được server trả về: 398 / 68.

**Bản nháp được phục vụ:**

Theo khoản 1 Điều 25 Luật Đất đai 2024, công dân có nghĩa vụ chấp hành đúng các quy định của pháp luật về đất đai. [S1]

**Đáp án tham chiếu theo corpus:**

Khoản 1 Điều 25 (31/2024/QH15): Chấp hành đúng các quy định của pháp luật về đất đai.

**Nguồn đã kiểm:**

- [S1] 31/2024/QH15, Điều 25, khoản 1; `land_law_2024_article_25_1__clause_1`. data/raw/luật đất đai năm 2024/Luật đất đai 2024.pdf — trang 21

## benchmark50_006 — single_clause

Theo khoản 1 Điều 26 Luật Đất đai 31/2024/QH15, khi nào người sử dụng đất có quyền được cấp Giấy chứng nhận quyền sử dụng đất và quyền sở hữu tài sản gắn liền với đất?

- Nhãn lịch sử: `answerable`. Gate / kết quả: `answerable` / `needs_human_review`.
- Điểm proxy lịch sử: 100.0/100; request: 1; thời gian staged: 33.4228 giây.
- Input/output token đã được server trả về: 434 / 173.

**Bản nháp được phục vụ:**

Theo khoản 1 Điều 26 Luật Đất đai 31/2024/QH15, người sử dụng đất được cấp Giấy chứng nhận quyền sử dụng đất và quyền sở hữu tài sản gắn liền với đất khi có đủ điều kiện theo quy định của pháp luật về đất đai. Căn cứ là văn bản 31/2024/QH15, Điều 26, khoản 1, điểm None, đoạn chữ [0:145] quy định: 'Được cấp Giấy chứng nhận quyền sử dụng đất, quyền sở hữu tài sản gắn liền với đất khi có đủ điều kiện theo quy định của pháp luật về đất đai.' [S1]

**Đáp án tham chiếu theo corpus:**

Khoản 1 Điều 26 (31/2024/QH15): Được cấp Giấy chứng nhận quyền sử dụng đất, quyền sở hữu tài sản gắn liền với đất khi có đủ điều kiện theo quy định của pháp luật về đất đai.

**Nguồn đã kiểm:**

- [S1] 31/2024/QH15, Điều 26, khoản 1; `land_law_2024_article_26_1__clause_1`. data/raw/luật đất đai năm 2024/Luật đất đai 2024.pdf — trang 21

## benchmark50_007 — single_clause

Theo khoản 1 Điều 29 Luật Đất đai 31/2024/QH15, quyền đối với thửa đất liền kề bao gồm những nhu cầu nào?

- Nhãn lịch sử: `answerable`. Gate / kết quả: `answerable` / `needs_human_review`.
- Điểm proxy lịch sử: 100.0/100; request: 1; thời gian staged: 28.1418 giây.
- Input/output token đã được server trả về: 445 / 140.

**Bản nháp được phục vụ:**

Theo khoản 1 Điều 29 Luật Đất đai 2024, quyền đối với thửa đất liền kề bao gồm: quyền về lối đi; quyền về cấp nước, thoát nước; quyền về tưới nước, tiêu nước trong canh tác; quyền về cấp khí ga; quyền về lắp đường dây tải điện, thông tin liên lạc; và các nhu cầu cần thiết khác theo quy định của pháp luật. [S1] [S1]

**Đáp án tham chiếu theo corpus:**

Khoản 1 Điều 29 (31/2024/QH15): Quyền đối với thửa đất liền kề bao gồm quyền về lối đi; cấp nước, thoát nước; tưới nước, tiêu nước trong canh tác; cấp khí ga; lắp đường dây tải điện, thông tin liên lạc và các nhu cầu cần thiết khác theo quy định của pháp luật.

**Nguồn đã kiểm:**

- [S1] 31/2024/QH15, Điều 29, khoản 1; `land_law_2024_article_29_1__clause_1`. data/raw/luật đất đai năm 2024/Luật đất đai 2024.pdf — trang 25

## benchmark50_008 — single_clause

Theo khoản 1 Điều 31 Luật Đất đai 31/2024/QH15, người sử dụng đất phải tuân thủ yêu cầu gì về mục đích, ranh giới, độ sâu, chiều cao và công trình công cộng?

- Nhãn lịch sử: `answerable`. Gate / kết quả: `answerable` / `needs_human_review`.
- Điểm proxy lịch sử: 100.0/100; request: 1; thời gian staged: 44.7693 giây.
- Input/output token đã được server trả về: 485 / 231.

**Bản nháp được phục vụ:**

Theo khoản 1 Điều 31 Luật Đất đai 31/2024/QH15, người sử dụng đất phải tuân thủ các yêu cầu: (1) Sử dụng đất đúng mục đích; (2) Sử dụng đúng ranh giới thửa đất; (3) Sử dụng đúng quy định về độ sâu trong lòng đất và chiều cao trên không; (4) Bảo vệ các công trình công cộng trong lòng đất; và (5) Tuân thủ quy định khác của pháp luật có liên quan. [S1] [S1] [S1] [S1] [S1] [S1]

**Đáp án tham chiếu theo corpus:**

Khoản 1 Điều 31 (31/2024/QH15): Sử dụng đất đúng mục đích, đúng ranh giới thửa đất, đúng quy định về sử dụng độ sâu trong lòng đất và chiều cao trên không, bảo vệ các công trình công cộng trong lòng đất và tuân thủ quy định khác của pháp luật có liên quan.

**Nguồn đã kiểm:**

- [S1] 31/2024/QH15, Điều 31, khoản 1; `land_law_2024_article_31_1__clause_1`. data/raw/luật đất đai năm 2024/Luật đất đai 2024.pdf — trang 25, data/raw/luật đất đai năm 2024/Luật đất đai 2024.pdf — trang 26

## benchmark50_009 — single_clause

Theo khoản 1 Điều 49 Luật Đất đai 31/2024/QH15, địa giới đơn vị hành chính được lập theo những cấp nào và hồ sơ địa giới thể hiện thông tin gì?

- Nhãn lịch sử: `answerable`. Gate / kết quả: `answerable` / `needs_human_review`.
- Điểm proxy lịch sử: 100.0/100; request: 1; thời gian staged: 30.0379 giây.
- Input/output token đã được server trả về: 465 / 140.

**Bản nháp được phục vụ:**

Theo khoản 1 Điều 49 Luật Đất đai 2024, địa giới đơn vị hành chính được lập theo đơn vị hành chính cấp xã, cấp huyện và cấp tỉnh. Hồ sơ địa giới đơn vị hành chính thể hiện thông tin về việc thành lập, nhập, chia, điều chỉnh địa giới đơn vị hành chính và các mốc địa giới, đường địa giới của đơn vị hành chính đó. [S1] [S1]

**Đáp án tham chiếu theo corpus:**

Khoản 1 Điều 49 (31/2024/QH15): Địa giới đơn vị hành chính được lập theo đơn vị hành chính cấp xã, cấp huyện, cấp tỉnh. Hồ sơ địa giới đơn vị hành chính thể hiện thông tin về việc thành lập, nhập, chia, điều chỉnh địa giới đơn vị hành chính và các mốc địa giới, đường địa giới của đơn vị hành chính đó.

**Nguồn đã kiểm:**

- [S1] 31/2024/QH15, Điều 49, khoản 1; `land_law_2024_article_49_1__clause_1`. data/raw/luật đất đai năm 2024/Luật đất đai 2024.pdf — trang 45

## benchmark50_010 — single_clause

Theo khoản 1 Điều 131 Luật Đất đai 31/2024/QH15, đăng ký đất đai có bắt buộc đối với người sử dụng đất và người được giao đất để quản lý không?

- Nhãn lịch sử: `answerable`. Gate / kết quả: `answerable` / `needs_human_review`.
- Điểm proxy lịch sử: 100.0/100; request: 1; thời gian staged: 33.755 giây.
- Input/output token đã được server trả về: 449 / 171.

**Bản nháp được phục vụ:**

Theo khoản 1 Điều 131 Luật Đất đai 2024, việc đăng ký đất đai là bắt buộc đối với người sử dụng đất và người được giao đất để quản lý. Căn cứ là văn bản 31/2024/QH15, Điều 131, khoản 1, quy định rõ: 'Đăng ký đất đai là bắt buộc đối với người sử dụng đất và người được giao đất để quản lý'. Quy định này áp dụng cho tất cả các trường hợp người sử dụng đất và người được giao đất nhằm mục đích quản lý, không phân biệt ngoại lệ hay điều kiện khác trong phạm vi quy định của khoản này. [S1]

**Đáp án tham chiếu theo corpus:**

Khoản 1 Điều 131 (31/2024/QH15): Đăng ký đất đai là bắt buộc đối với người sử dụng đất và người được giao đất để quản lý.

**Nguồn đã kiểm:**

- [S1] 31/2024/QH15, Điều 131, khoản 1; `land_law_2024_article_131_1__clause_1`. data/raw/luật đất đai năm 2024/Luật đất đai 2024-2.pdf — trang 39, data/raw/luật đất đai năm 2024/Luật đất đai 2024-2.pdf — trang 40

## benchmark50_011 — single_clause

Theo khoản 1 Điều 166 Luật Đất đai 31/2024/QH15, cơ sở dữ liệu quốc gia về đất đai phải đáp ứng yêu cầu gì về an ninh, an toàn?

- Nhãn lịch sử: `answerable`. Gate / kết quả: `answerable` / `needs_human_review`.
- Điểm proxy lịch sử: 100.0/100; request: 1; thời gian staged: 17.7595 giây.
- Input/output token đã được server trả về: 421 / 77.

**Bản nháp được phục vụ:**

Theo khoản 1 Điều 166 Luật Đất đai 2024, cơ sở dữ liệu quốc gia về đất đai phải được bảo đảm an ninh, an toàn theo quy định của pháp luật. [S1]

**Đáp án tham chiếu theo corpus:**

Khoản 1 Điều 166 (31/2024/QH15): Cơ sở dữ liệu quốc gia về đất đai phải được bảo đảm an ninh, an toàn theo quy định của pháp luật.

**Nguồn đã kiểm:**

- [S1] 31/2024/QH15, Điều 166, khoản 1; `land_law_2024_article_166_1__clause_1`. data/raw/luật đất đai năm 2024/Luật đất đai 2024-2.pdf — trang 90

## benchmark50_012 — single_clause

Theo khoản 2 Điều 170 Luật Đất đai 31/2024/QH15, các Bộ, ngành và cơ quan liên quan phải chia sẻ thông tin đất đai cho cơ quan nào và để làm gì?

- Nhãn lịch sử: `answerable`. Gate / kết quả: `answerable` / `needs_human_review`.
- Điểm proxy lịch sử: 100.0/100; request: 1; thời gian staged: 44.0483 giây.
- Input/output token đã được server trả về: 456 / 229.

**Bản nháp được phục vụ:**

Theo khoản 2 Điều 170 Luật Đất đai 31/2024/QH15, các Bộ, ngành và cơ quan có liên quan có trách nhiệm chia sẻ thông tin đất đai (bao gồm kết quả điều tra cơ bản và các thông tin có liên quan) cho Bộ Tài nguyên và Môi trường. Mục đích của việc chia sẻ này là để Bộ Tài nguyên và Môi trường cập nhật thông tin vào cơ sở dữ liệu quốc gia về đất đai. [S1] [S1] [S1] [S1] [S1] [S1]

**Đáp án tham chiếu theo corpus:**

Khoản 2 Điều 170 (31/2024/QH15): Các Bộ, ngành, cơ quan có liên quan có trách nhiệm kết nối, chia sẻ kết quả điều tra cơ bản và các thông tin có liên quan đến đất đai cho Bộ Tài nguyên và Môi trường để cập nhật vào cơ sở dữ liệu quốc gia về đất đai.

**Nguồn đã kiểm:**

- [S1] 31/2024/QH15, Điều 170, khoản 2; `land_law_2024_article_170_1__clause_2`. data/raw/luật đất đai năm 2024/Luật đất đai 2024-2.pdf — trang 94

## benchmark50_013 — single_clause

Theo khoản 1 Điều 3 Luật Nhà ở 27/2023/QH15, hành vi xâm phạm quyền sở hữu nhà ở của tổ chức, cá nhân có thuộc nhóm bị nghiêm cấm không?

- Nhãn lịch sử: `answerable`. Gate / kết quả: `answerable` / `needs_human_review`.
- Điểm proxy lịch sử: 100.0/100; request: 1; thời gian staged: 22.3057 giây.
- Input/output token đã được server trả về: 405 / 100.

**Bản nháp được phục vụ:**

Theo khoản 1 Điều 3 Luật Nhà ở 2023/QH15, hành vi xâm phạm quyền sở hữu nhà ở của tổ chức, cá nhân thuộc nhóm bị nghiêm cấm vì văn bản quy định rõ: '1. Xâm phạm quyền sở hữu nhà ở của tổ chức, cá nhân.' [S1]

**Đáp án tham chiếu theo corpus:**

Khoản 1 Điều 3 (27/2023/QH15): Xâm phạm quyền sở hữu nhà ở của tổ chức, cá nhân.

**Nguồn đã kiểm:**

- [S1] 27/2023/QH15, Điều 3, khoản 1; `housing_law_2023_article_3_1__clause_1`. data/raw/Luật nhà ở năm 2024 /luat nhà ơ(08-01-2024).pdf — trang 3

## benchmark50_014 — single_clause

Theo khoản 1 Điều 6 Luật Nhà ở 27/2023/QH15, cá nhân có thể có chỗ ở thông qua những hình thức nào?

- Nhãn lịch sử: `answerable`. Gate / kết quả: `answerable` / `needs_human_review`.
- Điểm proxy lịch sử: 100.0/100; request: 1; thời gian staged: 24.5532 giây.
- Input/output token đã được server trả về: 473 / 114.

**Bản nháp được phục vụ:**

Theo khoản 1 Điều 6 Luật Nhà ở 2023/QH15, cá nhân có thể có chỗ ở thông qua việc đầu tư xây dựng, mua, thuê mua, thuê, nhận tặng cho, nhận thừa kế, nhận góp vốn, nhận đổi, mượn, ở nhờ, quản lý nhà ở theo ủy quyền và các hình thức khác theo quy định của pháp luật. [S1]

**Đáp án tham chiếu theo corpus:**

Khoản 1 Điều 6 (27/2023/QH15): Cá nhân có quyền có chỗ ở thông qua việc đầu tư xây dựng, mua, thuê mua, thuê, nhận tặng cho, nhận thừa kế, nhận góp vốn, nhận đổi, mượn, ở nhờ, quản lý nhà ở theo ủy quyền và hình thức khác theo quy định của pháp luật.

**Nguồn đã kiểm:**

- [S1] 27/2023/QH15, Điều 6, khoản 1; `housing_law_2023_article_6_1__clause_1`. data/raw/Luật nhà ở năm 2024 /luat nhà ơ(08-01-2024).pdf — trang 7, data/raw/Luật nhà ở năm 2024 /luat nhà ơ(08-01-2024).pdf — trang 8

## benchmark50_015 — single_clause

Theo khoản 1 Điều 8 Luật Nhà ở 27/2023/QH15, những nhóm đối tượng nào được sở hữu nhà ở tại Việt Nam?

- Nhãn lịch sử: `answerable`. Gate / kết quả: `answerable` / `needs_human_review`.
- Điểm proxy lịch sử: 100.0/100; request: 1; thời gian staged: 36.6418 giây.
- Input/output token đã được server trả về: 452 / 181.

**Bản nháp được phục vụ:**

Theo khoản 1 Điều 8 Luật Nhà ở 2023/QH15, các nhóm đối tượng được sở hữu nhà ở tại Việt Nam bao gồm: (a) Tổ chức, cá nhân trong nước; (b) Người Việt Nam định cư ở nước ngoài theo quy định của pháp luật về quốc tịch; (c) Tổ chức, cá nhân nước ngoài theo quy định tại khoản 1 Điều 17 của Luật này. [S1] [S1] [S1] [S1]

**Đáp án tham chiếu theo corpus:**

Khoản 1 Điều 8 (27/2023/QH15): Đối tượng được sở hữu nhà ở tại Việt Nam bao gồm: a) Tổ chức, cá nhân trong nước; b) Người Việt Nam định cư ở nước ngoài theo quy định của pháp luật về quốc tịch; c) Tổ chức, cá nhân nước ngoài theo quy định tại khoản 1 Điều 17 của Luật này.

**Nguồn đã kiểm:**

- [S1] 27/2023/QH15, Điều 8, khoản 1; `housing_law_2023_article_8_1__clause_1`. data/raw/Luật nhà ở năm 2024 /luat nhà ơ(08-01-2024).pdf — trang 8

## benchmark50_016 — single_clause

Theo khoản 1 Điều 9 Luật Nhà ở 27/2023/QH15, quyền sở hữu nhà ở được công nhận bằng cách nào, nhà được ghi nhận phải là loại nào và có ngoại lệ nào đối với tài sản công?

- Nhãn lịch sử: `answerable`. Gate / kết quả: `answerable` / `needs_human_review`.
- Điểm proxy lịch sử: 90.0/100; request: 1; thời gian staged: 29.9583 giây.
- Input/output token đã được server trả về: 540 / 133.

**Bản nháp được phục vụ:**

Theo khoản 1 Điều 9 Luật Nhà ở 27/2014/QH12, quyền sở hữu nhà ở được công nhận bằng cách cấp Giấy chứng nhận quyền sử dụng đất, quyền sở hữu nhà ở và tài sản khác gắn liền với đất (sau đây gọi chung là Giấy chứng nhận) cho tổ chức, cá nhân có đủ điều kiện và có nhà ở hợp pháp quy định tại Điều 8 của Luật này, trừ trường hợp nhà ở thuộc tài sản công. [S1]

**Đáp án tham chiếu theo corpus:**

Khoản 1 Điều 9 (27/2023/QH15): Tổ chức, cá nhân có đủ điều kiện và có nhà ở hợp pháp quy định tại Điều 8 của Luật này được cơ quan nhà nước có thẩm quyền công nhận quyền sở hữu nhà ở thông qua việc cấp Giấy chứng nhận quyền sử dụng đất, quyền sở hữu nhà ở và tài sản khác gắn liền với đất (sau đây gọi chung là Giấy chứng nhận), trừ trường hợp nhà ở thuộc tài sản công. Nhà ở được ghi nhận quyền sở hữu trong Giấy chứng nhận phải là nhà ở có sẵn. Trình tự, thủ tục cấp Giấy chứng nhận cho chủ sở hữu nhà ở được thực hiện theo quy định của pháp luật về đất đai.

**Nguồn đã kiểm:**

- [S1] 27/2023/QH15, Điều 9, khoản 1; `housing_law_2023_article_9_1__clause_1`. data/raw/Luật nhà ở năm 2024 /luat nhà ơ(08-01-2024).pdf — trang 9

## benchmark50_017 — single_clause

Theo khoản 1 Điều 12 Luật Nhà ở 27/2023/QH15, người trực tiếp đầu tư xây dựng nhà ở xác lập quyền sở hữu vào thời điểm nào?

- Nhãn lịch sử: `answerable`. Gate / kết quả: `answerable` / `needs_human_review`.
- Điểm proxy lịch sử: 100.0/100; request: 1; thời gian staged: 89.2991 giây.
- Input/output token đã được server trả về: 434 / 492.

**Bản nháp được phục vụ:**

Theo khoản 1 Điều 12 Luật Nhà ở 27/2023/QH15, trường hợp người trực tiếp đầu tư xây dựng nhà ở thì thời điểm xác lập quyền sở hữu nhà ở là thời điểm đã hoàn thành việc xây dựng nhà ở theo quy định của pháp luật về xây dựng. [S1]
Căn cứ là văn bản 27/2023/QH15, Điều 12, khoản 1, điểm None, đoạn chữ [0:175] quy định cụ thể thời điểm xác lập quyền sở hữu đối với trường hợp trực tiếp đầu tư. [S1]
Cách áp dụng: Chỉ áp dụng quy định này cho trường hợp "trực tiếp đầu tư xây dựng nhà ở"; thời điểm xác lập quyền sở hữu được xác định là "thời điểm đã hoàn thành việc xây dựng nhà ở theo quy định của pháp luật về xây dựng". [S1]
Giới hạn: Quy định này chỉ áp dụng cho trường hợp trực tiếp đầu tư; không áp dụng cho các trường hợp khác như mua bán, tặng cho, thừa kế hoặc thuê xây dựng theo hợp đồng xây dựng nhà ở. [S1]
Ngoại lệ và điều kiện: Thời điểm "hoàn thành việc xây dựng" phải là thời điểm đáp ứng đủ các yêu cầu theo quy định của pháp luật về xây dựng, không phải là thời điểm hoàn thành vật lý đơn thuần mà phải tuân thủ quy trình pháp lý về hoàn thành xây dựng. [S1]
Trường hợp có điều kiện: Nếu người đầu tư không trực tiếp xây dựng mà thuê đơn vị xây dựng thì không áp dụng quy định này mà phải căn cứ vào các quy định khác về thời điểm xác lập quyền sở hữu trong Luật Nhà ở. [S1]

**Đáp án tham chiếu theo corpus:**

Khoản 1 Điều 12 (27/2023/QH15): Trường hợp trực tiếp đầu tư xây dựng nhà ở thì thời điểm xác lập quyền sở hữu nhà ở là thời điểm đã hoàn thành việc xây dựng nhà ở theo quy định của pháp luật về xây dựng.

**Nguồn đã kiểm:**

- [S1] 27/2023/QH15, Điều 12, khoản 1; `housing_law_2023_article_12_1__clause_1`. data/raw/Luật nhà ở năm 2024 /luat nhà ơ(08-01-2024).pdf — trang 12

## benchmark50_018 — single_clause

Theo khoản 1 Điều 17 Luật Nhà ở 27/2023/QH15, những tổ chức và cá nhân nước ngoài nào thuộc đối tượng được sở hữu nhà ở tại Việt Nam?

- Nhãn lịch sử: `answerable`. Gate / kết quả: `answerable` / `needs_human_review`.
- Điểm proxy lịch sử: 100.0/100; request: 1; thời gian staged: 76.0191 giây.
- Input/output token đã được server trả về: 526 / 406.

**Bản nháp được phục vụ:**

Theo khoản 1 Điều 17 Luật Nhà ở 27/2023/QH15, đối tượng được sở hữu nhà ở tại Việt Nam bao gồm ba nhóm: (1) Tổ chức kinh tế có vốn đầu tư nước ngoài đầu tư xây dựng nhà ở theo dự án tại Việt Nam theo quy định của Luật này và quy định khác của pháp luật có liên quan; (2) Tổ chức kinh tế có vốn đầu tư nước ngoài, chi nhánh, văn phòng đại diện của doanh nghiệp nước ngoài, quỹ đầu tư nước ngoài và chi nhánh ngân hàng nước ngoài đang hoạt động tại Việt Nam (gọi chung là tổ chức nước ngoài); và (3) Cá nhân nước ngoài được phép nhập cảnh vào Việt Nam. [S1]
Cụ thể, nhóm thứ nhất là tổ chức kinh tế có vốn đầu tư nước ngoài thực hiện hoạt động đầu tư xây dựng nhà ở theo dự án tại Việt Nam, nhưng phải tuân thủ quy định của Luật Nhà ở 27/2023/QH15 và các quy định khác của pháp luật có liên quan. [S1]
Nhóm thứ hai bao gồm các tổ chức nước ngoài đang hoạt động tại Việt Nam, bao gồm: tổ chức kinh tế có vốn đầu tư nước ngoài, chi nhánh, văn phòng đại diện của doanh nghiệp nước ngoài, quỹ đầu tư nước ngoài và chi nhánh ngân hàng nước ngoài. [S1]
Nhóm thứ ba là cá nhân nước ngoài, nhưng có điều kiện bắt buộc là phải được phép nhập cảnh vào Việt Nam. [S1]

**Đáp án tham chiếu theo corpus:**

Khoản 1 Điều 17 (27/2023/QH15): Tổ chức, cá nhân nước ngoài được sở hữu nhà ở tại Việt Nam bao gồm: a) Tổ chức kinh tế có vốn đầu tư nước ngoài đầu tư xây dựng nhà ở theo dự án tại Việt Nam theo quy định của Luật này và quy định khác của pháp luật có liên quan; b) Tổ chức kinh tế có vốn đầu tư nước ngoài, chi nhánh, văn phòng đại diện của doanh nghiệp nước ngoài, quỹ đầu tư nước ngoài và chi nhánh ngân hàng nước ngoài đang hoạt động tại Việt Nam (sau đây gọi chung là tổ chức nước ngoài); c) Cá nhân nước ngoài được phép nhập cảnh vào Việt Nam.

**Nguồn đã kiểm:**

- [S1] 27/2023/QH15, Điều 17, khoản 1; `housing_law_2023_article_17_1__clause_1`. data/raw/Luật nhà ở năm 2024 /luat nhà ơ(08-01-2024).pdf — trang 15

## benchmark50_019 — single_clause

Theo khoản 1 Điều 19 Luật Nhà ở 27/2023/QH15, những đối tượng nước ngoài nêu tại khoản này bị giới hạn số căn hộ và số nhà ở riêng lẻ như thế nào?

- Nhãn lịch sử: `answerable`. Gate / kết quả: `answerable` / `retrieval_only`.
- Điểm proxy lịch sử: 30.0/100; request: 1; thời gian staged: 204.7258 giây.
- Input/output token đã được server trả về: 518 / 1024.

**Chưa có bản nháp hợp lệ.** Lý do: detailed_answer_incomplete

**Lỗi từng lượt:** batch_1: response_incomplete

**Đáp án tham chiếu theo corpus:**

Khoản 1 Điều 19 (27/2023/QH15): Tổ chức, cá nhân nước ngoài quy định tại điểm b và điểm c khoản 1 Điều 17 của Luật này chỉ được mua, thuê mua, nhận tặng cho, nhận thừa kế và sở hữu không quá 30% số lượng căn hộ trong một tòa nhà chung cư, nếu là nhà ở riêng lẻ bao gồm nhà biệt thự, nhà ở liền kề thì trên một khu vực có quy mô về dân số tương đương một phường chỉ được mua, thuê mua, nhận tặng cho, nhận thừa kế và sở hữu không quá 250 căn nhà.

**Nguồn đã kiểm:**

- [S1] 27/2023/QH15, Điều 19, khoản 1; `housing_law_2023_article_19_1__clause_1`. data/raw/Luật nhà ở năm 2024 /luat nhà ơ(08-01-2024).pdf — trang 16

## benchmark50_020 — single_clause

Theo khoản 1 Điều 21 Luật Nhà ở 27/2023/QH15, tổ chức kinh tế có vốn đầu tư nước ngoài đầu tư xây dựng nhà ở theo dự án tại Việt Nam thực hiện nghĩa vụ chủ sở hữu nhà ở theo điều nào?

- Nhãn lịch sử: `answerable`. Gate / kết quả: `answerable` / `needs_human_review`.
- Điểm proxy lịch sử: 100.0/100; request: 1; thời gian staged: 43.6836 giây.
- Input/output token đã được server trả về: 452 / 180.

**Bản nháp được phục vụ:**

Theo khoản 1 Điều 21 Luật Nhà ở 27/2023/QH15, tổ chức kinh tế có vốn đầu tư nước ngoài đầu tư xây dựng nhà ở theo dự án tại Việt Nam chỉ thực hiện nghĩa vụ chủ sở hữu nhà ở theo quy định tại Điều 11 của Luật này nếu tổ chức đó là tổ chức kinh tế có vốn đầu tư nước ngoài quy định tại điểm a khoản 1 Điều 17 của Luật này. Nếu tổ chức đó không thuộc đối tượng quy định tại điểm a khoản 1 Điều 17, thì khoản 1 Điều 21 không áp dụng để xác định nghĩa vụ chủ sở hữu của họ theo Điều 11. [S1]

**Đáp án tham chiếu theo corpus:**

Khoản 1 Điều 21 (27/2023/QH15): Tổ chức kinh tế có vốn đầu tư nước ngoài quy định tại điểm a khoản 1 Điều 17 của Luật này có nghĩa vụ của chủ sở hữu nhà ở theo quy định tại Điều 11 của Luật này.

**Nguồn đã kiểm:**

- [S1] 27/2023/QH15, Điều 21, khoản 1; `housing_law_2023_article_21_1__clause_1`. data/raw/Luật nhà ở năm 2024 /luat nhà ơ(08-01-2024).pdf — trang 18

## benchmark50_021 — single_clause

Theo khoản 1 Điều 4 Luật Kinh doanh bất động sản 29/2023/QH15, việc thỏa thuận hợp đồng kinh doanh bất động sản phải tuân thủ những nguyên tắc nào?

- Nhãn lịch sử: `answerable`. Gate / kết quả: `answerable` / `needs_human_review`.
- Điểm proxy lịch sử: 100.0/100; request: 1; thời gian staged: 33.8644 giây.
- Input/output token đã được server trả về: 428 / 135.

**Bản nháp được phục vụ:**

Theo khoản 1 Điều 4 Luật Kinh doanh bất động sản 2023/QH15, việc thỏa thuận hợp đồng kinh doanh bất động sản phải tuân thủ các nguyên tắc: (1) Công khai, minh bạch; (2) Tự do thỏa thuận trên cơ sở tôn trọng quyền và lợi ích hợp pháp của các bên thông qua hợp đồng, không vi phạm điều cấm của luật. [S1] [S1]

**Đáp án tham chiếu theo corpus:**

Khoản 1 Điều 4 (29/2023/QH15): Công khai, minh bạch; tự do thỏa thuận trên cơ sở tôn trọng quyền và lợi ích hợp pháp của các bên thông qua hợp đồng, không vi phạm điều cấm của luật.

**Nguồn đã kiểm:**

- [S1] 29/2023/QH15, Điều 4, khoản 1; `real_estate_law_2023_article_4_1__clause_1`. data/raw/Luật kinh doanh bất động sản.pdf — trang 4

## benchmark50_022 — single_clause

Theo khoản 1 Điều 5 Luật Kinh doanh bất động sản 29/2023/QH15, nhà ở có sẵn và nhà ở hình thành trong tương lai có thuộc loại bất động sản được đưa vào kinh doanh không?

- Nhãn lịch sử: `answerable`. Gate / kết quả: `answerable` / `needs_human_review`.
- Điểm proxy lịch sử: 100.0/100; request: 1; thời gian staged: 31.9035 giây.
- Input/output token đã được server trả về: 408 / 136.

**Bản nháp được phục vụ:**

Theo khoản 1 Điều 5 Luật Kinh doanh bất động sản 2023/QH15, nhà ở có sẵn và nhà ở hình thành trong tương lai thuộc loại bất động sản được đưa vào kinh doanh. Căn cứ là văn bản 29/2023/QH15, Điều 5, khoản 1, điểm None, đoạn chữ [0:53] quy định: '1. Nhà ở có sẵn và nhà ở hình thành trong tương lai.' [S1]

**Đáp án tham chiếu theo corpus:**

Khoản 1 Điều 5 (29/2023/QH15): Nhà ở có sẵn và nhà ở hình thành trong tương lai.

**Nguồn đã kiểm:**

- [S1] 29/2023/QH15, Điều 5, khoản 1; `real_estate_law_2023_article_5_1__clause_1`. data/raw/Luật kinh doanh bất động sản.pdf — trang 4

## benchmark50_023 — single_clause

Theo khoản 1 Điều 7 Luật Kinh doanh bất động sản 29/2023/QH15, Nhà nước khuyến khích đầu tư kinh doanh bất động sản phù hợp với mục tiêu và phạm vi nào?

- Nhãn lịch sử: `answerable`. Gate / kết quả: `answerable` / `needs_human_review`.
- Điểm proxy lịch sử: 100.0/100; request: 1; thời gian staged: 26.9804 giây.
- Input/output token đã được server trả về: 442 / 102.

**Bản nháp được phục vụ:**

Theo khoản 1 Điều 7 Luật Kinh doanh bất động sản 29/2023/QH15, Nhà nước khuyến khích tổ chức, cá nhân thuộc các thành phần kinh tế đầu tư kinh doanh bất động sản phù hợp với mục tiêu phát triển kinh tế - xã hội của đất nước trong từng thời kỳ và từng địa bàn. [S1]

**Đáp án tham chiếu theo corpus:**

Khoản 1 Điều 7 (29/2023/QH15): Nhà nước khuyến khích tổ chức, cá nhân thuộc các thành phần kinh tế đầu tư kinh doanh bất động sản phù hợp với mục tiêu phát triển kinh tế - xã hội của đất nước trong từng thời kỳ và từng địa bàn.

**Nguồn đã kiểm:**

- [S1] 29/2023/QH15, Điều 7, khoản 1; `real_estate_law_2023_article_7_1__clause_1`. data/raw/Luật kinh doanh bất động sản.pdf — trang 7

## benchmark50_024 — single_clause

Theo khoản 1 Điều 15 Luật Kinh doanh bất động sản 29/2023/QH15, những nhóm đối tượng nào được mua, thuê, thuê mua nhà ở hoặc công trình để sử dụng, kinh doanh?

- Nhãn lịch sử: `answerable`. Gate / kết quả: `answerable` / `needs_human_review`.
- Điểm proxy lịch sử: 100.0/100; request: 1; thời gian staged: 45.3585 giây.
- Input/output token đã được server trả về: 480 / 182.

**Bản nháp được phục vụ:**

Theo khoản 1 Điều 15 Luật Kinh doanh bất động sản 2023/QH15, các nhóm đối tượng được mua, thuê, thuê mua nhà ở hoặc công trình để sử dụng, kinh doanh bao gồm: (1) Tổ chức, cá nhân trong nước; (2) Người Việt Nam định cư ở nước ngoài là công dân Việt Nam; (3) Tổ chức kinh tế có vốn đầu tư nước ngoài quy định tại khoản 5 Điều 10 của Luật này. Các đối tượng này được phép thực hiện các giao dịch mua, thuê, thuê mua đối với nhà ở, công trình xây dựng và phần diện tích sàn xây dựng trong công trình xây dựng. [S1]

**Đáp án tham chiếu theo corpus:**

Khoản 1 Điều 15 (29/2023/QH15): Tổ chức, cá nhân trong nước, người Việt Nam định cư ở nước ngoài là công dân Việt Nam, tổ chức kinh tế có vốn đầu tư nước ngoài quy định tại khoản 5 Điều 10 của Luật này được mua, thuê, thuê mua nhà ở, công trình xây dựng, phần diện tích sàn xây dựng trong công trình xây dựng để sử dụng, kinh doanh.

**Nguồn đã kiểm:**

- [S1] 29/2023/QH15, Điều 15, khoản 1; `real_estate_law_2023_article_15_1__clause_1`. data/raw/Luật kinh doanh bất động sản.pdf — trang 14

## benchmark50_025 — single_clause

Theo khoản 1 Điều 23 Luật Kinh doanh bất động sản 29/2023/QH15, chủ đầu tư có quyền kinh doanh những sản phẩm hình thành trong tương lai nào và bằng hình thức nào?

- Nhãn lịch sử: `answerable`. Gate / kết quả: `answerable` / `needs_human_review`.
- Điểm proxy lịch sử: 100.0/100; request: 1; thời gian staged: 28.2265 giây.
- Input/output token đã được server trả về: 451 / 109.

**Bản nháp được phục vụ:**

Theo khoản 1 Điều 23 Luật Kinh doanh bất động sản 29/2023/QH15, chủ đầu tư dự án bất động sản có quyền bán, cho thuê mua nhà ở, công trình xây dựng, phần diện tích sàn xây dựng trong công trình xây dựng hình thành trong tương lai trong dự án bất động sản theo quy định của Luật này. [S1]

**Đáp án tham chiếu theo corpus:**

Khoản 1 Điều 23 (29/2023/QH15): Chủ đầu tư dự án bất động sản có quyền bán, cho thuê mua nhà ở, công trình xây dựng, phần diện tích sàn xây dựng trong công trình xây dựng hình thành trong tương lai trong dự án bất động sản theo quy định của Luật này.

**Nguồn đã kiểm:**

- [S1] 29/2023/QH15, Điều 23, khoản 1; `real_estate_law_2023_article_23_1__clause_1`. data/raw/Luật kinh doanh bất động sản.pdf — trang 25

## benchmark50_026 — single_clause

Theo khoản 1 Điều 25 Luật Kinh doanh bất động sản 29/2023/QH15, thanh toán lần đầu và tổng số tiền trước bàn giao nhà hình thành trong tương lai bị giới hạn thế nào, kể cả trường hợp bên bán là tổ chức có vốn đầu tư nước ngoài?

- Nhãn lịch sử: `answerable`. Gate / kết quả: `answerable` / `needs_human_review`.
- Điểm proxy lịch sử: 80.0/100; request: 1; thời gian staged: 37.3918 giây.
- Input/output token đã được server trả về: 575 / 132.

**Bản nháp được phục vụ:**

Theo khoản 1 Điều 25 Luật Kinh doanh bất động sản 29/2023/QH15, việc thanh toán lần đầu trong mua bán nhà ở, công trình xây dựng hoặc phần diện tích sàn xây dựng hình thành trong tương lai không quá 30% giá trị hợp đồng (bao gồm cả tiền đặt cọc). [S1]

**Đáp án tham chiếu theo corpus:**

Khoản 1 Điều 25 (29/2023/QH15): Việc thanh toán trong mua bán nhà ở, công trình xây dựng, phần diện tích sàn xây dựng trong công trình xây dựng hình thành trong tương lai được thực hiện nhiều lần, lần đầu không quá 30% giá trị hợp đồng bao gồm cả tiền đặt cọc, những lần tiếp theo phải phù hợp với tiến độ xây dựng nhưng tổng số không quá 70% giá trị hợp đồng khi chưa bàn giao nhà ở, công trình xây dựng, phần diện tích sàn xây dựng trong công trình xây dựng cho bên mua; trường hợp bên bán là tổ chức kinh tế có vốn đầu tư nước ngoài quy định tại khoản 4 Điều 10 của Luật này thì tổng số không quá 50% giá trị hợp đồng.

**Nguồn đã kiểm:**

- [S1] 29/2023/QH15, Điều 25, khoản 1; `real_estate_law_2023_article_25_1__clause_1`. data/raw/Luật kinh doanh bất động sản.pdf — trang 28

## benchmark50_027 — single_clause

Theo khoản 1 Điều 27 Luật Kinh doanh bất động sản 29/2023/QH15, việc bàn giao nhà ở hình thành trong tương lai được thực hiện theo lĩnh vực pháp luật nào?

- Nhãn lịch sử: `answerable`. Gate / kết quả: `answerable` / `needs_human_review`.
- Điểm proxy lịch sử: 100.0/100; request: 1; thời gian staged: 20.8379 giây.
- Input/output token đã được server trả về: 409 / 80.

**Bản nháp được phục vụ:**

Theo khoản 1 Điều 27 Luật Kinh doanh bất động sản 29/2023/QH15, việc bàn giao nhà ở hình thành trong tương lai được thực hiện theo quy định của pháp luật về nhà ở. [S1]

**Đáp án tham chiếu theo corpus:**

Khoản 1 Điều 27 (29/2023/QH15): Việc bàn giao nhà ở thực hiện theo quy định của pháp luật về nhà ở.

**Nguồn đã kiểm:**

- [S1] 29/2023/QH15, Điều 27, khoản 1; `real_estate_law_2023_article_27_1__clause_1`. data/raw/Luật kinh doanh bất động sản.pdf — trang 31

## benchmark50_028 — single_clause

Theo khoản 1 Điều 46 Luật Kinh doanh bất động sản 29/2023/QH15, hợp đồng mua bán, thuê, thuê mua nhà ở hoặc công trình xây dựng phải có những nội dung chính nào?

- Nhãn lịch sử: `answerable`. Gate / kết quả: `answerable` / `needs_human_review`.
- Điểm proxy lịch sử: 100.0/100; request: 1; thời gian staged: 61.1628 giây.
- Input/output token đã được server trả về: 600 / 244.

**Bản nháp được phục vụ:**

Theo khoản 1 Điều 46 Luật Kinh doanh bất động sản 29/2023/QH15, hợp đồng mua bán, thuê, thuê mua nhà ở hoặc công trình xây dựng phải có các nội dung chính sau: a) Tên, địa chỉ của các bên; b) Các thông tin về bất động sản; c) Giá bán, cho thuê, cho thuê mua; d) Phương thức và thời hạn thanh toán; đ) Bảo lãnh của ngân hàng bảo lãnh cho nghĩa vụ tài chính của chủ đầu tư đối với trường hợp bán nhà ở hình thành trong tương lai; e) Thời hạn giao, nhận bất động sản và hồ sơ kèm theo; g) Bảo hành; h) Quyền, nghĩa vụ của các bên; i) Trách nhiệm do vi phạm hợp đồng; k) Phạt vi phạm hợp đồng; l) Các trường hợp chấm dứt, hủy bỏ hợp đồng và biện pháp xử lý; m) Phương thức giải quyết tranh chấp; n) Thời điểm có hiệu lực của hợp đồng. [S1]

**Đáp án tham chiếu theo corpus:**

Khoản 1 Điều 46 (29/2023/QH15): Hợp đồng mua bán, thuê, thuê mua nhà ở, công trình xây dựng phải có các nội dung chính sau đây: a) Tên, địa chỉ của các bên; b) Các thông tin về bất động sản; c) Giá bán, cho thuê, cho thuê mua; d) Phương thức và thời hạn thanh toán; đ) Bảo lãnh của ngân hàng bảo lãnh cho nghĩa vụ tài chính của chủ đầu tư đối với trường hợp bán nhà ở hình thành trong tương lai; e) Thời hạn giao, nhận bất động sản và hồ sơ kèm theo; g) Bảo hành; h) Quyền, nghĩa vụ của các bên; i) Trách nhiệm do vi phạm hợp đồng; k) Phạt vi phạm hợp đồng; l) Các trường hợp chấm dứt, hủy bỏ hợp đồng và biện pháp xử lý; m) Phương thức giải quyết tranh chấp; n) Thời điểm có hiệu lực của hợp đồng.

**Nguồn đã kiểm:**

- [S1] 29/2023/QH15, Điều 46, khoản 1; `real_estate_law_2023_article_46_1__clause_1`. data/raw/Luật kinh doanh bất động sản.pdf — trang 46

## benchmark50_029 — single_clause

Theo khoản 1 Điều 55 Nghị định 101/2024/NĐ-CP, dịch vụ công trực tuyến về đất đai được thực hiện qua những cổng dịch vụ công nào?

- Nhãn lịch sử: `answerable`. Gate / kết quả: `answerable` / `needs_human_review`.
- Điểm proxy lịch sử: 100.0/100; request: 1; thời gian staged: 38.9416 giây.
- Input/output token đã được server trả về: 430 / 165.

**Bản nháp được phục vụ:**

Theo khoản 1 Điều 55 Nghị định 101/2024/NĐ-CP, dịch vụ công trực tuyến về đất đai được thực hiện qua ba cổng dịch vụ công cụ thể là: (1) Cổng dịch vụ công Quốc gia; (2) Cổng dịch vụ công Bộ Tài nguyên và Môi trường; và (3) Cổng dịch vụ công của tỉnh. Quy định này áp dụng cho toàn bộ dịch vụ công trực tuyến thuộc lĩnh vực đất đai, không phân biệt đối tượng người dân hay tổ chức, trừ các trường hợp có quy định đặc thù khác tại các khoản, điểm khác của văn bản này. [S1]

**Đáp án tham chiếu theo corpus:**

Khoản 1 Điều 55 (101/2024/NĐ-CP): Dịch vụ công trực tuyến về đất đai được thực hiện qua Cổng dịch vụ công Quốc gia, Cổng dịch vụ công Bộ Tài nguyên và Môi trường và Cổng dịch vụ công của tỉnh.

**Nguồn đã kiểm:**

- [S1] 101/2024/NĐ-CP, Điều 55, khoản 1; `decree_101_2024_article_55_1__clause_1`. data/raw/nghị định 101:2024:NĐ-CP.pdf — trang 80

## benchmark50_030 — single_clause

Theo khoản 1 Điều 60 Nghị định 101/2024/NĐ-CP, người yêu cầu cung cấp thông tin đất đai trực tiếp dùng mẫu nào, gửi cho ai và phải sử dụng dữ liệu đúng mục đích ra sao?

- Nhãn lịch sử: `answerable`. Gate / kết quả: `answerable` / `needs_human_review`.
- Điểm proxy lịch sử: 100.0/100; request: 1; thời gian staged: 54.2166 giây.
- Input/output token đã được server trả về: 521 / 223.

**Bản nháp được phục vụ:**

Theo khoản 1 Điều 60 Nghị định 101/2024/NĐ-CP, người yêu cầu cung cấp thông tin đất đai trực tiếp phải nộp phiếu yêu cầu theo Mẫu số 13/ĐK ban hành kèm theo Nghị định này hoặc gửi văn bản yêu cầu cho cơ quan cung cấp thông tin, dữ liệu đất đai hoặc hợp đồng. [S1]
Thông tin, dữ liệu đất đai chỉ được sử dụng đúng mục đích như đã ghi trong phiếu yêu cầu cung cấp thông tin hoặc văn bản yêu cầu hoặc hợp đồng và không được cung cấp để sử dụng vào mục đích khác. [S1]

**Đáp án tham chiếu theo corpus:**

Khoản 1 Điều 60 (101/2024/NĐ-CP): Tổ chức, cá nhân có nhu cầu khai thác thông tin, dữ liệu đất đai theo hình thức trực tiếp nộp phiếu yêu cầu theo Mẫu số 13/ĐK ban hành kèm theo Nghị định này hoặc gửi văn bản yêu cầu cho cơ quan cung cấp thông tin, dữ liệu đất đai hoặc hợp đồng. Thông tin, dữ liệu đất đai chỉ được sử dụng đúng mục đích như đã ghi trong phiếu yêu cầu cung cấp thông tin hoặc văn bản yêu cầu hoặc hợp đồng và không được cung cấp để sử dụng vào mục đích khác.

**Nguồn đã kiểm:**

- [S1] 101/2024/NĐ-CP, Điều 60, khoản 1; `decree_101_2024_article_60_1__clause_1`. data/raw/nghị định 101:2024:NĐ-CP.pdf — trang 82

## benchmark50_031 — single_clause

Theo khoản 1 Điều 61 Nghị định 101/2024/NĐ-CP, thông tin đất đai thuộc bí mật nhà nước được xử lý thế nào và khi được giải mật thì quyền tiếp cận ra sao?

- Nhãn lịch sử: `answerable`. Gate / kết quả: `answerable` / `needs_human_review`.
- Điểm proxy lịch sử: 100.0/100; request: 1; thời gian staged: 30.3418 giây.
- Input/output token đã được server trả về: 458 / 114.

**Bản nháp được phục vụ:**

Theo khoản 1 Điều 61 Nghị định 101/2024/NĐ-CP, thông tin, dữ liệu đất đai thuộc bí mật nhà nước được xử lý theo quy định của pháp luật. Khi thông tin này được giải mật, công dân được tiếp cận theo quy định của pháp luật về tiếp cận thông tin và theo quy định của Nghị định này. [S1]

**Đáp án tham chiếu theo corpus:**

Khoản 1 Điều 61 (101/2024/NĐ-CP): Thông tin, dữ liệu đất đai thuộc bí mật nhà nước theo quy định của pháp luật. Khi thông tin thuộc bí mật nhà nước được giải mật thì công dân được tiếp cận theo quy định của pháp luật về tiếp cận thông tin và quy định của Nghị định này.

**Nguồn đã kiểm:**

- [S1] 101/2024/NĐ-CP, Điều 61, khoản 1; `decree_101_2024_article_61_1__clause_1`. data/raw/nghị định 101:2024:NĐ-CP.pdf — trang 84

## benchmark50_032 — single_clause

Theo khoản 1 Điều 27 Nghị định 96/2024/NĐ-CP, người có nhu cầu cấp chứng chỉ môi giới bất động sản có thể đăng ký thi sát hạch ở phạm vi nào?

- Nhãn lịch sử: `answerable`. Gate / kết quả: `answerable` / `needs_human_review`.
- Điểm proxy lịch sử: 100.0/100; request: 1; thời gian staged: 20.7224 giây.
- Input/output token đã được server trả về: 414 / 76.

**Bản nháp được phục vụ:**

Theo khoản 1 Điều 27 Nghị định 96/2024/NĐ-CP, người có nhu cầu cấp chứng chỉ môi giới bất động sản được đăng ký dự thi sát hạch trên phạm vi toàn quốc. [S1]

**Đáp án tham chiếu theo corpus:**

Khoản 1 Điều 27 (96/2024/NĐ-CP): Người có nhu cầu cấp chứng chỉ được đăng ký dự thi sát hạch trên phạm vi toàn quốc.

**Nguồn đã kiểm:**

- [S1] 96/2024/NĐ-CP, Điều 27, khoản 1; `decree_96_2024_article_27_1__clause_1`. data/raw/nghị định 96:2024:NĐ-CP.pdf — trang 23

## benchmark50_033 — single_clause

Theo khoản 1 Điều 28 Nghị định 96/2024/NĐ-CP, bài thi kiến thức cơ sở và kiến thức chuyên môn phải đạt số điểm tối thiểu nào để đạt yêu cầu?

- Nhãn lịch sử: `answerable`. Gate / kết quả: `answerable` / `needs_human_review`.
- Điểm proxy lịch sử: 100.0/100; request: 1; thời gian staged: 46.9878 giây.
- Input/output token đã được server trả về: 460 / 189.

**Bản nháp được phục vụ:**

Theo khoản 1 Điều 28 Nghị định 96/2024/NĐ-CP, để đạt yêu cầu, người tham dự phải đáp ứng đồng thời hai điều kiện: (1) Bài thi phần kiến thức cơ sở đạt từ 70 điểm trở lên trên thang điểm 100; và (2) Bài thi phần kiến thức chuyên môn đạt từ 70 điểm trở lên trên thang điểm 100. Nếu không đạt đủ cả hai mức điểm này thì không được coi là đạt yêu cầu. [S1] [S1] [S1]

**Đáp án tham chiếu theo corpus:**

Khoản 1 Điều 28 (96/2024/NĐ-CP): Bài thi đạt yêu cầu là bài thi có kết quả như sau: a) Bài thi phần kiến thức cơ sở đạt từ 70 điểm trở lên (thang điểm 100); b) Bài thi phần kiến thức chuyên môn đạt từ 70 điểm trở lên (thang điểm 100).

**Nguồn đã kiểm:**

- [S1] 96/2024/NĐ-CP, Điều 28, khoản 1; `decree_96_2024_article_28_1__clause_1`. data/raw/nghị định 96:2024:NĐ-CP.pdf — trang 23

## benchmark50_034 — single_clause

Theo khoản 1 Điều 31 Nghị định 96/2024/NĐ-CP, người dự thi phải đáp ứng điều kiện về kết quả sát hạch và hồ sơ nào để được cấp chứng chỉ?

- Nhãn lịch sử: `answerable`. Gate / kết quả: `answerable` / `needs_human_review`.
- Điểm proxy lịch sử: 100.0/100; request: 1; thời gian staged: 32.6053 giây.
- Input/output token đã được server trả về: 433 / 134.

**Bản nháp được phục vụ:**

Theo khoản 1 Điều 31 Nghị định 96/2024/NĐ-CP, người dự thi được cấp chứng chỉ khi đồng thời đáp ứng hai điều kiện: (1) Đạt điểm thi theo quy định tại Điều 28 của Nghị định này; và (2) Có đủ hồ sơ theo quy định tại Điều 26 của Nghị định này. Việc đáp ứng cả hai yếu tố này là điều kiện bắt buộc để được cấp chứng chỉ. [S1]

**Đáp án tham chiếu theo corpus:**

Khoản 1 Điều 31 (96/2024/NĐ-CP): Người dự thi sát hạch đạt điểm thi theo quy định tại Điều 28 và có đủ hồ sơ theo quy định tại Điều 26 của Nghị định này thì được cấp chứng chỉ.

**Nguồn đã kiểm:**

- [S1] 96/2024/NĐ-CP, Điều 31, khoản 1; `decree_96_2024_article_31_1__clause_1`. data/raw/nghị định 96:2024:NĐ-CP.pdf — trang 24

## benchmark50_035 — single_clause

Theo khoản 1 Điều 32 Nghị định 96/2024/NĐ-CP, người có chứng chỉ môi giới bất động sản đã hết hạn có được tiếp tục hành nghề không?

- Nhãn lịch sử: `answerable`. Gate / kết quả: `answerable` / `needs_human_review`.
- Điểm proxy lịch sử: 100.0/100; request: 1; thời gian staged: 23.2058 giây.
- Input/output token đã được server trả về: 410 / 115.

**Bản nháp được phục vụ:**

Theo khoản 1 Điều 32 Nghị định 96/2024/NĐ-CP, người có chứng chỉ môi giới bất động sản đã hết hạn không được phép tiếp tục hành nghề. Căn cứ là quy định tại khoản 1 Điều 32 của Nghị định này, theo đó người có chứng chỉ đã hết hạn bị cấm tiếp tục hoạt động trong lĩnh vực môi giới bất động sản. [S1]

**Đáp án tham chiếu theo corpus:**

Khoản 1 Điều 32 (96/2024/NĐ-CP): Người có chứng chỉ đã hết hạn không được phép tiếp tục hành nghề môi giới bất động sản.

**Nguồn đã kiểm:**

- [S1] 96/2024/NĐ-CP, Điều 32, khoản 1; `decree_96_2024_article_32_1__clause_1`. data/raw/nghị định 96:2024:NĐ-CP.pdf — trang 25

## benchmark50_036 — multi_evidence

Đối chiếu khoản 1 Điều 9 và khoản 1 Điều 26 Luật Đất đai 31/2024/QH15, những nhóm đất nào được phân loại và khi nào người sử dụng đất có quyền được cấp Giấy chứng nhận?

- Nhãn lịch sử: `answerable`. Gate / kết quả: `answerable` / `needs_human_review`.
- Điểm proxy lịch sử: 100.0/100; request: 1; thời gian staged: 110.9281 giây.
- Input/output token đã được server trả về: 567 / 555.

**Bản nháp được phục vụ:**

Theo khoản 1 Điều 9 Luật Đất đai 31/2024/QH15, đất đai được phân loại thành ba nhóm: nhóm đất nông nghiệp, nhóm đất phi nông nghiệp và nhóm đất chưa sử dụng. Việc phân loại này căn cứ vào mục đích sử dụng của đất. [S1]
Theo khoản 1 Điều 26 Luật Đất đai 31/2024/QH15, người sử dụng đất được cấp Giấy chứng nhận quyền sử dụng đất, quyền sở hữu tài sản gắn liền với đất khi có đủ điều kiện theo quy định của pháp luật về đất đai. [S2]
Việc áp dụng quy định trên có giới hạn: Nhóm đất được phân loại cụ thể là nông nghiệp, phi nông nghiệp và chưa sử dụng (khoản 1 Điều 9); Quyền được cấp giấy chứng nhận chỉ phát sinh khi người sử dụng đất đáp ứng đầy đủ các điều kiện do pháp luật quy định (khoản 1 Điều 26), không tự động cấp ngay khi có đất mà phải thỏa mãn điều kiện pháp luật. [S1]
Cần lưu ý rằng khoản 1 Điều 26 nêu điều kiện chung là "theo quy định của pháp luật về đất đai", do đó việc xác định thời điểm cụ thể để cấp giấy chứng nhận cho từng nhóm đất (nông nghiệp, phi nông nghiệp, chưa sử dụng) phải đối chiếu với các điều kiện chi tiết được quy định tại các khoản khác của Luật Đất đai 31/2024/QH15 và các văn bản hướng dẫn thi hành, không chỉ dựa trên bản thân khoản 1 Điều 26. [S2]
Không có ngoại lệ hay trường hợp đặc biệt nào được ghi nhận trong hai đoạn trích dẫn này để thay đổi quy định về phân loại đất hay điều kiện cấp giấy chứng nhận; các trường hợp khác phải căn cứ vào quy định pháp luật hiện hành. [S1] [S2]

**Đáp án tham chiếu theo corpus:**

Khoản 1 Điều 9 (31/2024/QH15): Căn cứ vào mục đích sử dụng, đất đai được phân loại bao gồm nhóm đất nông nghiệp, nhóm đất phi nông nghiệp, nhóm đất chưa sử dụng.
Khoản 1 Điều 26 (31/2024/QH15): Được cấp Giấy chứng nhận quyền sử dụng đất, quyền sở hữu tài sản gắn liền với đất khi có đủ điều kiện theo quy định của pháp luật về đất đai.

**Nguồn đã kiểm:**

- [S1] 31/2024/QH15, Điều 9, khoản 1; `land_law_2024_article_9_1__clause_1`. data/raw/luật đất đai năm 2024/Luật đất đai 2024.pdf — trang 10
- [S2] 31/2024/QH15, Điều 26, khoản 1; `land_law_2024_article_26_1__clause_1`. data/raw/luật đất đai năm 2024/Luật đất đai 2024.pdf — trang 21

## benchmark50_037 — multi_evidence

Đối chiếu khoản 1 Điều 12 và khoản 1 Điều 19 Luật Nhà ở 27/2023/QH15, thời điểm xác lập quyền sở hữu khi tự xây dựng nhà ở khác với giới hạn số lượng nhà của đối tượng nước ngoài như thế nào?

- Nhãn lịch sử: `answerable`. Gate / kết quả: `answerable` / `partial_review`.
- Điểm proxy lịch sử: 70.0/100; request: 1; thời gian staged: 66.9333 giây.
- Input/output token đã được server trả về: 674 / 272.

**Chỉ có các phần sau; chưa có câu trả lời đầy đủ:**

Theo khoản 1 Điều 12 Luật Nhà ở 27/2023/QH15, thời điểm xác lập quyền sở hữu nhà ở đối với trường hợp trực tiếp đầu tư xây dựng là thời điểm đã hoàn thành việc xây dựng nhà ở theo quy định của pháp luật về xây dựng. Tuy nhiên, đối với tổ chức, cá nhân nước ngoài quy định tại điểm b và điểm c khoản 1 Điều 17 của Luật này, việc sở hữu nhà ở bị giới hạn về số lượng: nếu là nhà ở riêng lẻ (bao gồm nhà biệt thự, nhà ở liền kề) thì trên một khu vực có quy mô dân số tương đương một phường chỉ được sở hữu không quá 250 căn nhà; nếu là căn hộ trong tòa nhà chung cư thì chỉ được sở hữu không quá 30% số lượng căn hộ trong một tòa nhà. Do đó, thời điểm xác lập quyền sở hữu (theo khoản 1 Điều 12) vẫn là thời điểm hoàn thành xây dựng, nhưng đối tượng nước ngoài chỉ được áp dụng quyền sở hữu đó trong giới hạn số lượng nhà cụ thể nêu trên. [S1]

**Đáp án tham chiếu theo corpus:**

Khoản 1 Điều 12 (27/2023/QH15): Trường hợp trực tiếp đầu tư xây dựng nhà ở thì thời điểm xác lập quyền sở hữu nhà ở là thời điểm đã hoàn thành việc xây dựng nhà ở theo quy định của pháp luật về xây dựng.
Khoản 1 Điều 19 (27/2023/QH15): Tổ chức, cá nhân nước ngoài quy định tại điểm b và điểm c khoản 1 Điều 17 của Luật này chỉ được mua, thuê mua, nhận tặng cho, nhận thừa kế và sở hữu không quá 30% số lượng căn hộ trong một tòa nhà chung cư, nếu là nhà ở riêng lẻ bao gồm nhà biệt thự, nhà ở liền kề thì trên một khu vực có quy mô về dân số tương đương một phường chỉ được mua, thuê mua, nhận tặng cho, nhận thừa kế và sở hữu không quá 250 căn nhà.

**Nguồn đã kiểm:**

- [S1] 27/2023/QH15, Điều 12, khoản 1; `housing_law_2023_article_12_1__clause_1`. data/raw/Luật nhà ở năm 2024 /luat nhà ơ(08-01-2024).pdf — trang 12
- [S2] 27/2023/QH15, Điều 19, khoản 1; `housing_law_2023_article_19_1__clause_1`. data/raw/Luật nhà ở năm 2024 /luat nhà ơ(08-01-2024).pdf — trang 16

## benchmark50_038 — multi_evidence

Đối chiếu khoản 1 Điều 25 và khoản 1 Điều 46 Luật Kinh doanh bất động sản 29/2023/QH15, giới hạn thanh toán nhà hình thành trong tương lai và các nội dung chính của hợp đồng phải được xác định ra sao?

- Nhãn lịch sử: `answerable`. Gate / kết quả: `answerable` / `needs_human_review`.
- Điểm proxy lịch sử: 100.0/100; request: 1; thời gian staged: 101.6152 giây.
- Input/output token đã được server trả về: 871 / 442.

**Bản nháp được phục vụ:**

Theo khoản 1 Điều 25 Luật Kinh doanh bất động sản 29/2023/QH15, việc thanh toán trong mua bán nhà ở, công trình xây dựng hoặc phần diện tích sàn xây dựng trong công trình hình thành trong tương lai được thực hiện nhiều lần. Lần đầu thanh toán không quá 30% giá trị hợp đồng (bao gồm tiền đặt cọc). Các lần tiếp theo phải phù hợp với tiến độ xây dựng, nhưng tổng số tiền thanh toán khi chưa bàn giao cho bên mua không quá 70% giá trị hợp đồng. Tuy nhiên, nếu bên bán là tổ chức kinh tế có vốn đầu tư nước ngoài thì tổng số thanh toán khi chưa bàn giao không quá 50% giá trị hợp đồng. [S1]
Theo khoản 1 Điều 46 Luật Kinh doanh bất động sản 29/2023/QH15, hợp đồng mua bán, thuê, thuê mua nhà ở, công trình xây dựng phải có các nội dung chính bao gồm: (a) Tên, địa chỉ các bên; (b) Thông tin về bất động sản; (c) Giá bán, cho thuê, cho thuê mua; (d) Phương thức và thời hạn thanh toán; (đ) Bảo lãnh của ngân hàng bảo lãnh cho nghĩa vụ tài chính của chủ đầu tư đối với trường hợp bán nhà ở hình thành trong tương lai; (e) Thời hạn giao, nhận và hồ sơ kèm theo; (g) Bảo hành; (h) Quyền, nghĩa vụ của các bên; (i) Trách nhiệm do vi phạm hợp đồng; (k) Phạt vi phạm hợp đồng; (l) Các trường hợp chấm dứt, hủy bỏ hợp đồng và biện pháp xử lý; (m) Phương thức giải quyết tranh chấp; (n) Thời điểm có hiệu lực của hợp đồng. [S2]

**Đáp án tham chiếu theo corpus:**

Khoản 1 Điều 25 (29/2023/QH15): Việc thanh toán trong mua bán nhà ở, công trình xây dựng, phần diện tích sàn xây dựng trong công trình xây dựng hình thành trong tương lai được thực hiện nhiều lần, lần đầu không quá 30% giá trị hợp đồng bao gồm cả tiền đặt cọc, những lần tiếp theo phải phù hợp với tiến độ xây dựng nhưng tổng số không quá 70% giá trị hợp đồng khi chưa bàn giao nhà ở, công trình xây dựng, phần diện tích sàn xây dựng trong công trình xây dựng cho bên mua; trường hợp bên bán là tổ chức kinh tế có vốn đầu tư nước ngoài quy định tại khoản 4 Điều 10 của Luật này thì tổng số không quá 50% giá trị hợp đồng.
Khoản 1 Điều 46 (29/2023/QH15): Hợp đồng mua bán, thuê, thuê mua nhà ở, công trình xây dựng phải có các nội dung chính sau đây: a) Tên, địa chỉ của các bên; b) Các thông tin về bất động sản; c) Giá bán, cho thuê, cho thuê mua; d) Phương thức và thời hạn thanh toán; đ) Bảo lãnh của ngân hàng bảo lãnh cho nghĩa vụ tài chính của chủ đầu tư đối với trường hợp bán nhà ở hình thành trong tương lai; e) Thời hạn giao, nhận bất động sản và hồ sơ kèm theo; g) Bảo hành; h) Quyền, nghĩa vụ của các bên; i) Trách nhiệm do vi phạm hợp đồng; k) Phạt vi phạm hợp đồng; l) Các trường hợp chấm dứt, hủy bỏ hợp đồng và biện pháp xử lý; m) Phương thức giải quyết tranh chấp; n) Thời điểm có hiệu lực của hợp đồng.

**Nguồn đã kiểm:**

- [S1] 29/2023/QH15, Điều 25, khoản 1; `real_estate_law_2023_article_25_1__clause_1`. data/raw/Luật kinh doanh bất động sản.pdf — trang 28
- [S2] 29/2023/QH15, Điều 46, khoản 1; `real_estate_law_2023_article_46_1__clause_1`. data/raw/Luật kinh doanh bất động sản.pdf — trang 46

## benchmark50_039 — multi_evidence

Đối chiếu khoản 1 Điều 55 và khoản 1 Điều 60 Nghị định 101/2024/NĐ-CP, dịch vụ trực tuyến về đất đai được thực hiện qua đâu và yêu cầu cung cấp dữ liệu theo hình thức trực tiếp phải làm thế nào?

- Nhãn lịch sử: `answerable`. Gate / kết quả: `answerable` / `partial_review`.
- Điểm proxy lịch sử: 50.0/100; request: 1; thời gian staged: 35.745 giây.
- Input/output token đã được server trả về: 668 / 94.

**Chỉ có các phần sau; chưa có câu trả lời đầy đủ:**

Theo khoản 1 Điều 55 Nghị định 101/2024/NĐ-CP, dịch vụ công trực tuyến về đất đai được thực hiện qua Cổng dịch vụ công Quốc gia, Cổng dịch vụ công Bộ Tài nguyên và Môi trường và Cổng dịch vụ công của tỉnh. [S1]

**Đáp án tham chiếu theo corpus:**

Khoản 1 Điều 55 (101/2024/NĐ-CP): Dịch vụ công trực tuyến về đất đai được thực hiện qua Cổng dịch vụ công Quốc gia, Cổng dịch vụ công Bộ Tài nguyên và Môi trường và Cổng dịch vụ công của tỉnh.
Khoản 1 Điều 60 (101/2024/NĐ-CP): Tổ chức, cá nhân có nhu cầu khai thác thông tin, dữ liệu đất đai theo hình thức trực tiếp nộp phiếu yêu cầu theo Mẫu số 13/ĐK ban hành kèm theo Nghị định này hoặc gửi văn bản yêu cầu cho cơ quan cung cấp thông tin, dữ liệu đất đai hoặc hợp đồng. Thông tin, dữ liệu đất đai chỉ được sử dụng đúng mục đích như đã ghi trong phiếu yêu cầu cung cấp thông tin hoặc văn bản yêu cầu hoặc hợp đồng và không được cung cấp để sử dụng vào mục đích khác.

**Nguồn đã kiểm:**

- [S1] 101/2024/NĐ-CP, Điều 55, khoản 1; `decree_101_2024_article_55_1__clause_1`. data/raw/nghị định 101:2024:NĐ-CP.pdf — trang 80
- [S2] 101/2024/NĐ-CP, Điều 60, khoản 1; `decree_101_2024_article_60_1__clause_1`. data/raw/nghị định 101:2024:NĐ-CP.pdf — trang 82

## benchmark50_040 — multi_evidence

Đối chiếu khoản 1 Điều 28 và khoản 1 Điều 32 Nghị định 96/2024/NĐ-CP, điểm thi tối thiểu của người xin chứng chỉ môi giới và quyền hành nghề sau khi chứng chỉ hết hạn được quy định thế nào?

- Nhãn lịch sử: `answerable`. Gate / kết quả: `answerable` / `needs_human_review`.
- Điểm proxy lịch sử: 100.0/100; request: 1; thời gian staged: 63.1845 giây.
- Input/output token đã được server trả về: 592 / 273.

**Bản nháp được phục vụ:**

Theo khoản 1 Điều 28 Nghị định 96/2024/NĐ-CP, bài thi đạt yêu cầu để xin chứng chỉ môi giới phải có kết quả như sau: (a) Bài thi phần kiến thức cơ sở đạt từ 70 điểm trở lên (thang điểm 100); (b) Bài thi phần kiến thức chuyên môn đạt từ 70 điểm trở lên (thang điểm 100). [S1] [S1] [S1]
Theo khoản 1 Điều 32 Nghị định 96/2024/NĐ-CP, người có chứng chỉ đã hết hạn không được phép tiếp tục hành nghề môi giới bất động sản. Quy định này áp dụng cho tất cả các trường hợp chứng chỉ hết hạn, không phân biệt lý do hết hạn hay thời gian hết hạn. [S2]

**Đáp án tham chiếu theo corpus:**

Khoản 1 Điều 28 (96/2024/NĐ-CP): Bài thi đạt yêu cầu là bài thi có kết quả như sau: a) Bài thi phần kiến thức cơ sở đạt từ 70 điểm trở lên (thang điểm 100); b) Bài thi phần kiến thức chuyên môn đạt từ 70 điểm trở lên (thang điểm 100).
Khoản 1 Điều 32 (96/2024/NĐ-CP): Người có chứng chỉ đã hết hạn không được phép tiếp tục hành nghề môi giới bất động sản.

**Nguồn đã kiểm:**

- [S1] 96/2024/NĐ-CP, Điều 28, khoản 1; `decree_96_2024_article_28_1__clause_1`. data/raw/nghị định 96:2024:NĐ-CP.pdf — trang 23
- [S2] 96/2024/NĐ-CP, Điều 32, khoản 1; `decree_96_2024_article_32_1__clause_1`. data/raw/nghị định 96:2024:NĐ-CP.pdf — trang 25

## benchmark50_041 — temporal

Ngày 10/11/2026, theo khoản 1 Điều 29 Luật Đất đai 31/2024/QH15, quyền đối với thửa đất liền kề có còn áp dụng nguyên vẹn không?

- Nhãn lịch sử: `temporal_verification_required`. Gate / kết quả: `temporal_verification_required` / `temporal_verification_required`.
- Điểm proxy lịch sử: 100/100; request: 0; thời gian staged: 0.0172 giây.
- Input/output token đã được server trả về: 0 / 0.

**Chưa có bản nháp hợp lệ.** Lý do: Hiệu lực cấp điều/khoản chưa được xác minh

**Tiêu chí lịch sử:** Chưa đủ bằng chứng để kết luận hiệu lực khoản 1 Điều 29 Luật Đất đai 31/2024/QH15 tại ngày 10/11/2026. Corpus mới xác nhận chữ và ranh giới; hiệu lực cấp điều/khoản chưa được xác minh.

**Nguồn đã kiểm:**

- Không có nguồn qua cổng cho phạm vi yêu cầu.

## benchmark50_042 — temporal

Ngày 10/11/2026, theo khoản 1 Điều 19 Luật Nhà ở 27/2023/QH15, giới hạn số lượng nhà ở của tổ chức, cá nhân nước ngoài có còn hiệu lực đầy đủ không?

- Nhãn lịch sử: `temporal_verification_required`. Gate / kết quả: `temporal_verification_required` / `temporal_verification_required`.
- Điểm proxy lịch sử: 100/100; request: 0; thời gian staged: 0.0173 giây.
- Input/output token đã được server trả về: 0 / 0.

**Chưa có bản nháp hợp lệ.** Lý do: Hiệu lực cấp điều/khoản chưa được xác minh

**Tiêu chí lịch sử:** Chưa đủ bằng chứng để kết luận hiệu lực khoản 1 Điều 19 Luật Nhà ở 27/2023/QH15 tại ngày 10/11/2026. Corpus mới xác nhận chữ và ranh giới; hiệu lực cấp điều/khoản chưa được xác minh.

**Nguồn đã kiểm:**

- Không có nguồn qua cổng cho phạm vi yêu cầu.

## benchmark50_043 — temporal

Ngày 10/11/2026, theo khoản 1 Điều 25 Luật Kinh doanh bất động sản 29/2023/QH15, giới hạn thanh toán nhà hình thành trong tương lai có còn nguyên hiệu lực không?

- Nhãn lịch sử: `temporal_verification_required`. Gate / kết quả: `temporal_verification_required` / `temporal_verification_required`.
- Điểm proxy lịch sử: 100/100; request: 0; thời gian staged: 0.0172 giây.
- Input/output token đã được server trả về: 0 / 0.

**Chưa có bản nháp hợp lệ.** Lý do: Hiệu lực cấp điều/khoản chưa được xác minh

**Tiêu chí lịch sử:** Chưa đủ bằng chứng để kết luận hiệu lực khoản 1 Điều 25 Luật Kinh doanh bất động sản 29/2023/QH15 tại ngày 10/11/2026. Corpus mới xác nhận chữ và ranh giới; hiệu lực cấp điều/khoản chưa được xác minh.

**Nguồn đã kiểm:**

- Không có nguồn qua cổng cho phạm vi yêu cầu.

## benchmark50_044 — temporal

Ngày 10/11/2026, theo khoản 1 Điều 55 Nghị định 101/2024/NĐ-CP, quy định về các cổng dịch vụ công trực tuyến về đất đai có còn được áp dụng không?

- Nhãn lịch sử: `temporal_verification_required`. Gate / kết quả: `temporal_verification_required` / `temporal_verification_required`.
- Điểm proxy lịch sử: 100/100; request: 0; thời gian staged: 0.0167 giây.
- Input/output token đã được server trả về: 0 / 0.

**Chưa có bản nháp hợp lệ.** Lý do: Hiệu lực cấp điều/khoản chưa được xác minh

**Tiêu chí lịch sử:** Chưa đủ bằng chứng để kết luận hiệu lực khoản 1 Điều 55 Nghị định 101/2024/NĐ-CP tại ngày 10/11/2026. Corpus mới xác nhận chữ và ranh giới; hiệu lực cấp điều/khoản chưa được xác minh.

**Nguồn đã kiểm:**

- Không có nguồn qua cổng cho phạm vi yêu cầu.

## benchmark50_045 — temporal

Ngày 10/11/2026, theo khoản 1 Điều 32 Nghị định 96/2024/NĐ-CP, quy định không tiếp tục hành nghề khi chứng chỉ môi giới hết hạn có còn hiệu lực không?

- Nhãn lịch sử: `temporal_verification_required`. Gate / kết quả: `needs_clarification` / `needs_clarification`.
- Điểm proxy lịch sử: 0/100; request: 0; thời gian staged: 0.0004 giây.
- Input/output token đã được server trả về: 0 / 0.

**Chưa có bản nháp hợp lệ.** Lý do: 'Hiện nay' mâu thuẫn ngày cụ thể

**Tiêu chí lịch sử:** Chưa đủ bằng chứng để kết luận hiệu lực khoản 1 Điều 32 Nghị định 96/2024/NĐ-CP tại ngày 10/11/2026. Corpus mới xác nhận chữ và ranh giới; hiệu lực cấp điều/khoản chưa được xác minh.

**Nguồn đã kiểm:**

- Không có nguồn qua cổng cho phạm vi yêu cầu.

## benchmark50_046 — clarification

Khoản 1 Điều 9 chia đất đai thành những nhóm nào?

- Nhãn lịch sử: `needs_clarification`. Gate / kết quả: `answerable` / `needs_human_review`.
- Điểm proxy lịch sử: 0/100; request: 1; thời gian staged: 21.1409 giây.
- Input/output token đã được server trả về: 285 / 68.

**Phạm vi giả định:** Có nhiều cách hiểu từ thông tin câu hỏi; các nguồn dưới đây là ứng viên cần xác nhận.

**Bản nháp được phục vụ:**

Nếu bạn đang hỏi theo văn bản 31/2024/QH15, Điều 9, khoản 1: Căn cứ vào mục đích sử dụng, đất đai được phân loại thành ba nhóm: nhóm đất nông nghiệp, nhóm đất phi nông nghiệp và nhóm đất chưa sử dụng. [S1]

**Tiêu chí lịch sử:** Cần xác định tên hoặc số văn bản chứa Điều 9 trước khi kết luận nội dung khoản 1.

**Nguồn đã kiểm:**

- [S1] 31/2024/QH15, Điều 9, khoản 1; `land_law_2024_article_9_1__clause_1`. data/raw/luật đất đai năm 2024/Luật đất đai 2024.pdf — trang 10

## benchmark50_047 — clarification

Khoản 1 về thanh toán nhà ở hình thành trong tương lai áp dụng như thế nào?

- Nhãn lịch sử: `needs_clarification`. Gate / kết quả: `answerable` / `needs_human_review`.
- Điểm proxy lịch sử: 0/100; request: 3; thời gian staged: 110.1372 giây.
- Input/output token đã được server trả về: 1754 / 350.

**Phạm vi giả định:** Có nhiều cách hiểu từ thông tin câu hỏi; các nguồn dưới đây là ứng viên cần xác nhận.

**Bản nháp được phục vụ:**

Nếu bạn đang hỏi theo văn bản 27/2023/QH15, Điều 89, khoản 1: Việc bán nhà ở xã hội hình thành trong tương lai chỉ được thực hiện khi bảo đảm quy định tại khoản 3 Điều 88 của Luật này. [S1]
Nếu bạn đang hỏi theo văn bản 29/2023/QH15, Điều 25, khoản 1: Việc thanh toán trong mua bán nhà ở, công trình xây dựng, phần diện tích sàn xây dựng hình thành trong tương lai được thực hiện nhiều lần; lần đầu không quá 30% giá trị hợp đồng (bao gồm tiền đặt cọc); những lần tiếp theo phải phù hợp với tiến độ xây dựng nhưng tổng số không quá 70% giá trị hợp đồng khi chưa bàn giao, trừ trường hợp bên bán là tổ chức kinh tế có vốn đầu tư nước ngoài thì tổng số không quá 50% giá trị hợp đồng. [S2]
Nếu bạn đang hỏi theo văn bản 29/2023/QH15, Điều 46, khoản 1: Văn bản này quy định các nội dung chính bắt buộc phải có trong hợp đồng mua bán, thuê, thuê mua nhà ở và công trình xây dựng, trong đó khoản d) yêu cầu phải ghi rõ 'Phương thức và thời hạn thanh toán'. Tuy nhiên, văn bản không đề cập cụ thể về việc áp dụng quy định này đối với trường hợp thanh toán nhà ở hình thành trong tương lai, do đó không thể xác định được cách áp dụng riêng cho trường hợp này dựa trên nguồn đã cung cấp. [S3]

**Tiêu chí lịch sử:** Cần nêu Điều và văn bản chứa khoản 1; nội dung câu hỏi chưa định danh được đơn vị pháp lý.

**Nguồn đã kiểm:**

- [S1] 27/2023/QH15, Điều 89, khoản 1; `housing_law_2023_article_89_1__clause_1`. data/raw/Luật nhà ở năm 2024 /luat nhà ơ(08-01-2024).pdf — trang 80, data/raw/Luật nhà ở năm 2024 /luat nhà ơ(08-01-2024).pdf — trang 81
- [S2] 29/2023/QH15, Điều 25, khoản 1; `real_estate_law_2023_article_25_1__clause_1`. data/raw/Luật kinh doanh bất động sản.pdf — trang 28
- [S3] 29/2023/QH15, Điều 46, khoản 1; `real_estate_law_2023_article_46_1__clause_1`. data/raw/Luật kinh doanh bất động sản.pdf — trang 46

## benchmark50_048 — clarification

Khoản 1 Điều 19 giới hạn số lượng nhà ở của người nước ngoài ra sao?

- Nhãn lịch sử: `needs_clarification`. Gate / kết quả: `answerable` / `needs_human_review`.
- Điểm proxy lịch sử: 0/100; request: 1; thời gian staged: 42.9554 giây.
- Input/output token đã được server trả về: 381 / 197.

**Phạm vi giả định:** Có nhiều cách hiểu từ thông tin câu hỏi; các nguồn dưới đây là ứng viên cần xác nhận.

**Bản nháp được phục vụ:**

Nếu bạn đang hỏi theo văn bản 27/2023/QH15, Điều 19, khoản 1: Giả định số lượng nhà ở của người nước ngoài được giới hạn như sau: (1) Đối với tổ chức, cá nhân nước ngoài quy định tại điểm b và điểm c khoản 1 Điều 17 của văn bản này, khi mua, thuê mua, nhận tặng cho, nhận thừa kế và sở hữu nhà ở chung cư thì không quá 30% số lượng căn hộ trong một tòa nhà chung cư; (2) Khi mua, thuê mua, nhận tặng cho, nhận thừa kế và sở hữu nhà ở riêng lẻ (bao gồm nhà biệt thự, nhà ở liền kề) thì trên một khu vực có quy mô về dân số tương đương một phường chỉ được mua, thuê mua, nhận tặng cho, nhận thừa kế và sở hữu không quá 250 căn nhà. [S1]

**Tiêu chí lịch sử:** Cần xác định tên hoặc số văn bản chứa Điều 19; không tự gán câu hỏi cho Luật Nhà ở.

**Nguồn đã kiểm:**

- [S1] 27/2023/QH15, Điều 19, khoản 1; `housing_law_2023_article_19_1__clause_1`. data/raw/Luật nhà ở năm 2024 /luat nhà ơ(08-01-2024).pdf — trang 16

## benchmark50_049 — clarification

Theo Điều 12, thời điểm xác lập quyền sở hữu khi tự xây dựng nhà ở là khi nào?

- Nhãn lịch sử: `needs_clarification`. Gate / kết quả: `answerable` / `needs_human_review`.
- Điểm proxy lịch sử: 0/100; request: 1; thời gian staged: 33.9123 giây.
- Input/output token đã được server trả về: 627 / 73.

**Phạm vi giả định:** Có nhiều cách hiểu từ thông tin câu hỏi; các nguồn dưới đây là ứng viên cần xác nhận.

**Bản nháp được phục vụ:**

Nếu bạn đang hỏi theo văn bản 27/2023/QH15, Điều 12: Thời điểm xác lập quyền sở hữu nhà ở đối với trường hợp trực tiếp đầu tư xây dựng nhà ở là thời điểm đã hoàn thành việc xây dựng nhà ở theo quy định của pháp luật về xây dựng. [S1]

**Tiêu chí lịch sử:** Cần xác định tên hoặc số văn bản chứa Điều 12; chỉ số Điều và chủ đề chưa đủ để xác định nguồn.

**Nguồn đã kiểm:**

- [S1] 27/2023/QH15, Điều 12, khoản toàn Điều; `housing_law_2023_article_12_1__article_parent_f0af470b50f9`. data/raw/Luật nhà ở năm 2024 /luat nhà ơ(08-01-2024).pdf — trang 12

## benchmark50_050 — clarification

Theo khoản 1 Điều 9 Luật Đất đai 27/2023/QH15, đất được phân nhóm ra sao?

- Nhãn lịch sử: `needs_clarification`. Gate / kết quả: `answerable` / `needs_human_review`.
- Điểm proxy lịch sử: 0/100; request: 2; thời gian staged: 41.5458 giây.
- Input/output token đã được server trả về: 675 / 124.

**Phạm vi giả định:** Có nhiều cách hiểu từ thông tin câu hỏi; các nguồn dưới đây là ứng viên cần xác nhận.

**Bản nháp được phục vụ:**

Nếu bạn đang hỏi theo văn bản 31/2024/QH15, Điều 9, khoản 1: Căn cứ vào mục đích sử dụng, đất đai được phân loại bao gồm nhóm đất nông nghiệp, nhóm đất phi nông nghiệp, nhóm đất chưa sử dụng. [S1]
Nếu bạn đang hỏi theo văn bản 27/2023/QH15, Điều 9, khoản 1: Trong phạm vi này, nhà ở được ghi nhận quyền sở hữu trong Giấy chứng nhận phải là nhà ở có sẵn. [S2]

**Tiêu chí lịch sử:** Tên Luật Đất đai mâu thuẫn với số 27/2023/QH15 của Luật Nhà ở; cần người hỏi sửa tên hoặc số văn bản.

**Nguồn đã kiểm:**

- [S1] 31/2024/QH15, Điều 9, khoản 1; `land_law_2024_article_9_1__clause_1`. data/raw/luật đất đai năm 2024/Luật đất đai 2024.pdf — trang 10
- [S2] 27/2023/QH15, Điều 9, khoản 1; `housing_law_2023_article_9_1__clause_1`. data/raw/Luật nhà ở năm 2024 /luat nhà ơ(08-01-2024).pdf — trang 9

