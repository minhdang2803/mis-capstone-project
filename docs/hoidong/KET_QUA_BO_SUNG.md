# Kết quả bổ sung cho hội đồng 28/12/2026 (bản nháp tổng hợp, 21/12/2026)

Tài liệu này gom số liệu mới nhất của mọi việc làm thêm theo góp ý của thầy. Khi tệp này lệch với `GIAI_THICH_DA_LAM_GI.md` trong từng thư mục `gop_y_XX`, **tệp này đúng hơn** (các tệp kia viết trước khi có E2 42 bài, c4, c5 và sửa `fold_key`).
Mọi lần chạy đều không đổi kết quả đóng băng RQ1 (35/42 an toàn, bộ giữ riêng chỉ chạy một lần).

## Trạng thái mã (chưa nhánh nào được merge vào `rq1_luanvan_final`)

| Nhánh | Commit | Nội dung | Review |
|---|---|---|---|
| `claude/rq2-analysis-tools` | `fa393df` | công cụ thống kê, phiếu người duyệt, `scipy` trong requirements | Antigravity 2 vòng |
| `claude/rq3-kb` | `2fd1586` | KB thử nghiệm, E1/E4, c4/c5; **đụng `app/`: sửa `agents/perception.py`, `core/settings.py`, `ingestion/news_collector.py`, thêm `services/knowledge_base.py` (cờ `KB_ENABLED` mặc định tắt); cần bạn đồng ý riêng trước khi merge** | Antigravity 2 vòng |
| `claude/rq3-e2-replay` | `405b684` | E2 phát lại 42 bài (đã merge `rq3-kb` tới `58eba0c`; thiếu một commit chỉ sửa tài liệu) | Antigravity 2 vòng |

Kết luận vòng 2 của Antigravity: các lỗi nặng vòng 1 đã sửa và kiểm lại (phiếu mù lộ đáp án, `fold_key` nhầm "Dương", E2 đếm trùng, Newcombe, thiếu `scipy`). Còn một số điểm cố ý để lại (xem mục "Hạn chế còn lại").

## Góp ý 1: dữ liệu chưa đủ lớn
- Lực McNemar ở n = 20 là 0,217 (khớp luận văn). Với chênh lệch quan sát (12 so 3): n = 100 lực 0,952, n = 140 lực 0,992.
- Cần khoảng 64 ca (α = 0,05) nếu chênh lệch thật gần số quan sát; nếu chênh lệch thật nhỏ hơn, cần 182 đến 300 ca, và hơn 600 ca ở giả định thận trọng nhất (chênh lệch gần như không có). Giả định "thận trọng" là của tác giả.
- **Chưa thêm ca nào.** Bộ giữ riêng 20 ca (p = 0,031) là bằng chứng độc lập; phép gộp 62 ca (p = 0,0015) chỉ bổ trợ vì 42 ca đã dùng khi thiết kế.
- Công cụ kiểm: McNemar (p(12/3) = 0,03516, p(6/0) = 0,03125 khớp luận văn). Khoảng Newcombe đã sửa hệ số hiệu chỉnh liên tục.

## Góp ý 2: dữ liệu lỗi (4 ca định tuyến #1, #8, #16, #42)
- Chạy lại `routing_ceiling.py`: `ring` né 38/42 (90,5%), `perpendicular` 21/42; kết quả từng ca trùng bản đã lưu.
- Bốn ca thất bại ở cả ba bán kính 250/350/500 m, nên không phải do vùng quá rộng.
- Tìm rộng hơn (21/12, `scripts/detour_search_4cases.py`): đường ngắn nhất, tuyến thay thế của OSRM và 288 điểm vòng tới 3 km. **Không ca nào có lộ trình tránh được vùng**; tốt nhất #16 vẫn chạm 47 m sau khi đi thêm 9 km.
- Bản đồ `gop_y_02_du_lieu_loi/BAN_DO_4_CA.html`: #42 là đường Bình Quới dọc bán đảo Thanh Đa (hai bên là sông); #8 vùng phủ nút giao Võ Nguyên Giáp – Mai Chí Thọ. Điểm đi và đến chỉ cách mép vùng 122 đến 700 m, đặt ở hai phía vùng, nên bốn ca thất bại chủ yếu do cách đặt kịch bản và mô hình vùng tròn.
- Vẫn chỉ là "một điểm vòng, ô tô, vùng tròn"; bạn nên tự xem bản đồ trước khi nói với hội đồng.

## Góp ý 3: dữ liệu có đúng không
- Độ nhạy bán kính (oracle, bỏ qua Perception): 250 m né 36/42; 350 m 37/42; 500 m 29/38 ca khả thi. Giả định vùng nhỏ hơn thực tế thì lộ trình vẫn vào vùng thật (250 m: 16/42 qua được bán kính gốc).
- **Không có người duyệt thứ hai.** Thay bằng kiểm tra chéo bằng AI (27/12, `gop_y_03_du_lieu_co_dung_khong/KET_QUA_DUYET_AI_20261227.md`): phiên AI chưa xem đáp án đọc mù 12 ca, tìm lại 19/20 đường, chỉ ra tác giả bỏ sót "Song Hành Xa lộ Hà Nội" (#19). Đọc bài gốc: 18/20 vùng có nguồn rõ; #3 nguồn yếu (link không khớp đoạn trích, đoạn trích không nói "ngập"). Ghim: 6/20 nằm trên đường, nhưng vòng tròn chạm tới đường ở cả 19 vùng có tên đường. **Không phải đồng thuận giữa hai người.**

## Góp ý 4: sự cố khác và đường một chiều
- 10 vùng sự cố tổng hợp: né 8/10 (khoảng tin cậy 49% đến 94%). Đường đi và về khác nhau hơn 50 m ở 28/42 ca.
- Chỉ chứng minh tầng định tuyến; Perception chưa thử với tin tai nạn hay cấm đường.

## Góp ý 5 và 8: dữ liệu thời gian thực và knowledge base (RQ3, bản thử nghiệm)
KB: mục có nguồn, thời điểm, độ tin cậy, hạn dùng (mưa 6 giờ, triều 12 giờ), trạng thái duyệt; trúng khi mọi đường của truy vấn đều có mục còn hạn. Cờ `KB_ENABLED` mặc định tắt.

| Thí nghiệm | Kết quả |
|---|---|
| E1b trúng KB (bỏ sự kiện của chính truy vấn) | **17/42** (c5; trước đó 14/42, nhờ sửa bộ trích tên đường) |
| E1b cận trên (KB đã có sự kiện) | 33/42 |
| E4 không thoái lui (c4 và c5) | **35/42 an toàn**, B1 0/42, 0 ca khác `results_rq2c_k2.csv`; trúng KB 36/42 (c4). Vòng tròn: KB nạp từ chính cache, chỉ chứng minh không làm hỏng kết quả |
| E1 độ trễ (cache ấm) | trung vị 88,8 ms (KB) so với 134,2 ms (đọc cache); **không phải** so với Gemini thật (trung vị 2,0 s, p95 15,1 s ở bản đóng băng) |
| E3 hết hạn | chưa duyệt thì không hiện 42/42; quá hạn 6 giờ thì biến mất 42/42 (đúng theo cấu tạo) |

**E2, phát lại 42 bài theo ngày đăng** (17 lượt Gemini tổng cộng; 25 bài dùng cache; kết quả đã khử trùng theo `fold_key`, sau merge, 0 lượt Gemini thêm):

| Điều kiện | Vùng cũ | Trúng KB | Vùng/truy vấn | Bỏ sót đường nêu đích danh |
|---|---|---|---|---|
| C0/C1 (không KB) | 0 | - | 1,95 | 4/82 |
| C2, TTL 6/12/72 giờ | 0 | 0/42 | 2,33/2,33/2,36 | 4/82 |
| C2, không hạn | **41/42 truy vấn có vùng cũ**, trung bình 25,5 vùng cũ (tổng 1072) | 10/42 | 28,86 | 4/82 |
| Gazetteer tĩnh 118 điểm | 42/42, trung bình 113,9 vùng cũ | - | 118 | 11/82 |

Đọc đúng:
- Hết hạn là **cần thiết**: không hạn thì KB mang vùng ngập của sự kiện cũ vào gần như mọi truy vấn.
- E2 **không cho thấy KB có lợi**: với TTL thật, KB trúng 0/42 vì các bài cách nhau nhiều năm (2011 đến 2026). "0 vùng cũ" là hệ quả của dữ liệu và cấu tạo TTL, không phải bằng chứng chất lượng.
- KB không cứu lỗi Perception (bỏ sót 4/82 ở mọi điều kiện).
- Bài N42 (27/11/2026, Tuổi Trẻ, đường Hiệp Bình) do tác giả đồng ý thêm; excerpt chưa được người đối chiếu nguyên văn (`excerpt_verbatim_checked_by_human: false`).
- Bộ thu thập tin: RSS chỉ giữ 7 giờ đến 3 ngày nên bỏ sót các trận ngập tháng 11; số bài mới không đủ để thay E2.

## Góp ý 7: ngập nhẹ
Trong 80 vùng Perception trích ra: 4/80 có độ sâu (trung vị 75 cm), 27/80 không có nhãn mức nghiêm trọng, 0/80 nhãn "nhẹ". Reflector chỉ dùng tâm và bán kính nên chưa phân biệt ngập nhẹ. Chưa làm quy tắc mới vì phải sửa `app/agents/` và chưa có ca ngập nhẹ.

## Góp ý 9: hallucination (đo trực tiếp trên cache)
Tên đường không có trong bài 1/80 vùng (khoảng tin cậy 95%: 0,2% đến 6,8%; kịch bản 7); phường 1/6; độ sâu 1/4; khung giờ 0/29. Chưa so với B1+ và B2; chưa bắt được định vị sai khi tên có trong bài. (Kịch bản 39 không thuộc loại này: Perception không trả về vùng nào, tức là bỏ sót.)

## Hạn chế còn lại (cố ý để lại, đã ghi trong phiếu review)
- Bộ trích tên đường của lớp thu thập tin chưa xử lý liên từ "hay" và mẫu "đường ở khu vực … như A, B". Chỉ ảnh hưởng 2/10 lần "trúng KB" ở điều kiện không hạn (N25, N06); không ảnh hưởng E1/E4. Sửa sẽ đổi hành vi bộ thu thập đang chạy theo lịch.
- `RQ3_KB_DESIGN.md` còn lệch mã ở vài chi tiết; E2 chỉ phân giải theo ngày; thứ tự N09 và N41 cùng ngày chưa phân định.
- Người duyệt trong thí nghiệm là `experiment-seed` (giả lập). Ground truth vẫn do một người gán.

## Việc chỉ bạn làm được
1. Gửi hai phiếu `review_20261215_*` cho người duyệt thứ hai, nhận lại bản đã điền rồi nhờ chạy `score_review.py`.
2. Xem bản đồ các ca #1, #8, #16, #42.
3. Đối chiếu excerpt N42 với bài gốc.
4. Quyết định merge ba nhánh; nhánh `rq3-kb` đụng `app/agents/perception.py` nên cần bạn đồng ý riêng.
