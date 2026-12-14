# Góp ý 2: Dữ liệu lỗi. Đã làm gì và khắc phục được gì

## Góp ý của thầy và nhược điểm của bài
Bộ 42 ca loại 8 ca (50 xuống 42), và có 7 ca hệ thống chưa giải: #7, #39 (Perception), #1, #8, #16, #42 (định tuyến) và #34 (sai số mô hình). Luận văn ghi bốn ca định tuyến "nhiều khả năng không có lối vòng" nhưng chưa kiểm chứng.

## Việc thực sự đã làm (15/12/2026, máy nhà, OSRM, không gọi LLM)
1. Chạy lại `scripts/routing_ceiling.py` trên 42 ca: đưa vùng ngập chuẩn thẳng cho Reasoning + Reflector, bỏ qua Perception, hai chiến lược `perpendicular` và `ring`.
2. So từng ca với `data/routing_ceiling_v2.json` đã lưu từ trước: né được, lề an toàn, số vòng, đi thêm đều giống hệt ở cả 42 ca (chỉ độ trễ khác).
3. Chạy độ nhạy bán kính (xem góp ý 3): #1, #8, #16, #42 không giải được ở cả ba bán kính 250, 350, 500 m.

## Kết quả chính
- `ring` (mặc định) né được 38/42 (90,5%); không giải: #1, #8, #16, #42. `perpendicular` 21/42.
- #16: đường đi thêm bằng 0, tức không có điểm vòng nào qua được kiểm tra. #1, #8, #42: có thử đường vòng nhưng vẫn vào vùng ngập.

## Khắc phục được gì
- Chứng minh bốn ca không phải kết quả ngẫu nhiên hay lần chạy hỏng: tái lập hoàn toàn.
- Cho biết chúng không thất bại vì vùng quá rộng (thất bại cả ở 250 m), củng cố nhận định "không có lối vòng trong mô hình hiện tại".

## Chưa khắc phục được
- Chưa xem tay trên bản đồ, nên chưa chứng minh được "không tồn tại đường vòng". Kết quả chỉ nói bộ quét hiện tại (64 điểm, tới 1 km) không tìm ra.
- Ca #7, #39 (lỗi Perception) và #34 không thuộc phần này.
- Chưa viết bảng tóm tắt lý do loại 8 ca.

## Câu trả lời gợi ý cho hội đồng
"Em chạy lại kiểm tra định tuyến và thấy bốn ca đó thất bại ở mọi bán kính vùng, nên không do vùng quá rộng. Em chưa khẳng định chúng không có đường vòng, vì mới kiểm bằng bộ quét của hệ thống chứ chưa xem tay trên bản đồ."

## Tệp liên quan
- `KET_QUA_KIEM_4_CA.md`; dữ liệu thô `data/routing_ceiling_v2_recheck_20261215.json`; mã `scripts/routing_ceiling.py`.
