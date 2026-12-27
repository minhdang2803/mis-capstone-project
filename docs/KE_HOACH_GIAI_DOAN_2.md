# Kế hoạch chi tiết giai đoạn 2 (luận văn)

Soạn 27/12/2026. Lịch 29/12/2026 đến 07/03/2027, khớp Bảng 7.1 của báo cáo.

Cách đọc: "Ai" là người làm chính (**Bạn**, **Claude**, **Agy**, **Thầy**). "Ngày" là số ngày công của bạn, gồm cả kiểm tra việc agent làm; đây là ước lượng. Tổng khoảng 37 ngày, thêm 6 ngày nếu làm khảo sát người dùng. Trong 9 tuần, đó là khoảng 4 ngày mỗi tuần (gần 5 nếu có khảo sát).

**Lịch trong tệp này đã cũ.** Hạn mới là 31/03/2027 (dự phòng 14/04); xem `KE_HOACH_GIAI_DOAN_2_RUT_GON.md`. Tệp này chỉ còn dùng để tra chi tiết từng đầu việc.

## 1. Đích đến

| Mảng | Phải có khi xong | Mức |
|---|---|---|
| RQ2 | Bộ khó từ 60 kịch bản, bộ giữ riêng mới chạy một lần, McNemar và TOST | Bắt buộc |
| RQ3 | Độ trễ cập nhật, xử lý tin hết hạn, p95 kèm tỷ lệ trúng kho, không thụt lùi trên 42 kịch bản | Bắt buộc |
| MIS | Khung DeLone và McLean, quy trình vận hành, ước tính chi phí | Bắt buộc |
| Khảo sát | 10 đến 20 người dùng | Chỉ khi thầy đồng ý |
| H2b (LLM tự phê bình) | So nguồn phản hồi | Không làm, trừ khi thầy yêu cầu |

## 2. Gói việc

### G0. Chốt phạm vi và dọn nền (tuần 1)

| Mã | Việc | Ai | Ngày | Cần trước | Xong khi |
|---|---|---|---|---|---|
| 0.1 | Ghi lại góp ý của hội đồng 28/12, xếp: làm, trả lời, bỏ qua | Bạn | 0,5 | buổi bảo vệ | Có danh sách trong `docs/` |
| 0.2 | Gửi thầy các câu hỏi ở mục 5 | Bạn | 0,5 | 0.1 | Có trả lời bằng văn bản |
| 0.3 | Làm thủ tục đổi tên đề tài với khoa | Bạn | 0,5 | 0.2 | Khoa xác nhận |
| 0.4 | Review `claude/rq2-analysis-tools` | Agy | 0,5 | | Thư review trong `.postbox/` |
| 0.5 | Review `claude/rq3-e2-replay` (đã gồm `rq3-kb`) | Agy | 0,5 | | Thư review |
| 0.6 | Tạo nhánh giai đoạn 2, merge hai nhánh trên, chạy test | Bạn duyệt, Claude làm | 0,5 | 0.4, 0.5 | Test qua; cờ tắt thì kết quả như bản đóng băng |

### G1. Dữ liệu RQ2 (tuần 2 và 3)

| Mã | Việc | Ai | Ngày | Cần trước | Xong khi |
|---|---|---|---|---|---|
| 1.1 | Chạy `scripts/rq2_power.py`, chốt số kịch bản và δ | Claude, Bạn | 0,5 | 0.6 | Số ghi vào giao thức |
| 1.2 | Viết tiêu chí nhận kịch bản **trước** khi dựng: từ 2 vùng ngập nằm gần nhau (chốt khoảng cách), OSRM đi qua vùng, hai đầu nằm ngoài vùng | Claude, Bạn | 0,5 | 1.1 | Tiêu chí đã commit |
| 1.3 | Gom tin thật: 41 bài cũ, tin cron thu được, tìm thêm sự kiện nhiều điểm ngập cùng ngày | Claude tìm, Bạn kiểm bài gốc | 3 | 1.2 | Mỗi đoạn trích đã đối chiếu từng chữ, có đường dẫn đúng |
| 1.4 | Script `scripts/build_rq2_hard_scenarios.py` và kiểm tra tọa độ | Claude; Agy review | 1 | 1.2 | `validate_scenarios.py` qua |
| 1.5 | Duyệt tay từng vùng ngập trên bản đồ | Bạn | 2 | 1.4 | Đủ 60 kịch bản, ghi rõ thật hay tổng hợp |
| 1.6 | Dựng bộ giữ riêng 20 đến 25 kịch bản, không trùng đường và vùng với các bộ trước | Claude dựng, Bạn duyệt | 1,5 | 1.5 | Commit, chưa chạy |
| 1.7 | Thêm cột lý do dừng (né được, hết vòng, không còn đường) ở bản ghi kết quả | Claude; Agy review | 0,5 | Bạn đồng ý sửa `app/agents/` | Test chứng minh lộ trình không đổi |

Lưu ý thiết kế cho 1.2: **không** lọc kịch bản theo điều kiện "Reflector cần từ 2 vòng". Lọc như vậy thì bước 1 lên 2 chắc chắn tăng, và H2 bị định đoạt trước khi chạy. Chỉ lọc theo hình học của dữ liệu. `RQ2_LUANVAN_PLAN.md` mục 3 đang ghi theo cách cũ, cần sửa.

### G2. Thực nghiệm RQ2 (tuần 3 đến 6)

| Mã | Việc | Ai | Ngày | Cần trước | Xong khi |
|---|---|---|---|---|---|
| 2.1 | Viết `docs/RQ2_PROTOCOL_v2.md`: H2, các mức k, δ, kiểm định, luật đọc kết quả, cách xử lý dòng lỗi | Claude nháp, Bạn sửa | 1 | 1.1, 0.2 | Gửi thầy trước 17/01 |
| 2.2 | Thầy duyệt, đóng băng, gắn tag | Thầy, Bạn | 0,5 | 2.1, 1.7 | Có tag |
| 2.3 | Lượt chính: Perception một lần, rồi k từ 0 đến 3 trên cache | Claude, Bạn duyệt quota | 1 | 2.2 | Không dòng lỗi, ghi tệp mới |
| 2.4 | Chạy bộ giữ riêng đúng một lần | Claude, Bạn duyệt | 0,5 | 2.3 | Tệp kết quả và commit |
| 2.5 | Bảng, McNemar, TOST, đường độ trễ theo k, phân tích ca lỗi | Claude; Agy kiểm số | 1,5 | 2.4 | Hai bên ra cùng số |

### G3. Knowledge base và RQ3 (tuần 1 đến 7)

| Mã | Việc | Ai | Ngày | Cần trước | Xong khi |
|---|---|---|---|---|---|
| 3.1 | Chốt định nghĩa trúng kho, hạn dùng (mưa 6 giờ, triều cường 12 giờ), ngưỡng | Bạn, Thầy | 0,5 | 0.2 | Ghi vào giao thức |
| 3.2 | Nối bước còn thiếu: trượt kho thì tin vào hàng chờ duyệt | Claude; Agy review | 1 | 0.6 | Có test |
| 3.3 | Công cụ duyệt tối giản (duyệt, sửa, từ chối, ghi giờ) | Claude; Agy review | 1 | 3.2 | Duyệt được 10 tin mẫu |
| 3.4 | Nối lớp thu thập tin vào hàng chờ | Claude; Agy review | 1 | 3.3 | Tin mới hiện trong hàng chờ |
| 3.5 | Viết `docs/RQ3_PROTOCOL.md`, ba điều kiện: không kho (C0), chỉ cache (C1), có kho (C2) | Claude nháp, Bạn sửa | 1 | 3.1 | Thầy đã xem |
| 3.6 | Đo p95 và trung vị, tách LLM, định tuyến, tra kho; kèm tỷ lệ trúng khi bỏ sự kiện của chính truy vấn | Claude, Bạn duyệt quota | 1 | 3.5, tag | Bảng C0, C1, C2 |
| 3.7 | Đo độ trễ cập nhật (duyệt đến lúc tuyến đổi) và xử lý tin hết hạn trên chuỗi tin giả lập | Claude; Agy kiểm | 1 | 3.5 | Bảng kết quả |
| 3.8 | Kiểm tra không thụt lùi trên 42 kịch bản | Claude | 0,5 | 3.5 | So từng ca với 35/42 |

Cần nói thẳng khi viết: trên ca trúng kho, p95 đạt ngưỡng gần như đương nhiên vì không gọi LLM. Con số có giá trị là tỷ lệ trúng; kết quả sơ bộ là 17/42 khi kho chưa có sự kiện đó.

### G4. Phần MIS (tuần 1 đến 6)

| Mã | Việc | Ai | Ngày | Cần trước | Xong khi |
|---|---|---|---|---|---|
| 4.1 | Đọc DeLone và McLean (2003) và 4 đến 6 bài DSS về chất lượng thông tin | Bạn | 2 | | Ghi chú kèm trích dẫn đã kiểm |
| 4.2 | Bảng ánh xạ: chỉ số RQ3 nào thuộc chất lượng hệ thống, chất lượng thông tin | Claude nháp, Bạn sửa | 0,5 | 4.1 | Đưa vào Chương 2 |
| 4.3 | Sơ đồ quy trình: thu tin, duyệt, đưa vào kho, hết hạn, sửa sai; ai chịu trách nhiệm | Claude vẽ, Bạn duyệt | 1 | 3.3 | Một hình và một bảng vai trò |
| 4.4 | Đo thời gian duyệt một tin trên 20 tin | Bạn | 0,5 | 3.3 | Có trung vị phút mỗi tin |
| 4.5 | Chi phí cho 1.000 truy vấn: số lượt LLM, giá tra lúc viết, công duyệt | Claude tính, Bạn kiểm | 0,5 | 3.6, 4.4 | Bảng có ghi giả định |

### G5. Khảo sát người dùng (chỉ khi thầy đồng ý)

| Mã | Việc | Ai | Ngày | Cần trước | Xong khi |
|---|---|---|---|---|---|
| 5.1 | Thiết kế: mỗi người xem 4 tình huống, có và không có giải thích, thứ tự xoay vòng; thang tin cậy của Jian và câu hỏi chịu đi vòng | Claude nháp, Bạn sửa | 1,5 | 0.2 | Thầy duyệt |
| 5.2 | Màn hình minh họa (dùng lại trang demo bản đồ) | Claude | 0,5 | 5.1 | Chạy được trên điện thoại |
| 5.3 | Thử với 2 người, sửa phiếu | Bạn | 0,5 | 5.2 | Phiếu chốt |
| 5.4 | Mời và thu 10 đến 20 người | Bạn | 2 | 5.3 | Đủ tối thiểu 10 phiếu |
| 5.5 | Phân tích mô tả và Wilcoxon, ghi là thăm dò | Claude, Bạn | 1,5 | 5.4 | Một mục ở Chương 6 |

### G6. Viết

| Mã | Phần cần viết | Tuần | Ngày |
|---|---|---|---|
| 6.1 | Chương 2: thêm khung DeLone và McLean | 2 | 1 |
| 6.2 | Chương 3: phương pháp RQ2, RQ3 (lấy từ hai giao thức) | 4 | 1 |
| 6.3 | Chương 4: knowledge base, hàng chờ duyệt, quy trình; thêm hình | 4 | 1 |
| 6.4 | Chương 5: kết quả RQ2 và biểu đồ; thêm biểu đồ và bản đồ cho RQ1 | 6 | 1,5 |
| 6.5 | Chương 5: kết quả RQ3 | 7 | 1,5 |
| 6.6 | Chương 6: ý nghĩa MIS và DSS, hạn chế, mối đe dọa hợp lệ | 8 | 1 |
| 6.7 | Tóm tắt, Chương 1, 8; đổi tên đề tài trên bìa và lời cam đoan | 8 | 1 |
| 6.8 | Rà toàn văn, đối chiếu mọi con số với tệp kết quả, sửa theo thầy | 9 | 2 |

## 3. Danh sách việc theo tuần

### Tuần 1 (29/12 đến 03/01)
- ☐ 0.1 đến 0.6
- ☐ 3.1
- ☐ 4.1 (bắt đầu)

### Tuần 2 (04 đến 10/01)
- ☐ 1.1, 1.2, 1.3, 1.4, 1.7
- ☐ 3.2, 3.3
- ☐ 4.1 (xong), 4.2, 6.1

### Tuần 3 (11 đến 17/01)
- ☐ 1.5, 1.6, 2.1
- ☐ 3.4, 3.5
- ☐ 4.3, 4.4; 5.1 nếu làm
- ☐ **Mốc 17/01:** đủ bộ khó và đã gửi hai giao thức

### Tuần 4 (18 đến 24/01)
- ☐ 2.2, 2.3
- ☐ 3.6
- ☐ 6.2, 6.3; 5.2, 5.3 nếu làm

### Tuần 5 (25 đến 31/01)
- ☐ 2.4, 2.5
- ☐ 3.7, 3.8
- ☐ 4.5; bắt đầu mời người khảo sát

### Tuần 6 (01 đến 05/02)
- ☐ 6.4
- ☐ Gửi thầy nháp kết quả RQ2

### Nghỉ Tết (06 đến 14/02)

### Tuần 7 (15 đến 21/02)
- ☐ 6.5; 5.4 nếu làm

### Tuần 8 (22 đến 28/02)
- ☐ 6.6, 6.7; 5.5 nếu làm
- ☐ Gửi thầy bản đầy đủ

### Tuần 9 (01 đến 07/03)
- ☐ 6.8, chốt bản nộp

## 4. Lượt gọi Gemini (ước tính, phải xin đồng ý trước mỗi lượt)

| Lượt | Ước tính |
|---|---|
| Perception cho bộ khó (60 đến 65) | khoảng 65 |
| Bộ giữ riêng RQ2 | khoảng 25 |
| Kiểm tra kết nối và thử lại khi lỗi | khoảng 30 |
| RQ3, đo độ trễ C0 với Gemini thật (2 lượt chạy 42 kịch bản) | khoảng 90 |
| Tin mới qua hàng chờ | khoảng 30 |
| **Tổng, không có H2b** | **khoảng 240** (H2b sẽ thêm khoảng 850) |

## 5. Câu cần thầy chốt

1. Tên đề tài: bỏ "ứng dụng di động"; "cá nhân hóa" giữ hay bỏ.
2. Nguyên văn RQ2 và H2; δ bằng 5 điểm % được không.
3. Định nghĩa trúng kho, hạn dùng và ngưỡng của RQ3.
4. Có khảo sát người dùng không; khoa có yêu cầu đồng thuận thế nào.
5. Có cần H2b không.
6. Phần MIS đưa vào Chương 2 và 6, không thêm câu hỏi nghiên cứu: được không.

## 6. Mốc quyết định và thứ tự cắt

| Mốc | Nếu chưa đạt |
|---|---|
| 03/01: thầy trả lời mục 5 | Làm tiếp G1 và G3; chưa đụng G5 |
| 17/01: đủ bộ khó, đã gửi giao thức | Bỏ khảo sát và H2b |
| 24/01: giao thức RQ2 được duyệt | Không chạy bộ giữ riêng; dời sang tuần 7 |
| 05/02: có số RQ2 | Dừng mọi việc code mới, chỉ phân tích và viết |

Thứ tự cắt: khảo sát, H2b, công cụ duyệt và nối cron (3.3, 3.4), đo độ trễ cập nhật. Không cắt: giao thức đăng ký trước, bộ giữ riêng chạy một lần, mục hạn chế.

## 7. Quy tắc (theo AGENTS.md)

- Kết quả mới ghi ra tệp mới; không sửa kết quả RQ1; không chạy lại bộ giữ riêng RQ1.
- Sửa `app/agents/` hoặc `app/services/` phải được bạn đồng ý, để sau cờ mặc định tắt.
- Mỗi việc code một nhánh; người viết không tự review; bạn quyết định merge.
