# Đối chiếu hiệu lực pháp lý — 23/10/2026

Đã đối chiếu số hiệu, ngày ban hành và mốc hiệu lực của 12 văn bản; tài liệu logic thứ 13 là phụ lục không có hiệu lực độc lập. Bảng này ghi **trạng thái cổng nguồn tại lúc tra cứu**, không xác nhận rằng toàn bộ câu chữ bản gốc còn áp dụng. Bản ghi máy đọc được nằm trong `data/review/legal_status_evidence.jsonl`.

| Tài liệu | Ban hành | Mốc hiệu lực đã đối chiếu | Trạng thái cổng nguồn | Nguồn |
|---|---|---|---|---|
| `amendment_law_43_2024` | 29/06/2024 | 01/08/2024 | Hết hiệu lực một phần | [Thuộc tính VBPL](https://vbpl.vn/TW/Pages/vbpq-thuoctinh.aspx?ItemID=170509) |
| `civil_code_2015` | 24/11/2015 | 01/01/2017 | Còn hiệu lực | [Thuộc tính VBPL](https://vbpl.vn/namdinh/Pages/ivbpq-thuoctinh.aspx?ItemID=95942&Keyword=) |
| `decree_101_2024` | 29/07/2024 | 01/08/2024 | Hết hiệu lực một phần | [VBPL](https://vbpl.vn/lamdong/Pages/vbpq-toanvan.aspx?ItemID=169188) |
| `decree_102_2024` | 30/07/2024 | 01/08/2024 | Hết hiệu lực một phần | [VBPL](https://vbpl.vn/bothongtin/Pages/vbpq-toanvan.aspx?ItemID=169363&Keyword=) |
| `decree_102_2024_appendix` | — | Theo văn bản mẹ; chưa gán mốc riêng | Không có trạng thái độc lập | [NĐ 102 trên VBPL](https://vbpl.vn/bothongtin/Pages/vbpq-toanvan.aspx?ItemID=169363&Keyword=) |
| `decree_226_2025` | 15/08/2025 | 15/08/2025 | Còn hiệu lực | [VBPL](https://vbpl.vn/daklak/Pages/vbpq-van-ban-goc.aspx?ItemID=181906) |
| `decree_49_2026` | 31/01/2026 | 31/01/2026 | Chưa xác minh đầy đủ | [Cổng Chính phủ](https://vanban.chinhphu.vn/?classid=1&docid=216860&pageid=27160) |
| `decree_50_2026` | 31/01/2026 | 31/01/2026 | Chưa xác minh đầy đủ | [Cổng Chính phủ](https://vanban.chinhphu.vn/?classid=1&docid=216861&orggroupid=2&pageid=27160) |
| `decree_96_2024` | 24/07/2024 | 01/08/2024 | Hết hiệu lực một phần | [VBPL](https://vbpl.vn/nganhangnhanuoc/Pages/vbpq-toanvan.aspx?ItemID=169708) |
| `housing_law_2023` | 27/11/2023 | 01/08/2024 | Hết hiệu lực một phần | [Thuộc tính VBPL](https://vbpl.vn/TW/Pages/ivbpq-thuoctinh.aspx?ItemID=169032) |
| `land_law_2024` | 18/01/2024 | 01/08/2024 theo Luật 43; Điều 190, 248 có mốc 01/04/2024 | Cổng ghi còn hiệu lực | [Luật 43](https://vbpl.vn/nganhangnhanuoc/Pages/vbpq-toanvan.aspx?ItemID=170509), [thuộc tính Luật Đất đai](https://vbpl.vn/quangnam/Pages/vbpq-thuoctinh.aspx?ItemID=177815&Keyword=) |
| `real_estate_law_2023` | 28/11/2023 | 01/08/2024 theo Luật 43 | Còn hiệu lực | [VBPL](https://vbpl.vn/TW/Pages/vbpq-vanbanlienquan.aspx?ItemID=169027), [Luật 43](https://vbpl.vn/nganhangnhanuoc/Pages/vbpq-toanvan.aspx?ItemID=170509) |
| `resolution_254_2025` | 11/12/2025 | 01/01/2026 | Còn hiệu lực | [VBPL](https://vbpl.vn/thainguyen/Pages/vbpq-toanvan.aspx?ItemID=186273&Keyword=) |

## Xung đột và ngoại lệ cần giữ trong dữ liệu

- Trang thuộc tính Luật Đất đai vẫn ghi mốc gốc `01/01/2025`. Khoản 2 Điều 1 Luật 43/2024 sửa khoản 1 Điều 252 thành `01/08/2024`; điều 190 và 248 có mốc riêng `01/04/2024`. Ưu tiên điều khoản sửa đổi khi xác định thời gian áp dụng; không sao chép mốc cũ của trang thuộc tính vào toàn bộ chunk. [Luật 43](https://vbpl.vn/nganhangnhanuoc/Pages/vbpq-toanvan.aspx?ItemID=170509), [thuộc tính Luật Đất đai](https://vbpl.vn/quangnam/Pages/vbpq-thuoctinh.aspx?ItemID=177815&Keyword=).
- Luật 43/2024 sửa mốc hiệu lực của Luật Nhà ở và Luật Kinh doanh bất động sản thành `01/08/2024`. Mốc này không chứng minh các điều của hai luật chưa bị sửa đổi sau đó. [Luật 43](https://vbpl.vn/nganhangnhanuoc/Pages/vbpq-toanvan.aspx?ItemID=170509).
- NĐ 49/2026 có Chương IV chỉ áp dụng đến trước `01/03/2027`; các quy định hết hiệu lực một phần của nghị định khác được liệt kê tại Điều 16. Không dùng `effective_to` chung cho toàn NĐ 49. [Bản gốc NĐ 49](https://vbpl.vn/FileData/TW/Lists/vbpq/Attachments/187157/VanBanGoc_Ngh%E1%BB%8B-%C4%91%E1%BB%8Bnh-49-2026-N%C4%90-CP.pdf).
- Ảnh PDF NĐ 49 trang 1 có dấu nhận `03/02/2025`, sớm hơn ngày ký `31/01/2026`. Bản OCR giữ đúng chữ trên ảnh và gắn cờ mâu thuẫn nguồn; dấu nhận không dùng làm ngày ban hành hoặc hiệu lực. [Bản gốc NĐ 49](https://vbpl.vn/FileData/TW/Lists/vbpq/Attachments/187157/VanBanGoc_Ngh%E1%BB%8B-%C4%91%E1%BB%8Bnh-49-2026-N%C4%90-CP.pdf).
- NĐ 101, 102, 96 và Luật Nhà ở được cổng VBPL báo `hết hiệu lực một phần`. Không thể suy ra khoản nào còn áp dụng chỉ từ trạng thái ở cấp văn bản. [NĐ 101](https://vbpl.vn/lamdong/Pages/vbpq-toanvan.aspx?ItemID=169188), [NĐ 102](https://vbpl.vn/bothongtin/Pages/vbpq-toanvan.aspx?ItemID=169363&Keyword=), [NĐ 96](https://vbpl.vn/nganhangnhanuoc/Pages/vbpq-toanvan.aspx?ItemID=169708), [Luật Nhà ở](https://vbpl.vn/TW/Pages/ivbpq-thuoctinh.aspx?ItemID=169032).

## Giới hạn nghiệm thu

Chưa rà toàn bộ lịch sử sửa đổi/bãi bỏ ở **cấp điều và khoản** cho 13 tài liệu; cổng VBPL có trang có thể cập nhật trễ. Hai NĐ 49/50 chỉ xác nhận ngày có hiệu lực từ Cổng Chính phủ, chưa khẳng định trạng thái hiện hành đầy đủ. Phụ lục NĐ 102 không có ngày hiệu lực độc lập và mẫu có thể đã thay đổi. Vì vậy `data/processed/documents.jsonl` và các chunk vẫn giữ metadata hiệu lực ở trạng thái `unverified`; không dùng bảng này để trả lời tự động “quy định hiện hành” cho một điều cụ thể.
