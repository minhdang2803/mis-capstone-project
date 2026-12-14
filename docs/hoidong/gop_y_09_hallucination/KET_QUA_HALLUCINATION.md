# Thước đo trực tiếp cho hallucination (góp ý 9), 15/12/2026

Script: `scripts/hallucination_metric.py`. Dữ liệu thô: `data/hallucination_cached_20261215.json`. 0 lượt Gemini
(phát lại Perception từ cache, khoá giả, chế độ strict; thiếu cache sẽ dừng).
Nguồn: cache Perception `.perception_cache_rq2` (42 mục, mỗi mục là một phản hồi của Gemini cho một kịch bản, tạo ngày 08/12/2026 trong đợt chạy thử RQ2).
Phạm vi: chỉ hệ thống đề xuất, 42 kịch bản bộ chính. "80" là số vùng ngập Perception trích ra (ground truth của 42 kịch bản có 74 vùng), không phải số ca. B1+, B2, B2+ và bộ giữ riêng chưa được đo.

## Kết quả
Perception trích 80 vùng ngập từ 41 kịch bản (1 kịch bản không có vùng nào).

| Thuộc tính | Kiểm tra | Không khớp | Ghi chú |
|---|---|---|---|
| Tên đường | có trong bài (nguyên từ, bỏ dấu, bỏ "đường") | 1/80 vùng (CI 95%: 0,2% đến 6,8%); 1/41 kịch bản (CI 0,4% đến 12,6%) | Kịch bản 7: "Huỳnh Tấn Phát" |
| Phường | có trong bài | 1/6 vùng có phường | Kịch bản 30: "Thảo Điền" không nằm trong bài |
| Độ sâu | khớp số đo cm hoặc m trong bài, hoặc "nửa mét" = 50 | 1/4 vùng có độ sâu | Kịch bản 7: 30 cm, bài chỉ có "200 m" (khoảng cách) |
| Khung giờ | mọi token có chữ số xuất hiện trong bài | 0/29 | Kiểm tra lỏng (chỉ so chữ số); 29/29 có số nên đều kiểm được |

## Đọc kết quả
- Hallucination thật sự thấy được chỉ là một vùng: kịch bản 7. Cả tên đường lẫn độ sâu (30 cm) của vùng này đều không có trong bài. Đây cũng là ca thất bại Perception đã biết của RQ1, không phải ca mới.
- Kịch bản 30: phường "Thảo Điền" không có trong bài. Có thể mô hình dùng kiến thức nền (Quốc Hương thật sự thuộc khu vực đó); tên đường vẫn đúng và có trong bài. Prompt yêu cầu chỉ ghi phường "nếu bài viết có nêu", nên đây là thuộc tính không có căn cứ trong bài, khác với bịa ra vùng ngập.
- Kịch bản 39 (tên đường có trong bài nhưng định vị sai, ca thất bại RQ1) không bị bắt vì kiểm tra này chỉ so với văn bản, không so với bản đồ.

## Giới hạn (nói rõ khi trình bày)
- Chỉ đo 80 vùng của một hệ thống; khoảng tin cậy còn rộng (tới 6,8%).
- "Không có trong bài" không luôn là lỗi: viết tắt hay đổi cách viết có thể khiến một tên đúng bị đánh dấu sai; các dòng bị đánh dấu đã được đọc tay ở trên.
- Chưa đo ngược chiều (bài có vùng ngập mà Perception bỏ sót): đó là recall, đã nằm trong số liệu RQ1 (0,95).
- Một tên đường chỉ là một phần nguyên từ của tên dài hơn trong bài (ví dụ "Quốc" trong "Quốc Hương") vẫn được tính là có trong bài, nên kiểm tra có thể bỏ sót loại lỗi này.
- Kiểm tra khung giờ lỏng, và vùng độ sâu chỉ có 4 mẫu.
- Chưa so với B2 hoặc B1+: cần thêm khoảng 42 lượt Gemini cho mỗi hệ thống và cần bạn đồng ý.
