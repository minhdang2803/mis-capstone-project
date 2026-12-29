# Nội dung slide bảo vệ (khớp Google Slides, 27/12/2026)

Tệp này chép lại chữ trên [bộ slide Google Slides](https://docs.google.com/presentation/d/17wSAjBWbkb-X5kYM6HQs8K-RKM6nej-y3L1ApNhjWQg/edit), kèm lời nói cho từng slide. Khi slide và tệp lệch nhau, slide là bản đúng. Số liệu lấy từ tab "V3 sau góp ý (27/12)" của Google Doc.

**Đánh số.** Tiêu đề slide đánh số X.Y theo 7 mục của slide "Nội dung trình bày":

1. Bối cảnh, vấn đề và câu hỏi nghiên cứu (1.1–1.2)
2. Tổng quan nghiên cứu liên quan và khoảng trống (2.1)
3. Phương pháp: Design Science, hệ thống so sánh, dữ liệu (3.1–3.6)
4. Thiết kế kiến trúc ba tác tử (4.1–4.5)
5. Kết quả thực nghiệm RQ1 (5.1–5.8)
6. Phân tích bổ sung, thảo luận và hạn chế (6.1–6.4)
7. Kế hoạch RQ2, RQ3 và kết luận (7.1–7.4)

Số X.Y là số slide trong bài trình bày, không phải số mục trong luận văn. Số Mục, Bảng, Hình của luận văn ghi trong ngoặc sau tên slide để tra lại.

**Cách dùng.** Mỗi slide có tối đa bốn phần:

- **Trên slide:** chữ hiện trên slide.
- **Hình:** hình hoặc tệp ảnh đặt trên slide.
- **Lời nói:** lời trình bày, khoảng 40–60 giây.
- **Không nói:** những câu dễ nói quá đà.

**Thời lượng.** 33 slide (30 slide nội dung) mất khoảng 20–22 phút.

- Nếu chỉ có 15 phút: lướt nhanh các slide hình 3.2, 3.5, 4.2, 4.3, 5.4 và bỏ 4.5.
- Nếu chỉ có 10 phút: giữ 1.1, 1.2, 3.3, 3.4, 4.1, 5.1, 5.2, 5.5, 5.6, 5.7, 6.3, 6.4, 7.1, 7.4.

Slide dự phòng (P1–P11) không nằm trong bộ slide chính, chỉ mở khi bị hỏi.

---

### Slide bìa
**Trên slide**
- ĐẠI HỌC QUỐC GIA THÀNH PHỐ HỒ CHÍ MINH · TRƯỜNG ĐẠI HỌC BÁCH KHOA · KHOA KHOA HỌC VÀ KỸ THUẬT MÁY TÍNH
- THỰC TẬP TỐT NGHIỆP
- NGHIÊN CỨU KIẾN TRÚC ĐA TÁC TỬ HỖ TRỢ TƯ VẤN VÀ CÁ NHÂN HÓA LỘ TRÌNH GIAO THÔNG ĐÔ THỊ TRÊN ỨNG DỤNG DI ĐỘNG
- Ngành: Hệ thống thông tin quản lý · Giảng viên hướng dẫn: PGS.TS. Trần Minh Quang · Học viên thực hiện: 2570384 – Lê Minh Đăng
- Thành phố Hồ Chí Minh, tháng 12/2026

**Lời nói:** "Kính chào thầy cô. Em xin trình bày luận văn về một kiến trúc đa tác tử đọc tin tức tiếng Việt để tư vấn lộ trình né ngập tại TP.HCM."

### Nội dung trình bày
**Trên slide**
1. Bối cảnh, vấn đề và câu hỏi nghiên cứu
2. Tổng quan nghiên cứu liên quan và khoảng trống
3. Phương pháp: Design Science, hệ thống so sánh, dữ liệu
4. Thiết kế kiến trúc ba tác tử
5. Kết quả thực nghiệm RQ1
6. Phân tích bổ sung, thảo luận và hạn chế
7. Kế hoạch RQ2, RQ3 và kết luận

---

## 1. BỐI CẢNH, VẤN ĐỀ VÀ CÂU HỎI NGHIÊN CỨU

### 1.1 Tin ngập đã có trên báo, nhưng phần mềm chỉ đường chưa đọc được (Mục 1.1–1.2)
**Trên slide** (ba thẻ và một câu hỏi)
- **TP.HCM ngập thường xuyên.** Mưa lớn và triều cường làm nhiều tuyến đường ngập, ví dụ Nguyễn Hữu Cảnh, Ung Văn Khiêm sau một cơn mưa chiều.
- **Thông tin ngập nằm trong tin tức.** Báo chí (Tuổi Trẻ, SGGP, VnExpress…) đưa tin đường nào ngập, nhưng ở dạng văn bản nên máy không dùng trực tiếp được.
- **Bộ định tuyến không biết chỗ ngập.** OSRM, bộ định tuyến mã nguồn mở, chỉ tìm đường ngắn nhất trên bản đồ tĩnh, nên có thể dẫn người dùng đi thẳng qua điểm ngập.
- **Câu hỏi đặt ra:** một hệ thống nhiều tác tử dùng mô hình ngôn ngữ lớn (LLM) có thể đọc tin, xác định vùng ngập trên bản đồ, rồi tự tìm và tự kiểm tra lộ trình né ngập, tốt hơn định tuyến thông thường và một tác tử LLM đơn lẻ không?

**Lời nói:** "Người lái xe biết có ngập qua báo, nhưng ứng dụng chỉ đường thì không đọc báo. Câu hỏi đặt ra là liệu một hệ thống dùng LLM có thể đọc tin, chuyển đường ngập thành vùng có tọa độ, rồi tự tìm và tự kiểm tra một lộ trình tránh vùng đó hay không."

### 1.2 Ba câu hỏi nghiên cứu (Mục 1.4)
**Trên slide**

| | Nội dung | Trạng thái |
|---|---|---|
| **RQ1** | Khi hệ thống đọc vùng ngập từ tin tức, tỷ lệ lộ trình né được ngập tăng bao nhiêu so với OSRM thông thường và so với một tác tử LLM đơn lẻ? | Đã có kết quả |
| **H1** | Kiến trúc ba tác tử Perception → Reasoning → Reflector né ngập nhiều hơn B1 (OSRM) và B2 (LLM đơn lẻ), khác biệt có ý nghĩa thống kê | Được chấp nhận |
| **RQ2** | Số vòng tự kiểm tra và sửa lộ trình (phản tư, từ 0 đến 3 vòng) ảnh hưởng thế nào đến tỷ lệ né ngập và thời gian phản hồi? | Đã chạy thử (pilot) |
| **RQ3** | Khi tin ngập được lưu vào kho tri thức có thời điểm và hạn dùng, hệ thống có cập nhật đúng, bỏ tin hết hạn đúng và phản hồi trong 3,5 s (p95) mà vẫn né tốt không? | Có kết quả sơ bộ |

- Ngoài H1, hệ thống còn đặt hai tiêu chí chất lượng: thời gian phản hồi toàn trình dưới 3,5 s và độ chính xác trích xuất từ 90% trở lên.

**Lời nói:** "Luận văn có ba câu hỏi. Giai đoạn này trả lời đầy đủ RQ1. RQ2 và RQ3 mới có kết quả sơ bộ; kế hoạch ở phần 7. Hai tiêu chí chất lượng được báo cáo, nhưng không thuộc phạm vi kiểm định của H1."

**Không nói:** "đã trả lời cả ba câu hỏi".

---

## 2. TỔNG QUAN NGHIÊN CỨU LIÊN QUAN VÀ KHOẢNG TRỐNG

### 2.1 Các nghiên cứu trước chưa đánh giá thực nghiệm bài toán né ngập từ tin tức (Mục 2.1–2.6, Bảng 2.1)
**Trên slide**

| Khía cạnh | Nghiên cứu trước | Luận văn này |
|---|---|---|
| Nguồn thông tin | Dữ liệu có cấu trúc hoặc văn bản tiếng Anh | Tin tức tiếng Việt về ngập |
| Địa bàn | Thành phố có sẵn hạ tầng dữ liệu tốt | TP.HCM, nơi chưa có API dữ liệu ngập mở |
| Cách kiểm tra lộ trình | LLM tự đánh giá (Reflexion, MAS4POI), phân loại lỗi (STAR), ngưỡng ràng buộc tổng (RouteLLM) | Đo hình học từng đoạn lộ trình xem có cắt vùng ngập không, rồi đề xuất điểm đi vòng |
| Cách đánh giá | Khung khái niệm, tổng quan, minh họa định tính trên lưới giả lập | Benchmark với ba hệ thống đối chứng trên bản đồ đường thật (OSRM), kèm một bộ kiểm tra giữ riêng |

- **Cơ sở thiết kế:** LLM khó tự sửa lỗi khi thiếu phản hồi từ bên ngoài (Huang et al.), nên việc kiểm tra được giao cho một bộ kiểm định độc lập (LLM-Modulo, Kambhampati et al.).

**Lời nói:** "Các công trình định tuyến tránh ngập (Li 2023, Ogawa 2023, de Faria 2026) đều giả định đã có sẵn bản đồ ngập. Các công trình tác tử LLM đô thị mới dừng ở khung khái niệm, còn RouteLLM chỉ minh họa trên lưới giả lập. Ở TP.HCM, khâu còn thiếu là chuyển văn bản thành vùng cần tránh. Luận văn giao khâu đó cho LLM, còn phần kiểm tra giao cho phép tính hình học, đúng tinh thần LLM-Modulo."

---

## 3. PHƯƠNG PHÁP: DESIGN SCIENCE, HỆ THỐNG SO SÁNH, DỮ LIỆU

### 3.1 Luận văn theo phương pháp Design Science, qua hai vòng thiết kế (Mục 3.1)
**Trên slide**
- Sơ đồ năm bước: Xác định vấn đề → Mục tiêu giải pháp → **Thiết kế và xây dựng** → **Đánh giá (benchmark)** → Đúc kết; hai bước giữa ↺ lặp lại theo từng vòng thiết kế.
- **Vòng 1:** dịch vụ tìm tọa độ công cộng đôi khi trả sai vị trí mà không báo lỗi, nên tác giả thêm bước đối chiếu hai nguồn và một danh mục điểm ngập (gazetteer).
- **Vòng 2:** Reflector bản đầu (v1) chỉ né được 31,0% kịch bản vì thử quá ít hướng, nên bản v2 quét nhiều điểm đi vòng quanh vùng ngập.
- Mã nguồn giữ cả hai bản Reflector để so sánh trực tiếp trên cùng dữ liệu.
- Mọi hệ thống chạy trên cùng kịch bản và được chấm bằng cùng một hàm đánh giá.

**Lời nói:** "Luận văn theo năm hoạt động của Peffers. Hai bước thiết kế và đánh giá được lặp hai vòng; mỗi vòng sửa một điểm yếu mà benchmark chỉ ra. Em giữ cả bản v1 lẫn v2 để hội đồng thấy rõ vòng 2 thay đổi được bao nhiêu."

### 3.2 Quy trình Design Science: xây dựng, đánh giá, rồi lặp lại (Hình 3.1)
**Hình:** Hình 3.1. Activity Diagram của quy trình Design Science Research.

**Lời nói:** "Sơ đồ này là quy trình ở slide trước, vẽ chi tiết: sau mỗi lần đánh giá, kết quả quay lại bước thiết kế."

### 3.3 Năm hệ thống được so sánh; mỗi cặp tách riêng một yếu tố (Mục 3.2, Bảng 3.1)
**Trên slide**

| Hệ thống | Mô tả | Vai trò |
|---|---|---|
| **B1 – OSRM** | Chỉ tìm đường ngắn nhất, không đọc tin tức | Đối chứng 1 |
| **B2 – LLM đơn lẻ** | Một tác tử Gemini tự tìm tọa độ và gọi định tuyến (kiểu ReAct), không có bước kiểm tra | Đối chứng 2 |
| **B2+** | B2 có thêm công cụ kiểm tra hình học của Reflector, tối đa 12 bước | Đối chứng mạnh |
| **B1+ (ablation)** | Perception đọc tin, rồi chọn tuyến ít cắt vùng ngập nhất trong các tuyến thay thế của OSRM | Đo riêng phần của Reflector |
| **Proposed** | Perception → Reasoning → Reflector, tối đa 2 vòng tự sửa | Hệ thống đề xuất |

- B1 → B1+: giá trị của thông tin ngập. B1+ → Proposed: phần thêm của vòng tự sửa.
- B2 → B2+: giá trị của bước kiểm tra. B2+ → Proposed: giá trị của việc chia vai trò (so sánh chặt nhất).

**Lời nói:** "B2+ là đối chứng mạnh em thêm vào: nó có đúng phép kiểm tra của Reflector. Nhờ đó so sánh B2+ với Proposed cô lập được tác động của việc chia vai trò và của việc giao bước sửa lộ trình cho mã tất định."

### 3.4 Dữ liệu: 42 kịch bản từ tin thật, chọn sao cho OSRM luôn đi qua vùng ngập (Mục 3.3–3.4)
**Trên slide** (bốn con số)
- **42** kịch bản chính, chứa 74 vùng ngập
- **41** bài báo về 35 trận ngập, đã mở đọc từng bài
- **118** điểm ngập trong danh mục gazetteer
- **20** kịch bản giữ riêng, chỉ chạy đúng 1 lần

- **Lấy từ thực tế:** bài báo, ngày đăng, tên đường ngập, tọa độ vùng ngập (gazetteer, hoặc hai nguồn tìm tọa độ lệch nhau dưới 2 km) và bản đồ đường OpenStreetMap.
- **Do tác giả dựng:** cặp điểm đi, điểm đến (38/42 kịch bản), đặt ở hai phía vùng ngập, cách mép 300–800 m.
- Mẫu được chọn có chủ đích để phân biệt các hệ thống, nên OSRM (B1) né 0% ngay từ thiết kế.
- Vì vậy kết quả chỉ dùng để so sánh các hệ thống với nhau; 83,3% không phải tỷ lệ né trên chuyến đi thật.

**Lời nói:** "Bộ dữ liệu cố ý làm khó: lộ trình thông thường luôn đi qua vùng ngập. Vì vậy con số 83% không phải tỷ lệ trên chuyến đi thật, mà là tỷ lệ sửa được lộ trình sai. Kết luận dựa trên phép so sánh giữa các hệ thống."

**Không nói:** "83% chuyến đi thật sẽ an toàn".

### 3.5 Benchmark ở chế độ strict: mọi hệ thống nhận cùng một đầu vào (Hình 3.4)
**Hình:** Hình 3.4. Activity Diagram: quy trình chạy benchmark ở chế độ strict.

**Lời nói:** "Ở chế độ strict, nếu Gemini lỗi thì lượt chạy được ghi là lỗi, hệ thống không lặng lẽ dùng danh mục có sẵn thay cho phần đọc tin. Trong lượt chạy chính thức không có lỗi nào."

### 3.6 Cách chấm điểm và kiểm định thống kê (Mục 3.6–3.8)
**Trên slide**
- **Né ngập:** một lộ trình được tính là an toàn khi mọi đoạn của nó cách tâm mỗi vùng ngập thật (nhãn chuẩn) ít nhất một bán kính.
- Hệ thống được chấm theo vùng ngập thật, không theo vùng nó tự nhận ra, để không thưởng cho hệ thống đọc tin kém.
- **Chỉ số phụ:** biên an toàn, quãng đường đi thêm, precision và recall khi trích tên đường, tỷ lệ tên đường có trong bài (grounding), thời gian phản hồi (đã trừ thời gian chờ do giới hạn API).
- **Kiểm định:** McNemar chính xác hai phía trên các kịch bản mà hai hệ thống cho kết quả khác nhau; có 5 phép so sánh nên ngưỡng Bonferroni là α/5 = 0,01.
- **Temperature = 0:** chạy lại cho cùng kết quả; độ bất định chỉ đến từ việc chọn mẫu kịch bản.
- **Bộ giữ riêng:** cách phân tích được commit trước khi chạy; phép kiểm định chính là Proposed so với B2+, α = 0,05.

**Lời nói:** "Vòng thiết kế 2 dựa trên phân tích lỗi của chính bộ 42 kịch bản, nên kết quả có thể lạc quan. Em xử lý bằng một bộ giữ riêng 20 kịch bản: không trùng tên đường với bộ 42, đăng ký giao thức trước và chỉ chạy một lần trên bản đóng băng (tag `rq1-frozen`, 01/12/2026). Lực kiểm định của bộ này đã được nêu trước là chỉ khoảng 0,22."

---

## 4. THIẾT KẾ KIẾN TRÚC BA TÁC TỬ

### 4.1 Kiến trúc ba tác tử: chỉ Perception dùng LLM, bước kiểm tra là phép tính hình học (Mục 4.1, Bảng 4.1)
**Trên slide**
- Sơ đồ: Tin tức + điểm đi, điểm đến → **Perception** (Gemini đọc tin → tọa độ vùng ngập) → **Reasoning** (gọi OSRM lấy tuyến → chọn tuyến ít vi phạm) → **Reflector** (đo vi phạm hình học → đề xuất điểm vòng); ↺ còn vi phạm thì lặp lại (tối đa 2 vòng).
- Các tác tử được nối bằng LangGraph, cung cấp qua API FastAPI và dùng chung một trạng thái (AgentState).
- Reasoning gọi OSRM trực tiếp, không qua LLM: OSRM không có tham số "tránh vùng" và mọi tham số đã biết, nên LLM chỉ chép lại tọa độ.
- Ở chế độ strict, Gemini lỗi thì hệ thống báo lỗi, không lặng lẽ dùng danh mục có sẵn; trường `perception_source` ghi nguồn thật.
- Khi hết số vòng, hệ thống trả lộ trình ít vi phạm nhất kèm `is_safe = false`, không báo an toàn giả.

**Lời nói:** "Chỉ có một chỗ gọi LLM, và gọi một lần. Hai tác tử còn lại là mã tất định: cùng lộ trình luôn cho cùng kết quả kiểm định, và ai cũng tính lại được. Đây vẫn là hệ đa tác tử theo định nghĩa kinh điển của Russell–Norvig và Wooldridge, vì định nghĩa đó không đòi tác tử phải dùng LLM."

**Không nói:** "các tác tử hội thoại với nhau". Các tác tử chạy nối tiếp.

### 4.2 Sơ đồ kiến trúc tổng thể của hệ thống đề xuất (Hình 4.1)
**Hình:** Hình 4.1. Kiến trúc hệ thống đề xuất.

**Lời nói:** "Đây là toàn bộ hệ thống: ứng dụng gọi API, API chạy đồ thị LangGraph, Perception gọi Gemini và tra tọa độ, Reasoning và Reflector gọi OSRM chạy trên máy."

### 4.3 LangGraph điều phối vòng lặp giữa Reasoning và Reflector, có giới hạn số vòng (Hình 4.3)
**Hình:** Hình 4.3. State Machine Diagram của LangGraph StateGraph.

**Lời nói:** "Vòng lặp chỉ đi giữa Reasoning và Reflector. Perception chạy một lần ở đầu, nên số lượt gọi Gemini không tăng theo số vòng."

### 4.4 Reflector v2 thử 64 điểm đi vòng quanh vùng ngập rồi chọn tuyến tốt nhất (Mục 4.3–4.4, Hình 4.7–4.8)
**Trên slide**
- **Tìm vi phạm:** Reflector đo khoảng cách từ tâm vùng ngập tới từng đoạn lộ trình; đoạn nào gần hơn bán kính là vi phạm.
- **Tạo điểm thử:** 16 hướng × 4 vòng tròn (bán kính cộng 150, 300, 600, 1.000 m) = 64 điểm.
- **Lọc điểm:** kéo mỗi điểm về con đường gần nhất; bỏ điểm cách đường quá 200 m hoặc nằm trong vùng ngập khác.
- **Chọn tuyến:** gọi OSRM cho từng điểm, giữ tuyến an toàn ngắn nhất; thử vòng gần trước.
- Không điểm nào tốt hơn thì Reflector dừng, và không bao giờ trả tuyến tệ hơn tuyến ban đầu.
- Hai thẻ: **v1: 31,0%** (đặt 1 điểm vuông góc hướng đi: né 13/42 kịch bản) và **v2: 83,3%** (quét 64 điểm trên các vòng tròn: né 35/42 kịch bản).
- Mỗi lần gọi OSRM trên máy chỉ mất khoảng 7 ms, rẻ hơn nhiều so với một lần gọi Gemini.

**Lời nói:** "Quyết định quan trọng là đặt điểm đi vòng ở đâu, và quyết định đó thuộc về Reflector, dựa trên phép đo. Để LLM chép lại tọa độ vào lời gọi công cụ chỉ tốn thêm thời gian và tạo thêm khả năng chép sai: B2, nơi LLM tự gọi công cụ, mất trung bình 18,3 giây so với 5,6 giây."

### 4.5 Dữ liệu địa lý và bộ thu thập tin tự động (Mục 4.5, 4.8) *(có thể bỏ nếu thiếu giờ)*
**Trên slide**
- **Tìm tọa độ theo ba tầng**
  - Tầng 1: danh mục 118 điểm ngập (78 gốc, 40 bổ sung)
  - Tầng 2: Nominatim và Photon, chỉ nhận khi hai nguồn lệch nhau ≤ 2 km
  - Tầng 3: không định vị chắc thì bỏ, không đoán (19 tên đường bị bỏ)
  - Ví dụ lỗi đã chặn: "Lê Cơ" bị trỏ sang Tân Nhựt
- **Thu thập tin (không gọi LLM)**
  - Đọc RSS của 10 đầu báo mỗi 6 giờ, chạy từ 02/12/2026
  - Lọc bằng luật, tôn trọng robots.txt; tin mới cần người duyệt
  - Nhận đúng 41/41 bài; trích tên đường đạt recall 0,889, precision 0,728 (cận dưới, trên tập phát triển)
  - Bộ thu thập chưa được nối vào luồng chỉ đường

**Lời nói:** "Hệ thống không crawl tràn lan: nguồn cố định, lọc bằng luật, có người duyệt. Từ 02 đến 09/12, cron chạy 21 lần, ra 6 ứng viên, không ứng viên nào đạt sau khi duyệt. RSS chỉ giữ tin từ 7 giờ đến 3 ngày nên đã bỏ sót các trận ngập tháng 11."

---

## 5. KẾT QUẢ THỰC NGHIỆM RQ1

### 5.1 Hệ thống đề xuất né ngập 83,3% kịch bản, cao nhất trong năm hệ thống (Mục 5.1, Bảng 5.1)
**Trên slide** (biểu đồ thanh "Tỷ lệ kịch bản né được ngập (42 kịch bản)")
- B1 – OSRM: 0% (0/42)
- B2 – LLM đơn lẻ: 9,5% (4/42)
- B1+ (ablation): 28,6% (12/42)
- B2+: 61,9% (26/42)
- **Proposed: 83,3% (35/42)**

- Để né ngập, hệ thống đề xuất đi thêm trung bình 1,14 km. Trên 12 kịch bản mà cả Proposed và B1+ đều né được, hai hệ thống đi vòng dài như nhau (0,46 km): Proposed không đổi quãng đường lấy tỷ lệ né.
- *Chú thích:* B1 đạt 0% do cách dựng dữ liệu. Chạy ngày 30/10/2026 (B2+: 10/11/2026), 0 lỗi, phần đọc tin do Gemini thật.

**Lời nói:** "Proposed né được 35 trên 42 kịch bản. Về quãng đường: trung bình 1,14 km cao hơn B1+ vì Proposed giải thêm các kịch bản khó, cần đi vòng xa hơn; trên những kịch bản cả hai cùng giải được thì đường vòng như nhau."

**Không nói:** "83,3% là tỷ lệ an toàn ngoài thực tế".

### 5.2 H1 được chấp nhận: không kịch bản nào đối chứng né được mà Proposed trượt (Mục 5.2, Bảng 5.2)
**Trên slide**

| So sánh A với B | Chỉ A né | Chỉ B né | p |
|---|---|---|---|
| Proposed vs B1 | 35 | 0 | 5,8 × 10⁻¹¹ |
| Proposed vs B2 | 31 | 0 | 9,3 × 10⁻¹⁰ |
| Proposed vs B1+ | 23 | 0 | 2,4 × 10⁻⁷ |
| Reflector v2 vs v1 | 22 | 0 | 4,8 × 10⁻⁷ |
| Proposed vs B2+ | 12 | 3 | 0,035 |

- Có 5 phép so sánh nên ngưỡng Bonferroni là α/5 = 0,01. Bốn phép so sánh đầu đều đạt. Phép so sánh với B2+ chưa đạt trên 42 kịch bản, nên được kiểm tra lại trên bộ giữ riêng (mục 5.6).
- Reflector chỉ tạo khác biệt có ý nghĩa ở bản v2: so với B1+, p = 1,0 với v1 nhưng p = 2,4 × 10⁻⁷ với v2.

**Lời nói:** "H1 được chấp nhận ở ngưỡng Bonferroni. Cột 'Chỉ B né' toàn số 0 với B1, B2 và B1+: không có kịch bản nào đối chứng né được mà Proposed trượt. Về trích xuất, Proposed đạt precision 0,92, recall 0,95, grounding 0,95, tức đạt tiêu chí từ 90% trở lên; B2 chỉ đạt recall 0,80."

### 5.3 Khác biệt đến từ việc thử nhiều hướng hơn, không phải từ tăng số vòng (Mục 5.3, Bảng 5.3)
**Trên slide** (ba con số)
- **31,0% → 83,3%:** Reflector v1 → v2, cùng giới hạn 2 vòng tự sửa
- **22 / 0:** v2 sửa được 22 kịch bản v1 trượt, không làm hỏng kịch bản nào
- **28,0 → 15,1 s:** thời gian p95 giảm vì v2 thường xong sớm hơn

- Với vùng ngập chuẩn, tăng số vòng của v1 từ 2 lên 5 chỉ nâng từ 14 lên 20 kịch bản; thử nhiều hướng hơn (v2) nâng mức tối đa lên 38.
- Trên 13 kịch bản cả hai bản đều né được, v2 đi vòng ngắn hơn: 0,44 km so với 0,67 km.
- v2 thường dừng sớm: 14 kịch bản không cần vòng nào, 23 cần một vòng, 5 dùng hết hai vòng.
- **Bài học:** ablation cho kết quả âm tính chỉ nói cách cài đặt đó chưa đóng góp, không chứng minh thành phần đó vô dụng.

**Lời nói:** "Nếu dừng ở vòng thiết kế 1, em đã kết luận Reflector vô dụng. Kết luận đúng là: Reflector cài đặt theo cách đó thì không đóng góp. Đây là lý do Design Science yêu cầu lặp."

### 5.4 Minh họa: v1 thử một hướng mỗi vòng, v2 thử 64 điểm rồi chọn tuyến tốt nhất
**Hình:** `docs/hoidong/anh_slide/reflector_v1.png` (trái) và `docs/hoidong/anh_slide/reflector_v2.png` (phải).

**Trên slide**
- **v1 (né 13/42):** thử 1 điểm đi vòng; tuyến mới vẫn cắt vùng ngập thì vòng sau thử bên kia.
- **v2 (né 35/42):** 64 điểm thử (16 hướng × 4 vòng), chọn tuyến an toàn ngắn nhất.
- *Chú thích:* Sơ đồ minh họa, không phải bản đồ thật. Cả hai phiên bản cùng giới hạn tối đa 2 vòng tự sửa.

**Lời nói:** "Bên trái, v1 chỉ thử một điểm mỗi vòng; nếu điểm đó vẫn cắt vùng ngập thì hết lượt. Bên phải, v2 thử 64 điểm một lúc rồi giữ tuyến an toàn ngắn nhất. Phần demo sẽ cho thấy hai tuyến này trên bản đồ thật."

### 5.5 Bước kiểm tra hình học tạo phần lớn lợi ích; LLM tự sửa lộ trình còn kém (Mục 5.7, Bảng 5.6–5.7)
**Trên slide**

| | B2 | B2+ | Proposed |
|---|---|---|---|
| Tỷ lệ né ngập | 9,5% | 61,9% | 83,3% |
| Recall khi trích tên đường | 0,80 | 0,92 | 0,95 |
| Số lần gọi LLM mỗi kịch bản | ≈ 3 | ≈ 8 | 1 |
| Trung vị đi vòng (23 ca chung) | – | 2,35 km | 0,68 km |

- Chỉ thêm công cụ kiểm tra hình học cho LLM đơn lẻ đã nâng tỷ lệ né từ 9,5% (B2) lên 61,9% (B2+).
- B2+ trượt 16 kịch bản: ở 13 kịch bản nó thấy đủ vùng ngập nhưng không tìm được đường vòng; ở 7 kịch bản nó trả nguyên tuyến ngắn nhất.
- Trên 23 kịch bản cả hai cùng né, B2+ đi vòng dài hơn ở 20 (kiểm định dấu, p = 4,9 × 10⁻⁴), dài nhất 13,3 km.
- Trên 42 kịch bản, Proposed hơn B2+ nhưng chưa có ý nghĩa thống kê (12/3, p = 0,035).

**Lời nói:** "Đây là phát hiện quan trọng nhất và em trình bày thẳng: phần lớn lợi ích đến từ việc đưa bước kiểm tra ra khỏi LLM, không phải từ việc có nhiều tác tử. LLM biết lộ trình vi phạm ở đâu nhưng đặt điểm đi vòng kém."

### 5.6 Bộ giữ riêng: Proposed né 85,0% và hơn B2+ có ý nghĩa thống kê (6/0, p = 0,031) (Mục 5.8, Bảng 5.8–5.9)
**Trên slide** (biểu đồ thanh "Tỷ lệ né ngập trên 20 kịch bản giữ riêng")
- B1: 0% · B2: 5,0% · B1+: 25,0% · B2+: 55,0% · **Proposed: 85,0%**
- Chạy đúng một lần ngày 02/12/2026, trên bản mã đã đóng băng (rq1-frozen), theo giao thức đăng ký trước.
- Khoảng tin cậy 95%: 62,1–96,8%, bao gồm mức 83,3% của bộ 42 kịch bản.
- Kết quả còn mong manh: nếu là 6/1 thì p = 0,125; lực kiểm định dự kiến chỉ khoảng 0,22.
- Gộp 62 kịch bản cho p = 0,0015, chỉ để tham khảo vì 42 kịch bản đã dùng khi thiết kế.
- *Chú thích:* Gồm 3 kịch bản từ tin thật và 17 kịch bản tổng hợp; nhóm tổng hợp chủ yếu kiểm tra phần định tuyến.

**Lời nói:** "Bằng chứng độc lập là p = 0,031 trên bộ giữ riêng, không phải p = 0,0015 của phép gộp. Em không chỉnh hệ thống sau khi xem kết quả. Nhóm tin thật chỉ có 3 kịch bản, nên bộ này chủ yếu củng cố khâu định tuyến."

**Không nói:** lấy p = 0,0015 làm kết luận chính; "đã chứng minh Proposed tốt hơn B2+".

### 5.7 Bảy kịch bản thất bại; bốn trong số đó không có đường vòng nào né được (Mục 5.4, 5.9)
**Trên slide**

| Kịch bản | Đường vi phạm | Biên (m) | Nguyên nhân |
|---|---|---|---|
| #7 | Hoàng Quốc Việt | −318,7 | Perception đọc sai |
| #39 | KĐT CityLand (Đường số 7) | −226,0 | Perception bỏ sót |
| #1 | Lý Tế Xuyên, Linh Đông | −280,4 | Không có đường vòng |
| #8 | Võ Nguyên Giáp | −274,4 | Không có đường vòng |
| #16 | Lã Xuân Oai | −162,4 | Không có đường vòng |
| #42 | Bình Quới | −338,5 | Không có đường vòng |
| #34 | Phan Huy Ích | −8,6 | Sai số mô hình |

- Biên âm nghĩa là lộ trình lấn vào vùng ngập bấy nhiêu mét. Nếu Perception đọc đúng hoàn toàn, hệ thống né được 38/42; thực tế đạt 35/42, phần chênh chủ yếu là #7 và #39. Điểm yếu đã dịch chuyển: với v1, 27/29 lỗi do định tuyến; với v2, lỗi đọc tin chiếm 2/7.

**Hình (nếu cần mở thêm):** `docs/hoidong/gop_y_02_du_lieu_loi/anh_ban_do/ban_do_4_ca_gop.png`, hoặc ảnh riêng từng ca `ban_do_ca_1.png`, `ban_do_ca_8.png`, `ban_do_ca_16.png`, `ban_do_ca_42.png`.

**Lời nói:** "#7: Perception trích ra 'Huỳnh Tấn Phát', một tên không có trong tin. #39: Perception bỏ sót 'khu đô thị CityLand'. #34 chỉ lấn 8,6 m, khoảng 1,7% bán kính, do hai bộ nhãn lệch nhau. Bốn kịch bản còn lại không phải do Reflector bỏ sót lối vòng có sẵn: phép tìm rộng 288 điểm, xa tới 3 km, cũng không thoát được vùng. Ví dụ #42 là đường Bình Quới chạy dọc bán đảo Thanh Đa, hai bên là sông. Em giữ nguyên các kịch bản này để không sửa dữ liệu sau khi xem kết quả."

**Không nói:** "chứng minh không tồn tại đường vòng". Nói đúng là "trong mô hình vùng tròn, một điểm vòng, xe ô tô, không tìm được".

### 5.8 Thời gian phản hồi: trung vị 2,0 s đạt mục tiêu, nhưng p95 là 15,1 s, chưa đạt (Mục 5.5, Bảng 5.5)
**Trên slide** (ba con số)
- **2,0 s:** trung vị (mục tiêu dưới 3,5 s)
- **15,1 s:** p95: 5% yêu cầu chậm nhất vượt mức này
- **716 ms:** p95 khi chỉ chạy phần định tuyến, không gọi Gemini

- Phần chậm gần như hoàn toàn do thời gian Gemini phản hồi, không phải do bước quét 64 điểm.
- Hai lượt chạy cho cùng kết quả đúng sai, nhưng p95 chênh 2,6 lần (15,1 s và 5,8 s).
- B2 chậm gấp ba (trung bình 18,3 s) vì mỗi bước gọi công cụ là một lần gọi Gemini.
- Trên bộ giữ riêng, trung vị là 6,3 s do hôm chạy Gemini phản hồi chậm. Hướng cải thiện: lưu sẵn kết quả đọc tin (cache) và kho tri thức (RQ3).

**Lời nói:** "Em báo cáo thẳng: mục tiêu 3,5 giây chưa đạt ở phần đuôi; chỉ 59,5% lượt dưới 3,5 giây. Hướng giảm là bỏ bớt lượt gọi LLM bằng cache và kho tri thức, đó là nội dung RQ3."

---

## 6. PHÂN TÍCH BỔ SUNG, THẢO LUẬN VÀ HẠN CHẾ

### 6.1 Sáu phân tích bổ sung đều không làm thay đổi kết luận về H1 (Mục 5.9)
**Trên slide** (sáu thẻ)
- **Bốn kịch bản không có đường vòng:** thử 288 điểm đi vòng xa tới 3 km, không kịch bản nào né được; điểm đi, điểm đến chỉ cách mép vùng 122–700 m.
- **Độ nhạy theo bán kính vùng ngập:** khi đọc tin đúng hoàn toàn, bán kính 250 m né 36/42, 350 m né 37/42, 500 m né 29/38 kịch bản khả thi.
- **Kiểm tra chéo nhãn vùng ngập:** một phiên AI đọc lại bài báo mà không xem nhãn, tìm lại 19/20 đường; 18/20 vùng có nguồn rõ; #3 nguồn yếu, #19 bị sót.
- **Các loại rủi ro khác:** với 10 vùng rủi ro tổng hợp, hệ thống né 8/10; phép thử này chỉ kiểm tra phần định tuyến.
- **Ngập nhẹ và tên đường bịa:** không vùng nào trong 80 vùng có nhãn "ngập nhẹ"; chỉ 1/80 tên đường không có trong bài báo.
- **Cỡ mẫu:** với 20 kịch bản, lực kiểm định chỉ 0,22; cần khoảng 64 kịch bản (α = 0,05) nếu chênh lệch thật bằng mức quan sát.
- *Chú thích:* Các phân tích làm sau trên bản đã đóng băng, không gọi thêm Gemini, không chạy lại bộ giữ riêng; kiểm tra bằng AI không thay người duyệt thứ hai.

**Lời nói:** "Sáu phân tích này kiểm tra những điểm yếu có thể bị hỏi. Chúng không đổi kết luận, nhưng chỉ rõ chỗ nào đã kiểm và chỗ nào mới kiểm một phần. Riêng bán kính: đoán thiếu bán kính nguy hiểm hơn đoán thừa, vì lộ trình tìm với 250 m chỉ 16/42 tránh được bán kính gốc."

**Không nói:** "đã có người duyệt thứ hai". Đây là AI kiểm tra, có thể mắc cùng kiểu lỗi với Perception.

### 6.2 Thảo luận: lợi ích chủ yếu đến từ việc tách bước kiểm tra ra khỏi LLM (Chương 6, Mục 6.1–6.2)
**Trên slide**
- **Phát hiện 1:** chỉ cần trao công cụ kiểm tra hình học cho LLM đơn lẻ, tỷ lệ né đã tăng từ 9,5% lên 61,9%; LLM biết lộ trình sai ở đâu nhưng chọn điểm đi vòng kém.
- **Phát hiện 2:** vòng tự sửa chỉ có giá trị khi số hướng thử đủ nhiều (31,0% → 83,3% với cùng kiến trúc).
- **Trả lời RQ1:** thông tin ngập nâng tỷ lệ né từ 0% lên 28,6% (B1 → B1+); phần tăng từ 28,6% lên 83,3% đến từ Reflector.
- **Ý nghĩa với MIS và hệ hỗ trợ quyết định:** chia vai trò giúp đo và sửa từng phần; bộ kiểm tra cho biết lộ trình lấn vào vùng ngập bao nhiêu mét; chế độ strict giúp minh bạch nguồn dữ liệu.
- Bằng chứng cho lợi ích của việc tách riêng tác tử đọc tin yếu hơn kỳ vọng, vì B2+ vẫn trích tên đường với recall 0,92.

**Lời nói:** "Với một hệ hỗ trợ quyết định liên quan an toàn, điều quan trọng là hệ thống nói được khi nào nó không chắc. Reflector biết chính xác lộ trình còn vi phạm vùng nào và bao nhiêu mét, và trả `is_safe = false` khi không tìm được đường an toàn."

### 6.3 Hạn chế (1/2): cỡ mẫu, vận hành và mô hình ngôn ngữ (Mục 6.3)
**Trên slide**
- **Cỡ mẫu còn nhỏ:** có 42 kịch bản chính và 20 kịch bản giữ riêng, trong đó chỉ 3 lấy từ tin thật. Khoảng tin cậy 95% trên bộ giữ riêng còn rộng (62,1–96,8%) và lực kiểm định chính chỉ khoảng 0,22. Cỡ mẫu mục tiêu là 100–140 kịch bản; nếu chênh lệch thật nhỏ hơn mức quan sát thì cần 182–300.
- **Chưa đo dao động của LLM:** với temperature = 0, hai lượt chạy độc lập cho kết quả giống hệt, nhưng độ nhạy của hệ thống khi temperature > 0 chưa được đo.
- **Thời gian phản hồi chưa đạt ở phần đuôi:** trung vị 2,0 s nhưng p95 lên tới 15,1 s (mục tiêu 3,5 s); trên bộ giữ riêng, khi Gemini chậm, trung vị là 6,3 s. Cache kết quả đọc tin đã cài nhưng mặc định tắt và chưa được đánh giá khi vận hành.
- **Chỉ thử một mô hình ngôn ngữ:** gemini-3.1-flash-lite ở gói miễn phí; kết quả chưa được kiểm chứng với mô hình lớn hơn hoặc của nhà cung cấp khác.

**Lời nói:** "Hạn chế lớn nhất là cỡ mẫu: khoảng tin cậy còn rộng và lực kiểm định thấp. Về vận hành, mục tiêu 3,5 giây chưa đạt ở phần đuôi."

### 6.4 Hạn chế (2/2): mô hình hóa, đầu vào và độ tin cậy của nhãn (Mục 6.3–6.4)
**Trên slide**
- **Vùng ngập được đơn giản hóa:** mỗi vùng là một hình tròn quanh một điểm trên đường, không phải đoạn đường ngập thật, nên biên an toàn vài chục mét nằm trong sai số mô hình. Kết quả khá ổn định ở bán kính 250–350 m nhưng giảm ở 500 m. Chưa phân biệt mức độ ngập.
- **Lộ trình chưa sát thực tế:** OSRM dùng profile ô tô trong khi TP.HCM chủ yếu đi xe máy, và dùng vận tốc tĩnh nên không tối ưu thời gian đi thật. Đường vòng trung bình 1,14 km, cá biệt 6,89 km, và chưa được đặt trần.
- **Đầu vào được chuẩn bị sẵn:** điểm đi, điểm đến là tọa độ và đoạn tin được đưa sẵn. Lớp thu thập tin chạy định kỳ từ 02/12/2026 nhưng chưa nối vào luồng định tuyến; tên đường vẫn cần người duyệt.
- **Nhãn và đánh giá có thể thiên lệch:** tác giả vừa dựng ground truth vừa duyệt, chưa đo đồng thuận giữa hai người; kiểm tra chéo bằng AI chỉ là biện pháp thay thế (chỉ ra một đường bị sót ở #19, nguồn yếu ở #3). Cặp điểm đi, điểm đến do tác giả dựng và v2 được thiết kế từ lỗi của 42 kịch bản.

**Lời nói:** "Về mô hình hóa, vùng ngập hình tròn và profile ô tô là hai chỗ xa thực tế nhất. Thêm một điểm: Proposed bao trùm B1+ về thiết kế, nên kết quả 23/0 chỉ đo phần gia tăng."

---

## 7. KẾ HOẠCH RQ2, RQ3 VÀ KẾT LUẬN

### 7.1 RQ2 chạy thử: tăng từ 0 lên 1 vòng tự sửa tạo gần hết mức cải thiện (Mục 7.1)
**Trên slide** (biểu đồ thanh "Tỷ lệ né ngập theo số vòng tự sửa tối đa (42 kịch bản)")
- 0 vòng: 28,6% · **1 vòng: 81,0%** · 2 vòng: 83,3% · 3 vòng: 83,3%
- Từ 0 lên 1 vòng: sửa được 22 kịch bản, không hỏng kịch bản nào (p = 4,8 × 10⁻⁷).
- Từ 1 lên 2 vòng chỉ khác 1 kịch bản; từ 2 lên 3 không khác.
- Trên bộ 42, chỉ tối đa 5 kịch bản có thể đổi, nên đây chưa phải bằng chứng hiệu quả đã bão hòa.
- Giai đoạn 2: bộ từ 60 kịch bản khó, kiểm định tương đương TOST, giao thức và bộ giữ riêng mới.
- *Chú thích:* Chạy thử ngày 08–09/12/2026, dùng kết quả đọc tin đã lưu (cache). H2: từ 0 lên 1 vòng tăng có ý nghĩa; từ 1 lên 2 và từ 2 lên 3 thì không.

**Lời nói:** "Kết quả thử ủng hộ H2, nhưng em không coi đó là bằng chứng bão hòa, vì trên bộ 42 kết luận đó đã chắc chắn ngay trước khi chạy. Cần bộ kịch bản khó hơn."

**Nếu bị hỏi:** bỏ #7 và #39 (hai kịch bản Perception đọc sai) thì còn 40 kịch bản: 30,0% / 85,0% / 87,5% / 87,5%. Bước 1 → 2 chỉ khác kịch bản #18.

### 7.2 RQ3: kho tri thức tin ngập có hạn dùng, kết quả sơ bộ (Mục 7.2)
**Trên slide**
- **Thiết kế**
  - Mỗi bản ghi lưu tên đường, tọa độ, bán kính, nguồn, thời điểm, độ tin cậy, hạn dùng và trạng thái duyệt
  - Perception tra kho trước, chỉ gọi LLM khi kho chưa có tin
  - H3: p95 ≤ 3,5 s; né ít nhất 35/42; tin hết hạn không còn khiến lộ trình đi vòng
- **Kết quả sơ bộ**
  - Không giảm chất lượng: vẫn né 35/42 khi dùng kho
  - Kho có sẵn tin cho 17/42 truy vấn, khi đã loại tin của chính sự kiện được hỏi
  - Không có hạn dùng: 41/42 truy vấn bị kéo theo vùng ngập cũ; có hạn dùng: 0
  - Tra kho mất 88,8 ms, so với 134,2 ms khi đọc cache
  - Chưa thấy kho mang lại lợi ích rõ; p95 và độ trễ cập nhật chưa đo

**Lời nói:** "Kho thử nghiệm nằm trên nhánh riêng, ngoài bản đóng băng, và tắt theo mặc định. Phép phát lại 42 bài chứng minh hạn dùng là bắt buộc, chứ chưa chứng minh kho có lợi: với hạn dùng thật, kho trúng 0/42 vì các bài cách nhau nhiều năm. Lợi ích thật phải đo khi có dòng tin liên tục."

**Không nói:**
- "Kho tri thức làm hệ thống tốt hơn". Kết quả 35/42 chỉ cho thấy kho không làm hỏng, vì kho được nạp từ chính đầu ra đã lưu.
- "88,8 ms so với 2 giây của Gemini".

### 7.3 Kế hoạch giai đoạn 2, từ 14/12/2026 đến 07/03/2027 (Mục 7.3–7.4, Bảng 7.1–7.2)
**Trên slide**

| Thời gian | Phần | Công việc |
|---|---|---|
| 14/12–03/01 | RQ2 + RQ3 | Xây bộ kịch bản khó và công cụ TOST; cài đặt kho tri thức, đo thời gian phản hồi ban đầu |
| 28/12–03/01 | RQ2 | Viết giao thức đăng ký trước, giảng viên duyệt, đóng băng mã nguồn |
| 04–24/01 | RQ2 + RQ3 | Chạy thực nghiệm chính và bộ giữ riêng cho RQ2; đo vận hành cho RQ3 |
| 25/01–05/02 | RQ3 | Phân tích và viết kết quả RQ3 |
| 15/02–07/03 | Chung | Cập nhật toàn văn luận văn, giảng viên duyệt bản hoàn chỉnh |

- Rủi ro lớn nhất là giảm thời gian p95 từ 15,1 s xuống 3,5 s. Phương án dự phòng: đo riêng thời gian của từng thành phần và báo cáo trung thực phần chưa đạt.

**Lời nói:** "Mốc phụ thuộc nhiều nhất là hai lượt thầy duyệt: câu hỏi và giả thuyết RQ2, rồi giao thức đăng ký trước."

**Không nói:** "bộ kịch bản khó đã xong". Đến 27/12, script phân tích và kho tri thức thử nghiệm đã có, nhưng bộ kịch bản khó chưa dựng.

### 7.4 Kết luận (Chương 8)
**Trên slide**
- **Kết quả chính:** kiến trúc ba tác tử sửa được 83,3% lộ trình OSRM đi qua vùng ngập, trong khi một LLM đơn lẻ chỉ sửa được 9,5%; H1 được chấp nhận.
- **Bộ giữ riêng:** hệ thống đạt 85,0% và hơn B2+ có ý nghĩa (p = 0,031), đi vòng ngắn hơn khoảng ba lần, chỉ 1 lần gọi LLM thay vì khoảng 8.
- **Đóng góp:** backend tách bước kiểm tra ra khỏi LLM; bộ 42 kịch bản và danh mục 118 điểm ngập; khung benchmark công bằng có bộ giữ riêng; bộ thu thập tin tự động.
- **Hướng tiếp theo:** cải thiện việc đọc tên địa điểm của Perception, mở rộng dữ liệu, đo độ nhạy khi temperature > 0, giới hạn độ dài đường vòng, hoàn tất RQ2 và RQ3.

**Lời nói:** "Tóm lại, hệ thống đa tác tử né ngập tốt hơn rõ rệt so với các đối chứng. Bài học chính: hãy để LLM đọc, còn kiểm tra thì giao cho phép tính."

### Cảm ơn
**Trên slide:** "Cảm ơn quý thầy cô đã lắng nghe" · Q & A

**Lời nói:** "Em xin cảm ơn thầy cô đã lắng nghe. Kính mong nhận được góp ý của hội đồng."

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
| 10. Kiến trúc tổng thể | Mục 4.1, slide 4.1–4.2 |
| 11. RQ3 và độ trễ | Mục 1.4, 5.5, 7.2 |

### P9. Tái lập kết quả (Phụ lục B)
- Tag `rq1-frozen` (aa3f393): mọi kết quả RQ1
- Tag `luanvan-2026-12-14` (c9a4662): script bổ sung, bộ giữ riêng, công cụ RQ2
- Mọi lệnh ghi ra tệp mới; 63 kiểm thử tự động ở bản đóng băng
- Phân tích ở Mục 5.9 và KB thử nghiệm: trên các nhánh chưa merge (hỏi thì nêu tên script)

### P10. Phạm vi và đóng góp (Mục 1.5–1.6)
*(trước đây là một slide chính; nay chỉ mở khi bị hỏi)*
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
  3. Khung benchmark công bằng, có đối chứng mạnh và bộ kiểm tra giữ riêng

**Lời nói:** "Phạm vi được thu hẹp để kết quả kiểm chứng được. Đóng góp chính không phải một thuật toán mới, mà là cách tách việc kiểm tra lộ trình ra khỏi LLM và một khung đánh giá công bằng."

### P11. Bảng tổng hợp năm hệ thống (Mục 5.1, Bảng 5.1)
| Hệ thống | Né ngập | Quãng đường thêm TB | Thời gian phản hồi TB | Recall |
|---|---|---|---|---|
| B1 – OSRM | 0/42 (0%) | 0,00 km | 6 ms | – |
| B2 – LLM đơn lẻ | 4/42 (9,5%) | 2,44 km | 18,3 s | 0,80 |
| B1+ (ablation) | 12/42 (28,6%) | 0,13 km | 5,9 s | 0,95 |
| B2+ (lượt chạy riêng 10/11) | 26/42 (61,9%) | – | không so được | 0,92 |
| **Proposed** | **35/42 (83,3%)** | **1,14 km** | **5,6 s** (trung vị 2,0 s) | **0,95** |

- Trích xuất của Proposed: precision 0,92, recall 0,95, grounding 0,95, đạt tiêu chí từ 90% trở lên.
