# Script thuyết trình 15–20 phút (theo Google Slides ngày 29/12/2026)

Tổng theo mốc giờ: 13:15, gồm 10:15 nói và 3 phút demo (chưa bấm giờ thử). Nói chậm và chuyển slide thì khoảng 14–16 phút.
Mốc giờ ghi ở cuối mỗi slide là **thời điểm nên xong slide đó**. Chậm hơn 30 giây thì rút gọn slide kế tiếp.
Chữ in nghiêng là thao tác, không đọc ra.

---

## Bìa — 15 giây (trang 1)

Em kính chào quý thầy cô trong hội đồng. Em là Lê Minh Đăng, học viên ngành Hệ thống thông tin quản lý, giảng viên hướng dẫn là PGS.TS. Trần Minh Quang. Hôm nay em xin trình bày kết quả giai đoạn 1 của luận văn: kiến trúc đa tác tử hỗ trợ tư vấn lộ trình né ngập tại TP.HCM.

*(0:15)*

## Nội dung trình bày — 10 giây (trang 2)

Bài trình bày gồm: bối cảnh và câu hỏi nghiên cứu; phương pháp, các hệ thống so sánh và dữ liệu; thiết kế hệ thống kèm demo; kết quả; hạn chế; rồi kế hoạch tiếp theo và kết luận.

*(0:25)*

## 1.1 Bối cảnh vấn đề — 40 giây (trang 3)

TP.HCM ngập thường xuyên. Chỉ một cơn mưa chiều là những tuyến như Nguyễn Hữu Cảnh hay Ung Văn Khiêm đã ngập.

Thông tin đường nào ngập thật ra đã có, vì báo chí đưa tin rất nhanh. Nhưng tin ở dạng văn bản, nên phần mềm chỉ đường không dùng được. Một bộ định tuyến như OSRM chỉ tìm đường ngắn nhất trên bản đồ tĩnh, và vẫn có thể dẫn người dùng đi thẳng qua điểm ngập.

Từ đó em đặt câu hỏi: một hệ thống nhiều tác tử có dùng mô hình ngôn ngữ lớn có thể đọc tin, xác định vùng ngập, rồi tự tìm và tự kiểm tra lộ trình né ngập, tốt hơn định tuyến thông thường và tốt hơn một tác tử LLM đơn lẻ hay không?

*(1:05)*

## 1.2 Ba câu hỏi nghiên cứu — 50 giây (trang 4)

Luận văn có ba câu hỏi. RQ1 so sánh kiến trúc đa tác tử với các hệ thống đối chứng. RQ2 hỏi số vòng tự sửa ảnh hưởng thế nào. RQ3 đánh giá chất lượng vận hành: khi tin ngập được lưu vào kho tri thức, hệ thống có cập nhật đúng, gỡ tin hết hạn đúng, và trả lời trong 3,5 giây với 95% lần tra cứu không.

Em xin nói rõ về phạm vi: tên đề tài đăng ký có nhắc ứng dụng di động. Sau khi trao đổi và được thầy hướng dẫn đồng ý, em điều chỉnh sang đánh giá chất lượng vận hành của backend ở RQ3, thay cho việc xây ứng dụng. Tên đề tài với khoa em chưa cập nhật. Phần cá nhân hóa theo người dùng em cũng chưa thực hiện.

Giai đoạn này em tập trung vào RQ1, với giả thuyết H1: hệ thống đề xuất né ngập tốt hơn các hệ thống đối chứng. Ngoài ra em đặt hai tiêu chí chất lượng: phản hồi dưới 3,5 giây và độ chính xác trích xuất từ 90% trở lên.

*(1:55)*

## 2.1 Design Science Research, hai vòng thiết kế — 40 giây (trang 5)

Em theo phương pháp Design Science: xác định vấn đề, đặt mục tiêu, xây dựng, đánh giá, rồi lặp lại.

Vòng 1, em phát hiện dịch vụ tìm tọa độ công cộng đôi khi trả sai vị trí mà không báo lỗi. Vì vậy em thêm bước đối chiếu hai nguồn và một danh mục điểm ngập.

Vòng 2, bộ kiểm tra bản đầu, gọi là Reflector v1, chỉ né được 31% kịch bản vì thử quá ít hướng. Bản v2 quét nhiều điểm đi vòng hơn.

Em giữ cả hai bản trong mã nguồn để so sánh trực tiếp trên cùng dữ liệu.

*(2:35)*

## 2.2 Tổng quan hệ thống — 20 giây (trang 6)

Trước khi so sánh, em giới thiệu nhanh hệ thống đề xuất. Perception dùng Gemini đọc tin và rút ra vị trí vùng ngập. Reasoning gọi OSRM để lấy tuyến đường. Reflector kiểm tra tuyến đó có cắt vùng ngập không; nếu có thì đề xuất điểm đi vòng để Reasoning tính lại, tối đa hai vòng. Chi tiết em trình bày ở phần 3.

*(2:55)*

## 2.3 Năm hệ thống được so sánh — 40 giây (trang 7)

Em so sánh năm hệ thống. B1 là OSRM thuần. B1+ là OSRM có thông tin ngập nhưng không có vòng tự sửa. B2 là một tác tử LLM đơn lẻ. B2+ là LLM đơn lẻ được trao thêm công cụ kiểm tra hình học. Cuối cùng là hệ thống đề xuất, Proposed.

Mỗi cặp tách riêng một yếu tố. Từ B1 sang B1+ là giá trị của thông tin ngập. Từ B1+ sang Proposed là giá trị của vòng tự sửa. Từ B2 sang B2+ là giá trị của bước kiểm tra. So sánh chặt nhất là B2+ với Proposed: cùng có công cụ kiểm tra, chỉ khác ở chỗ có chia vai trò hay không.

*(3:35)*

## 2.4 Dữ liệu nghiên cứu — 40 giây (trang 8)

Bộ chính có 42 kịch bản, chứa 74 vùng ngập, lấy từ 41 bài báo về 35 trận ngập. Em đã mở đọc từng bài. Danh mục có 118 điểm ngập. Ngoài ra có 20 kịch bản giữ riêng, chỉ chạy đúng một lần.

Em xin nói rõ một điểm: điểm đi và điểm đến do em đặt ở hai phía vùng ngập. Mẫu được chọn có chủ đích để phân biệt các hệ thống, nên OSRM né 0% ngay từ thiết kế. Vì vậy kết quả chỉ dùng để so sánh các hệ thống với nhau. Con số 83% không phải tỷ lệ né trên chuyến đi thật.

*(4:15)*

## 3.1 Kiến trúc ba tác tử — 35 giây (trang 9)

Hệ thống có ba tác tử. Perception dùng Gemini đọc tin và trả ra tọa độ vùng ngập. Reasoning gọi OSRM lấy tuyến đường. Reflector đo xem tuyến có cắt vùng ngập không và đề xuất điểm đi vòng. Còn vi phạm thì lặp lại, tối đa hai vòng.

Điểm chính: chỉ Perception dùng LLM. Bước kiểm tra là phép tính hình học, nên nó không "ảo giác". Khi hết vòng mà vẫn chưa an toàn, hệ thống trả tuyến ít vi phạm nhất và báo rõ là chưa an toàn, không báo an toàn giả.

*(4:50)*

## 3.2 Sơ đồ kiến trúc tổng thể của hệ thống đề xuất — 15 giây (trang 10)

Đây là sơ đồ tổng thể. Các tác tử được cung cấp qua API FastAPI, dùng chung một trạng thái, và OSRM chạy cục bộ trong Docker.

*(5:05)*

## 3.3 Tác tử Reflector — 35 giây (trang 11)

Đây là phần tạo khác biệt. Reflector v2 tạo 64 điểm thử: 16 hướng trên 4 vòng tròn quanh vùng ngập. Mỗi điểm được kéo về con đường gần nhất. Điểm nào nằm trong vùng ngập khác thì bị bỏ. Sau đó hệ thống gọi OSRM cho từng điểm và giữ tuyến an toàn ngắn nhất.

Mỗi lần gọi OSRM chỉ mất khoảng 7 mili giây, rẻ hơn nhiều so với một lần gọi Gemini. Kết quả: v1 né 13 trên 42 kịch bản, v2 né 35 trên 42.

*(5:40)*

## 3.4 Hai hướng thiết kế V1 và V2 — 20 giây (trang 12)

Hình bên trái: v1 mỗi vòng chỉ thử một điểm, vuông góc với hướng đi. Nếu tuyến mới vẫn cắt vùng ngập, vòng sau nó thử bên kia. Hình bên phải: v2 thử 64 điểm cùng lúc rồi chọn tuyến tốt nhất. Em xin demo trên bản đồ thật.

*(6:00)*

## 3.5 Demo trực tiếp — 3 phút (trang 13)

*Chuyển sang trình duyệt, mở demo_carto.html, chọn sẵn ca #9.*

Đây là ca số 9, lấy từ tin thật.

- *Bước ①:* Vòng tròn đỏ là vùng ngập của kịch bản này.
- *Bước ②:* Đường OSRM gốc, ngắn nhất, đi thẳng qua vùng ngập.
- *Bước ③:* Reflector v2 đưa ra tuyến đi vòng và né được hoàn toàn.
- *Bước ④:* Đường tím là v1. Nó thử một điểm vàng, nhưng tuyến vẫn cắt vùng ngập. Đây đúng là khác biệt giữa 31% và 83%.

*Chuyển sang ca #16.*

Em cũng xin trình bày một ca thất bại. Ở ca 16, điểm đi nằm sát mép vùng ngập, nên không có đường vòng nào né được. Cả năm hệ thống đều trượt. Em sẽ nói kỹ hơn về các ca này ở phần kết quả.

*Quay lại slide.*

*(9:00)*

## 4.1 Kết quả đo lường 5 hệ thống — 30 giây (trang 14)

Trên 42 kịch bản: OSRM né 0%, LLM đơn lẻ né 9,5%, B1+ né 28,6%, B2+ né 61,9%, và hệ thống đề xuất né 83,3%, tức 35 trên 42, cao nhất.

Để né ngập, hệ thống đi thêm trung bình 1,14 km. Trên các ca cả Proposed và B1+ đều né được, quãng đi vòng của hai bên bằng nhau. Nghĩa là Proposed không đánh đổi quãng đường để lấy tỷ lệ né.

*(9:30)*

## 4.2 So sánh hệ thống đề xuất với các đối chứng — 35 giây (trang 15)

Bảng này cho biết khi hai hệ thống ra kết quả khác nhau thì bên nào thắng.

*(Chỉ dòng đầu)* So với B1, có 35 kịch bản chỉ hệ thống của em né được, và không có kịch bản nào chỉ B1 né được. Với B2 là 31–0, với B1+ là 23–0.

*(Chỉ dòng 4)* Bản Reflector v2 hơn bản v1 22 kịch bản, không thua kịch bản nào.

*(Chỉ dòng vàng)* Riêng với B2+, đối thủ mạnh nhất, em thắng 12 và thua 3. Vì so sánh 5 lần nên em dùng ngưỡng chặt hơn là 0,01. Phép này được 0,035 nên chưa đạt. Em không kết luận ở đây mà kiểm tra lại trên bộ giữ riêng, ở slide 4.4.

*(10:05)*

## 4.3 Lợi ích của bước kiểm tra hình học — 30 giây (trang 16)

Chỉ cần trao công cụ kiểm tra hình học cho LLM đơn lẻ, tỷ lệ né đã tăng từ 9,5% lên 61,9%. Như vậy phần lớn lợi ích đến từ bước kiểm tra.

Nhưng LLM tự sửa lộ trình còn kém. Nó biết tuyến sai ở đâu nhưng chọn điểm đi vòng không tốt. Trên 23 ca cả hai cùng né, B2+ đi vòng dài hơn ở 20 ca, có ca dài tới 13,3 km.

*(10:35)*

## 4.4 Bộ giữ riêng - Held-out set — 35 giây (trang 17)

Bộ giữ riêng 20 kịch bản được chạy đúng một lần, ngày 02/12, trên bản mã đã đóng băng, theo giao thức em commit trước khi chạy.

Proposed né 85%. So với B2+, kết quả là 6 ca chỉ Proposed né, 0 ca ngược lại, p bằng 0,031, đạt ngưỡng 0,05 đã đăng ký trước.

Em xin nói thẳng là kết quả này còn mong manh. Chỉ cần lệch 6/1 thì p lên 0,125, và lực kiểm định chỉ khoảng 0,22. Vì vậy giai đoạn 2 sẽ mở rộng mẫu.

*(11:10)*

## 4.5 Các kịch bản thất bại — 30 giây (trang 18)

Hệ thống trượt 7 ca. Trong đó 4 ca không có đường vòng nào né được: em đã thử 288 điểm, xa tới 3 km, vẫn không né được. Hai ca do Perception đọc sai hoặc bỏ sót tên đường. Một ca chỉ lấn 8,6 mét, vì vùng ngập hệ thống dùng nhỏ hơn vùng ngập trong đáp án một chút.

Điểm yếu đã dịch chuyển. Với v1, hầu hết lỗi do định tuyến. Với v2, 4 trong 7 ca là không tìm được đường vòng, 2 ca do đọc tin. Cải thiện phần đọc tin là hướng tiếp theo.

*(11:40)*

## 5. Hạn chế và các mối đe dọa đến tính hợp lệ — 35 giây (trang 19)

Em xin nêu các hạn chế chính.

- Cỡ mẫu còn nhỏ, bộ giữ riêng chỉ có 3 kịch bản từ tin thật.
- Vùng ngập được mô hình hóa bằng hình tròn.
- Em chỉ dùng một mô hình LLM, và độ trễ p95 là 15,1 giây, chưa đạt mục tiêu 3,5 giây, chủ yếu do thời gian Gemini phản hồi.
- Đáp án chấm điểm do em gán, chưa có người duyệt thứ hai. Phần lớn tọa độ trong đáp án lấy cùng danh mục với hệ thống, nên kết quả đo khả năng đọc tin và tìm đường tránh, chưa đo độ chính xác của tọa độ ngoài thực tế.
- Reflector v2 được thiết kế dựa trên lỗi của chính bộ 42, nên em mới dùng bộ giữ riêng để kiểm tra lại.

*(12:15)*

## 6. Kế hoạch giai đoạn 2, từ 14/12/2026 đến 07/03/2027 — 25 giây (trang 20)

Giai đoạn 2, từ 14/12/2026 đến 07/03/2027, em sẽ làm RQ2 và RQ3.

Chạy thử RQ2 cho thấy tăng từ 0 lên 1 vòng tự sửa tạo gần hết mức cải thiện. RQ3 đánh giá chất lượng vận hành, thử với kho tri thức tin ngập có hạn dùng để dữ liệu còn đúng và giảm độ trễ. Rủi ro lớn nhất là kéo p95 từ 15 giây xuống 3,5 giây. Nếu không đạt, em sẽ báo cáo trung thực phần chưa đạt.

*(12:40)*

## 7. Kết luận — 30 giây (trang 21)

Tóm lại, kiến trúc ba tác tử sửa được 83,3% lộ trình đi qua vùng ngập, trong khi LLM đơn lẻ chỉ sửa được 9,5%. H1 được chấp nhận. Trên bộ giữ riêng, hệ thống đạt 85% và hơn B2+ có ý nghĩa thống kê, đi vòng ngắn hơn khoảng ba lần, và chỉ gọi LLM một lần thay vì khoảng tám lần.

Thông điệp chính của em: để LLM làm việc nó giỏi là đọc tin, còn việc kiểm tra nên giao cho một bộ kiểm tra tất định.

*(13:10)*

## Cảm ơn / Q&A — 5 giây (trang 22)

Em xin cảm ơn quý thầy cô đã lắng nghe, và rất mong nhận được góp ý của hội đồng.

*(13:15)*

---

## Nói thêm nếu còn giờ (hai slide đang ẩn)

### Kết quả sơ bộ RQ2: số vòng tự sửa — 25 giây

Với RQ2, em đã chạy thử với số vòng tự sửa từ 0 đến 3. Không có vòng nào, hệ thống né được 28,6%. Chỉ thêm một vòng, tỷ lệ lên 81%. Vòng thứ hai chỉ thêm một kịch bản, vòng thứ ba không thêm gì.

Tuy vậy em chưa kết luận là hiệu quả đã bão hòa, vì bộ 42 còn rất ít kịch bản có thể thay đổi. Giai đoạn 2 em sẽ kiểm tra trên bộ khó hơn.

### Kết quả sơ bộ RQ3: kho tri thức tin ngập — 25 giây

Với RQ3, em dựng thử một kho lưu tin ngập, mỗi tin có thời điểm và hạn dùng. Dùng kho thì hệ thống vẫn né được 35 trên 42 kịch bản, tức là không làm giảm chất lượng.

Hạn dùng là bắt buộc: nếu không có, 41 trên 42 truy vấn bị kéo theo vùng ngập cũ. Em chưa đo thời gian p95 nên chưa khẳng định kho mang lại lợi ích.

---

## Mở slide dự phòng khi được hỏi

| Câu hỏi | Mở slide |
|---|---|
| Các nghiên cứu trước | "Các nghiên cứu trước chưa đánh giá thực nghiệm…" (nằm giữa P5 và P6) |
| Quy trình Design Science chi tiết | P1 |
| Chế độ strict, cách chạy benchmark công bằng | P2 |
| Chấm điểm thế nào, vì sao McNemar, vì sao Bonferroni | P3 |
| Tìm tọa độ địa điểm, bộ thu thập tin | P4 |
| v1 và v2 khác nhau bao nhiêu, tăng số vòng có giúp không | P5 |
| Độ trễ, vì sao p95 chậm | P6 |
| Độ nhạy theo bán kính, kiểm tra chéo nhãn, cỡ mẫu | P7 |
| Ý nghĩa với MIS, hệ hỗ trợ quyết định | P8 |
| RQ2 | P9 |
| RQ3 | P10 |
