# Góp ý 8: Agent dùng knowledge base ra sao, setup gì, hay crawl bừa. Đã làm gì và khắc phục được gì

> **Cập nhật 21/12/2026: số trong tệp này viết ngày 14 đến 15/12, một phần đã cũ.** Số mới nhất ở `../KET_QUA_BO_SUNG.md`:
> E1b trúng KB 17/42 khi bỏ sự kiện của chính truy vấn, cận trên 33/42 (c5); E4 35/42 an toàn ở cả c2 đến c5, trúng KB 36/42 (c4);
> E2 nay là 42 bài (17 lượt Gemini), đã khử trùng: KB không hạn 41/42 truy vấn có vùng cũ, KB có hạn 0 vùng cũ nhưng trúng 0/42.
> Antigravity đã review hai vòng; chưa merge. Bản sao báo cáo trong thư mục này đã chép lại bản mới nhất ngày 21/12.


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

## Kết quả E1 và E4 (15/12/2026, do Claude Code chạy trên máy nhà, OSRM thật, 0 lượt Gemini)
Lệnh: KB nạp từ cache 42 ca (77 mục), `PERCEPTION_CACHE_DIR` trỏ cache cũ, khóa giả `cache-only`, `--allow-fallback`. Không dòng nào có `perception_source = gazetteer_fallback` (28 dòng `kb`, 14 dòng `gemini` = đọc từ cache, 0 lỗi).

**E4, không thoái lui.** PROPOSED qua KB: 35/42 an toàn (83,3%), B1 0/42. Từng ca trùng khớp với `data/results_rq2c_k2.csv` (0 ca khác kết quả). Trúng KB 28/42 (cao hơn 26/42 của E1b vì KB nạp từ chính 42 ca; đây là cận trên, không phải khả năng tổng quát).
Lưu ý: E4 là kiểm tra vòng tròn (KB nạp từ chính cache của 42 ca), chỉ chứng minh thêm KB không làm hỏng kết quả, không chứng minh KB tốt hơn.

**E1, độ trễ.** Trung vị: dòng trúng KB 88,8 ms (28 ca, trung bình 198,6 ms); dòng đọc cache 134,2 ms (14 ca, trung bình 744,2 ms). Cả hai nhánh đều là đọc từ ổ đĩa, chưa có lời gọi Gemini thật, nên đây **không** phải so sánh "KB so với Gemini". Độ trễ Gemini thật lấy từ lần chạy đóng băng: trung vị 2,0 s, p95 15,1 s. Đọc đúng: KB bỏ được bước gọi LLM, phần còn lại là định tuyến và vòng phản chiếu (p95 của cả lượt chạy này 1344 ms, nhưng đo khi cache ấm).

**Mốc thời gian (giờ VN):** 00:17:30 dựng KB (`kb_seed_20261215.jsonl`); 00:17:50 chạy xong (khoảng 20 giây), ghi `results_rq3_c2_20261215.csv`. Đây là lần Claude Code chạy trong phiên của nó, không phải lần dán lệnh ở terminal (lần đó thất bại vì khóa giả và đường dẫn cache). KB seed hết hạn TTL 6 giờ lúc khoảng 06:17 cùng ngày, muốn chạy lại phải dựng lại KB.

**c3 (00:24:09):** `results_rq3_c3_20261215.csv` chạy sau khi Claude Code sửa bộ trích xuất của KB (35/42 như c2, trúng KB 36/42 thay vì 28/42). Phần sửa này nằm trên nhánh `claude/rq3-kb`, chưa review, và đổi hành vi truy vấn KB nên c3 là cấu hình khác c2. Báo cáo c2 là lần chạy đã ghi cấu hình; c3 chỉ dùng sau khi review diff của bộ trích xuất.
