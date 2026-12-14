# Sự cố khác ngoài ngập và ràng buộc một chiều (góp ý 4), 15/12/2026

Script: `scripts/other_hazards_routing.py`. Dữ liệu thô: `data/other_hazards_routing_20261215.json`. Chạy ở máy nhà với OSRM, 0 lượt Gemini.
Kết quả là phép đo oracle trên ca **tổng hợp**, chỉ kiểm tầng định tuyến (Reasoning + Reflector, ring, 2 vòng). Không nói gì về việc Perception đọc được tin tai nạn hay cấm đường.

## 1. Vùng sự cố tổng hợp
10 kịch bản chọn bằng seed 20261215 từ bộ 42 (đường ngắn nhất dài từ 2 km). Vùng sự cố đặt ở giữa đường ngắn nhất, xen kẽ tai nạn (150 m) và cấm đường (250 m). Hai bán kính là giả định của tác giả.

| Kết quả | Giá trị |
|---|---|
| Đường ngắn nhất đi qua vùng (do cách dựng) | 10/10 |
| Né được sau khi chạy Reflector | 8/10 (Wilson 95%: 49% đến 94%) |
| Không giải được | kịch bản 11 (tai nạn 150 m), kịch bản 30 (cấm đường 250 m) |
| Đi thêm trung vị trên 8 ca né được | khoảng 0,25 km (âm ở 2 ca: đường thay thế của OSRM ngắn hơn đường chính) |
| Số vòng phản tư trên ca né được | 0 vòng ở 4 ca, 1 vòng ở 4 ca |

Đọc kết quả:
- Reflector xử lý tai nạn và cấm đường giống như ngập, vì chỉ đọc tâm và bán kính vùng, không đọc nguyên nhân.
- Hai ca thất bại đều đã nằm trong nhóm khó của RQ1 (#11 chỉ né được ở bán kính 350 m với đường vòng 6,9 km; #30 vào khu vực có ít lối vòng). Chúng không chứng minh thêm điều gì mới về nguyên nhân sự cố.
- Chỉ 10 ca, nên khoảng tin cậy rộng; không dùng để so sánh tai nạn với cấm đường.

## 2. Ràng buộc một chiều
So đường A→B với B→A cho 42 kịch bản: độ dài khác nhau hơn 50 m ở 28/42 kịch bản, chênh lớn nhất 2.782 m (kịch bản 39: 2,38 km so với 5,16 km). Vậy OSRM (profile ô tô) đang áp dụng ràng buộc theo chiều đi, và mọi lộ trình của hệ thống, kể cả đường vòng qua waypoint, đều do OSRM trả về nên tuân theo.
Giới hạn: chênh lệch cũng có thể do cách OSRM gán điểm vào đường hoặc cấm rẽ, nên đây là bằng chứng ràng buộc theo chiều có tác dụng, không phải bằng chứng từng ca là đường một chiều.

## Câu nên dùng khi trả lời hội đồng
"Tầng định tuyến không phân biệt nguyên nhân: trên 10 ca sự cố tổng hợp, hệ thống né được 8/10. Đây chỉ là kiểm tra tầng định tuyến; chưa kiểm tra Perception với tin tai nạn hay cấm đường. Ràng buộc một chiều do OSRM xử lý: đường đi và về khác nhau ở 28/42 kịch bản. Profile xe máy chưa được thử."
