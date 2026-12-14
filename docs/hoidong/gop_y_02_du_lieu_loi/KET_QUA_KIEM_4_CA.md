# Kết quả kiểm 4 ca định tuyến, 15/12/2026 (máy nhà, OSRM, 0 lượt Gemini)

Tệp thô: `data/routing_ceiling_v2_recheck_20261215.json`, `data/radius_sensitivity_v2_20261215.json`.
Cả hai là phép đo oracle (đưa vùng ngập chuẩn cho Reasoning + Reflector), không đo chất lượng Perception.

## Kiểm 4 ca định tuyến (góp ý 2)
- Chạy lại cho kết quả giống hệt `data/routing_ceiling_v2.json` cũ ở cả 42 ca (né được, lề an toàn, số vòng, quãng đi thêm). Chỉ độ trễ khác.
- `ring` (mặc định): 38/42 (90,5%), không giải được #1, #8, #16, #42. `perpendicular`: 21/42 (50,0%).
- Ca #16: sau 1 vòng đường đi thêm bằng 0, tức không có điểm vòng nào qua được kiểm tra. Ca #1, #8, #42 có thử vòng nhưng vẫn vào vùng ngập.
- Kết quả này chưa chứng minh "không có lối vòng": nó chỉ cho thấy bộ quét 64 điểm (4 vòng tới 1 km) không tìm ra. Cần xem tay trên bản đồ.

