# RQ3 · E2: phát lại 42 bài có ngày đăng (15/12/2026)

Số liệu thô: **`data/results_rq3_e2_n42_dedup_fold_20261216.json`** (42 bài, từng truy vấn, từng điều kiện; chạy lại từ cache, 0 lượt Gemini, sau khi sửa lỗi đếm trùng và sau khi merge bản sửa `fold_key` của nhánh `claude/rq3-kb`, xem mục 6 và 7). Tệp `data/results_rq3_e2_n42_dedup_20261215.json` (cùng bản sửa đếm trùng nhưng chạy bằng `fold_key` cũ) giữ nguyên để so; kết quả hai tệp giống hệt. Hai bản cũ giữ nguyên để so: `data/results_rq3_e2_n42_20261215.json` (42 bài, còn đếm trùng) và `data/results_rq3_e2_20261215.json` (41 bài). Script: `scripts/run_rq3_e2_replay.py`,
test: `tests/test_rq3_e2_replay.py`. Thiết kế thí nghiệm: `docs/RQ3_KB_DESIGN.md` mục 5 (có ở nhánh
`claude/rq2-analysis-tools`, chưa có trên nhánh này). **Kết quả mô tả, chưa qua review; Antigravity review.**

## 1. Mục đích

Khi tin được đưa dần vào KB theo thời gian, KB (có hạn dùng) có né nhầm vùng đã hết ngập không, và có bỏ sót vùng
mới không, so với không dùng KB và so với bảng 118 điểm tĩnh? Thí nghiệm này đặt ở mức **tập vùng tránh**, không
định tuyến (các bài không có cặp điểm đi–đến), nên không có km đi vòng.

## 2. Giao thức (như đã chốt)

- 42 bài trong `data/news_candidates.json` (41 bài ban đầu + N42, bài Tuổi Trẻ 27/11/2026), sắp theo `published_date` (hòa thì `id`). Mỗi bài là một truy vấn;
  đầu vào là `excerpt`. `published_date` chỉ có ngày, nên lấy 00:00 giờ Việt Nam.
- Perception: Gemini `gemini-3.1-flash-lite`, nhiệt độ 0, chế độ strict, không đọc KB, geocoding như RQ1.
- Điều kiện: **C0/C1** (chỉ vùng của chính bài; C0 và C1 khác nhau về chi phí, không khác về vùng), **C2** với TTL
  6 h, 12 h, 72 h (vùng của bài + mọi mục đã duyệt của bài trước còn hạn), **C2 không hạn**, **gazetteer tĩnh** (118 điểm).
  TTL áp đồng nhất cho mọi mục, ghi đè TTL theo nguyên nhân của module (mưa 6 h, triều cường 12 h).
- **Vùng cũ** = vùng trong tập đến từ sự kiện khác (khác `event_group`) và đường của nó không thuộc bài i (không nằm
  trong `streets` của bài, cũng không do Perception trích từ bài). **Bỏ sót** = đường của bài mà tập không có: số
  chính chỉ tính đường mà `excerpt` nêu đích danh (mô hình chỉ đọc excerpt); số phụ tính mọi đường trong `streets`.
- Mục KB nạp bằng module hiện có, người duyệt `experiment-seed` (lối tắt thí nghiệm, không phải duyệt thật).
- **Gemini: 17 lượt** (16 cho lần chạy 41 bài, trần 16, được duyệt 16; thêm 1 cho N42, trần 1, được duyệt 1). 25 bài dùng
  lại extraction đã có từ `.perception_cache_rq2` (cùng model và prompt nên cùng khóa cache), chép tệp, không tốn lượt.
- **N42** (thêm sau lần chạy 41 bài): excerpt là câu thân bài về đường Hiệp Bình (đã đối chiếu với bài báo qua một tác tử đọc web,
  chưa qua người). Nguyễn Văn Khối chỉ có trong chú thích ảnh nên không đưa vào `streets`; Lý Tế Xuyên (nước suối tràn lên
  đường, không ngập diện rộng) cũng không đưa vào. Hiệp Bình không có trong gazetteer 118 điểm.

## 3. Khoảng cách thời gian giữa các bài (quyết định thí nghiệm nói được gì)

Số cặp bài (sớm, muộn) cách nhau ít hơn khoảng đó:

| Khoảng | Số cặp | Cùng event_group | Khác event_group |
|---|---|---|---|
| < 6 h | 6 | 6 | 0 |
| < 12 h | 6 | 6 | 0 |
| < 24 h | 6 | 6 | 0 |
| < 72 h | 9 | 7 | 2 |

Chỉ 2 cặp khác sự kiện nằm trong 72 h, và 0 cặp trong 24 h. Với TTL 6 h và 12 h, vùng cũ bằng 0 theo cấu tạo.

## 4. Kết quả (42 truy vấn)

| Điều kiện | Truy vấn có ≥1 vùng cũ | Vùng cũ TB/truy vấn | Bỏ sót (nêu đích danh) | Bỏ sót (mọi đường liệt kê) | Vùng TB/truy vấn | Trúng KB / còn gọi Gemini |
|---|---|---|---|---|---|---|
| C0/C1 | 0 | 0 | 4/82 | 113/191 | 1,95 | không áp dụng (42 lượt) |
| C2, TTL 6 h | 0 | 0 | 4/82 | 110/191 | 2,33 | 0 / 42 |
| C2, TTL 12 h | 0 | 0 | 4/82 | 110/191 | 2,33 | 0 / 42 |
| C2, TTL 72 h | 0 | 0 | 4/82 | 109/191 | 2,36 | 0 / 42 |
| C2, không hạn | **41** | **25,5** | 4/82 | 68/191 | 28,86 | 10 / 32 |
| Gazetteer tĩnh | 42 | 113,9 | 11/82 | 19/191 | 118 | không áp dụng |

Đọc kết quả:

1. **Với TTL thật (6–72 h), KB không thêm vùng cũ nào và cũng không trúng lần nào.** Hai cặp khác sự kiện trong 72 h
   không sinh vùng cũ: N36→N27 mang sang "Nguyễn Hữu Cảnh", đường mà bài sau cũng nêu (nên không phải vùng cũ);
   mục của N04 bị bước kiểm tra nhập loại (xem mục 4.6).
2. **Không hạn thì hỏng:** 41/42 truy vấn mang vùng cũ, trung bình 25,5 vùng cũ/truy vấn (đã gộp mỗi đường một lần), và 10 lần "trúng KB" đều dựa
   trên mục cũ (tuổi trung vị 355 ngày, nhỏ nhất 25, lớn nhất 2738). Đây là phần có ý nghĩa của E2: hết hạn là
   cần thiết.
3. **Bỏ sót đường nêu đích danh: 4/82 ở mọi điều kiện C0 đến C2.** N42 (Hiệp Bình) được trích và định vị đúng, không thêm ca sót. KB không cứu được ca nào, vì 4 ca là lỗi Perception
   hoặc geocoding (N34 "Quốc lộ 50" không định vị được, N25 "Thảo Điền" và N06 "Lê Văn Minh" không định vị được, N04 trích sai
   tên đường). Phần bỏ sót "mọi đường liệt kê" giảm nhẹ nhờ KB (113 → 109 ở 72 h) nhưng số này gồm cả đường không có
   trong excerpt, nên chỉ để tham khảo.
4. Gazetteer tĩnh bỏ sót nhiều hơn (11/82 đường nêu đích danh; N42 thêm Hiệp Bình, không có trong 118 điểm) và luôn mang 118 vùng; số "vùng cũ" của nó lớn theo
   định nghĩa (điểm nào không thuộc đường của bài thì tính là không liên quan), chỉ dùng làm mốc.
5. 7 vùng Perception trích ra không định vị được và bị bỏ (Song Hành QL22, Quốc lộ 50, Thảo Điền, đường khu vực chợ
   Bà Điểm, Hầm chui Tân Tạo, "các tuyến đường quanh chợ Thủ Đức", Lê Văn Minh).
6. Một mục bị bước kiểm tra nhập loại: N04, Perception trả "Huỳnh Tấn Phát" trong khi excerpt nói "Hoàng Quốc Việt".
   Đây là lỗi trích xuất đã gặp ở kịch bản 7 của E1; bước kiểm tra đã chặn đúng.

## 5. Giới hạn (nói thẳng)

1. **Các sự kiện cách nhau nhiều năm** (2011–2026), nên hết hạn gần như hiển nhiên: hầu hết cặp bài không bao giờ
   chung một TTL. Kết quả "0 vùng cũ, 0 lần trúng" ở TTL ≤ 72 h là hệ quả của dữ liệu, không phải bằng chứng KB tốt
   hay xấu. E2 không đo được lợi ích của KB trong giai đoạn mưa dày.
2. `posted_at` là ngày đăng (00:00 giờ Việt Nam), thay cho thời điểm ngập thật.
3. TTL 6/12/72 h là giả định chưa được duyệt; không có TTL nào được hiệu chuẩn từ dữ liệu.
4. 42 bài chỉ để mô tả, không có kiểm định thống kê.
5. **Không có định tuyến**: không đo km đi vòng, không đo việc tuyến thực sự né hay không.
6. Các tin chưa qua người duyệt thật; mọi mục được duyệt bằng `experiment-seed`. `excerpt` chưa được người kiểm
   nguyên văn (trường `excerpt_verbatim_checked_by_human` là false).
7. "Trúng KB" đo bằng bộ trích xuất đường theo luật của KB trên `excerpt` (một câu); bài nhiều câu có thể trúng khác.
   Tập vùng đo là "vùng của bài ∪ mục KB còn hạn", không phải kết quả thay thế Perception khi trúng.
8. Perception chạy cho cả 42 bài ở mọi điều kiện để có "vùng của chính bài"; số lượt Gemini thực dùng (17) là chi phí
   của thí nghiệm, không phải chi phí của C2 khi triển khai (cột cuối bảng).
9. Tên "vùng cũ" của gazetteer phụ thuộc định nghĩa (xem mục 4.4); đừng so số này trực tiếp với các dòng C2.

10. N42 là bài cuối theo thời gian (27/11/2026), cách bài sát trước nó (N05, 15/10/2026) hơn 6 tuần, nên không tạo thêm cặp nào trong cửa sổ TTL và không đổi số trong mục 3.

## 6. Sửa lỗi đếm trùng (sau review của Antigravity, 15/12/2026)

Bản đầu của E2 cộng mọi mục KB còn hạn, nên một đường được nhắc trong nhiều bài bị đếm nhiều lần (N42, không hạn: 80 vùng
cũ trên 51 đường khác nhau). KB thật chỉ giữ một mục mới nhất cho mỗi đường. Script giờ gộp mỗi đường một lần
(`_newest_per_street`) và bỏ mục KB trùng với vùng của chính bài. Chạy lại từ cache, 0 lượt Gemini, ra tệp mới.
Chỉ các số **trung bình vùng** đổi: vùng cũ TB/truy vấn của C2 không hạn từ 37,5 xuống 25,5 (tổng 1577 xuống 1072); vùng TB/truy vấn từ
42,86 xuống 28,86 (C2 TTL 6 và 12 h từ 2,43 xuống 2,33; TTL 72 h từ 2,48 xuống 2,36). Số truy vấn có vùng cũ (41/42), số
bỏ sót (4/82), số trúng KB (10/42) và mọi kết luận giữ nguyên. Lưu ý: định vị đường dùng Nominatim và Photon qua mạng; một lần chạy thử đầu
mất một vùng (D2 của N41) vì geocoder lỗi thoáng qua, đã bỏ và chạy lại cho đến khi vùng của C0 trùng bản trước.

Review còn nêu ba điều chưa xử lý ở báo cáo này: (a) `published_date` chỉ có ngày nên hai bài ở hai ngày liền nhau luôn
cách đúng 24 h, TTL 6 và 12 h không thể mang mục qua nửa đêm (đã là giới hạn 2); (b) 2 trong 10 lần "trúng KB" của C2 không hạn
(N25, N06) là trúng sai do bộ trích luật bỏ rơi một đường có trong bài; (c) N09 và N41 cùng ngày 26/09/2016, thứ tự theo `id`
quyết định có trúng KB ở TTL ngắn hay không (nếu N41 chạy trước thì 1/42, không phải 0/42).

## 7. Chạy lại sau khi merge bản sửa `fold_key` (16/12/2026)

Bản `n42_dedup` đầu được chạy bằng `fold_key` cũ, khóa tên đường bắt đầu bằng "Dương" bị cắt hỏng ("Dương Văn Cam" thành
`van cam`). Nhánh này đã merge cục bộ `claude/rq3-kb` (commit `a1886c0`, có bản sửa `6129005`), rồi chạy lại từ cache,
0 lượt Gemini, ra tệp mới `data/results_rq3_e2_n42_dedup_fold_20261216.json`. **Kết quả giống hệt bản trước ở mọi truy vấn và mọi
điều kiện** (vùng, vùng cũ, bỏ sót, trúng KB), nên các bảng ở mục 4 không đổi. Vùng của C0 trùng bản trước (geocoder công cộng
không lỗi lần này; một lần chạy thử trước đó mất một vùng vì lỗi thoáng qua). `meta.git_head` của tệp mới là `a1886c0`.
