# Tiêu chí nhận kịch bản mở rộng

Soạn 27/12/2026. **Trạng thái: đã chốt 27/12/2026** (sếp yêu cầu 130 kịch bản và giao Claude quyết cách làm). Commit trước khi dựng kịch bản đầu tiên. Luật dựng chuyến đi giữ nguyên như `scripts/build_scenarios_from_news.py`, để so sánh được với bộ 42.

## 1. Mục tiêu

| Nhóm | Số ca |
|---|---|
| Tổng số ca mới | 130 |
| Trong đó tin thật | mục tiêu 50, càng nhiều càng tốt; phần còn lại là ca tổng hợp |
| Trong đó tập con khó (mục 5) | ít nhất 60 |

Không đạt số tin thật hay số ca khó thì báo số đạt được, không nới tiêu chí nhận ca.

## 2. Tin thật được nhận khi đủ cả

1. Mô tả một trận ngập **đã xảy ra** ở TP.HCM; không phải dự báo hay tin về công trình chống ngập.
2. Đã mở bài gốc; có đường dẫn đến đúng bài; ngày đăng đọc từ trang đó.
3. Đoạn trích chép **nguyên văn** từ bài và nêu tên đường ngập.
4. Là sự kiện (ngày ngập) chưa dùng trong bộ 42, bộ giữ riêng và `news_candidates.json`.
5. Mỗi sự kiện tối đa **2 ca**, và hai ca phải dùng hai vùng ngập khác nhau.

## 3. Vùng ngập chuẩn (ground truth)

1. Chỉ gồm đường được nêu trong đoạn trích; mọi đường định vị được đều phải đưa vào.
2. Định vị bằng danh mục điểm ngập; nếu không có thì Nominatim và Photon, khi hai nguồn cách nhau không quá 2 km.
3. Đường không định vị chắc chắn thì bỏ đường đó, không đoán. Không còn đường nào thì bỏ bài.
4. Bán kính lấy từ danh mục; mặc định 350 m.

## 4. Chuyến đi

1. Điểm đi và điểm đến ở hai phía của một vùng ngập, cách mép 300 đến 800 m, nằm trên đường (không xa quá 120 m).
2. Cả hai nằm ngoài mọi vùng, thêm biên 30 m.
3. Lộ trình OSRM thông thường phải cắt ít nhất một vùng.
4. Sinh bằng hạt giống ngẫu nhiên cố định. **Không chỉnh tay** điểm đi, điểm đến.
5. Không trùng cặp đi–đến với bất kỳ ca nào đã có.

## 5. Tập con khó (cho RQ2)

Ca có **từ 2 vùng ngập trở lên, trong đó ít nhất một cặp vùng có mép cách nhau không quá 500 m**.

- Chỉ xét hình học của ground truth. Không dùng số vòng phản tư hay kết quả của hệ thống nào để chọn.
- Bộ 42 cũ có 9 ca (khoảng 21%) đạt điều kiện này. Muốn đủ 60 trong 130 thì phải chủ động tìm bài nêu nhiều đường gần nhau.

## 6. Ca tổng hợp

1. Chỉ từ điểm ngập trong danh mục, hoặc điểm mới đã kiểm tọa độ và có nguồn.
2. Câu tin theo mẫu như bộ giữ riêng; gắn `source_type: "synthetic"`.
3. Ghép nhiều điểm thì các điểm phải nằm trên đường khác nhau.
4. Mỗi điểm ngập dùng cho tối đa 2 ca tổng hợp.

## 7. Được phép trùng, nhưng phải gắn cờ

Trùng tên đường hoặc vùng ngập với bộ cũ được chấp nhận nếu khác sự kiện và khác chuyến đi. Mỗi ca ghi `new_street` và `new_zone` (đúng, sai) để báo cáo tách nhóm.

## 8. Cấm

- Chạy Perception, Reflector hay bất kỳ hệ thống so sánh nào trên bộ mới trước khi đóng băng và đăng ký giao thức. OSRM thuần túy chỉ dùng để dựng chuyến đi (mục 4).
- Loại hay sửa ca sau khi đã thấy kết quả.
- Ghi đè tệp kịch bản hay kết quả đã có.

## 9. Đầu ra và duyệt

- Tệp `data/scenarios_ext.json`, kèm danh sách ứng viên bị loại và lý do.
- Sếp duyệt từng ca: đoạn trích khớp bài gốc; vùng ngập nằm đúng đường; đúng trận ngập ở TP.HCM. Ca không đạt thì loại cả ca.
- `scripts/validate_scenarios.py` không có lỗi.

Sửa tiêu chí sau khi đã chốt: chỉ trước khi đóng băng, ghi ngày và lý do.

## 10. Ghi chú sửa đổi

28/12/2026, trước khi đóng băng và trước khi chạy bất kỳ hệ thống nào:

- **Số ca:** sếp cho phép vượt 130 nếu dữ liệu đủ. Đợt 1 là 130 ca, đợt 2 là phần còn lại. Thứ tự chỉ dựa vào hình học và tên đường: 60 ca khó trước, sau đó ưu tiên ca ít lặp đường.
- **Mục 3.1, làm rõ:** ground truth gồm các đường được nói là **bị ngập**. Đường chỉ dùng làm mốc đầu, cuối đoạn ngập thì không đưa vào.
- **Mục 3.2, làm rõ:** bỏ đường khi tọa độ định vị được nằm ở quận khác với quận nêu trong bài.
- **Mục 2.4, làm rõ:** hai ngày liền nhau tính là một trận ngập.
