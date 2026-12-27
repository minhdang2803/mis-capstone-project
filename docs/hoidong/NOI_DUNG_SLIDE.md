# Nội dung slide bảo vệ (theo bản V3, 27/12/2026)

Nguồn số liệu: tab "V3 sau góp ý (27/12)" của Google Doc. Mỗi slide ghi số Mục tương ứng để tra lại.

**Cách dùng.** Mỗi slide có bốn phần:

- **Trên slide:** chữ hiện trên slide, mỗi dòng là một gạch đầu dòng ngắn.
- **Hình:** hình hoặc bảng nên đặt vào slide.
- **Lời nói:** lời trình bày, khoảng 40–60 giây.
- **Không nói:** những câu dễ nói quá đà.

**Thời lượng.** 25 slide chính mất khoảng 18–20 phút.

- Nếu chỉ có 15 phút: bỏ slide 11, ghép slide 4 vào slide 3, ghép slide 18 vào slide 12, ghép slide 23 vào slide 22.
- Nếu chỉ có 10 phút: giữ các slide 1, 2, 3, 6, 9, 12, 14, 15, 16, 20, 21, 22, 24.

Slide dự phòng (P1–P9) đặt sau slide cảm ơn, chỉ mở khi bị hỏi.

---

## PHẦN 1. GIỚI THIỆU (Chương 1)

### Slide 1. Tiêu đề
**Trên slide**
- NGHIÊN CỨU KIẾN TRÚC ĐA TÁC TỬ HỖ TRỢ TƯ VẤN VÀ CÁ NHÂN HÓA LỘ TRÌNH GIAO THÔNG ĐÔ THỊ TRÊN ỨNG DỤNG DI ĐỘNG
- A Multi-Agent Architecture for Urban Traffic Advisory and Personalized Route Assistance on Mobile Platforms
- Học viên: Lê Minh Đăng – 2570384 · GVHD: PGS.TS. Trần Minh Quang
- Ngành Hệ thống thông tin quản lý · TP.HCM, 12/2026

**Lời nói:** "Kính chào thầy cô. Em xin trình bày luận văn về một kiến trúc đa tác tử đọc tin tức tiếng Việt để tư vấn lộ trình né ngập tại TP.HCM."

### Slide 2. Bối cảnh và vấn đề (Mục 1.1–1.2)
**Trên slide**
- TP.HCM ngập thường xuyên do mưa lớn và triều cường (Nguyễn Hữu Cảnh, Ung Văn Khiêm, Quốc Hương…)
- Thông tin ngập nằm trong tin tức tiếng Việt, dạng văn bản phi cấu trúc
- Bộ định tuyến như OSRM tối ưu trên đồ thị tĩnh, không biết đường nào đang ngập
- Ba khoảng trống:
  1. Chưa có API ngập mở theo thời gian thực
  2. Dữ liệu rủi ro phân tán trong văn bản
  3. Định tuyến tĩnh bị "mù ngữ cảnh"

**Hình:** ảnh một bài báo ngập đặt cạnh lộ trình OSRM đi thẳng qua điểm ngập.

**Lời nói:** "Người lái xe biết có ngập qua báo, nhưng ứng dụng chỉ đường thì không đọc báo. Câu hỏi đặt ra là liệu một hệ thống dùng LLM có thể đọc tin, chuyển đường ngập thành vùng có tọa độ, rồi tự tìm và tự kiểm tra một lộ trình tránh vùng đó hay không."

### Slide 3. Câu hỏi nghiên cứu và giả thuyết (Mục 1.4)
**Trên slide**
- **RQ1 (trọng tâm):** Việc Perception trích xuất tin ngập và chuyển thành vùng cần tránh cải thiện tỷ lệ né ngập ở mức nào so với OSRM thuần túy và tác tử LLM đơn lẻ?
- **H1:** Kiến trúc Perception → Reasoning → Reflector né ngập tốt hơn có ý nghĩa thống kê so với cả B1 và B2
- Hai tiêu chí chất lượng, được báo cáo nhưng không thuộc phạm vi kiểm định của H1:
  - độ trễ dưới 3,5 giây;
  - độ chính xác trích xuất từ 90% trở lên.
- **RQ2:** số vòng phản tư từ 0 đến 3 ảnh hưởng thế nào → hiện có kết quả sơ bộ
- **RQ3:** chất lượng vận hành, gồm dữ liệu thời gian thực (knowledge base có hạn dùng) và thời gian tính toán (p95 ≤ 3,5 giây) → hiện có kết quả sơ bộ

**Lời nói:** "Luận văn có ba câu hỏi. Giai đoạn này trả lời đầy đủ RQ1. RQ2 và RQ3 mới có kết quả sơ bộ, kế hoạch ở Chương 7."

**Không nói:** "đã trả lời cả ba câu hỏi".

### Slide 4. Phạm vi và đóng góp (Mục 1.5–1.6)
**Trên slide**
- **Phạm vi:**
  - TP.HCM, OpenStreetMap, OSRM profile ô tô;
  - chỉ xét ngập lụt;
  - mô hình gemini-3.1-flash-lite (free tier);
  - 42 kịch bản chính và 20 kịch bản giữ riêng.
- **Thu hẹp so với đề cương:**
  - chỉ xét ngập;
  - đọc tin phi cấu trúc;
  - Reasoning gọi OSRM bằng mã thay vì function calling.
- **Ba đóng góp:**
  1. Backend đa tác tử trên OSRM thật, trong đó việc kiểm tra và sửa lộ trình tách khỏi LLM
  2. Bộ kịch bản ngập TP.HCM kèm gazetteer 118 điểm
  3. Khung benchmark công bằng, có baseline mạnh và bộ kiểm tra giữ riêng

**Lời nói:** "Phạm vi được thu hẹp để kết quả kiểm chứng được. Đóng góp chính không phải một thuật toán mới, mà là cách tách việc kiểm tra lộ trình ra khỏi LLM và một khung đánh giá công bằng."

---

## PHẦN 2. TỔNG QUAN (Chương 2)

### Slide 5. Cơ sở lý thuyết và khoảng trống (Mục 2.1–2.6, Bảng 2.1)
**Trên slide**
- **Khung DSS:**
  - quyết định cần hỗ trợ là chọn lộ trình;
  - thành phần dữ liệu là tin ngập;
  - thành phần mô hình là bộ định tuyến có ràng buộc.
- **Định tuyến tránh ngập** (Li 2023, Ogawa 2023, de Faria 2026) đều giả định bản đồ ngập có sẵn
- **Tác tử LLM đô thị** (Han 2025, Xu 2025) mới dừng ở khung khái niệm hoặc tổng quan
- **RouteLLM** (Zhe 2025) là kiến trúc tham chiếu, nhưng chỉ minh họa định tính trên lưới giả lập
- **LLM tự kiểm tra kém** (Huang 2024, Stechly 2025). Khung LLM-Modulo (Kambhampati 2024) đề xuất giao việc kiểm tra cho bộ kiểm định bên ngoài
- **Khoảng trống:** chưa có đánh giá thực nghiệm một hệ đa tác tử LLM né ngập từ tin tiếng Việt trên mạng lưới đường thật

**Hình:** Bảng 2.1, rút gọn còn bốn dòng (nguồn ngữ cảnh, địa bàn, cách kiểm định, cách đánh giá).

**Lời nói:** "Các công trình tránh ngập đều có sẵn bản đồ ngập. Ở TP.HCM, khâu còn thiếu là chuyển văn bản thành vùng cần tránh. Luận văn giao khâu đó cho LLM, còn phần kiểm tra giao cho phép tính hình học, đúng tinh thần LLM-Modulo."

---

## PHẦN 3. PHƯƠNG PHÁP (Chương 3)

### Slide 6. Design Science và chuỗi so sánh (Mục 3.1–3.2, Bảng 3.1)
**Trên slide**
- DSR theo năm hoạt động của Peffers. Thiết kế và đánh giá lặp qua **hai vòng**
- Thực nghiệm **ghép cặp**: mọi hệ thống chạy trên cùng kịch bản và được chấm bằng cùng một hàm

| Hệ thống | Mô tả |
|---|---|
| B1 | OSRM thuần túy |
| B2 | Một tác tử Gemini tự gọi geocoding và định tuyến |
| B2+ | B2 có thêm công cụ kiểm tra hình học của Reflector |
| B1+ | Perception, rồi chọn lộ trình ít vi phạm nhất của OSRM; không phản tư |
| Proposed | Perception → Reasoning → Reflector |

- Mỗi cặp so sánh tách một yếu tố:
  - B1 → B1+: giá trị của thông tin ngập;
  - B1+ → Proposed: giá trị của vòng phản tư;
  - B2 → B2+: giá trị của bước kiểm định;
  - **B2+ → Proposed: giá trị của việc phân vai** (phép so sánh chặt nhất).

**Hình:** Hình 3.1 (Activity Diagram DSR), hoặc sơ đồ năm hệ thống nối bằng mũi tên.

**Lời nói:** "B2+ là baseline mạnh em thêm vào: nó có đúng phép kiểm tra của Reflector. Nhờ đó so sánh B2+ với Proposed cô lập được tác động của việc phân vai và của việc giao bước sửa lộ trình cho mã tất định."

### Slide 7. Dữ liệu và chỉ số (Mục 3.3–3.4)
**Trên slide**
- 41 bài báo về 35 sự kiện ngập, mở và kiểm từng trang gốc → **42 kịch bản, 74 vùng ngập**
- Ground truth chỉ gồm đường được nêu trong đoạn tin, định vị qua gazetteer hoặc khi hai nguồn geocoding khớp nhau
- Mỗi chuyến đi được dựng sao cho **lộ trình OSRM luôn cắt vùng ngập** → B1 = 0% ngay từ thiết kế
- Thật hay dựng:
  - bài báo, tên đường, tọa độ và mạng lưới đường là dữ liệu thật;
  - chỉ việc ghép điểm đi với điểm đến là được dựng.
- **Tỷ lệ né ngập:** khoảng cách từ tâm vùng tới **từng đoạn** lộ trình phải lớn hơn hoặc bằng bán kính
- Chỉ số khác: biên an toàn, quãng đường phát sinh, precision/recall, grounding, độ trễ
- Hàm chấm dùng **vùng ngập chuẩn**, không dùng vùng hệ thống tự đọc

**Hình:** bảng "Dữ liệu thật và dữ liệu được dựng" ở Mục 3.4.

**Lời nói:** "Bộ dữ liệu cố ý làm khó: lộ trình thông thường luôn đi qua vùng ngập. Vì vậy con số 83% không phải tỷ lệ trên chuyến đi thật, mà là tỷ lệ sửa được lộ trình sai. Kết luận dựa trên phép so sánh giữa các hệ thống."

**Không nói:** "83% chuyến đi thật sẽ an toàn".

### Slide 8. Kiểm định và tính khách quan (Mục 3.6–3.8)
**Trên slide**
- **McNemar chính xác, hai phía** trên các cặp bất đồng. Bonferroni α/5 = 0,01 cho 5 phép so sánh
- **H1 được chấp nhận** khi Proposed vượt cả B1 và B2 ở ngưỡng α/5
- Temperature = 0 → kết quả tất định; đơn vị suy luận là kịch bản
- **Năm biện pháp khách quan:**
  1. hàm chấm chung;
  2. ground truth bám sát văn bản;
  3. chốt tham số trước khi chạy;
  4. không loại kịch bản khó;
  5. chế độ strict.
- **Bộ giữ riêng 20 kịch bản:**
  - không trùng tên đường và không chạm vùng ngập của bộ 42;
  - giao thức được commit **trước** lượt chạy;
  - **chạy đúng một lần** trên bản đóng băng (tag `rq1-frozen`, 01/12/2026).

**Lời nói:** "Vòng thiết kế 2 dựa trên phân tích lỗi của chính bộ 42 kịch bản, nên kết quả có thể lạc quan. Em xử lý bằng một bộ giữ riêng, đăng ký giao thức trước và chỉ chạy một lần. Lực kiểm định của bộ này đã được nêu trước là chỉ khoảng 0,22."

---

## PHẦN 4. THIẾT KẾ HỆ THỐNG (Chương 4)

### Slide 9. Kiến trúc tổng thể (Mục 4.1, Hình 4.1, Bảng 4.1)
**Trên slide**
- Luồng: API (FastAPI) → LangGraph StateGraph: **Perception → Reasoning → Reflector**; Reflector quay lại Reasoning khi cần tìm lại

| Tác tử | Nhiệm vụ | Dùng LLM? |
|---|---|---|
| Perception | Đọc tin, trích tên đường, định vị qua gazetteer/Nominatim/Photon | **Có**: Gemini, **1 lượt mỗi yêu cầu**, đầu ra có cấu trúc |
| Reasoning | Gọi OSRM, chọn tuyến ít vi phạm nhất | Không |
| Reflector | Kiểm hình học, đặt waypoint đi vòng, tối đa 2 vòng | Không |

- Nguyên tắc: **chỉ dùng LLM ở nơi cần hiểu ngôn ngữ**; tính toán và kiểm định giao cho mã tất định
- Tọa độ do mã tra bảng, không do LLM sinh ra

**Hình:** Hình 4.1 (kiến trúc). Có thể thêm Hình 4.3 (máy trạng thái LangGraph).

**Lời nói:** "Chỉ có một chỗ gọi LLM, và gọi một lần. Hai tác tử còn lại là mã tất định: cùng lộ trình luôn cho cùng kết quả kiểm định, và ai cũng tính lại được. Đây vẫn là hệ đa tác tử theo định nghĩa kinh điển của Russell–Norvig và Wooldridge, vì định nghĩa đó không đòi tác tử phải dùng LLM."

**Không nói:** "các tác tử hội thoại với nhau". Các tác tử chạy nối tiếp.

### Slide 10. Reflector và quyết định thiết kế (Mục 4.3–4.4, Hình 4.7–4.8)
**Trên slide**
- **Tìm vi phạm:** đo khoảng cách từ tâm vùng ngập tới từng đoạn lộ trình
- **Quét ứng viên (vòng 2):** 16 hướng × 4 vòng (bán kính + 150/300/600/1.000 m) = 64 điểm
  - snap vào đường, loại điểm rơi vào vùng ngập khác;
  - giữ **tuyến an toàn ngắn nhất**; duyệt vòng trong trước.
- **Luôn giữ lần thử tốt nhất** → không bao giờ trả lộ trình tệ hơn lần đầu
- **Vì sao Reasoning không dùng function calling:**
  1. OSRM không có tham số "tránh vùng"; cách duy nhất là chèn waypoint
  2. Không còn quyết định nào cần đến LLM
  3. B2 (LLM tự gọi công cụ): trung bình 18,3 giây so với 5,6 giây

**Hình:** Hình 4.8, hoặc một hình vẽ tay vùng tròn với 64 điểm ứng viên.

**Lời nói:** "Quyết định quan trọng là đặt waypoint ở đâu, và quyết định đó thuộc về Reflector, dựa trên phép đo. Để LLM chép lại tọa độ vào lời gọi công cụ chỉ tốn thêm thời gian và tạo thêm khả năng chép sai."

### Slide 11. Geocoding và lớp thu thập tin (Mục 4.5, 4.8) *(có thể bỏ nếu thiếu giờ)*
**Trên slide**
- **Geocoding:**
  - geocoder công cộng có thể trả sai mà không báo lỗi ("Lê Cơ" bị trỏ sang Tân Nhựt);
  - thứ tự tra: gazetteer 118 điểm, rồi Nominatim và Photon khớp nhau trong 2 km;
  - không định vị chắc thì bỏ (19 đường).
- **Lớp thu thập tin tự động:**
  - không dùng LLM; đọc RSS 10 báo; tôn trọng robots.txt; lọc bằng luật;
  - có người duyệt trước khi dùng;
  - trên 41 bài: recall tên đường 0,889, precision 0,728 (cận dưới; đo trên tập phát triển);
  - cron chạy 02–09/12: 21 lần, 6 ứng viên, 0/6 đạt sau duyệt, gợi ý tự động khớp 6/6;
  - giới hạn: RSS chỉ giữ tin 7 giờ đến 3 ngày nên bỏ sót các trận ngập tháng 11.

**Lời nói:** "Hệ thống không crawl tràn lan: nguồn cố định, lọc bằng luật, có người duyệt. Lớp này chưa nối vào luồng định tuyến."

---

## PHẦN 5. KẾT QUẢ RQ1 (Chương 5)

### Slide 12. Kết quả chính, H1 được chấp nhận (Mục 5.1–5.2, Bảng 5.1–5.2)
**Trên slide**

| Hệ thống | Né ngập | Quãng đường thêm TB | Độ trễ TB | Recall |
|---|---|---|---|---|
| B1 – OSRM | 0/42 (0%) | 0,00 km | 6 ms | – |
| B2 – Single-Agent | 4/42 (9,5%) | 2,44 km | 18,3 s | 0,80 |
| B1+ (ablation) | 12/42 (28,6%) | 0,13 km | 5,9 s | 0,95 |
| B2+ (lượt chạy riêng 10/11) | 26/42 (61,9%) | – | không so được | 0,92 |
| **Proposed** | **35/42 (83,3%)** | **1,14 km** | **5,6 s** (trung vị 2,0 s) | **0,95** |

- McNemar:
  - Proposed vs B1: 35/0, p = 5,8 × 10⁻¹¹;
  - Proposed vs B2: 31/0, p = 9,3 × 10⁻¹⁰;
  - Proposed vs B1+: 23/0, p = 2,4 × 10⁻⁷.
- Không có kịch bản nào mà baseline né được còn Proposed thất bại
- Trích xuất: precision 0,92, recall 0,95, grounding 0,95 → **đạt tiêu chí ≥ 90%**. B2 chỉ đạt 0,80

**Lời nói:** "H1 được chấp nhận ở ngưỡng Bonferroni. Về quãng đường: trên 12 kịch bản mà cả Proposed và B1+ cùng giải được, đường vòng trung bình như nhau, 0,46 km. Trung bình 1,14 km cao hơn vì Proposed giải thêm các ca khó, gọi là hiệu ứng cấu thành."

**Không nói:** "83,3% là tỷ lệ an toàn ngoài thực tế".

### Slide 13. Hai vòng thiết kế: v1 so với v2 (Mục 5.3, Bảng 5.3)
**Trên slide**
- v1, đặt waypoint vuông góc với hướng đi: **13/42 (31,0%)**, p95 28,0 giây. So với B1+: p = 1,0, tức Reflector khi đó không đóng góp gì
- v2, quét 16 × 4 ứng viên: **35/42 (83,3%)**, p95 15,1 giây
- v2 bao trùm v1: sửa được 22 kịch bản, **0 ca thoái lui**
- Tăng số vòng của v1 lên 5 chỉ nâng từ 14/42 lên 20/42 → **hướng tìm kiếm quan trọng hơn số vòng lặp**
- Trên 13 ca cả hai cùng giải được, v2 đi vòng ngắn hơn: 0,44 km so với 0,67 km

**Lời nói:** "Nếu dừng ở vòng 1, em đã kết luận Reflector vô dụng. Kết luận đúng là: Reflector cài đặt theo cách đó thì không đóng góp. Đây là lý do DSR yêu cầu lặp."

### Slide 14. So với baseline mạnh B2+ (Mục 5.7, Bảng 5.6–5.7)
**Trên slide**
- Chỉ thêm công cụ kiểm tra hình học đã đưa B2 từ **9,5% lên 61,9%** → phần lớn lợi ích đến từ bước kiểm định
- **Proposed vs B2+: 12/3, p = 0,035**, chưa qua ngưỡng α/5 = 0,01 trên bộ 42
- Lợi thế vững là đường vòng và chi phí:
  - trên 23 ca cả hai cùng giải được, trung vị đường vòng **0,68 km so với 2,35 km** (kiểm định dấu, p = 4,9 × 10⁻⁴);
  - **1 lượt gọi LLM so với khoảng 8**.
- B2+ thất bại chủ yếu ở khâu sửa lộ trình: 13/16 ca đã thấy đủ vùng ngập nhưng không tìm được lối vòng
- Recall của B2+ là 0,92, nên lợi ích riêng của việc tách tác tử đọc tin nhỏ hơn kỳ vọng

**Lời nói:** "Đây là phát hiện quan trọng nhất và em trình bày thẳng: phần lớn lợi ích đến từ việc đưa bước kiểm tra ra khỏi LLM, không phải từ việc có nhiều tác tử. LLM biết lộ trình vi phạm ở đâu nhưng đặt điểm đi vòng kém."

### Slide 15. Bộ kiểm tra giữ riêng (Mục 5.8, Bảng 5.8–5.9)
**Trên slide**
- 20 kịch bản chưa dùng khi thiết kế, chạy **một lần** ngày 02/12/2026 trên `rq1-frozen`: 100 dòng, 0 lỗi
- Kết quả: Proposed **17/20 (85,0%)**, B2+ 11/20, B1+ 5/20, B2 1/20, B1 0/20
- **Kiểm định chính đã đăng ký trước:** Proposed vs B2+ = **6/0, p = 0,031** (α = 0,05) → đạt
- Khoảng tin cậy 95% (Clopper–Pearson) là 62,1–96,8%, chứa 83,3% → kết quả trên bộ 42 không bị bác bỏ
- Phép gộp 62 kịch bản (18/3, p = 0,0015) **chỉ mang tính bổ trợ**, vì 42 kịch bản trong đó đã dùng khi thiết kế
- Bằng chứng còn mong manh: chỉ cần một cặp đảo chiều (6/1) là p = 0,125. Lực kiểm định khoảng 0,22

**Lời nói:** "Bằng chứng độc lập là p = 0,031 trên bộ giữ riêng, không phải p = 0,0015 của phép gộp. Em không chỉnh hệ thống sau khi xem kết quả. Nhóm tin thật chỉ có 3 kịch bản, nên bộ này chủ yếu củng cố khâu định tuyến."

**Không nói:** lấy p = 0,0015 làm kết luận chính; "đã chứng minh Proposed tốt hơn B2+".

### Slide 16. Phân tích bảy ca thất bại (Mục 5.4, 5.9)
**Trên slide**
- **Perception (2 ca):**
  - #7: trích ra "Huỳnh Tấn Phát", một tên không có trong tin;
  - #39: bỏ sót "khu đô thị CityLand".
- **Sai số mô hình (1 ca):** #34 lấn 8,6 m, khoảng 1,7% bán kính, do hai bộ nhãn lệch nhau
- **Định tuyến (4 ca: #1, #8, #16, #42):** biết vùng ngập nhưng không có lối vòng
  - Tìm rộng hơn: 288 điểm trên 12 vòng tới 3 km → **không ca nào thoát được vùng**
  - Tốt nhất là #16: đi thêm 9,0 km vẫn lấn 47 m
  - Nguyên nhân: điểm đi và đến đặt sát hai phía vùng, cộng mô hình vùng tròn. Ví dụ #42 là đường Bình Quới chạy dọc bán đảo Thanh Đa, hai bên là sông
- Trần với Perception hoàn hảo: 38/42; thực tế đạt 35/42

**Hình:** `docs/hoidong/gop_y_02_du_lieu_loi/anh_ban_do/ban_do_4_ca_gop.png`. Có ảnh riêng từng ca: `ban_do_ca_1.png`, `ban_do_ca_8.png`, `ban_do_ca_16.png`, `ban_do_ca_42.png`.

**Lời nói:** "Bốn ca định tuyến không phải do Reflector bỏ sót lối vòng có sẵn. Ngay cả phép tìm rộng gấp bốn lần, xa tới 3 km, cũng không thoát được vùng. Em giữ nguyên các ca này để không sửa dữ liệu sau khi xem kết quả."

**Không nói:** "chứng minh không tồn tại đường vòng". Nói đúng là "trong mô hình vùng tròn, một điểm vòng, xe ô tô, không tìm được".

### Slide 17. Phân tích độ vững bổ sung (Mục 5.9)
**Trên slide** (tất cả là phân tích hậu kiểm, không gọi thêm Gemini, không đổi kết luận về H1)
- **Bán kính:**
  - 250 m né 36/42; 350 m né 37/42; 500 m né 29/38;
  - đoán thiếu bán kính nguy hiểm hơn: lộ trình tìm với 250 m chỉ 16/42 tránh được bán kính gốc.
- **Kiểm tra chéo nhãn bằng AI** (12 ca, đọc mù):
  - tìm lại 19/20 đường (Wilson 76–99%);
  - phát hiện tác giả bỏ sót một đường ở #19;
  - #3 có nguồn yếu.
- **Rủi ro khác:**
  - 10 vùng tai nạn hoặc cấm đường tổng hợp: né 8/10;
  - lộ trình đi và về khác nhau ở 28/42 ca, tức OSRM có áp dụng đường một chiều.
- **Hallucination đo trực tiếp:** 1/80 tên đường không có trong bài (#7); độ sâu 1/4; khung giờ 0/29
- **Ngập nhẹ:** 0/80 vùng mang nhãn "nhẹ" → chưa có dữ liệu để đánh giá quy tắc "ngập nhẹ vẫn đi"
- **Cỡ mẫu:** cần 64–92 ca nếu chênh lệch thật như đã quan sát; 182–300 ca nếu chênh lệch nhỏ hơn

**Lời nói:** "Sáu phân tích này kiểm tra những điểm yếu có thể bị hỏi. Chúng không đổi kết luận, nhưng chỉ rõ chỗ nào đã kiểm và chỗ nào mới kiểm một phần."

**Không nói:** "đã có người duyệt thứ hai". Đây là AI kiểm tra, có thể mắc cùng kiểu lỗi với Perception.

### Slide 18. Độ trễ (Mục 5.5, Bảng 5.5)
**Trên slide**
- Proposed: trung vị **2,0 giây**, trung bình 5,6 giây, **p95 15,1 giây**; 59,5% lượt dưới 3,5 giây → **chưa đạt ở phần đuôi**
- Lượt chạy thứ hai (chỉ B1 và Proposed): trung vị 1,6 giây, p95 5,8 giây → độ trễ phụ thuộc thời gian phản hồi của Gemini
- Riêng phần định tuyến: p95 chỉ 716 ms → gần như toàn bộ độ trễ nằm ở LLM
- B2 trung bình 18,3 giây, vì mỗi bước gọi công cụ là một lượt gọi Gemini
- Trên bộ giữ riêng: trung vị 6,3 giây (hôm đó Gemini chậm)

**Lời nói:** "Em báo cáo thẳng: mục tiêu 3,5 giây chưa đạt ở phần đuôi. Hướng giảm là bỏ bớt lượt gọi LLM bằng cache và knowledge base, đó là nội dung RQ3."

---

## PHẦN 6. THẢO LUẬN (Chương 6)

### Slide 19. Hai phát hiện chính và ý nghĩa với MIS (Chương 6, Mục 6.1–6.2)
**Trên slide**
- **Phát hiện 1:** lợi ích chủ yếu đến từ việc đưa bước kiểm tra và sửa lộ trình ra khỏi LLM (B2 9,5% → B2+ 61,9% → Proposed 83,3%)
- **Phát hiện 2:** vòng phản tư chỉ có giá trị khi không gian tìm kiếm đủ rộng (31,0% → 83,3% với cùng 2 vòng)
- **Trả lời RQ1:**
  - thông tin ngập đóng góp 0% → 28,6% (B1 → B1+);
  - vòng phản tư đóng góp 28,6% → 83,3%;
  - Perception là điều kiện cần.
- **Ý nghĩa với DSS:**
  - phân vai giúp đo và sửa từng phần;
  - kiểm định tất định tạo nền cho lòng tin (`is_safe = false` khi không tìm được đường an toàn);
  - `perception_source` và chế độ strict bảo đảm minh bạch nguồn dữ liệu.
- **Bài học:** nút thắt dịch chuyển sau mỗi vòng thiết kế (27/29 lỗi định tuyến → Perception chiếm 2/7)

**Lời nói:** "Với một DSS liên quan an toàn, điều quan trọng là hệ thống nói được khi nào nó không chắc. Reflector biết chính xác lộ trình còn vi phạm vùng nào và bao nhiêu mét."

### Slide 20. Hạn chế và mối đe dọa tính hợp lệ (Mục 6.3–6.4)
**Trên slide**
- **Cỡ mẫu nhỏ:** 42 + 20 kịch bản; nhóm tin thật chỉ có 3; lực kiểm định khoảng 0,22
- **Mô hình vùng tròn**, profile ô tô (trong khi TP.HCM chủ yếu xe máy), chỉ dùng một LLM
- **Dữ liệu tĩnh:** chưa nối thời gian thực; lớp thu thập tin chưa vào luồng định tuyến
- **Ground truth do tác giả gán:** chưa đo đồng thuận giữa hai người duyệt; kiểm tra chéo bằng AI chỉ là biện pháp thay thế
- **Chưa phân biệt mức ngập;** chưa xét rủi ro khác ở khâu đọc tin
- **Hợp lệ ngoại tại:** 38/42 cặp điểm được dựng → không suy ra tỷ lệ trên chuyến đi thật
- **Proposed bao trùm B1+ về thiết kế** → kết quả 23/0 là tất yếu, chỉ đo phần gia tăng

**Lời nói:** "Hạn chế lớn nhất là cỡ mẫu và mô hình vùng tròn. Cả hai đều được đưa vào kế hoạch giai đoạn 2."

---

## PHẦN 7. KẾ HOẠCH RQ2 VÀ RQ3 (Chương 7)

### Slide 21. RQ2: số vòng phản tư (Mục 7.1)
**Trên slide**
- **H2:** tăng từ 0 lên 1 vòng có ý nghĩa thống kê; từ 1 lên 2 hoặc 3 thì không
- Thiết kế: 4 mức (0–3); cache Perception để cô lập biến số vòng; McNemar cho các mức liền kề, ngưỡng α/3
- **Nghiên cứu thử (08–09/12):**

| Mức | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| 42 kịch bản | 28,6% | 81,0% | 83,3% | 83,3% |
| 40 kịch bản (bỏ #7, #39) | 30,0% | 85,0% | 87,5% | 87,5% |

- 0 → 1: 22/0, p = 4,8 × 10⁻⁷. 1 → 2: chỉ khác 1 ca (#18). 2 → 3: không khác ca nào
- **Lưu ý:** trên bộ 42, các bước 1→2 và 2→3 tất yếu không có ý nghĩa thống kê (tối đa 5 và 3 cặp bất đồng)
- **Giai đoạn 2:**
  - bộ kịch bản khó từ 60 ca trở lên;
  - kiểm định tương đương TOST;
  - giao thức và bộ giữ riêng mới.

**Lời nói:** "Kết quả thử ủng hộ H2, nhưng em không coi đó là bằng chứng bão hòa, vì trên bộ 42 kết luận đó đã chắc chắn ngay trước khi chạy. Cần bộ kịch bản khó hơn."

### Slide 22. RQ3: chất lượng vận hành (Mục 7.2)
**Trên slide**
- **H3:** dùng KB và cache thì p95 ≤ 3,5 giây; tỷ lệ né ≥ 35/42; tin hết hạn không còn làm lộ trình đi vòng
- **KB thử nghiệm:**
  - trên nhánh riêng, ngoài bản đóng băng, tắt theo mặc định;
  - mỗi mục có nguồn, thời điểm đăng, độ tin cậy, hạn dùng (mưa 6 giờ, triều cường 12 giờ), trạng thái duyệt.
- **Kết quả sơ bộ:**
  1. Không thụt lùi: 35/42, trùng từng kịch bản
  2. Trúng kho 17/42 khi bỏ sự kiện của chính truy vấn; 33/42 khi kho đã có sự kiện đó
  3. Phát lại 42 bài (17 lượt Gemini): không có hạn dùng → 41/42 truy vấn mang theo vùng cũ, trung bình 25,5 vùng; có hạn dùng → 0
  4. Tra kho: trung vị 88,8 ms
- **Chưa chứng minh KB có lợi:** với hạn dùng thật, kho trúng 0/42, vì các bài cách nhau nhiều năm
- **Chưa đo:** độ trễ cập nhật, p95 với Gemini thật

**Lời nói:** "Phép phát lại chứng minh hạn dùng là bắt buộc, chứ chưa chứng minh kho có lợi. Lợi ích thật phải đo khi có dòng tin liên tục."

**Không nói:**
- "KB làm hệ thống tốt hơn". Kết quả (1) chỉ cho thấy kho không làm hỏng, vì kho được nạp từ chính đầu ra đã lưu.
- "88,8 ms so với 2 giây của Gemini".

### Slide 23. Tiến độ và rủi ro (Mục 7.3–7.4, Bảng 7.1–7.2)
**Trên slide**
- 08–09/12: nghiên cứu thử RQ2 ✔
- 14–27/12:
  - script phân tích ✔;
  - **bộ kịch bản khó: chưa dựng**;
  - KB thử nghiệm ✔ (dự kiến hoàn thiện trước 03/01).
- 28/12–03/01: giao thức RQ2, giảng viên hướng dẫn duyệt, đóng băng mã nguồn
- 04–10/01: chạy RQ2 chính và bộ giữ riêng RQ2
- 04–24/01: đo RQ3
- 11/01–05/02: viết kết quả. 15/02–07/03: hoàn chỉnh
- **Rủi ro lớn nhất:** RQ3, vì phải đưa p95 từ 15,1 giây xuống 3,5 giây. Dự phòng: báo cáo trung thực và tách độ trễ theo thành phần

**Lời nói:** "Mốc phụ thuộc nhiều nhất là hai lượt thầy duyệt: câu hỏi và giả thuyết RQ2, rồi giao thức đăng ký trước."

---

## PHẦN 8. KẾT LUẬN (Chương 8)

### Slide 24. Kết luận và hướng phát triển (Chương 8)
**Trên slide**
- **RQ1 đã được trả lời:**
  - 83,3% so với 9,5% (B2) và 0% (B1); **H1 được chấp nhận**;
  - trên bộ giữ riêng: 85,0% (khoảng tin cậy 62,1–96,8%);
  - so với B2+: đường vòng ngắn hơn khoảng 3 lần, 1 lượt gọi LLM thay vì khoảng 8; hơn có ý nghĩa trên bộ giữ riêng (p = 0,031).
- **Đóng góp:**
  1. Backend tách việc kiểm định khỏi LLM
  2. Bộ kịch bản và gazetteer 118 điểm
  3. Khung benchmark công bằng
  4. Bộ giữ riêng có giao thức đăng ký trước
  5. Lớp thu thập tin
- **Hướng phát triển:**
  - cải thiện Perception (tên địa điểm; kiểm tra tên trích ra có trong tin);
  - vùng ngập theo đoạn đường; profile xe máy;
  - mô hình hóa mức ngập;
  - mở rộng lên 100–140 kịch bản, có người duyệt thứ hai độc lập;
  - RQ2 và RQ3 ở giai đoạn 2.

**Lời nói:** "Tóm lại, hệ thống đa tác tử né ngập tốt hơn rõ rệt so với các baseline. Bài học chính: hãy để LLM đọc, còn kiểm tra thì giao cho phép tính."

### Slide 25. Cảm ơn
**Trên slide:** "Em xin cảm ơn thầy cô đã lắng nghe. Kính mong nhận được góp ý của hội đồng."

---

## SLIDE DỰ PHÒNG (chỉ mở khi bị hỏi)

### P1. Bảng McNemar đầy đủ
- **Bộ 42 kịch bản:**
  - Proposed vs B1: 35/0;
  - Proposed vs B2: 31/0;
  - Proposed vs B1+: 23/0;
  - v2 vs v1: 22/0;
  - B2+ vs B2: 22/0;
  - B2+ vs B1+: 17/3 (p = 2,6 × 10⁻³);
  - Proposed vs B2+: 12/3 (p = 0,035).
- **Bộ giữ riêng:**
  - Proposed vs B2+: 6/0 (p = 0,031, ngưỡng 0,05);
  - Proposed vs B2: 16/0;
  - Proposed vs B1+: 12/0;
  - B2+ vs B2: 11/1 (p = 6,4 × 10⁻³);
  - gộp 62 kịch bản: 18/3 (p = 1,5 × 10⁻³).

### P2. Quãng đường và hiệu ứng cấu thành (Mục 5.1, 5.3)
- Trung bình trên những ca mỗi hệ thống giải được: B2 0,66 km (4 ca), Proposed 1,12 km (35 ca), B1+ 0,46 km (12 ca)
- Trên 12 ca Proposed và B1+ cùng giải được: cả hai đều 0,46 km
- 22 ca v2 giải thêm so với v1: trung bình 1,52 km, dài nhất 6,89 km
- Overhead âm (#37: −0,42 km): OSRM tối ưu thời gian, không tối ưu quãng đường. Điều này chưa kiểm chứng được vì CSV không ghi thời gian di chuyển

### P3. Lực kiểm định và cỡ mẫu (Mục 3.8, 5.9)
- Lực ở n = 20 là 0,22; ở n = 62 (gộp) là 0,79
- Nếu chênh lệch thật như đã quan sát (12/3): cần 64 ca (α 0,05) hoặc 92 ca (α 0,01); 100–140 ca cho lực 0,95–0,99
- Nếu chênh lệch thật nhỏ hơn: cần 182–300 ca; hơn 600 ca ở giả định thận trọng nhất
- Chưa thêm ca nào: thêm ca sau khi đã xem kết quả dễ làm lệch kết luận

### P4. Kiểm tra chéo nhãn bằng AI (Mục 5.9)
- 12 kịch bản chọn phân tầng theo hạt giống cố định; phiên Claude mới, không dùng công cụ, chưa xem nhãn
- Bước đọc mù: độ phủ 19/20; độ chính xác 19/22; phát hiện thiếu "Song Hành Xa lộ Hà Nội" ở #19
- Đối chiếu bài gốc:
  - 18/20 vùng có nguồn rõ;
  - #39: "Đường số 7" không có trong đoạn trích;
  - #3: đoạn trích không nói "ngập" và link mở ra video về khu vực khác.
- Vị trí: tâm vùng nằm trên đường ở 6/20 vùng, nhưng hình tròn chạm tới đường ở cả 19 vùng có tên đường
- Kết quả đóng băng không được sửa theo kiểm tra này

### P5. Knowledge base: những gì đã và chưa chứng minh (Mục 7.2)
- **Đã chứng minh:**
  - kho không làm hỏng kết quả (35/42);
  - hạn dùng là bắt buộc (41/42 truy vấn mang vùng cũ khi không có hạn dùng);
  - khi nạp, kho chặn được tên đường không có trong bài (ca #7). Ý này có trong `KET_QUA_BO_SUNG.md` nhưng không có trong V3, nên chỉ nói khi bị hỏi.
- **Chưa chứng minh:**
  - kho có lợi (trúng 0/42 với hạn dùng thật);
  - độ trễ cập nhật;
  - p95 với Gemini thật.
- Người duyệt trong thử nghiệm là giả lập. Cờ `KB_ENABLED` mặc định tắt

### P6. Hallucination và ngập nhẹ (Mục 5.1, 5.9, 6.3)
- Chặn bằng cấu trúc:
  - LLM chỉ có ở Perception; temperature = 0; đầu ra có cấu trúc;
  - tọa độ do mã tra;
  - bỏ mục không định vị được;
  - hàm chấm dùng ground truth.
- Đo trực tiếp:
  - tên đường không có trong bài 1/80 (Wilson 0,2–6,8%);
  - phường 1/6; độ sâu 1/4; khung giờ 0/29.
- Chưa bắt được trường hợp tên có trong bài nhưng định vị sai; chưa đo cho B1+ hay B2
- Ngập nhẹ:
  - chỉ 4/80 vùng có độ sâu (trung vị 75 cm);
  - 27/80 vùng không có nhãn mức nghiêm trọng;
  - 0/80 vùng mang nhãn "nhẹ".

### P7. Ca #34: sai số mô hình (Mục 5.4)
- Tâm vùng trong gazetteer lệch khoảng 78 m so với nhãn chuẩn; bán kính 450 m so với 500 m
- Reflector tìm được tuyến 4,71 km nằm hoàn toàn ngoài vùng 450 m; chấm theo nhãn chuẩn thì lấn 8,6 m
- Biên vài chục mét nằm trong sai số của mô hình vùng tròn

### P8. Đối chiếu 11 góp ý với nội dung bổ sung
| Góp ý | Nội dung trong luận văn |
|---|---|
| 1. Dữ liệu chưa đủ lớn | Mục 5.9 (cỡ mẫu), Mục 6.3 |
| 2. Dữ liệu lỗi (7 ca) | Mục 5.4, 5.9 (tìm vòng 3 km, bản đồ) |
| 3. Dữ liệu có đúng không | Mục 5.9 (bán kính, kiểm tra chéo bằng AI) |
| 4. Giao thông khác, ràng buộc tuyến | Mục 5.9 (10 sự cố tổng hợp, đường một chiều) |
| 5. Dữ liệu tĩnh / thời gian thực | Mục 7.2 (KB, phát lại E2), Mục 6.3 |
| 6. Bộ giữ riêng và phép gộp | Mục 5.8, Tóm tắt, Chương 8 (phép gộp chỉ bổ trợ) |
| 7. Ngập nhẹ | Mục 5.9, Mục 6.3 |
| 8. Knowledge base, nguồn tin | Mục 4.8, Mục 7.2 |
| 9. Hallucination | Mục 5.1, 5.9, 6.3 |
| 10. Kiến trúc tổng thể | Mục 4.1, slide 9 |
| 11. RQ3 và độ trễ | Mục 1.4, 5.5, 7.2 |

### P9. Tái lập kết quả (Phụ lục B)
- Tag `rq1-frozen` (aa3f393): mọi kết quả RQ1
- Tag `luanvan-2026-12-14` (c9a4662): script bổ sung, bộ giữ riêng, công cụ RQ2
- Mọi lệnh ghi ra tệp mới; 63 kiểm thử tự động ở bản đóng băng
- Phân tích ở Mục 5.9 và KB thử nghiệm: trên các nhánh chưa merge (hỏi thì nêu tên script)
