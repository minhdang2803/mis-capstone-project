# Kế hoạch RQ2 cho giai đoạn 2 của luận văn

Viết 08/12/2026. Bổ sung cho [`RQ2_PROTOCOL.md`](RQ2_PROTOCOL.md) (giao thức của lượt chạy thử) và
Mục 5 của [`RQ1_LUANVAN_PLAN.md`](RQ1_LUANVAN_PLAN.md). Các mục đánh dấu **[cần thầy duyệt]** chưa được chốt.

## 0. Tóm tắt

- **Đến 14/12 (giai đoạn 1):** chạy ablation 0–3 vòng hiện có như một **nghiên cứu thử (pilot)** trên 40
  kịch bản. Báo cáo số liệu như kết quả sơ bộ, không kết luận H2. Báo trước với thầy rằng RQ2 đầy đủ thuộc giai đoạn 2.
- **Giai đoạn 2 (14/12/2026–24/01/2027, Mục 8):** làm RQ2 đúng chuẩn, gồm ba việc mà bản pilot không làm được:
  1. dựng bộ kịch bản đủ khó để số vòng phản tư thực sự tạo ra khác biệt;
  2. kiểm định bão hòa bằng **kiểm định tương đương**, không dựa vào việc "không có ý nghĩa thống kê";
  3. (nếu thầy đồng ý) so sánh **nguồn phản hồi**: bộ kiểm định hình học với LLM tự phê bình.
  Mọi thứ được đăng ký trước, rồi chạy thêm một bộ held-out mới đúng một lần.

## 1. Vì sao bản hiện tại chưa đủ

1. **Thiếu lực kiểm định ở 1→2 và 2→3.** Trong lần chạy RQ1 chỉ 5/42 kịch bản dùng đến vòng 2. Reflector
   tất định, nên mức 1 và mức 2 chỉ có thể khác nhau ở tối đa 5 kịch bản. McNemar chính xác với ngưỡng
   0,0167 cần ít nhất 7 kịch bản cùng chiều (5/0 cho p = 0,0625). Vì vậy kết luận "1→2 không có ý nghĩa"
   được đảm bảo sẵn trước khi chạy, và nó không phải bằng chứng cho bão hòa.
2. **Kết quả gần như suy ra được từ RQ1.** Perception được cache, Reflector tất định, nên ablation trên
   42 kịch bản chủ yếu tái hiện cột `reflections` của RQ1. Phần đóng góp mới của nó nhỏ.
3. **Độ trễ chênh rất ít giữa các mức.** Khi đã có cache thì không còn thời gian gọi Gemini, nên đường
   cong chất lượng theo độ trễ chỉ khác nhau phần định tuyến (khoảng vài trăm ms).

## 2. Câu hỏi và giả thuyết đề xuất [cần thầy duyệt, đối chiếu đề cương]

Repo không lưu nguyên văn RQ2 trong đề cương. Luận văn hiện chỉ ghi "câu hỏi về thiết kế vòng phản tư"
(Mục 1.3). Sếp cần dán nguyên văn RQ2/H2 của đề cương để chốt lại cách phát biểu.

- **RQ2 (đề xuất):** Trong kiến trúc đa tác tử định tuyến tránh ngập, vòng phản tư nên được thiết kế thế
  nào để cân bằng chất lượng lộ trình và chi phí: cần bao nhiêu vòng, và phản hồi nên đến từ bộ kiểm định
  tất định hay từ chính LLM?
- **H2a (số vòng):** tỷ lệ né ngập tăng có ý nghĩa từ 0 lên 1 vòng. Từ 1 vòng trở lên, chênh lệch so với
  mức cao nhất nằm trong biên tương đương δ (đề xuất δ = 5 điểm %), còn chi phí (độ trễ, quãng đường) vẫn tăng.
- **H2b (nguồn phản hồi, tùy chọn):** ở cùng số vòng, phản tư dựa trên bộ kiểm định hình học đạt tỷ lệ né cao
  hơn phản tư mà LLM tự phê bình lộ trình của mình. H2b nối thẳng với nhóm tài liệu "giới hạn tự kiểm
  định" ở Chương 2 và với kết quả B2/B2+ của RQ1, nên đóng góp lý thuyết lớn hơn H2a.

## 3. Dữ liệu

| Bộ | Vai trò | Số kịch bản | Trạng thái |
|---|---|---|---|
| `scenarios_v2.json` (bỏ #7, #39) | Pilot, phát triển | 40 | Có sẵn |
| **Bộ khó nhiều vùng ngập** (mới) | Thực nghiệm chính RQ2 | ≥ 60 | Cần dựng |
| **Held-out RQ2** (mới) | Kiểm tra một lần | 20–25 | Cần dựng |

- **Bộ khó:** mỗi kịch bản có từ 2 vùng ngập trở lên nằm gần nhau, sao cho đường vòng né vùng thứ nhất dễ đi
  vào vùng thứ hai. Đó là tình huống cần vòng phản tư thứ 2 và thứ 3. Nguồn dữ liệu: các sự kiện có nhiều điểm ngập
  cùng ngày trong 61 điểm ngập và tập 41 bài báo, cộng các bài mới từ lớp thu thập tin (Mục 4.8).
  Tiêu chí nhận một kịch bản (ghi trước): lộ trình OSRM đi qua ít nhất một vùng ngập, và kiểm tra hình học
  offline (không gọi Gemini) cho thấy kịch bản cần từ 2 vòng trở lên với ground truth.
- **Cỡ mẫu:** để khoảng tin cậy 90% của chênh lệch ghép cặp hẹp hơn ±5 điểm % khi gần như không có kịch bản
  đổi kết quả, cần khoảng 60 kịch bản (cận trên ≈ 3/n). Nếu có nhiều kịch bản đổi kết quả thì cần nhiều hơn.
  Tính lại bằng `scripts/rq2_power.py` (Mục 6) trước khi chốt số lượng.
- **Held-out RQ2:** dựng trước, theo cùng tiêu chí, không trùng tên đường hay vùng ngập với hai bộ trên (giống
  `HELDOUT_PROTOCOL.md`). Không dùng lại held-out của RQ1, vì bộ đó đã chạy.
- **#7, #39:** giữ Perception như `rq1-frozen` và loại hai ca này ở mọi bộ. Sửa Perception là một biến khác,
  không thuộc RQ2.

## 4. Thiết kế thực nghiệm

- **Biến độc lập:**
  - số vòng k ∈ {0, 1, 2, 3, 4};
  - (H2b) nguồn phản hồi ∈ {kiểm định hình học, LLM tự phê bình}.
- **Giữ cố định:** Perception, nhờ cache theo kịch bản (một lượt Gemini cho mọi mức); OSRM; tham số ring.
- **Biến phụ thuộc:** né ngập (có/không); quãng đường đi thêm; độ trễ (khi đã có cache và khi chưa có);
  số vòng thực dùng; **lý do dừng** (né được, hết số vòng, không tìm được đường vòng). Script cần ghi thêm
  cột lý do dừng.
- **Biến thể LLM tự phê bình (H2b):** Gemini nhận lộ trình và danh sách vùng ngập, tự quyết lộ trình có an toàn
  không và đề xuất điểm đi vòng. Lộ trình cuối vẫn được chấm bằng cùng hàm đánh giá. Đây là code mới trong
  `app/agents/`, mặc định tắt, nên cần sếp đồng ý vì đụng luật 4 của AGENTS.md.
- **Độ biến thiên của LLM (tùy chọn):** 3 lượt Perception ở `temperature > 0`, mỗi lượt có cache riêng, để xem
  kết luận về số vòng có giữ nguyên khi kết quả Perception thay đổi không.

## 5. Phân tích (đăng ký trước, trong một giao thức mới `RQ2_PROTOCOL_v2.md`)

1. Bảng theo mức k: tỷ lệ né ngập kèm KTC 95% Wilson, quãng đường đi thêm, độ trễ trung vị và p95,
   phân bố lý do dừng.
2. **0→1:** McNemar chính xác.
3. **Bão hòa:** với mỗi k ≥ 1, tính KTC 90% của chênh lệch ghép cặp so với mức cao nhất (Tango hoặc
   Newcombe). Bão hòa ở k khi toàn bộ khoảng nằm trong ±δ (TOST). Báo cáo cả số kịch bản đổi kết quả.
4. **Xu hướng tổng thể:** Cochran's Q trên các mức k, rồi so sánh liền kề có hiệu chỉnh Holm.
5. **H2b:** McNemar ghép cặp giữa hai nguồn phản hồi ở từng k, cộng đường cong chất lượng theo chi phí (số lượt Gemini, độ trễ).
6. **Đánh đổi:** vẽ đường Pareto chất lượng theo độ trễ, chọn k mặc định theo quy tắc ghi trước (k nhỏ nhất đã bão hòa).
7. Mọi dòng có lỗi: chạy lại, không báo cáo dở. Thêm phân tích độ nhạy với #7, #39 giữ lại.

## 6. Code cần làm

| Việc | Nơi | Gọi Gemini? |
|---|---|---|
| Ghi lý do dừng của Reflector vào kết quả | `app/agents/reflector.py`, runner | Không |
| Script dựng và lọc bộ khó (kiểm tra offline) | `scripts/build_rq2_hard_scenarios.py` | Không |
| Thêm TOST, Cochran's Q, Holm vào phân tích | `scripts/analyze_rq2.py` + test | Không |
| Biến thể Reflector bằng LLM (H2b) | `app/agents/`, cờ mặc định tắt | Có |
| Script tính lực kiểm định và cỡ mẫu | `scripts/rq2_power.py` | Không |

Bản đóng băng RQ1 (`rq1-frozen`) giữ nguyên. Thay đổi cho RQ2 đi vào phiên bản riêng, đóng băng bằng tag mới
trước khi chạy thực nghiệm chính. Mỗi việc một nhánh `claude/…` hoặc `agy/…`; bên kia review.

## 7. Quota Gemini (ước tính, cần sếp duyệt từng lượt)

| Lượt | Ước tính |
|---|---|
| Pilot 40 kịch bản (sáng 08/12) | ~47 |
| Bộ khó, H2a: Perception 1 lần/kịch bản | ~65 |
| Bộ khó, H2b: LLM phản tư, k = 1–4 | ~60 × (1+2+3+4) ≈ 600, chia nhiều ngày |
| Held-out RQ2 | ~25 (H2a) + ~250 (H2b) |
| Độ biến thiên `temperature > 0` (tùy chọn) | ~3 × 65 ≈ 200 |

Không có H2b thì tổng dưới 400 lượt. Có H2b thì khoảng 1.200 lượt, tức 3–4 ngày quota, nên lên lịch trước.

## 8. Lộ trình

**Giai đoạn 1 (đến 14/12/2026):**

- [ ] 08/12: chạy pilot (giao thức hiện có, thêm ghi chú về lực kiểm định trước khi chạy).
- [ ] 09–10/12: viết một mục ngắn "Kết quả sơ bộ RQ2" trong luận văn và sửa Mục 7.2 thành kế hoạch giai đoạn 2.
  08/12 đã có: Mục 3.9 (thiết kế pilot), khung Mục 5.9, đề xuất sửa Mục 1.4, 1.5, 2.4, 7.2 chờ sếp duyệt.
  Còn: điền số vào 5.9.
- [ ] Antigravity review `claude/perception-cache`, sếp quyết định merge.
- [ ] Gửi thầy: kết quả pilot, kế hoạch này, xin duyệt RQ2/H2 và việc có làm H2b không.

**Giai đoạn 2: 6 tuần, 14/12/2026–24/01/2027** (sếp chốt 08/12; xong trước Tết 06/02/2027).

Sếp có 12 tuần cho giai đoạn 2. Lịch dùng 6 tuần vì việc thực chỉ khoảng 18–20 ngày làm (chỉ làm H2a thì
khoảng 3 tuần); 6 tuần còn lại để trống.

| Tuần | Ngày | Việc | Gemini |
|---|---|---|---|
| 1 | 14–20/12 | Gửi thầy (kết quả pilot, kế hoạch này, xin chốt RQ2/H2, H2b, δ); ghi lý do dừng; `rq2_power.py`; TOST, Cochran's Q, Holm + test; bắt đầu dựng bộ khó | 0 |
| 2 | 21–27/12 | Dựng xong bộ khó (≥ 60) và held-out RQ2 (20–25); kiểm tra tọa độ; review | 0 |
| 3 | 28/12–03/01 | (H2b) Code Reflector bằng LLM, test offline; viết `RQ2_PROTOCOL_v2.md`; thầy duyệt; đóng băng; tag | ~10 |
| 4 | 04–10/01 | Chạy thực nghiệm chính (H2a ~65, H2b ~600 chia 2–3 ngày); chạy held-out RQ2 một lần | ~950 |
| 5 | 11–17/01 | Phân tích; viết Chương 3 (phương pháp RQ2), Chương 5 (kết quả), Chương 6 (thảo luận, hạn chế) | 0 |
| 6 | 18–24/01 | Thầy góp ý, sửa; đệm cho Gemini 503 hoặc thiếu quota | 0 |

Ước tính công sức (ngày làm): công cụ ~2, dựng bộ khó và held-out ~5, H2b 2–3, giao thức ~1, chạy 3–4 (giới
hạn bởi quota ~500 lượt/ngày dùng chung, không quá ~400 lượt/ngày), phân tích và viết ~5.

**Đường găng là hai lượt thầy duyệt, không phải công sức.** Thầy trả lời chậm một tuần thì cả lịch lùi một tuần.

1. RQ2/H2 và có làm H2b không: cần trước 28/12 để code H2b ở tuần 3. Đến 03/01 chưa có thì chỉ làm H2a.
2. Giao thức v2: duyệt trước khi chạy ở tuần 4, vì held-out phải đăng ký trước và chạy một lần. Muộn nhất
   cuối tháng 1, trước khi thầy có thể khó liên lạc vì Tết.

## 9. Rủi ro

- **Bộ khó không đủ 60 kịch bản thật:** thêm kịch bản tổng hợp từ các điểm ngập thật, và báo cáo tách nhóm
  thật với nhóm tổng hợp như held-out RQ1.
- **Gemini quá tải hoặc thiếu quota:** chạy chia ngày, có cache. Lượt nào chưa có cache thì ghi rõ trong số liệu độ trễ.
- **H2b thay đổi `app/agents/`:** làm sau cờ mặc định tắt, có test chứng minh hành vi cũ không đổi.
- **Kết quả bộ khó trái với pilot:** đó vẫn là kết quả, báo cáo cả hai và giải thích vì sao bộ 42 kịch bản không đủ khó.

## 10. Cần sếp và thầy quyết

1. Nguyên văn RQ2/H2 trong đề cương (sếp dán vào).
2. Có làm H2b (so nguồn phản hồi) không: đóng góp lớn hơn, tốn khoảng 800 lượt Gemini và 1–2 tuần.
3. Biên tương đương δ: 5 điểm % (cần ≥ 60 kịch bản) hay 10 điểm % (khoảng 30).
4. ~~Ngày bắt đầu và kết thúc giai đoạn 2.~~ Đã chốt 08/12: 14/12/2026–24/01/2027 (Mục 8).
