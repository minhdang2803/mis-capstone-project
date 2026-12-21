# Kết quả kiểm 4 ca định tuyến, 15/12/2026 (máy nhà, OSRM, 0 lượt Gemini)

Tệp thô: `data/routing_ceiling_v2_recheck_20261215.json`, `data/radius_sensitivity_v2_20261215.json`.
Cả hai là phép đo oracle (đưa vùng ngập chuẩn cho Reasoning + Reflector), không đo chất lượng Perception.

## Kiểm 4 ca định tuyến (góp ý 2)
- Chạy lại cho kết quả giống hệt `data/routing_ceiling_v2.json` cũ ở cả 42 ca (né được, lề an toàn, số vòng, quãng đi thêm). Chỉ độ trễ khác.
- `ring` (mặc định): 38/42 (90,5%), không giải được #1, #8, #16, #42. `perpendicular`: 21/42 (50,0%).
- Ca #16: sau 1 vòng đường đi thêm bằng 0, tức không có điểm vòng nào qua được kiểm tra. Ca #1, #8, #42 có thử vòng nhưng vẫn vào vùng ngập.
- Kết quả này chưa chứng minh "không có lối vòng": nó chỉ cho thấy bộ quét 64 điểm (4 vòng tới 1 km) không tìm ra. Cần xem tay trên bản đồ.


## Tìm đường vòng rộng hơn và bản đồ (21/12/2026, OSRM, 0 lượt Gemini, không dùng mã `app/`)
Mã `scripts/detour_search_4cases.py` (có test); tệp thô `data/detour_search_4cases_20261221.json`; bản đồ `BAN_DO_4_CA.html`
(mở bằng trình duyệt có mạng; đen: đường ngắn nhất, xanh nét đứt: đường có lề lớn nhất tìm được, đỏ: vùng ngập chuẩn).
Thử đường ngắn nhất, các tuyến thay thế của OSRM, và 288 điểm vòng đơn (12 vòng 250 m tới 3 km quanh trung điểm, 24 hướng).
Lề = khoảng cách nhỏ nhất từ lộ trình tới tâm vùng trừ bán kính; âm là đi vào vùng.

| Ca | Đường ngắn nhất | Đường tốt nhất tìm được | Điểm đi / đến cách mép vùng |
|---|---|---|---|
| #1 | 2,05 km, lề -268 m | không tốt hơn đường ngắn nhất (-268 m) | 447 m / 122 m (vùng Linh Đông) |
| #8 | 3,47 km, lề -345 m | -287 m, đi thêm 2,0 km | 700 m / 379 m |
| #16 | 2,64 km, lề -162 m | -47 m, đi thêm 9,0 km | 343 m / 426 m |
| #42 | 1,87 km, lề -395 m | -338 m, đi thêm 1,3 km | 352 m / 276 m |

Đọc đúng:
- Cả bốn ca, không có lộ trình một điểm vòng nào trong 3 km tránh được vùng ngập chuẩn. Bộ quét rộng gấp 3 lần và dày gấp 4,5 lần bộ quét của hệ thống.
- Trên bản đồ: #42 nằm trên đường Bình Quới chạy dọc bán đảo Thanh Đa, hai bên là sông, điểm đi và điểm đến ở hai phía vùng ngập.
  #8: vùng ngập phủ nút giao Võ Nguyên Giáp với Mai Chí Thọ, giữa điểm đi và điểm đến. #1: hai vùng chồng nhau phủ hành lang Phạm Văn Đồng
  giữa hai điểm. #16: đi vòng 9 km vẫn chạm mép vùng 47 m.
- Điểm đi và điểm đến chỉ cách mép vùng 122 đến 700 m, và nằm ở hai phía của vùng (ba ca #8, #16, #42 được đặt tên "Điểm đi gần X", "Điểm đến sau X"; #1 là giao lộ Phạm Văn Đồng – Tô Ngọc Vân đến chợ Linh Đông). Vì vậy bốn ca này
  thất bại chủ yếu do cách đặt kịch bản và mô hình vùng tròn, không phải do bộ định tuyến bỏ sót một đường vòng có sẵn.
- Giới hạn: một điểm vòng, profile ô tô, mô hình vùng tròn; chưa thử hai điểm vòng. Tác giả vẫn nên tự xem bản đồ trước khi nói với hội đồng.
