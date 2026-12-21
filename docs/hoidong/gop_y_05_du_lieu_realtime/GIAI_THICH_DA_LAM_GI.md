# Góp ý 5: Dữ liệu tĩnh, vấn đề realtime. Đã làm gì và khắc phục được gì

> **Cập nhật 21/12/2026: số trong tệp này viết ngày 14 đến 15/12, một phần đã cũ.** Số mới nhất ở `../KET_QUA_BO_SUNG.md`:
> E1b trúng KB 17/42 khi bỏ sự kiện của chính truy vấn, cận trên 33/42 (c5); E4 35/42 an toàn ở cả c2 đến c5, trúng KB 36/42 (c4);
> E2 nay là 42 bài (17 lượt Gemini), đã khử trùng: KB không hạn 41/42 truy vấn có vùng cũ, KB có hạn 0 vùng cũ nhưng trúng 0/42.
> Antigravity đã review hai vòng; chưa merge. Bản sao báo cáo trong thư mục này đã chép lại bản mới nhất ngày 21/12.


## Góp ý của thầy và nhược điểm của bài
Toàn bộ kịch bản là tin đã đăng, chạy lại trên bản đóng băng; hệ thống chưa nhận dữ liệu thời gian thực và chưa có cơ chế hết hạn tin. Lớp thu thập tin (RSS) có chạy nhưng chưa nối vào luồng định tuyến.

## Việc thực sự đã làm (14/12/2026, máy ảo, không gọi LLM, không cần OSRM)
Trên nhánh `claude/rq3-kb` (chưa review, chưa merge), `scripts/run_rq3_kb.py` đo hai thứ trên knowledge base bản thử nghiệm:
1. **E1b, tỷ lệ trúng KB:** KB nạp vùng ngập chuẩn đã duyệt; tên đường của truy vấn lấy từ bộ trích luật của lớp thu thập tin.
2. **E3, độ mới và hết hạn:** dùng đồng hồ giả lập (một tin chưa duyệt thì không hiện; duyệt rồi thì hiện; quá hạn dùng thì biến mất) và đo đánh đổi của "hành lang" quanh tuyến.

## Kết quả chính
- E1b: trúng 14/42 khi bỏ sự kiện của chính truy vấn (leave-one-event-out); cận trên 26/42 nếu KB đã có sự kiện đó; bộ trích luật không tìm thấy đường nào ở 8/42. Điều kiện trúng là mọi đường đều có mục (bảo thủ có chủ ý).
- E3: chưa duyệt thì không hiện 42/42; hết hạn 6 giờ thì biến mất 42/42; vùng ngập thật trả về trong hành lang 1 km là 53/74. Biên hành lang nhỏ thì sót vùng thật, biên lớn thì né nhầm vùng của sự kiện khác.

## Khắc phục được gì
- Có một cơ chế cụ thể cho độ mới (tin có thời điểm, hạn dùng, trạng thái duyệt) và chứng minh hành vi hết hạn hoạt động trong mô phỏng.
- Chỉ ra đánh đổi của cách truy vấn theo hành lang thay vì chỉ nói "cần realtime".

## Chưa khắc phục được (nói thẳng)
- "Hết hạn thì biến mất" và "độ trễ gần 0" đúng theo cấu tạo, không phải bằng chứng chất lượng. Độ trễ cập nhật thật của hệ thống triển khai là độ trễ duyệt của con người.
- E1 và E4 đã chạy ngày 15/12 (xem mục cuối). Độ trễ so với Gemini thật chưa đo (cache ấm).
- Chỉ có 1/3 truy vấn trúng KB; `near()` (truy vấn hành lang) chưa nối vào luồng; không có dữ liệu thời gian thực thật.

## Tệp liên quan
- `BAN_SAO_RQ3_PRELIM_2026-12-14.md` (bản sao, nguồn trên nhánh `claude/rq3-kb`), `rq3_e1b_hitrate.json`, `rq3_e3_expiry.json`.
- Mã: nhánh `claude/rq3-kb`: `app/services/knowledge_base.py`, `scripts/run_rq3_kb.py`.

## Kết quả E1 và E4 (15/12/2026, do Claude Code chạy trên máy nhà, OSRM thật, 0 lượt Gemini)
Lệnh: KB nạp từ cache 42 ca (77 mục), `PERCEPTION_CACHE_DIR` trỏ cache cũ, khóa giả `cache-only`, `--allow-fallback`. Không dòng nào có `perception_source = gazetteer_fallback` (28 dòng `kb`, 14 dòng `gemini` = đọc từ cache, 0 lỗi).

**E4, không thoái lui.** PROPOSED qua KB: 35/42 an toàn (83,3%), B1 0/42. Từng ca trùng khớp với `data/results_rq2c_k2.csv` (0 ca khác kết quả). Trúng KB 28/42 (cao hơn 26/42 của E1b vì KB nạp từ chính 42 ca; đây là cận trên, không phải khả năng tổng quát).
Lưu ý: E4 là kiểm tra vòng tròn (KB nạp từ chính cache của 42 ca), chỉ chứng minh thêm KB không làm hỏng kết quả, không chứng minh KB tốt hơn.

**E1, độ trễ.** Trung vị: dòng trúng KB 88,8 ms (28 ca, trung bình 198,6 ms); dòng đọc cache 134,2 ms (14 ca, trung bình 744,2 ms). Cả hai nhánh đều là đọc từ ổ đĩa, chưa có lời gọi Gemini thật, nên đây **không** phải so sánh "KB so với Gemini". Độ trễ Gemini thật lấy từ lần chạy đóng băng: trung vị 2,0 s, p95 15,1 s. Đọc đúng: KB bỏ được bước gọi LLM, phần còn lại là định tuyến và vòng phản chiếu (p95 của cả lượt chạy này 1344 ms, nhưng đo khi cache ấm).

**Mốc thời gian (giờ VN):** 00:17:30 dựng KB (`kb_seed_20261215.jsonl`); 00:17:50 chạy xong (khoảng 20 giây), ghi `results_rq3_c2_20261215.csv`. Đây là lần Claude Code chạy trong phiên của nó, không phải lần dán lệnh ở terminal (lần đó thất bại vì khóa giả và đường dẫn cache). KB seed hết hạn TTL 6 giờ lúc khoảng 06:17 cùng ngày, muốn chạy lại phải dựng lại KB.

**c3 (00:24:09):** `results_rq3_c3_20261215.csv` chạy sau khi Claude Code sửa bộ trích xuất của KB (35/42 như c2, trúng KB 36/42 thay vì 28/42). Phần sửa này nằm trên nhánh `claude/rq3-kb`, chưa review, và đổi hành vi truy vấn KB nên c3 là cấu hình khác c2. Báo cáo c2 là lần chạy đã ghi cấu hình; c3 chỉ dùng sau khi review diff của bộ trích xuất.

## Kết quả E2: phát lại 41 bài có ngày đăng (15/12/2026, nhánh `claude/rq3-e2-replay`, chưa review)
16 lượt Gemini (được duyệt), 25 bài dùng lại cache. Mức tập vùng tránh, không định tuyến. Bản sao báo cáo: `BAN_SAO_RQ3_E2_REPLAY_2026-12-15.md`.
- **Hết hạn là cần thiết:** KB không hạn thì 40/41 truy vấn mang vùng cũ (trung bình 36,5 vùng/truy vấn); 10 lần "trúng KB" đều dựa mục cũ (tuổi trung vị 355 ngày). KB có hạn (TTL 6, 12, 72 giờ): 0 vùng cũ.
- **E2 không cho thấy KB có lợi:** với TTL thật, KB trúng 0/41 lần, vì các bài cách nhau nhiều năm (2011-2026); chỉ 6 cặp bài nằm trong 24 giờ, đều cùng sự kiện. Kết quả "0 vùng cũ" là hệ quả của dữ liệu và cấu tạo TTL.
- **KB không cứu lỗi Perception:** bỏ sót đường nêu đích danh 4/81 ở mọi điều kiện; gazetteer tĩnh bỏ sót 10/81 và luôn mang 118 vùng.
- Giới hạn: `posted_at` là ngày đăng; TTL là giả định; người duyệt là `experiment-seed`; 41 bài chỉ mô tả; không đo km đi vòng.
