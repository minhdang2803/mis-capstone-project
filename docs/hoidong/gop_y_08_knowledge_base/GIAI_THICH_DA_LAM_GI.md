# Góp ý 8: Agent dùng knowledge base ra sao, setup gì, hay crawl bừa. Đã làm gì và khắc phục được gì

## Góp ý của thầy và nhược điểm của bài
Lớp thu thập tin chạy bằng luật (không dùng LLM), tôn trọng robots.txt và cần người duyệt, nhưng chưa có một knowledge base chuẩn: kho lưu tin đã duyệt kèm nguồn, thời điểm, mức tin cậy và hạn dùng.

## Việc thực sự đã làm (14/12/2026, nhánh `claude/rq3-kb`, chưa review, chưa merge)
1. **Thiết kế** (`BAN_SAO_RQ3_KB_DESIGN.md`): lý do, lược đồ mục lưu, điều kiện trúng KB, các thí nghiệm E1 đến E5.
2. **Module `app/services/knowledge_base.py`:** mỗi mục có tên đường, tọa độ, bán kính, nguồn, thời điểm đăng, độ tin cậy, hạn dùng, trạng thái duyệt; chỉ dùng mục đã duyệt, còn hạn và đủ tin cậy; truy vấn trúng chỉ khi mọi đường đều có mục.
3. **Kiểm tra khi nạp:** từ chối mục có tên đường không có trong bài, tọa độ ngoài TP.HCM hoặc bán kính vô lý. Khi nạp từ cache: 71/72 mục được lưu, mục bị chặn là kịch bản #7 (đúng ca hallucination đã biết).
4. **Tích hợp có cờ:** `KB_ENABLED` mặc định tắt nên kết quả RQ1 đóng băng không đổi; có test cho trường hợp cờ tắt. Perception chỉ thêm một nhánh: nếu KB trúng thì bỏ qua lệnh gọi LLM.
5. Toàn bộ test trên nhánh đó: 132 passed, 2 skipped.

## Khắc phục được gì
- Có một thiết kế KB cụ thể và một bản thử nghiệm chạy được, trả lời "agent dùng KB ra sao": thu thập, duyệt, lưu, rồi truy vấn theo hạn dùng.
- Chặn được loại lỗi tên đường không có trong bài trước khi lưu (xem góp ý 9).

## Chưa khắc phục được (nói thẳng)
- Đây là bản thử nghiệm: E1 (độ trễ) và E4 (42 ca qua KB so với 35/42) chưa chạy; chưa có kết quả chất lượng. Cập nhật tệp này sau khi có.
- Tỷ lệ trúng KB còn thấp (14/42 khi bỏ sự kiện của chính truy vấn).
- `near()` (truy vấn theo hành lang) chưa nối vào luồng; mã trên nhánh chưa được Antigravity review và chưa merge.
- Việc nạp KB trong thí nghiệm dùng cache của chính 42 ca, nên E4 chỉ là kiểm tra không thoái lui.
- Phần duyệt trong thí nghiệm là người duyệt giả lập ("experiment-seed"), không phải duyệt thật bằng người.

## Tệp liên quan
- `BAN_SAO_RQ3_KB_DESIGN.md` (bản sao, nguồn trên nhánh `claude/rq2-analysis-tools`).
- Mã: nhánh `claude/rq3-kb`: `app/services/knowledge_base.py`, `scripts/kb_build.py`, `tests/test_knowledge_base.py`.
