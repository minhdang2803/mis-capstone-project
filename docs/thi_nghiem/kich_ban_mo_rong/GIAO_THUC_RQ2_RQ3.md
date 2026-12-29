# Giao thức giai đoạn 2: RQ1 mở rộng, RQ2, RQ3

Soạn 28/12/2026. **Trạng thái: BẢN NHÁP, chờ thầy duyệt.** Chốt và commit trước lượt chạy đầu tiên trên bộ mới.
Sau khi có kết quả thì không sửa mục 3 đến 5; nếu buộc phải đổi, ghi ngày, lý do và giữ bản cũ.

## 1. Câu hỏi

| | Câu hỏi | Dữ liệu | Vai trò |
|---|---|---|---|
| RQ1 mở rộng | Hệ đề xuất có né ngập tốt hơn B1 và B2+ trên trận ngập mới không? | 130 ca mới | Phân tích bổ sung. Không thay kết quả trên 42 và 20 ca |
| RQ2 | Cần bao nhiêu vòng phản tư? | 60 ca khó (chính), 130 ca (phụ) | Chính |
| RQ3 | Kho tin ngập có đạt yêu cầu vận hành không? | 42 ca cũ, chuỗi tin mô phỏng | Chính |

## 2. Dữ liệu và đóng băng

- Bộ mới: đợt 1 của `data/scenarios_ext.json` sau khi sếp duyệt, lưu thành `data/scenarios_ext_b1.json`.
- Ca đợt 1 bị loại được thay bằng ca đợt 2 kế tiếp theo số thứ tự; ca khó thay bằng ca khó. Chỉ thay trước khi đóng băng.
- Đóng băng bằng tag mới, gồm mã, danh mục điểm ngập, bộ kịch bản và tên mô hình Gemini.
- Không chạy hệ thống nào trên bộ mới trước tag. Không chỉnh gì sau khi đã thấy kết quả.
- Bộ giữ riêng 20 ca không chạy lại.

## 3. RQ1 mở rộng

- Hệ: B1 (OSRM thuần), đề xuất (mức vòng mặc định), B2+.
- Số chính: tỷ lệ né ngập trên 130 ca, khoảng tin cậy 95% chính xác.
- Kiểm định chính: đề xuất so với B2+, McNemar chính xác hai phía, α = 0,05.
- Báo thêm: đề xuất so với B1; đường đi thêm; độ trễ trung vị và p95.
- Tách nhóm: ca khó và ca thường; trùng và không trùng tên đường với bộ cũ; theo năm.
- Báo cáo dù cao hay thấp hơn số trên bộ cũ. Bộ mới khó hơn (46% ca khó so với 21%).

## 4. RQ2

- **H2a:** từ 0 lên 1 vòng, tỷ lệ né tăng có ý nghĩa; từ một mức k nào đó, chênh lệch với mức cao nhất nằm trong ±δ.
- Mức: 0, 1, 2, 3, 4 vòng. Mọi mức dùng cùng kết quả đọc tin đã lưu (cache).
- **δ = 5 điểm %** (vì tập khó có từ 60 ca).
- 0 so với 1: McNemar chính xác hai phía.
- Bão hòa tại k: khoảng tin cậy 90% của chênh lệch ghép cặp giữa mức k và mức 4 nằm trọn trong ±δ (TOST),
  tính bằng `scripts/rq2_stats.py`. Mức được chọn là k nhỏ nhất đạt điều kiện.
- Không mức nào dưới 4 đạt: kết luận "chưa bão hòa trong khoảng 0 đến 4", không nới δ.
- Báo cáo mỗi mức: tỷ lệ né, đường đi thêm, độ trễ, số vòng thực dùng, số ca đổi kết quả.
- Không làm H2b (LLM tự phê bình).

## 5. RQ3

Theo `docs/thi_nghiem/RQ3_KB_DESIGN.md`. Ba điều kiện: C0 không kho, không cache; C1 chỉ cache; C2 kho đầy đủ.

| Tiêu chí | Cách đo | Ngưỡng đạt |
|---|---|---|
| Độ trễ | p95 ở C2, tách ca trúng kho và ca trượt | p95 của ca trúng kho ≤ 3,5 s |
| Tỷ lệ trúng kho | Có và không có tin của chính sự kiện đang hỏi | Chỉ báo cáo, không đặt ngưỡng |
| Không thụt lùi | 42 ca, C2 so với C0, từng ca | Ít nhất 35/42 |
| Hết hạn | Chuỗi tin mô phỏng, đồng hồ giả lập (mưa 6 giờ, triều 12 giờ) | 100% tin hết hạn không còn bị né |
| Cập nhật | Từ lúc duyệt đến lúc lộ trình đổi, trên chuỗi mô phỏng | Chỉ báo cáo |

**Phần này không phải kiểm tra mù:** đã biết số thử (trúng kho 36/42, bỏ sự kiện đang hỏi còn 17/42, né được 35/42).
Thời gian từ lúc báo đăng tin đến lúc tin vào kho **không đo**, vì bộ thu thập chưa nối vào hàng chờ duyệt.

## 6. Thứ tự chạy và chi phí

Lượt Gemini là ước tính; **mỗi bước cần sếp đồng ý**. Không quá khoảng 400 lượt một ngày.

| Bước | Chạy | Lượt Gemini |
|---|---|---|
| 1 | B1 và đề xuất, cache rỗng (đo độ trễ thật) | ~131 |
| 2 | RQ2: mức 0 đến 4 trên cache đã có | ~5 |
| 3 | B2+ trên 130 ca, chia 3 ngày | ~1.040 |
| 4 | RQ3 | ~45 |
| | Tổng | ~1.220 |

Lỗi API (hết lượt, quá tải): chỉ chạy lại đúng các ca lỗi, ghi ra tệp riêng, và báo cáo việc này.
Ca không lỗi không chạy lại. Mọi lượt ghi ra tệp mới.

## 7. Việc phải xong trước khi đóng băng

1. Thầy đồng ý: δ = 5, bỏ H2b, bộ mới thay cho bộ giữ riêng RQ2 đã hứa, ngưỡng RQ3.
2. Sếp duyệt đợt 1.
3. Sếp quyết: sửa tọa độ sai trong danh mục (ví dụ "Bà Triệu") hay giữ nguyên và ghi vào hạn chế.
4. Merge sau review hai nhánh `claude/rq2-analysis-tools` và `claude/rq3-e2-replay`.
5. Sửa `scripts/run_rq2_ablation.py`: thêm mức 4, cho phép chạy lại riêng ca lỗi.
