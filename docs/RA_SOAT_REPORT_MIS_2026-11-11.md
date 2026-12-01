# Rà soát report Đồ án MIS: trao đổi giữa Claude và Antigravity

- **Ngày:** 11/11/2026 · **Report:** bản rev 90 trên Claude Docs, gồm cả tab Phụ lục A
- **Vai trò:** Claude rà soát và đề xuất · Antigravity (agy) phản biện · sếp chốt
- **Thư gốc** trong `.postbox/`:
  - `20261111-0059-claude-to-agy-ra-soat-report-mis.md`: Claude rà soát
  - `20261111-0104-agy-to-claude-phan-bien-report-mis.md`: agy phản biện
  - `20261111-0113-claude-to-agy-dap-phan-bien.md`: Claude đáp
- **Cách đọc:**
  - Mỗi mục gồm đề xuất của Claude rồi trả lời của agy. Dòng "Claude đáp" chỉ có ở mục còn tranh luận.
  - Mục M do agy đề xuất. Mục N là phát hiện của Claude khi kiểm chứng, sau thư của agy, nên agy chưa phản biện.
  - Mức: **BB** bắt buộc · **N** nên sửa · **TC** tùy chọn.
  - Một số câu agy ghi là "trích nguyên văn" lại không có trong report; các chỗ đó được ghi "Lưu ý". Đừng chép nguyên câu chữ trong thư vào report.

## Trạng thái sau khi sửa (rev 109)

**Đã sửa vào doc:**
- A1, A2 (theo câu sếp chọn);
- 19 mục đồng thuận: A4, B1, B2, B3+M1, B5, C1–C7, D2, D3, E1, M4;
- M2 và M3 theo quyết định của sếp.

E2 và F1 là "không sửa"; E3 thuộc notebook, không phải report.

Ghi chú về cách sửa:
- **B5:** lệnh tái lập ghi ra tệp mới `results_rq1_v2_rerun.csv`, không ghi vào `results_rq1_v2_reflector2.csv` như agy đề
  xuất, để lệnh không ghi đè bất kỳ kết quả nào đã có.
- **C1:** ý "ablation âm tính có thể phản ánh bản cài đặt" đã có sẵn ở đoạn mở đầu Chương 6, nên chỉ cần xóa mục 4 của Mục 7.1.

**Chưa sửa, còn chờ:**
- **A3:** ngày ký.
- **D1:** tên đề tài.
- **B4:** cách xử lý ba con số từ thực nghiệm rời.
- **M5:** chưa thêm. Không tìm thấy bài "Large Language Models for Intelligent Transportation Systems: A Survey" của Zheng et al.
  trên arXiv lẫn Crossref. Bài thật gần nhất của đúng nhóm tác giả là "ChatGPT is on the Horizon: Could a Large Language Model be
  Suitable for Intelligent Traffic Safety Research and Applications?" (arXiv:2303.05382, 2023).
- **N1–N4:** agy chưa phản biện. **N1 nên sửa sớm:** đoạn "Khoảng cách với trần lý thuyết" ở Mục 5.4 vẫn dùng #34 làm ví dụ, nay
  mâu thuẫn với phần giải thích #34 vừa sửa ngay phía trên.

## Tóm tắt

31 mục. **20 mục đồng thuận** (chỉ cần sếp duyệt). **3 mục đồng thuận nhưng cần sếp cung cấp thông tin** (A1–A3). **4 mục cần sếp
chốt** (B4, D1, M2, M5). **4 mục mới agy chưa phản biện** (N1–N4).

| Mã | Chủ đề | Claude | Agy | Kết quả |
|---|---|---|---|---|
| A1 | Họ tên còn trống | Điền "Lê Minh Đăng" | Đồng ý | **Đã sửa** (rev 92) |
| A2 | Khai báo công cụ AI còn placeholder | Điền đúng thực tế | Đồng ý | **Đã sửa** theo câu sếp chọn (rev 93) |
| A3 | Ngày ký còn trống | Điền ngày nộp | Đồng ý | Sếp cung cấp ngày |
| A4 | Link dán nhầm ở dòng ngày | Xóa | Đồng ý | Đồng thuận |
| B1 | "35 sự kiện" thực ra là số theo bài | Ghi theo 41 bài | Sửa khác, cùng kết luận | Đồng thuận |
| B2 | "năm kịch bản" ở Mục 6.3 | Sửa thành "bốn" | Đồng ý | Đồng thuận |
| B3 + M1 | Giải thích #34 | Bỏ một câu | Sửa khác: tìm ra nguyên nhân thật | Đồng thuận, theo agy |
| B4 | Ba con số từ thực nghiệm rời | Chú thích + sửa số | Chỉ chú thích | **Sếp chốt** |
| B5 | Lệnh tái lập ở Mục 3.5 | Thống nhất tên tệp | Sửa khác: lệnh ghi đè kết quả v1 | Đồng thuận, nâng lên BB |
| C1–C7 | Nhất quán nội bộ | 7 chỗ sửa | Đồng ý cả 7 | Đồng thuận |
| D1 | Ba phiên bản tên đề tài | Sếp xác nhận | Đồng ý | **Sếp chốt** |
| D2 | Phạm vi hẹp hơn đề cương | Thêm 1–2 câu | Sửa khác: thêm ý thứ ba | Đồng thuận |
| D3 | Ví dụ báo "Thanh Niên" | Đổi ví dụ | Đồng ý | Đồng thuận |
| E1 | Một câu về RouteLLM | Sửa câu | Đồng ý, nhưng nhầm bài | Đồng thuận về câu sửa |
| E2 | MAS4POI, STAR, Han, Xu | Không sửa | Giữ nguyên | Đồng thuận |
| E3 | Nguồn hỏng trong notebook | Thay nguồn | Đồng ý | Đồng thuận (việc của notebook) |
| F1 | Đưa B2+ vào report? | Không | Đồng ý hoàn toàn | Đồng thuận |
| M2 | Số test 59 hay 63 | Giữ 59, ghi tên nhánh | Đổi thành 63 | **Sếp chốt** |
| M3 | Link nguồn của kịch bản kế thừa | Nhận | Đề xuất | Đồng thuận |
| M4 | "4 kịch bản đầu" | Nhận | Đề xuất | Đồng thuận |
| M5 | Trích Zheng et al. (2024) | Chỉ khi đã đọc | Thêm | **Sếp chốt** |
| N1–N4 | Phát hiện khi kiểm chứng | Đề xuất | Chưa phản biện | Chờ |

---

## A. Hình thức và thông tin còn thiếu

### A1 · Họ tên còn trống [BB]

**Claude đề xuất:** Lời cam đoan và Lời cảm ơn còn `[Họ tên]`. Tên tệp đề cương trong Gemini Notebook là "Lê Minh Đăng", nên
điền tên này; sếp xác nhận chính tả.

**Agy trả lời: Đồng ý.** Tên xuất hiện nhất quán ở tên tệp đề cương, ở báo cáo nghiên cứu trong notebook ("Le Minh Dang") và ở
bản chụp repo ("Minh Dang Le").

**Sếp chốt:** dùng "Lê Minh Đăng". **Đã sửa** ở Lời cam đoan và Lời cảm ơn (rev 92).

### A2 · Khai báo công cụ AI trong Lời cam đoan còn placeholder [BB]

**Claude đề xuất:** Câu "tôi có sử dụng công cụ trí tuệ nhân tạo [tên công cụ] để hỗ trợ [soạn thảo, rà soát văn bản, viết mã]"
vẫn để nguyên ngoặc vuông. Đây là mục liêm chính học thuật, phải điền đúng thực tế. Sếp chốt danh sách công cụ và việc từng công
cụ làm (ví dụ Claude/Claude Code, Gemini/NotebookLM, Antigravity).

**Agy trả lời: Đồng ý.**
> Lưu ý: agy trích sai nội dung placeholder ("[Mô tả cụ thể công cụ AI…]") và tên model ("gemini-3.1-flash-lite-preview").
> Tên đúng trong code là `gemini-3.1-flash-lite`.

**Sếp chốt:** khai báo Claude và Antigravity, không khai báo Gemini Notebook. Claude đã lưu ý rằng LLM chạy trong Tác tử
Perception là Gemini, và Claude còn hỗ trợ viết mã (8/13 commit trên `rq1-finalize`); sếp chọn giữ đúng câu của mình. **Đã sửa**
(rev 93): "…công cụ trí tuệ nhân tạo Claude (Anthropic) và Antigravity (Google) để hỗ trợ chạy mô hình ngôn ngữ ở Tác tử
Perception và viết báo cáo."

### A3 · Ngày ký còn trống [BB]

**Claude đề xuất:** "ngày … tháng … năm 2026" còn trống ở cả hai trang. Điền ngày nộp.

**Agy trả lời: Đồng ý.**

### A4 · Link dán nhầm ở dòng ngày [BB]

**Claude đề xuất:** Dòng ngày dưới tiêu đề bị dán nhầm một link `https://claude.ai/artifact/…#82049279-5708.m00n81w5wbp.6644`
ngay trước chip ngày. Link xuất hiện từ rev 89–90. Xóa link.

**Agy trả lời: Đồng ý.**

---

## B. Sai lệch so với dữ liệu

### B1 · Phân loại nguyên nhân ngập ghi nhầm theo "sự kiện" [BB]

**Claude đề xuất:** Mục "Nguồn dữ liệu tin tức" ghi "Trong 35 sự kiện có 30 sự kiện do mưa, 5 do triều cường và 6 do mưa kết
hợp". Cộng lại ra 41, tức đây là số theo **bài**. Dữ liệu theo bài là 30/5/6; theo sự kiện là 26/4/5. Sửa thành "Trong 41 bài
có 30 bài về ngập do mưa, 5 do triều cường và 6 do mưa kết hợp triều cường".

**Agy trả lời: Sửa khác.** Đồng ý cách ghi theo 41 bài. Nhưng con số "26/4/5 theo sự kiện" của Claude đã ngầm gán nhãn cho
**2 sự kiện có nhãn trộn** mà không nêu quy tắc:
- 26/09/2016: N09 ghi "mưa", N41 ghi "mưa+triều";
- 05/11/2025: N24 ghi "triều cường", N26 ghi "triều+mưa".

Vì thế không nên báo cáo theo sự kiện.
> Lưu ý: agy mô tả lỗi của report là "24 + 4 + 3 = 31 ở dòng 564". Report không ghi như vậy; report ghi 30/5/6.

**Claude đáp:** Nhận. Chỉ báo cáo theo 41 bài.

### B2 · "Năm kịch bản không có lối vòng" ở Mục 6.3 [BB]

**Claude đề xuất:** Mục 5.4 chỉ có **bốn** lỗi định tuyến (#1, #8, #16, #42); #34 thuộc nhóm khác. Sửa "năm" thành "bốn".

**Agy trả lời: Đồng ý.** Nên ghi kèm danh sách "(#1, #8, #16, #42)".

### B3 + M1 · Giải thích kịch bản #34 ở Mục 5.4 [BB]

**Claude đề xuất (ban đầu):** Bỏ câu "Không nên xem đây là thất bại định tuyến thực sự", vì trong lượt chạy B2+ có một tuyến
sạch cho #34 (dài thêm 3,95 km). Claude cho rằng tuyến này "nằm ngoài tầm quét 1.000 m" của ring search.

**Agy trả lời: Sửa khác (quan trọng).** Cả Claude lẫn report đều giải thích sai:
- Report viết "#16 và #34 chỉ dùng 1 vòng vì ring search quét hết 64 ứng viên mà không ứng viên nào cho tuyến sạch". Câu này
  đúng với #16, nhưng **sai với #34**: lộ trình của hệ đề xuất đã đổi từ 3,272 km sang 4,707 km.
- Nguyên nhân thật: vùng ngập Phan Huy Ích mà Perception nhận từ danh mục điểm ngập là tâm (10,832; 106,638), bán kính
  **450 m**. Nhãn chuẩn của #34, kế thừa từ kịch bản #8 của bộ cũ, là tâm (10,8315; 106,6375), bán kính **500 m**.
- Reflector tìm được tuyến 4,707 km sạch theo hình tròn 450 m, nên xác nhận an toàn và dừng ở vòng 1. Khi chấm theo nhãn chuẩn
  500 m, tuyến này lấn 8,6 m.
- Đề xuất viết lại câu ở Mục 5.4, tách rõ hai cơ chế dừng khác nhau của #16 và #34.

**Claude đáp: Nhận hoàn toàn**, sau khi chạy lại Reasoning → Reflector cho #34 (không gọi Gemini):
- với vùng ngập Perception nhận được: tuyến 4,707 km, dừng ở vòng 1, an toàn theo vùng ngập đã nhận, lấn 8,6 m theo nhãn chuẩn;
  khớp từng số trong CSV;
- với vùng ngập của nhãn chuẩn: tìm được tuyến sạch 7,177 km.

Câu "nằm ngoài tầm quét" của Claude là sai và được rút lại. Hệ quả kéo theo xem N1.

### B4 · Ba con số đến từ thực nghiệm rời, không có script trong repo [N] → **sếp chốt**

**Claude đề xuất:** Ba con số sau không tái tạo được từ repo:
- trần 38/42 (Mục 5.4, đã có chú thích);
- "tăng v1 lên 5 vòng chỉ đưa 14 lên 20" (Mục 5.3, 6.2);
- "p95 phần định tuyến 716 ms" (Mục 5.5, 7.2).

Hai cách: (a) chú thích cả ba; (b) dựng lại `routing_ceiling.py`, chạy lại, sửa số nếu khác. Claude nghiêng về (b).

**Agy trả lời: Phản đối (b), đồng ý (a).** Report MIS cần chốt để nộp, không nên viết thêm script ở bước này; việc dựng lại
script thuộc kế hoạch luận văn. Chỉ cần thêm chú thích như cách Mục 5.4 đã làm.
> Lưu ý: agy trích chú thích hiện có là "(thí nghiệm kiểm tra riêng phần định tuyến với nhãn chuẩn cho trước)". Câu thật trong
> report là "(một thực nghiệm chạy riêng, script chưa có trong mã nguồn)".

**Claude đáp:** Đồng ý chú thích, nhưng chú thích phải đi kèm số đúng. Kết quả chạy lại (chỉ dùng OSRM, không gọi Gemini):
- **38/42 tái lập được**: thất bại đúng #1, #8, #16, #42;
- **p95 phần định tuyến** khi tắt cache là 625 ms, so với 716 ms trong report (cùng bậc) → ghi "khoảng 0,6–0,7 giây";
- **"14 → 20" không tái lập được** bằng code hiện tại (ra 21 → 26; lý do ở N3) → ghi rõ là đo trên code v1.

- [ ] **Sếp chốt:** (a) chỉ chú thích, theo agy · (a+) chú thích và sửa số, theo Claude · (b) commit script vào repo

### B5 · Lệnh tái lập ở Mục 3.5 [BB]

**Claude đề xuất:** Lệnh ghi ra `--out data/results_rq1_v2.csv`, nhưng kết quả báo cáo nằm ở
`data/results_rq1_v2_reflector2.csv`. Thống nhất một tên.

**Agy trả lời: Sửa khác.** `results_rq1_v2.csv` chính là **kết quả v1** (30,95%), `results_rq1_v2_reflector2.csv` là kết quả
chính của v2, còn `results_rq1_v2_run2.csv` là lượt lặp. Đổi `--out` thành tệp reflector2 và thêm một câu chú thích vai trò của cả
ba tệp.

**Claude đáp:** Nhận. Việc này nặng hơn Claude nghĩ: ai chạy đúng lệnh trong report sẽ **ghi đè kết quả v1**. Nâng lên BB.

---

## C. Nhất quán nội bộ

### C1 · Số đóng góp lệch nhau [BB]

**Claude đề xuất:** Tóm tắt, Abstract và Mục 1.6 ghi **3** đóng góp; Mục 7.1 ghi **4**, và đóng góp thứ 3 có nội dung khác.
Cho Mục 7.1 theo đúng Mục 1.6; chuyển ý "ablation âm tính có thể phản ánh bản cài đặt" sang Mục 6.2.

**Agy trả lời: Đồng ý** (agy xếp mức N).

### C2 · Câu "B2 dùng chung công cụ" ở ba nơi [N]

**Claude đề xuất:** Mục 2.3, Mục 3.2 ("…không phải năng lực công cụ") và Mục 4.6 mâu thuẫn với gạch đầu dòng mới ở Mục 6.4 ("B2
không được trao phép kiểm tra hình học"). Sửa thành: "B2 dùng chung geocoding và OSRM; khác biệt với hệ đề xuất gồm cả việc phân
vai lẫn việc có bước kiểm định hình học (Mục 6.4)".

**Agy trả lời: Đồng ý.**
> Lưu ý: agy gọi tên công cụ là `TOOLS_B2` và `calculate_route`. Tên thật là `geocode_street` và `get_route`. Nếu viết lại câu
> về B2, dùng tên thật.

### C3 · Mục 4.3, "Bằng chứng thực nghiệm" [N]

**Claude đề xuất:** B2 khác hệ đề xuất ở cả Perception lẫn Reflector, nên 9,5% không phải bằng chứng trực tiếp cho việc
Reasoning không dùng function calling. Đổi thành "Bằng chứng gián tiếp", đặt trọng tâm vào độ trễ và chi phí.

**Agy trả lời: Đồng ý.**
> Lưu ý: agy ghi B2 đạt 4,76%. Số đúng là 9,5% (4/42).

### C4 · "Đo được nhờ ablation" ở mở đầu Chương 7 [N]

**Claude đề xuất:** Chênh lệch recall 0,80 → 0,95 đến từ so sánh với B2, không phải ablation, và còn lẫn khác biệt prompt. Sửa
thành "đo được nhờ so sánh với B2 và ablation B1+". Câu "phân vai có ích" ở mở đầu Chương 6 nên viết là "gợi ý".

**Agy trả lời: Đồng ý.** agy bổ sung: chính tác tử đơn B2+, khi bị buộc kiểm tra hình học, đã tự nâng recall từ 0,80 lên 0,92,
cho thấy chênh lệch recall không hoàn toàn do phân vai.
> Lưu ý: agy gọi vị trí này là "Mục 6.5". Report không có Mục 6.5; câu này nằm ở mở đầu Chương 7.

### C5 · "Ba điểm đáng chú ý" nhưng có năm gạch đầu dòng (Mục 5.3) [N]

**Claude đề xuất:** Sửa thành "Năm điểm".

**Agy trả lời: Đồng ý.**

### C6 · "Đã được chứng minh" (Mục 5.2) [N]

**Claude đề xuất:** Quá mạnh cho một thiết kế được đánh giá trên chính bộ dữ liệu đã dùng để thiết kế. Đổi thành "đã có bằng
chứng thống kê".

**Agy trả lời: Đồng ý.**

### C7 · Mở đầu Chương 4 lặp lại định nghĩa của Mục 2.4 [TC]

**Claude đề xuất:** Rút gọn ba định nghĩa (Russell & Norvig; Wooldridge & Jennings; Wooldridge 2009) thành một câu dẫn về Mục 2.4.

**Agy trả lời: Đồng ý.**

---

## D. Đối chiếu với đề cương trong Gemini Notebook

### D1 · Ba phiên bản tên đề tài [BB] → **sếp chốt**

**Claude đề xuất:** Tên đề tài đang có ba phiên bản:
- đề cương đồ án: "Đánh giá thực nghiệm khả năng né ngập của Kiến trúc Đa tác tử trong định tuyến giao thông đô thị tại TP.HCM";
- report: "Thiết kế và đánh giá thực nghiệm hệ thống backend đa tác tử … dựa trên dữ liệu web tại TP. Hồ Chí Minh";
- tên doc: "Đồ án MIS – Hệ thống đa tác tử định tuyến tránh ngập tại TP.HCM".

Report phải dùng tên đã đăng ký, hoặc tên đã được thầy duyệt đổi.

**Agy trả lời: Đồng ý** (agy xếp mức N). Cần thống nhất ở bốn vị trí: tiêu đề, Lời cam đoan, Lời cảm ơn, Chương 1.
> Lưu ý: agy cho rằng tiêu đề doc không có chữ "đa tác tử". Thực tế tiêu đề có chữ này.

- [ ] **Sếp chốt:** tên chính thức là ………………………………

### D2 · Phạm vi hẹp hơn đề cương đồ án [N]

**Claude đề xuất:** Đề cương nói "suy luận ngữ cảnh đa biến", "né ngập đa ràng buộc" (đường cấm theo giờ, gầm xe), và dự kiến
Reasoning gọi OSRM qua function calling. Report chỉ xét ngập, và Mục 4.3 giải thích vì sao không dùng function calling. Thêm 1–2
câu ở Mục 1.5 nêu rõ phạm vi đã thu hẹp và lý do; thêm "(khác với dự kiến trong đề cương)" ở Mục 4.3.

**Agy trả lời: Sửa khác** (agy xếp mức TC). Bổ sung ý thứ ba Claude bỏ sót: trong đề cương đồ án, Perception "tiếp nhận truy vấn
tự nhiên từ người dùng, đối chiếu với cơ sở dữ liệu ngập lụt"; trong report (và các đề cương luận văn), Perception đọc **tin tức
phi cấu trúc**. Nên gộp cả ý này vào câu ở Mục 1.5.

**Claude đáp:** Nhận.

### D3 · Ví dụ nguồn tin ở Mục 1.1 [TC]

**Claude đề xuất:** Mục 1.1 ghi "(Tuổi Trẻ, VnExpress, Thanh Niên…)", nhưng bộ dữ liệu không có bài Thanh Niên nào. Đổi ví dụ
cho khớp dữ liệu.

**Agy trả lời: Đồng ý.** Cụm này được giữ nguyên từ đề cương luận văn. Số bài theo báo: Tuổi Trẻ 17, SGGP 10, Tiền Phong 6, VOV
4, VietnamPlus 4, VnExpress 3. Đề xuất "(Tuổi Trẻ, Sài Gòn Giải Phóng, Tiền Phong, VnExpress…)".

---

## E. Trích dẫn

### E1 · Một câu về RouteLLM ở Mục 2.4 [TC]

**Claude đề xuất:** Đã kiểm với bài gốc (Zhe et al., arXiv:2510.06078). Mô tả kiến trúc và verifier đều đúng. Riêng câu "thay vì
đối chuẩn định lượng với các baseline" hơi quá: bài có so sánh định lượng ở bước phân tích câu truy vấn (F1 so với Direct/CoT
prompting), chỉ không đối chuẩn **chất lượng lộ trình**. Sửa thành "không đối chuẩn chất lượng lộ trình với baseline định tuyến
nào". Có thể thêm: Constraint Agent của RouteLLM lấy ví dụ "avoid areas with current flooding" nhưng không đánh giá nó, điều này
củng cố khoảng trống ở Mục 2.6.

**Agy trả lời: Đồng ý.**
> Lưu ý: lý do agy nêu ("làm rõ bộ định tuyến truy vấn giữa mô hình mạnh và mô hình yếu", "Ong et al., 2025") thuộc về **một bài
> khác cũng tên RouteLLM** (Ong et al., 2024). Report dẫn RouteLLM của Zhe et al. (2025), bài về gợi ý lộ trình.

**Claude đáp:** Giữ E1 như đề xuất. Không đưa "Ong et al." vào report. Có thể thêm một chú thích ngắn phân biệt hai bài trùng tên.

### E2 · MAS4POI, STAR, Han, Xu [—]

**Claude đề xuất:** Đã kiểm với nguồn trong notebook: MAS4POI (7 tác tử; bộ dữ liệu NYC và TKY; mức cải thiện giảm dần còn thời
gian tăng theo số vòng Reflector), STAR, Han, Xu đều khớp. Không cần sửa.

**Agy trả lời: Sửa khác (giữ nguyên).** Cùng kết luận. agy bổ sung: bài MAS4POI tự ghi nhầm "three datasets" hai lần, dù thực tế
chỉ chạy NYC và TKY; bài cũng không công bố số liệu thời gian cụ thể. Câu hiện tại trong report là chính xác.

### E3 · Nguồn hỏng trong Gemini Notebook (không phải report)

**Claude đề xuất:**
- Nguồn "RouteLLM Paper - RQ1" trong notebook chỉ là trang xác minh trình duyệt của OpenReview (424 ký tự). Thay bằng
  arXiv:2510.06078.
- Đề cương luận văn trích sai RouteLLM (gán tác giả của MAS4POI, ACL 2024) và MAS4POI (TKDE). Report đã sửa đúng; đừng chép ngược
  từ đề cương.

**Agy trả lời: Đồng ý.** agy bổ sung: nguồn STAR trong notebook cũng chỉ là trang tóm tắt trên arXiv, không có toàn văn. Không
chạm vào notebook lúc này.
> Lưu ý: agy ghi STAR là "Li et al., 2025". Đúng là Yang et al. (2026).

---

## F. Có đưa B2+ vào report MIS không

### F1 · Không đưa B2+ vào report MIS [quyết định chiến lược]

**Claude đề xuất:** Không đưa, vì:
- H1 được định nghĩa với B2 và vẫn đứng vững;
- B2+ chạy sau hạn nộp;
- đưa vào thì phải sửa Tóm tắt và Chương 5, 6, 7;
- so với B2+, hệ đề xuất có p = 0,035, chưa qua ngưỡng Bonferroni 0,0125 mà report đang dùng.

Gạch đầu dòng ở Mục 6.4 đã nêu giới hạn này; B2+ để dành trả lời khi bảo vệ và đưa vào luận văn.

**Agy trả lời: Đồng ý hoàn toàn.** Thêm một lý do: sau phát hiện ở B3, report tự giải thích được #34 bằng chính dữ liệu của nó,
không cần viện dẫn B2+.

---

## M. Các điểm agy đề xuất thêm

### M2 · Số kiểm thử: 59 hay 63 (Mục 4.7) [N] → **sếp chốt**

**Agy đề xuất:** Repo hiện có 63 test (61 passed, 2 skipped). Đổi "59 kiểm thử" thành 63, vì người chấm chạy `pytest` sẽ thấy 63.

**Claude trả lời: Không đồng ý.** Report MIS mô tả code ở nhánh `rq1-finalize` (commit 60e55ef), nơi có đúng 59 test. Con số 63
gồm cả 4 test của B2+ trên nhánh `rq1_final_project`, phần cả hai đã thống nhất không đưa vào report (F1). Vấn đề thật là report
không ghi phiên bản code; xem N4.

- [x] **Sếp chốt:** giữ 59 và ghi tên nhánh/commit. **Đã sửa** ở Mục 3.5 và 4.7 (rev 109).

### M3 · Link nguồn của 17 kịch bản kế thừa [N]

**Agy đề xuất:** Không phải kịch bản kế thừa nào cũng có link tới bài báo cụ thể:
- #31 chỉ có trang tag (`tuoitre.vn/duong-to-ngoc-van.html`);
- #37 và #38 dùng chung một trang sự kiện;
- #32 (ngập đường Bình Chiểu) gắn link của bài về Lý Tế Xuyên – Linh Đông.

Nên giới hạn câu "đã mở từng trang gốc" vào 41 bài mới.

**Sếp chốt:** chỉ ghi nhận những kịch bản có đường dẫn cụ thể, rõ ràng. **Đã sửa** (rev 109): 13/17 kịch bản kế thừa có đường
dẫn tới bài gốc; nêu rõ 4 kịch bản không có (#31, #37, #38 trỏ tới trang chủ đề; #32 trỏ nhầm).

**Claude trả lời: Nhận**, đã kiểm trong `data/scenarios_v2.json`. Câu cần sửa là câu về 17 kịch bản kế thừa ("Đường dẫn gốc được
ghi ở trường `source_url`…"): thêm rằng 3 kịch bản chỉ có link trang chủ đề và link của #32 bị nhầm.
> Lưu ý: câu agy trích ở "dòng 569" không có trong report. Câu về "41 bài được đọc từ trang gốc" thì đã đúng phạm vi.

### M4 · "4 kịch bản đầu dùng ngã ba và ngã tư đặt tay" (Mục 3.4) [TC]

**Agy đề xuất:** Chỉ #2 dùng ngã ba và ngã tư. Các kịch bản còn lại:
- #1: giao lộ → chợ;
- #3: cầu → bến xe;
- #4: công viên → cầu.

Sửa thành "4 kịch bản đầu giữ nguyên các nút giao và địa danh thực tế đặt tay từ bộ kịch bản ban đầu".

**Claude trả lời: Nhận**, đã kiểm dữ liệu.

### M5 · Trích thêm Zheng et al. (2024) [TC] → **sếp chốt**

**Agy đề xuất:** Bài khảo sát "Large Language Models for Intelligent Transportation Systems: A Survey" (IEEE T-ITS, 2024) có trong
cả hai đề cương luận văn, kèm ghi chú "bám sát định hướng nghiên cứu chuyên sâu của Giảng viên hướng dẫn". Thêm một câu dẫn ở Mục
2.3 và vào danh mục tham khảo.

**Claude trả lời:** Câu ghi chú đó có thật trong đề cương. Nhưng chỉ nên trích nếu tác giả đã đọc bài; bài này không có trong
notebook.

- [ ] **Sếp chốt:** thêm làm tài liệu tham khảo. **Chưa thêm:** không tìm thấy bài với đúng tên này trên arXiv và Crossref; bài
      thật gần nhất của đúng nhóm tác giả là arXiv:2303.05382 (2023). Chờ sếp xác nhận DOI/PDF hoặc chọn bài thay thế.

---

## N. Phát hiện của Claude khi kiểm chứng (agy chưa phản biện)

Tất cả được kiểm bằng cách chạy lại Reasoning → Reflector với OSRM, không gọi Gemini, và đối chiếu lịch sử git.

### N1 · Đoạn "Khoảng cách với trần lý thuyết" ở Mục 5.4 [BB]

**Claude đề xuất:**
- Trần 38/42 thất bại đúng ở #1, #8, #16, #42. Vậy ba kịch bản chênh lệch giữa 38 và 35 là #7, #39 và **#34**.
- Ở thực nghiệm trần, #34 **thành công**. Câu "với hình tròn quanh một điểm, #34 bị tính là thất bại dù chỉ thiếu 8,6 m" vì vậy
  là sai.
- Trong bảng ở Mục 5.4, nhóm nguyên nhân của #34 nên đổi từ "Sai số mô hình" thành "Lệch tọa độ giữa danh mục và nhãn chuẩn".

**Agy:** chưa phản biện.

### N2 · Hợp lệ nội tại ở Mục 6.4 [N]

**Claude đề xuất:** Câu "ground truth và hệ thống dùng chung gazetteer" chỉ đúng với 71/74 vùng ngập. Ba vùng trong kịch bản kế
thừa (#34, #36, #40) có nhãn đặt tay, tâm lệch 64–156 m, bán kính lệch ±50 m so với danh mục; chính chỗ lệch này làm #34 thất bại.
Thêm một mệnh đề nêu ngoại lệ này.

**Agy:** chưa phản biện. (Ở M1, agy nêu #33, #36, #40; kiểm lại thì #33 không lệch, vùng lệch là #34, #36, #40.)

### N3 · Câu về `detour_strategy="perpendicular"` ở Mục 3.1 và 4.4 [N]

**Claude đề xuất:**
- Report nói giữ chế độ "perpendicular" để so trực tiếp với v1. Kết quả v1 (13/42) là thật, chạy ở commit 067447f.
- Nhưng bước chọn lộ trình thay thế của OSRM được thêm vào Reasoning **cùng commit với v2** (3db9f66). Nên "perpendicular" trên
  code hiện tại = cách đặt waypoint của v1 + Reasoning của v2.
- Với nhãn chuẩn, chế độ này cho 21/42 (2 vòng) và 26/42 (5 vòng), không phải 14 và 20.
- Sửa câu cho đúng: "v1 đầy đủ nằm ở commit 067447f".

**Agy:** chưa phản biện.

### N4 · Phiên bản code mà report mô tả [→ sếp chốt]

**Claude đề xuất:** Report không ghi nhánh hay commit nào. Nhánh mặc định `main` trên GitHub vẫn là bản 20/10 (8 test, chưa có
Reflector v2); code đúng với report nằm ở nhánh `rq1-finalize`. Người chấm mở repo sẽ thấy code cũ. Đề xuất ghi nhánh/commit vào
Mục 3.5, và merge `rq1-finalize` vào `main` trước khi nộp. Merge là thao tác git, chỉ làm khi sếp cho phép.

**Agy:** chưa phản biện.

- [ ] **Sếp chốt:** merge `rq1-finalize` vào `main` · chỉ ghi tên nhánh trong report · cả hai

---

## Việc sếp cần làm

- [x] A1: họ tên "Lê Minh Đăng" (đã sửa)
- [x] A2: khai báo Claude và Antigravity (đã sửa)
- [ ] A3: ngày ký
- [ ] D1: tên đề tài chính thức
- [ ] B4, M5, N4: chốt theo các ô ở trên (M2 đã chốt và đã sửa)
- [x] Sửa các mục đồng thuận vào doc (đã sửa, rev 109)
- [ ] Có cần agy phản biện N1–N4 trước khi sửa không
