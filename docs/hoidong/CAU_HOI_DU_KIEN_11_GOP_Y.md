# Câu hỏi dự kiến theo 11 góp ý của thầy (bản nháp 21/12/2026, bạn duyệt)

Cách dùng: mỗi câu có **câu hỏi có thể gặp**, **trả lời ngắn** (nói trong 30 đến 45 giây), **số liệu** để dẫn khi bị hỏi tiếp,
và **không nói** (những câu dễ nói quá). Số liệu đã đối chiếu với tệp kết quả ngày 21/12; nguồn chi tiết ở `KET_QUA_BO_SUNG.md`.

Lưu ý: nguyên văn góp ý 6, 10 và 11 không có trong repo. Mình suy ra nội dung từ checklist (6: cách trình bày bộ giữ riêng và
phép gộp; 10: slide kiến trúc; 11: RQ3). Bạn sửa câu hỏi cho đúng lời thầy.

## Số liệu nền cần thuộc (RQ1, bản đóng băng `rq1-frozen`)

| | Bộ chính 42 ca | Bộ giữ riêng 20 ca (chạy một lần) |
|---|---|---|
| Đề xuất (Perception → Reasoning → Reflector) | **35/42 (83,3%)** | **17/20 (85%)**, khoảng tin cậy 62,1% đến 96,8% |
| B2+ (một agent + bộ kiểm) | 26/42 | 11/20 |
| B1+ (ablation: Perception + tuyến thay thế của OSRM, không phản chiếu) | 12/42 | 5/20 |
| B2 (một agent) | 4/42 | 1/20 |
| B1 (OSRM thuần) | 0/42 | 0/20 |
| McNemar Đề xuất so với B2+ | hơn 12, kém 3, p = 0,035 | hơn 6, kém 0, p = 0,031 |

Gộp 62 ca: p = 0,0015 (không độc lập, xem câu 6). Độ trễ Đề xuất: trung vị 2,0 s, p95 15,1 s, 59,5% dưới 3,5 s.
Perception: precision 0,92, recall 0,95, grounding 0,95 (B2: 0,97, 0,80, 0,80).

---

## Câu 1. Dữ liệu chưa đủ lớn (góp ý 1)
**Câu hỏi có thể gặp:** "42 ca và 20 ca có đủ để kết luận không? Vì sao chọn 100 đến 140 ca cho giai đoạn sau?"

**Trả lời ngắn:** "Dạ chưa đủ để khẳng định chắc chắn. Trên bộ giữ riêng 20 ca, kết quả có ý nghĩa (p = 0,031) nhưng lực kiểm định chỉ
khoảng 0,22, tức là đúng nhưng chưa đảm bảo lặp lại. Em đã tính lại cỡ mẫu bằng McNemar chính xác: nếu chênh lệch thật gần mức đã
quan sát thì cần khoảng 64 ca; 100 đến 140 ca cho lực 0,95 đến 0,99. Nếu chênh lệch thật nhỏ hơn thì cần 182 đến 300 ca. Nên con số
100 đến 140 là có điều kiện, không phải con số tuyệt đối."

**Số liệu:** lực n = 20: 0,22; n = 100: 0,95; n = 140: 0,99. Cần 64 ca (α 0,05) hoặc 92 ca (α 0,01) ở chênh lệch quan sát.
Mã `scripts/rq_sample_size.py`, `scripts/rq2_stats.py`.

**Không nói:** "kết quả đã được chứng minh"; "đã thêm ca" (chưa thêm ca nào, vẫn 42 + 20).

## Câu 2. Dữ liệu lỗi, 7 ca hệ thống làm sai (góp ý 2)
**Câu hỏi có thể gặp:** "Các ca thất bại là do đâu? Bốn ca định tuyến có thật là không có đường vòng không?"

**Trả lời ngắn:** "Bảy ca sai chia làm ba nhóm: hai ca do Perception (#7 trích một tên đường không có trong bài, #39 bỏ sót tên địa điểm “khu đô thị CityLand”), một ca
do sai số mô hình (#34), và bốn ca định tuyến (#1, #8, #16, #42). Với bốn ca định tuyến, em kiểm ba lớp: chạy lại cho kết quả giống hệt;
thất bại ở cả ba bán kính 250, 350 và 500 m; và tìm rộng hơn 288 điểm vòng tới 3 km cùng các tuyến thay thế của OSRM, vẫn không có lộ
trình nào tránh được vùng. Trên bản đồ, ví dụ #42 là đường Bình Quới chạy dọc bán đảo Thanh Đa, hai bên là sông."

**Số liệu:** bộ quét của hệ thống 64 điểm tới 1 km; bộ tìm kiểm tra 288 điểm tới 3 km. Tốt nhất là #16: đi thêm 9 km vẫn chạm mép vùng
47 m. Điểm đi và đến chỉ cách mép vùng 122 đến 700 m, ở hai phía của vùng. Bản đồ: `gop_y_02_du_lieu_loi/BAN_DO_4_CA.html`.

**Không nói:** "chứng minh không tồn tại đường vòng". Nói "trong mô hình vùng tròn, một điểm vòng, xe ô tô, không tìm được". Nếu bị hỏi
"vì sao không đặt kịch bản khác": bốn ca này thất bại chủ yếu do cách đặt điểm đi và đến sát hai phía vùng ngập; em giữ nguyên để không
sửa dữ liệu sau khi xem kết quả.

## Câu 3. Dữ liệu còn lại có thực sự đúng không (góp ý 3)
**Câu hỏi có thể gặp:** "Vùng ngập chuẩn do ai gán? Có ai kiểm tra lại không? Bán kính 350 m lấy ở đâu?"

**Trả lời ngắn:** "Vùng chuẩn do em gán, đây là hạn chế em đã ghi. Em không có người duyệt thứ hai, nên em làm một kiểm tra chéo bằng AI:
chọn ngẫu nhiên 12 ca phân tầng, cho một phiên AI chưa xem đáp án đọc mù. Nó tìm lại 19/20 đường em gán và chỉ ra em bỏ sót một đường ở
kịch bản 19. Đọc bài gốc, 18/20 vùng có nguồn hỗ trợ rõ; kịch bản 3 có nguồn yếu. Về bán kính, em chạy độ nhạy 250, 350, 500 m: số ca né được
là 36, 37 và 29 trên 38 ca khả thi; đoán thiếu bán kính nguy hiểm hơn đoán thừa."

**Số liệu:** bước 1: độ phủ 19/20 (95%, khoảng tin cậy 76% đến 99%), độ chính xác 19/22. Ghim: 6/20 nằm trên đường (≤ 50 m), nhưng vòng tròn
chạm tới đường ở cả 19 vùng có tên đường; Lê Văn Thọ và Phan Huy Ích chỉ vừa chạm. Bán kính: lên kế hoạch ở 250 m chỉ 16/42 lộ trình còn
tránh được bán kính gốc. Chi tiết: `gop_y_03_du_lieu_co_dung_khong/KET_QUA_DUYET_AI_20261227.md`.

**Không nói:** "đã có người duyệt thứ hai" hay "đồng thuận giữa hai người". Đây là AI kiểm tra, dùng chung kiểu sai với LLM. Đoạn trích ở bước
một do em chọn nên độ phủ dễ cao. Mẫu 12 ca có 4 ca hệ thống làm sai, nên không dùng để suy tỷ lệ đúng của hệ thống. Nếu bị hỏi về kịch bản 3:
"link nguồn không khớp đoạn trích và đoạn trích không nói 'ngập'; em không sửa vì kết quả đã đóng băng, và ghi đó là một ca có nguồn yếu."

## Câu 4. Chỉ xử lý ngập, còn giao thông khác và ràng buộc tuyến (góp ý 4)
**Câu hỏi có thể gặp:** "Hệ thống có xử lý tai nạn, cấm đường, đường một chiều, xe máy không?"

**Trả lời ngắn:** "Tầng định tuyến không phân biệt nguyên nhân vùng cần tránh. Em thử 10 vùng sự cố tổng hợp (tai nạn 150 m, cấm đường
250 m) đặt ngay trên đường ngắn nhất: hệ thống né được 8/10. Về chiều đi, mọi lộ trình đều do OSRM trả về nên tuân theo dữ liệu một chiều
của OSRM; đường đi và đường về khác nhau hơn 50 m ở 28/42 ca. Em chưa thử Perception đọc tin tai nạn thật, và chưa thử profile xe máy."

**Số liệu:** khoảng tin cậy 8/10: 49% đến 94%. Hai ca không giải (11, 30) vốn thuộc nhóm khó của RQ1. Chênh đi và về lớn nhất 2,78 km
(kịch bản 39).

**Không nói:** "hệ thống xử lý được mọi loại sự cố". Đây chỉ là bằng chứng ở tầng định tuyến, với ca tổng hợp.

## Câu 5. Dữ liệu tĩnh, vấn đề thời gian thực (góp ý 5)
**Câu hỏi có thể gặp:** "Hệ thống chạy trên tin đã đăng, vậy làm sao dùng thời gian thực? Tin cũ có làm né nhầm không?"

**Trả lời ngắn:** "Em đã làm bản thử nghiệm knowledge base: mỗi tin đã duyệt có thời điểm và hạn dùng (mưa 6 giờ, triều 12 giờ). Em phát
lại 42 bài báo theo đúng thứ tự ngày đăng. Nếu KB không có hạn dùng, 41/42 truy vấn mang theo vùng ngập của sự kiện cũ, trung bình
25,5 vùng mỗi truy vấn. Có hạn dùng thì không còn vùng cũ. Tức là hạn dùng là bắt buộc. Nhưng em phải nói rõ: với hạn dùng thật, KB trúng
0/42 lần, vì các bài trong dữ liệu cách nhau nhiều năm. E2 chứng minh hạn dùng cần thiết, chưa chứng minh KB có lợi."

**Số liệu:** gazetteer tĩnh 118 điểm: mọi truy vấn mang trung bình 113,9 vùng cũ, bỏ sót 11/82 đường nêu đích danh; KB bỏ sót 4/82 ở mọi
điều kiện. E2 dùng 17 lượt Gemini.

**Không nói:** "hệ thống đã chạy thời gian thực". Lớp thu thập tin RSS có chạy nhưng chưa nối vào định tuyến; RSS chỉ giữ tin 7 giờ đến
3 ngày nên đã bỏ sót các trận ngập tháng 11.

## Câu 6. Cách trình bày bộ giữ riêng và phép gộp 62 ca (góp ý 6)
**Câu hỏi có thể gặp:** "p = 0,0015 của 62 ca có đáng tin không? Bộ giữ riêng có bị dùng để chỉnh hệ thống không?"

**Trả lời ngắn:** "Bằng chứng độc lập là bộ giữ riêng 20 ca, p = 0,031. Bộ này chỉ chạy đúng một lần, ngày 02/12, trên hệ đã đóng băng
(tag `rq1-frozen`, 01/12), và em không chỉnh hệ thống sau khi xem kết quả. Phép gộp 62 ca chỉ là bổ trợ, vì 42 ca trong đó đã được dùng khi
phát triển hệ thống, nên không độc lập."

**Số liệu:** bộ giữ riêng Đề xuất 17/20, B2+ 11/20; hơn 6, kém 0. Giao thức: `docs/HELDOUT_PROTOCOL.md`.

**Không nói:** lấy p = 0,0015 làm kết luận chính.

## Câu 7. Ngập nhẹ vẫn đi được hay cấm hết (góp ý 7)
**Câu hỏi có thể gặp:** "Ngập 10 cm xe vẫn đi được, sao hệ thống né hết?"

**Trả lời ngắn:** "Dạ đúng, hiện mỗi vùng là một hình tròn cấm đi, Reflector chỉ dùng tâm và bán kính. Em đã đếm lại: trong 80 vùng
Perception trích ra, chỉ 4 vùng có độ sâu và không vùng nào mang nhãn ngập nhẹ, vì báo chí chủ yếu đưa tin ngập nặng. Nên em chưa có
dữ liệu để kiểm một quy tắc 'ngập nhẹ vẫn đi'. Đây là hướng của giai đoạn 2: thu thêm ca có độ sâu thật, rồi mới đổi quy tắc."

**Số liệu:** 4/80 có độ sâu (trung vị 75 cm); 27/80 không có nhãn mức nghiêm trọng; 0/80 nhãn "nhẹ".

**Không nói:** hứa thêm quy tắc trước hội đồng. Đổi quy tắc là đổi `app/agents/` sau đóng băng.

## Câu 8. Agent dùng knowledge base ra sao, hay crawl bừa (góp ý 8)
**Câu hỏi có thể gặp:** "Dữ liệu tin tức lấy thế nào? Có kiểm soát nguồn không? Knowledge base gồm gì?"

**Trả lời ngắn:** "Lớp thu thập tin chạy bằng luật, không dùng LLM, tôn trọng robots.txt, và tin phải được người duyệt mới dùng. KB
thử nghiệm lưu mỗi tin với nguồn, thời điểm đăng, độ tin cậy, hạn dùng và trạng thái duyệt. Khi nạp, KB chặn tin có tên đường không có
trong bài, tọa độ ngoài TP.HCM hoặc bán kính vô lý; nó chặn đúng ca #7 là ca bịa tên đường đã biết. Perception chỉ bỏ lệnh gọi Gemini khi
mọi đường của câu hỏi đều có trong KB và còn hạn. Chạy lại 42 ca qua KB vẫn được 35/42, không ca nào đổi kết quả."

**Số liệu:** trúng KB 17/42 khi bỏ sự kiện của chính câu hỏi; cận trên 33/42. Độ trễ khi trúng KB trung vị 88,8 ms (cache ấm).
Cờ `KB_ENABLED` mặc định tắt nên kết quả đóng băng không đổi.

**Không nói:** "KB làm hệ thống tốt hơn" (E4 là kiểm tra vòng tròn, KB nạp từ chính 42 ca; chỉ chứng minh không làm hỏng). Không nói
"88,8 ms so với 2 giây của Gemini" như một phép so sánh: hai nhánh đều đo khi cache ấm. Người duyệt trong thí nghiệm là giả lập.

## Câu 9. Xử lý hallucination chưa (góp ý 9)
**Câu hỏi có thể gặp:** "LLM có bịa tên đường hay tọa độ không? Đo bằng gì?"

**Trả lời ngắn:** "Hệ thống chặn hallucination bằng cấu trúc: LLM chỉ ở Perception, đầu ra có cấu trúc, tọa độ do mã tra bảng và
geocoding chứ không do LLM đưa ra. Em đo trực tiếp thêm: trong 80 vùng Perception trích ra, 1 vùng có tên đường không có trong bài,
là ca #7 đã nằm trong nhóm thất bại. Lỗi này đã bị chặn ở bước nạp KB."

**Số liệu:** 1/80 (khoảng tin cậy 0,2% đến 6,8%); phường 1/6; độ sâu 1/4; khung giờ 0/29.

**Không nói:** "hệ thống không hallucinate". Phép đo chưa bắt được trường hợp tên có trong bài nhưng định vị sai, và chưa so với
B1+ và B2.

## Câu 10. Kiến trúc tổng thể (góp ý 10)
**Câu hỏi có thể gặp:** "Em vẽ lại luồng dữ liệu: LLM được gọi ở đâu, mấy lần, phần nào là tất định?"

**Trả lời ngắn:** "Có ba agent nối tiếp. Perception là chỗ duy nhất gọi LLM (Gemini), một lần mỗi câu hỏi: đọc tin, trích tên đường và
mức ngập; tọa độ lấy từ bảng 118 điểm và geocoding. Reasoning gọi OSRM tìm đường và các điểm vòng. Reflector kiểm tra hình học, không
dùng LLM: lộ trình có cắt vùng ngập thì yêu cầu Reasoning tìm lại, tối đa 2 vòng. Bản có KB thêm một nhánh trước Perception: trúng KB thì
bỏ lệnh gọi LLM."

**Số liệu:** chi phí Gemini mỗi câu hỏi: Đề xuất và B1+ 1 lượt; B2 khoảng 3; B2+ khoảng 8. RQ2 (số vòng phản chiếu): 0 vòng 12/42,
1 vòng 34/42, 2 vòng 35/42, 3 vòng 35/42.

**Không nói:** "multi-agent tự hội thoại"; các agent nối tiếp và Reflector là kiểm tra tất định.

## Câu 11. RQ3 và độ trễ (góp ý 11)
**Câu hỏi có thể gặp:** "Mục tiêu dưới 3,5 giây đã đạt chưa? RQ3 sẽ làm gì?"

**Trả lời ngắn:** "Chưa đạt: trung vị 2,0 giây nhưng chỉ 59,5% câu hỏi dưới 3,5 giây, p95 khoảng 15 giây. Gần như toàn bộ độ trễ là lệnh
gọi LLM. RQ3 đo chất lượng vận hành theo hai tiêu chí: dữ liệu thời gian thực và thời gian tính toán. Knowledge base là cách bỏ lệnh gọi
LLM khi tin đã có sẵn và còn hạn; bản thử nghiệm cho thấy cơ chế chạy đúng, còn lợi ích thật phải đo ở giai đoạn 2 với dữ liệu tin liên
tục."

**Số liệu:** p95 = 15,1 s theo cách tính của script (phần tử thứ 39 của 42 giá trị đã sắp). Nếu tính bằng nội suy tuyến tính thì ra
khoảng 18,7 s. Với 42 giá trị, p95 rơi vào ba lần chạy chậm nhất nên rất nhạy với cách tính. Cách nào cũng cao hơn nhiều so với 3,5 s.

**Không nói:** "KB giải quyết được độ trễ" (chưa đo với Gemini thật).

---

## Câu hỏi khó có thể gặp ngoài 11 góp ý
- **"Tại sao không dùng mô hình lớn hơn để Perception chính xác hơn?"** Mô hình hiện tại là `gemini-3.1-flash-lite`, chọn vì độ trễ và
  chi phí; hai lỗi Perception là trích một tên không có trong bài (#7) và bỏ sót tên địa điểm (#39), không chắc mô hình lớn hơn sửa được. Chưa thử, nên không khẳng định.
- **"Code đã được ai kiểm tra?"** Phần làm thêm được một agent khác (Antigravity) review hai vòng; các lỗi tìm được đã sửa và có test.
  Chưa merge vào nhánh luận văn.
- **"Sao không thêm ca để tăng lực?"** Thêm ca sau khi đã xem kết quả dễ làm lệch; giai đoạn 2 sẽ đăng ký giao thức và quy tắc kiểm định
  trước khi chạy.
