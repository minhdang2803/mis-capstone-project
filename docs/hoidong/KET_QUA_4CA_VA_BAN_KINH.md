# Kết quả 15/12/2026 (chạy ở máy nhà, OSRM, 0 lượt Gemini)

Tệp thô: `data/routing_ceiling_v2_recheck_20261215.json`, `data/radius_sensitivity_v2_20261215.json`.
Cả hai là phép đo oracle (đưa vùng ngập chuẩn cho Reasoning + Reflector), không đo chất lượng Perception.

## 1. Kiểm 4 ca định tuyến (góp ý 2)
- Chạy lại cho kết quả giống hệt `data/routing_ceiling_v2.json` cũ ở cả 42 ca (né được, lề an toàn, số vòng, quãng đi thêm). Chỉ độ trễ khác.
- `ring` (mặc định): 38/42 (90,5%), không giải được #1, #8, #16, #42. `perpendicular`: 21/42 (50,0%).
- Ca #16: sau 1 vòng đường đi thêm bằng 0, tức không có điểm vòng nào qua được kiểm tra. Ca #1, #8, #42 có thử vòng nhưng vẫn vào vùng ngập.
- Kết quả này chưa chứng minh "không có lối vòng": nó chỉ cho thấy bộ quét 64 điểm (4 vòng tới 1 km) không tìm ra. Cần xem tay trên bản đồ.

## 2. Độ nhạy bán kính (góp ý 3), chiến lược `ring`, ngân sách 2 vòng
Mọi vùng ngập đặt cùng một bán kính r. `matched`: chấm theo r. `vs_std`: chấm theo bán kính gốc của từng vùng.

| r (m) | Ca khả thi | Né được (matched) | Né được vs bán kính gốc | Ca không giải (matched) | Đi thêm trung vị / trung bình trên ca né được (km) |
|---|---|---|---|---|---|
| 250 | 42 | 36/42 | 16/42 | 1, 8, 11, 16, 18, 42 | 0,11 / 0,41 |
| 350 | 42 | 37/42 | 29/42 | 1, 3, 8, 16, 42 | 0,76 / 1,20 |
| 500 | 38 | 29/38 khả thi | 37/42 | 1, 3, 4, 7, 8, 12, 16, 18, 19, 26, 29, 30, 42 | 1,26 / 1,76 |

Bán kính gốc của 74 vùng ngập: 350 m (34 vùng), 300 (10), 400 (9), 450 (7), 500 (7), 250 (3), 150 (3), 200 (1).

Đọc kết quả:
- Từ 250 đến 350 m kết quả ổn định (36 và 37/42); ở 500 m giảm còn 29/38 ca khả thi và 4 ca (#1, #19, #26, #29) trở thành không khả thi vì điểm đi hoặc điểm đến nằm trong vùng.
- #1, #8, #16, #42 không giải được ở cả ba bán kính, kể cả 250 m, nên chúng không do vùng quá rộng.
- Đi thêm tăng theo bán kính (trung vị 0,11, 0,76, 1,26 km). Các tập ca né được khác nhau giữa các mức, nên so sánh chỉ mang tính tham khảo.
- Nếu hệ thống giả định vùng nhỏ hơn thực tế, nhiều lộ trình vẫn đi vào vùng thật: planned ở 250 m chỉ 16/42 qua được bán kính gốc, 350 m là 29/42, 500 m là 37/42. Đoán thừa bán kính an toàn hơn đoán thiếu, đổi lại đi thêm nhiều hơn và có ca không khả thi.
- r = 350 đồng nhất (37/42) khác bản đóng băng (38/42), vì bán kính gốc không đồng đều. Khác biệt là ca #3.
