# Câu hỏi giảng viên có thể hỏi sau phần thuyết trình (27/12/2026, bổ sung 29/12/2026)

Số liệu lấy từ bộ slide hiện tại và [CAU_HOI_DU_KIEN_11_GOP_Y.md](CAU_HOI_DU_KIEN_11_GOP_Y.md). Số trong ngoặc là số mục trên bộ slide ngày 29/12 (P là slide dự phòng) để mở lại khi trả lời.
★ là câu nên thuộc trước.

## A. Đề tài và đóng góp

**1. ★ Tên đề tài có "cá nhân hóa" và "ứng dụng di động", hai phần đó đâu?** (1.2, 7)
"Sau khi trao đổi và được thầy hướng dẫn đồng ý, em điều chỉnh: thay vì xây ứng dụng di động, em đánh giá chất lượng vận hành của backend ở RQ3. Tên đề tài với khoa em chưa cập nhật. Cá nhân hóa theo người dùng em chưa làm, nên không báo cáo kết quả."
*Cần hỏi thầy trước:* tên mới, có bỏ chữ "cá nhân hóa" không, thủ tục và hạn đổi tên.

**1a. ★ Vì sao bỏ ứng dụng di động mà đánh giá chất lượng vận hành?** (1.2, P10)
"Vì đây là đề tài MIS, em quan tâm hệ thống có hỗ trợ quyết định tốt không: thông tin còn đúng và đến kịp không. Ứng dụng di động chủ yếu là giao diện gọi API, còn câu hỏi về chất lượng phải trả lời trước."
*Không nói:* "em không kịp làm app".

**1b. Đổi hướng nghiên cứu như vậy có được không, chủ đề còn giữ không?** (1.2)
"Chủ đề giữ nguyên: kiến trúc đa tác tử tư vấn lộ trình giao thông đô thị. Em điều chỉnh phạm vi ở sản phẩm đầu ra, có thầy hướng dẫn đồng ý."

**1c. Chất lượng vận hành gồm những gì, đo thế nào?** (P10)
"Chất lượng hệ thống: thời gian phản hồi p95 không quá 3,5 s. Chất lượng thông tin: tin hết hạn không còn làm lộ trình đi vòng, độ trễ cập nhật, và vẫn né ít nhất 35/42. Kết quả sơ bộ: vẫn né 35/42, có hạn dùng thì không còn vùng ngập cũ; p95 hiện là 15,1 s, chưa đạt; độ trễ cập nhật chưa đo."
*Không nói:* "đã đánh giá theo mô hình DeLone và McLean"; chưa đo sự hài lòng hay mức độ sử dụng. Chỉ nhắc mô hình này nếu report đã trích.

**2. ★ Đóng góp mới là gì? Nhìn như ghép LLM với OSRM.** (7)
"Đóng góp không phải thuật toán định tuyến mới. Đóng góp là tách bước kiểm tra lộ trình ra khỏi LLM thành phép tính hình học, và đo được tác động đó: cùng công cụ kiểm tra, LLM đơn lẻ né 9,5% lên 61,9%, hệ đề xuất 83,3%. Kèm bộ 42 kịch bản từ tin thật và bộ giữ riêng."

**3. Đề tài thuộc ngành MIS ở chỗ nào?** (P8)
"Đây là hệ hỗ trợ quyết định: biến tin tức phi cấu trúc thành dữ liệu dùng được, đưa ra lộ trình, và nói rõ khi nào không an toàn. Chia vai trò giúp đo và sửa từng phần; chế độ strict cho biết dữ liệu đến từ đâu."

**4. Vì sao không dùng Google Maps hoặc Waze?** (1.1)
"Em cần một bộ định tuyến chạy được trên máy, lặp lại được và cho phép chèn điểm đi vòng, nên chọn OSRM. Em chưa so sánh với Google Maps hay Waze, nên không khẳng định hơn hay kém."

**5. Đối tượng dùng là ai, triển khai thật thế nào?**
"Người đi đường hoặc đơn vị vận tải, gọi qua API. Hiện là nguyên mẫu nghiên cứu: chưa nối tin thời gian thực, chưa có xác thực và giới hạn lượt gọi."

## B. Kiến trúc và tác tử

**6. ★ Chỉ một tác tử dùng LLM, sao gọi là đa tác tử?** (3.1)
"Theo định nghĩa của Russell–Norvig và Wooldridge, tác tử là thực thể nhận đầu vào và hành động theo mục tiêu, không bắt buộc dùng LLM. Ba tác tử của em có vai trò riêng, dùng chung trạng thái và Reflector gửi phản hồi lại Reasoning."
*Không nói:* "các tác tử hội thoại với nhau".

**7. ★ Reflector không dùng LLM thì có còn là "reflection" không?** (3.3, P8)
"Vẫn là vòng phản hồi: kiểm tra, chỉ ra chỗ sai, tạo lại. Em chọn phép tính vì LLM tự kiểm tra kém khi thiếu phản hồi bên ngoài (Huang et al.; khung LLM-Modulo)."

**8. Vì sao Reasoning không dùng function calling?** (3.1)
"OSRM không có tham số tránh vùng và mọi tham số đã biết, nên LLM chỉ chép lại tọa độ, thêm thời gian và khả năng chép sai."

**9. Vì sao 16 hướng, 4 vòng tròn, tối đa 2 lần lặp?** (3.3, P5, P9)
"16 hướng × 4 bán kính cho 64 điểm, mỗi lần gọi OSRM khoảng 7 ms. Chạy thử RQ2 cho thấy từ 0 lên 1 vòng tạo gần hết cải thiện: 28,6% lên 81,0%; 2 vòng 83,3%, 3 vòng không thêm."
*Không nói:* "đã tối ưu tham số"; chưa có thí nghiệm quét số hướng và bán kính.

**10. Vì sao chọn gemini-3.1-flash-lite? Đổi mô hình thì sao?** (5)
"Em chọn vì độ trễ và chi phí. Em chỉ thử một mô hình, đây là hạn chế đã ghi."

## C. Dữ liệu và phương pháp

**11. ★ B1 bằng 0% là do em dựng dữ liệu, vậy 83,3% nghĩa là gì?** (2.4)
"Đúng ạ. Em cố ý chọn chuyến đi mà đường ngắn nhất qua vùng ngập để phân biệt các hệ thống. 83,3% là tỷ lệ sửa được lộ trình sai, không phải tỷ lệ an toàn trên chuyến đi thật."

**12. ★ 42 và 20 kịch bản có đủ không?** (P7)
"Chưa đủ để khẳng định chắc chắn. Lực kiểm định trên bộ 20 chỉ khoảng 0,22; nếu chênh lệch thật bằng mức quan sát thì cần khoảng 64 kịch bản."

**13. ★ Ai gán vùng ngập chuẩn? Có ai kiểm tra lại không?** (P7, 5)
"Em gán, chưa có người duyệt thứ hai. Em kiểm tra chéo bằng một phiên AI đọc mù 12 kịch bản: tìm lại 19/20 đường."
*Không nói:* "đã có người duyệt thứ hai".

**14. ★ Vì sao mô hình vùng ngập là hình tròn 350 m?** (P7, 5)
"Tin báo nêu tên đường, không cho hình dạng đoạn ngập, nên em dùng hình tròn làm xấp xỉ. Độ nhạy khi đọc tin đúng hoàn toàn: 250 m né 36/42, 350 m né 37/42, 500 m né 29/38 kịch bản khả thi."

**15. So sánh với B2 có công bằng không?** (2.3, 4.3)
"B2 không có công cụ kiểm tra nên em thêm B2+: cùng phép kiểm tra hình học, tối đa 12 bước. Cả hai được chấm bằng cùng một hàm trên vùng ngập thật."

**16. Vì sao dùng McNemar và Bonferroni?** (P3)
"Mọi hệ thống chạy trên cùng kịch bản và kết quả là né được hay không, nên dùng McNemar chính xác cho dữ liệu cặp. Có 5 phép so sánh nên ngưỡng là 0,05/5 = 0,01."

## D. Kết quả

**17. ★ So với B2+, p = 0,035 không đạt ngưỡng 0,01. Vậy đa tác tử hơn gì?** (4.2, 4.3, 4.4)
"Trên 42 kịch bản em không khẳng định hơn có ý nghĩa. Trên bộ giữ riêng, phép kiểm định đã đăng ký trước cho 6/0, p = 0,031. Ngoài ra hệ đề xuất đi vòng ngắn hơn (trung vị 0,68 so với 2,35 km) và gọi LLM 1 lần so với khoảng 8."

**18. ★ v2 sửa theo lỗi của chính 42 kịch bản, có phải quá khớp không?** (P5, 4.4)
"Có nguy cơ đó, nên em làm bộ giữ riêng 20 kịch bản, chạy đúng một lần trên bản đóng băng: 17/20 (85%), khoảng tin cậy 62,1–96,8%."
*Lưu ý:* bộ giữ riêng chỉ có 3 kịch bản từ tin thật.

**19. p = 0,0015 của 62 kịch bản sao không lấy làm kết luận?** (4.4)
"Vì 42 kịch bản trong đó đã dùng khi thiết kế, không độc lập."

**20. ★ 7 kịch bản thất bại do đâu?** (4.5)
"Hai do đọc tin (#7, #39), một do vùng ngập hệ thống dùng nhỏ hơn vùng ngập trong đáp án nên lấn 8,6 m (#34), bốn không tìm được đường vòng (#1, #8, #16, #42), kể cả khi thử 288 điểm xa tới 3 km."
*Không nói:* "chứng minh không có đường vòng".

**21. Đường vòng dài tới 6,89 km thì người dùng có chấp nhận không?** (4.1, 5)
"Trung bình đi thêm 1,14 km. Hiện chưa giới hạn độ dài đường vòng; đó là hướng tiếp theo."

**22. ★ Thời gian phản hồi p95 15,1 s, sao dùng thực tế được?** (P6)
"Chưa đạt mục tiêu 3,5 s ở phần đuôi; trung vị 2,0 s. Phần chậm chủ yếu do Gemini, riêng định tuyến p95 716 ms. Hướng giảm là cache và kho tri thức."

**23. LLM có bịa tên đường không?** (P7)
"Đo được 1/80 tên đường không có trong bài (kịch bản #7). Tọa độ do mã tra, không do LLM sinh."
*Không nói:* "hệ thống không hallucinate".

## E. Hạn chế và hướng tiếp theo

**24. Ngập nhẹ xe vẫn đi được, sao né hết?** (P7, 5)
"Hiện mỗi vùng là cấm đi. Trong 80 vùng trích ra không vùng nào ghi ngập nhẹ, nên em chưa có dữ liệu để kiểm một quy tắc khác."

**25. Xe máy, tai nạn, cấm đường thì sao?** (P7, 5)
"Chỉ thử lộ trình ô tô. Với 10 vùng sự cố tổng hợp, tầng định tuyến né 8/10; chưa thử đọc tin tai nạn thật."

**26. Dữ liệu tĩnh, tin hết hạn xử lý thế nào?** (P10)
"Em làm thử kho tri thức có hạn dùng: không có hạn thì 41/42 truy vấn kéo theo vùng ngập cũ, có hạn thì 0. Chưa chứng minh kho có lợi."

**27. Giai đoạn 2 làm gì, rủi ro nào lớn nhất?** (P9, P10, 6)
"RQ2 với từ 60 kịch bản khó và kiểm định TOST, RQ3 đo vận hành. Rủi ro lớn nhất là đưa p95 từ 15,1 s xuống 3,5 s."

## F. Bổ sung ngày 29/12

**28. ★ Đáp án chấm điểm lấy ở đâu, có độc lập với hệ thống không?** (2.4, 5)
"Em gán từ bài báo. Vị trí của 71/74 vùng ngập trong đáp án giống hệt danh mục mà hệ thống dùng, nên kết quả đo khả năng đọc tin và tìm đường tránh, chưa đo vị trí có đúng ngoài thực tế không. Các hệ thống được chấm bằng cùng một đáp án nên so sánh với nhau vẫn có giá trị."
*Không nói:* "đáp án độc lập với hệ thống".

**29. Hệ thống có nhìn thấy đáp án khi chạy không?** (2.4)
"Không. Đáp án nằm trong tệp kịch bản, mục ground_truth_hazards. Chương trình thí nghiệm chỉ dùng nó để chấm sau khi hệ thống đã trả về lộ trình và để kiểm tra kịch bản có khả thi không. Mã của ba tác tử không dùng tới nó."
*Mở khi cần:* data/scenarios_v2.json; app/services/evaluation.py, hàm evaluate_route.

**30. ★ Ca #34 chỉ lấn 8,6 m, sao vẫn tính là trượt?** (4.5)
"Hệ thống né đúng vùng bán kính 450 m trong danh mục, nhưng đáp án ghi 500 m và tâm lệch khoảng 78 m. Em giữ nguyên và tính là trượt, không sửa dữ liệu sau khi đã xem kết quả."
*Không nói:* "em cố ý để hai bộ khác nhau".

**31. ★ Trị số p nghĩa là gì?** (4.2)
"Giả sử hai hệ thống thật ra ngang nhau, p là khả năng vẫn thấy chênh lệch lớn như vậy hoặc hơn chỉ do may rủi. p càng nhỏ thì càng khó giải thích bằng may rủi."
*Không nói:* "p là xác suất hệ thống của em sai".

**32. Vì sao mức 5%, rồi lại chia thành 0,01?** (4.2, P3)
"5% là mức quy ước phổ biến. Em làm 5 phép so sánh; nếu phép nào cũng dùng 5% thì khả năng có ít nhất một kết luận nhầm có thể lên tới khoảng 23%. Chia cho 5 để giữ tổng rủi ro không quá 5%."

**33. McNemar tính thế nào, giải thích đơn giản?** (4.2, P3)
"Chỉ xét những kịch bản mà hai hệ thống cho kết quả khác nhau. So với B2+ có 15 kịch bản như vậy: hệ đề xuất thắng 12, B2+ thắng 3. Nếu ngang nhau thì phải gần 50–50; tỷ số 12/3 cho p = 0,035."

**34. ★ Bộ giữ riêng p = 0,031 có chắc chắn không?** (4.4)
"Còn mong manh. Kết quả là 6/0; chỉ cần B2+ thắng một kịch bản, thành 6/1, thì p là 0,125 và không còn ý nghĩa. Vì vậy em nêu cỡ mẫu là hạn chế và mở rộng dữ liệu ở giai đoạn 2."

**35. Vì sao bộ giữ riêng dùng ngưỡng 0,05 mà không phải 0,01?** (4.4)
"Vì ở đó em đăng ký trước đúng một phép kiểm định chính, hệ đề xuất so với B2+. Chỉ có một phép nên không phải chia."

**36. ★ Chỉ cần B2+ là đủ, cần gì đa tác tử?** (4.3)
"Em công nhận bước kiểm tra mang lại phần lớn lợi ích. Nhưng trong 16 kịch bản B2+ trượt, có 13 kịch bản nó biết đủ chỗ ngập mà vẫn không tìm được đường tránh. Giao việc sửa đường cho thuật toán thì đi vòng ngắn hơn và chỉ gọi LLM 1 lần thay vì khoảng 8."
*Lưu ý:* 7 kịch bản trả nguyên tuyến ngắn nhất nằm trong 13 kịch bản này, không cộng thêm.

**37. B1+ để làm gì?** (2.3)
"B1+ cũng đọc tin, rồi chọn tuyến ít cắt vùng ngập nhất trong các tuyến có sẵn của OSRM, không có vòng tự sửa. Nó né 28,6%, hệ đầy đủ 83,3%; chênh lệch là phần đóng góp của vòng tự sửa."

**38. Recall và precision khi đọc tin là gì?** (4.3)
"Recall 0,95: trong các đường ngập có trong đáp án, hệ thống tìm ra trung bình 95%. Precision 0,92: trong các đường hệ thống nêu ra, trung bình 92% là đúng."

**39. LLM lấy tọa độ ở đâu? Có tự bịa không?** (3.1)
"LLM chỉ đọc ra tên đường, phường, quận, mức ngập. Tọa độ do mã tra: danh mục 118 điểm trước, không có thì hỏi hai dịch vụ bản đồ; nếu hai nơi lệch quá 2 km thì bỏ qua."

**40. Độ sâu ngập có ảnh hưởng tới lộ trình không?** (3.1, 5)
"Hiện chưa. Hệ thống có đọc độ sâu nhưng mọi vùng ngập đều được coi là cần tránh."

**41. Nếu không tìm được đường an toàn thì hệ thống làm gì?** (3.3)
"Sau tối đa 2 vòng, hệ thống trả về tuyến ít lấn vùng ngập nhất và ghi rõ là không an toàn. Nó không báo an toàn giả."
*Lưu ý:* hệ thống chỉ biết theo dữ liệu của nó. Nếu đọc tin sai (#7, #39) hoặc vùng ngập lệch (#34) thì nó không tự phát hiện được.

**42. Gemini bị lỗi giữa chừng thì sao, có làm đẹp số liệu không?** (P2)
"Khi chạy thí nghiệm em dùng chế độ strict: Gemini lỗi thì ghi là lỗi, không lặng lẽ thay bằng danh mục có sẵn. Lượt chạy chính thức không có lỗi nào."

**43. ★ Demo này có chạy trực tiếp không?** (3.5)
"Bản đồ được tính sẵn bằng đúng phần tìm đường và kiểm tra của hệ thống, để ổn định khi trình bày. Vùng ngập trên bản đồ lấy từ đáp án, không gọi Gemini. Bảng kết quả bên cạnh mới là của hệ thống đầy đủ, có Gemini đọc tin."
*Không nói:* "vòng tròn đỏ là vùng Gemini vừa đọc được".

**44. RQ2 và RQ3 đã có kết quả chưa?** (6, P9, P10)
"Mới có kết quả chạy thử. RQ2: từ 0 lên 1 vòng tự sửa, tỷ lệ né tăng từ 28,6% lên 81,0%; vòng 2 chỉ thêm 1 kịch bản. RQ3: dùng kho tri thức vẫn né 35/42. Em chưa kết luận hai câu hỏi này trong giai đoạn 1."

**45. Vì sao không so sánh p95 khi có kho tri thức?** (P10)
"Em chưa đo p95 của cả hệ thống khi dùng kho, nên chưa nói kho giúp nhanh hơn. Đó là việc của giai đoạn 2."

## Khi không biết câu trả lời

"Dạ phần này em chưa đo nên chưa dám khẳng định. Em ghi nhận và đưa vào giai đoạn 2."

## Số cần thuộc

| | 42 kịch bản | 20 giữ riêng |
|---|---|---|
| Proposed | 35 (83,3%) | 17 (85%) |
| B2+ | 26 (61,9%) | 11 (55%) |
| B1+ | 12 (28,6%) | 5 (25%) |
| B2 | 4 (9,5%) | 1 (5%) |
| B1 | 0 | 0 |
