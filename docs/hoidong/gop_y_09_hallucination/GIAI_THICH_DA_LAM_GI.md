# Góp ý 9: Xử lý hallucination chưa. Đã làm gì và khắc phục được gì

## Góp ý của thầy và nhược điểm của bài
Luận văn đã có precision 0,92, recall 0,95, grounding 0,95 nhưng không dùng từ "hallucination" và chưa có thước đo trực tiếp cho lỗi này.

## Việc thực sự đã làm (15/12/2026, không gọi Gemini)
1. `scripts/hallucination_metric.py` phát lại cache Perception (42 mục, tạo 08/12/2026) và kiểm từng vùng đã trích so với bài báo gốc: tên đường, phường, độ sâu, khung giờ có thật sự nằm trong bài không. Có 4 test.
2. Đọc tay các dòng bị đánh dấu để phân biệt bịa với khác cách viết.
3. Chặn tên đường không có trong bài trước khi nạp vào KB (xem góp ý 8).

## Kết quả chính (80 vùng ngập từ 41 kịch bản; "80" là số vùng, không phải số ca)
- Tên đường không có trong bài: 1/80 vùng (khoảng tin cậy 95%: 0,2% đến 6,8%); kịch bản 7 ("Huỳnh Tấn Phát"), cũng có độ sâu 30 cm không có trong bài. Đây là ca thất bại Perception đã biết của RQ1.
- Phường không có trong bài: 1/6 (kịch bản 30, "Thảo Điền", có thể do kiến thức nền của mô hình).
- Độ sâu không khớp: 1/4. Khung giờ: 0/29.

## Khắc phục được gì
- Biến "chưa có thước đo trực tiếp" thành một số đo cụ thể, có khoảng tin cậy, kiểm lại được bằng script.
- Cho biết lỗi bịa tên đường rất hiếm trong dữ liệu này và đã được chặn ở bước nạp KB.

## Chưa khắc phục được
- Chỉ đo hệ thống đề xuất trên 42 ca; chưa so với B1+ và B2 (cần khoảng 42 lượt Gemini mỗi hệ thống và cần bạn đồng ý).
- Kịch bản 39 (tên đường có trong bài nhưng định vị sai) không bị bắt vì kiểm tra chỉ so với văn bản, không so với bản đồ.
- Kiểm tra khung giờ lỏng; độ sâu chỉ có 4 mẫu; một tên đường là phần nguyên từ của tên dài hơn trong bài vẫn bị tính là "có".

## Câu trả lời gợi ý cho hội đồng
"Em đo trực tiếp: trong 80 vùng ngập Perception trích ra, 1 vùng có tên đường không có trong bài (kịch bản 7, đã là ca thất bại đã biết). Em chưa so với các hệ thống khác và chưa bắt được lỗi định vị sai khi tên có trong bài."

## Tệp liên quan
- `KET_QUA_HALLUCINATION.md`; dữ liệu thô `data/hallucination_cached_20261215.json`; mã `scripts/hallucination_metric.py`, `tests/test_hallucination_metric.py`.
- `../chung/HAN_CHE_VA_HALLUCINATION.md`: bản nháp chữ cho phần Hạn chế (phần lớn đã có sẵn trong luận văn nộp).
