# Góp ý 3: Dữ liệu còn lại có thực sự đúng không. Đã làm gì và khắc phục được gì

## Góp ý của thầy và nhược điểm của bài
Vùng ngập chuẩn do một người (tác giả) gán, chưa có đo mức đồng thuận độc lập. Bán kính vùng ngập là một mô hình hình tròn, chưa biết kết quả có nhạy với bán kính hay không.

## Việc thực sự đã làm
1. **Độ nhạy bán kính (15/12, máy nhà, OSRM, không gọi LLM):** `scripts/radius_sensitivity.py` đặt cùng một bán kính r (250, 350, 500 m) cho mọi vùng ngập chuẩn, chạy Reasoning + Reflector (ring, 2 vòng), chấm theo r và theo bán kính gốc của từng vùng.
2. **Chuẩn bị đo đồng thuận (14/12):** chọn ngẫu nhiên 12 kịch bản (seed 20261214, phân tầng theo số vùng ngập: #3, 5, 8, 9, 16, 18, 19, 20, 21, 33, 39, 42), làm hai phiếu cho người duyệt thứ hai (bước 1: liệt kê đường ngập không thấy nhãn của tác giả; bước 2: kiểm vùng và tọa độ của tác giả) và script chấm `scripts/score_review.py` (độ phủ, độ chính xác, đồng thuận kèm khoảng tin cậy Wilson).

## Kết quả chính
- Bán kính (chiến lược ring): 250 m né 36/42; 350 m né 37/42; 500 m né 29/38 ca khả thi (4 ca không khả thi vì điểm đi hoặc đến nằm trong vùng).
- Nếu hệ thống giả định vùng nhỏ hơn thực tế thì lộ trình vẫn vào vùng thật: lên kế hoạch ở 250 m chỉ 16/42 qua được bán kính gốc, 350 m 29/42, 500 m 37/42.
- Bán kính gốc của 74 vùng không đồng đều (150 đến 500 m, 350 m chiếm 34 vùng), nên "350 đồng nhất" cho 37/42 chứ không phải 38/42 của bản đóng băng (khác ở ca #3).
- Phiếu người duyệt: **chưa có người điền**, chưa có số đồng thuận.

## Khắc phục được gì
- Cho biết kết quả khá ổn định trong khoảng 250 đến 350 m và giảm ở 500 m; đoán thiếu bán kính nguy hiểm hơn đoán thừa.

## Chưa khắc phục được
- Chưa đo đồng thuận người duyệt: ground truth vẫn do một người gán. Đây vẫn là hạn chế.
- Phép đo bán kính là oracle (Perception bị bỏ qua), không nói gì về chất lượng Perception.
- 4/12 ca trong mẫu là ca hệ thống đã làm sai (33%, so với 17% ở toàn bộ), nên mẫu này không dùng để suy tỷ lệ đúng của hệ thống.

## Cách tiếp theo
Gửi `review_20261215_step1_blind.csv` và `review_20261215_step2_verify.csv` cho người duyệt thứ hai. File đáp án `review_20261215_ANSWER_KEY_author_only.csv` (nhánh `claude/rq2-analysis-tools`) chỉ tác giả giữ, không gửi. Khi có phiếu, chạy `scripts/score_review.py`.

## Tệp liên quan
- `KET_QUA_DO_NHAY_BAN_KINH.md`; dữ liệu thô `data/radius_sensitivity_v2_20261215.json`; mã `scripts/radius_sensitivity.py`.
- Hai phiếu CSV trong thư mục này (bản sao từ nhánh `claude/rq2-analysis-tools`, không gồm file đáp án).

> Cập nhật 21/12: bộ phiếu 20261214 bị lộ đáp án (cột điểm đi/đến chứa tên đường ngập) và đã gỡ; dùng bộ 20261215 (cùng 12 ca, cùng seed).
