# Xác nhận đối chiếu OCR của Project Owner — 24/10/2026

Project Owner xác nhận trong cuộc trao đổi: **đã so từng dòng OCR với ảnh cho đủ 898 trang** và không thấy vấn đề; phạm vi được xác nhận bao gồm dấu nhận, chữ ký số và bảng phụ lục. Đây là xác nhận của người sở hữu dự án, không phải kết quả kiểm độc lập của AI. Không có biên bản riêng cho từng trang.

Xác nhận này áp dụng cho bản `pages_clean.jsonl` ngay trước lần sửa tiếp theo ở `91 Signed.pdf` trang vật lý 1. QA sau đó xác nhận ảnh ghi `Văn bản gửi đăng Công báo` còn OCR trước sửa ghi `Văn bản gui dàng công bảo`; Worker sửa đúng một dòng và QA kiểm lại vùng đó. Trong 898 trang scan, 897 trang giữ nguyên sau xác nhận; trang này đã đổi từ SHA-256 văn bản `e4115721da12857f4d34ca594bbf8d28406dfb52b61fccc131216cfff428c432` sang `94c175f1e2b52a52b6455da836f327f583a59b983cc4134cbb19d46c0f6267f5`. Bản trước sửa lưu tại `data/review/history/file_d2f9e486faa8aa20_before_stamp_20261024.jsonl`.

`data/review/ocr_owner_review_2026-10-24.jsonl` mở rộng xác nhận chung thành 898 khóa trang, hash PDF, hash OCR của bản đã so và hash bản hiện tại lúc ghi. Audit sẽ dừng nếu bản hiện tại đổi tiếp. **Các dòng này được tạo từ một xác nhận chung; Project Owner không ghi 898 quyết định riêng.** 897 dòng khớp bản hiện tại, một dòng trỏ đến bản trước khi QA sửa dấu Công báo. Cột `individual_page_decision_recorded=false` giữ rõ giới hạn này.

Nguồn để tái đối chiếu: `data/manifests/files.jsonl` SHA-256 `cf6f0e2ac2af468acce36bdc0afb80ca35686dcbd8ce04bee918ed18d52b6ae1`; bản `data/interim/pages_clean.jsonl` sau sửa SHA-256 `e777e9710e17d93363e2588dde8b25a73519bf3b0fa5804b05a6dcffb21904ff`. PDF `91 Signed.pdf` có SHA-256 `d2f9e486faa8aa205dff952c813251acb82475a614b388d2a52449a05dd37205`.

Lưu ý: dòng viết tay/dấu nhận `Gi....C.i` ở cùng trang còn là OCR xấp xỉ, chưa có bản chép chữ độc lập từ ảnh. Xác nhận “không thấy vấn đề” của Project Owner được giữ nguyên; QA không biến xác nhận này thành PASS độc lập cho toàn văn. Hiệu lực pháp lý và ranh giới chunk là các kiểm tra riêng.
