# Góp ý 4: Chỉ xử lý ngập, giao thông khác và hạn chế tuyến đường. Đã làm gì và khắc phục được gì

## Góp ý của thầy và nhược điểm của bài
Luận văn chỉ xử lý ngập (một mô hình, một thành phố, profile ô tô). Chưa có bằng chứng nào cho thấy tầng định tuyến dùng được cho sự cố khác, hay tôn trọng ràng buộc đường một chiều.

## Việc thực sự đã làm (15/12/2026, máy nhà, OSRM, không gọi LLM)
`scripts/other_hazards_routing.py` có hai phần:
1. **10 vùng sự cố tổng hợp:** chọn 10 kịch bản bằng seed cố định, đặt một vùng sự cố ở giữa đường ngắn nhất của OSRM, xen kẽ tai nạn (150 m) và cấm đường (250 m). Hai bán kính là giả định của tác giả. Reasoning + Reflector tìm đường tránh, chấm bằng hàm đánh giá cũ.
2. **Kiểm tra một chiều:** so đường A→B với B→A cho 42 kịch bản.

## Kết quả chính
- Né được 8/10 (khoảng tin cậy 95%: 49% đến 94%); không giải: kịch bản 11 và 30 (cả hai đã thuộc nhóm khó của RQ1).
- Đường A→B và B→A khác nhau hơn 50 m ở 28/42 kịch bản, chênh lớn nhất 2.782 m (kịch bản 39: 2,38 km so với 5,16 km).

## Khắc phục được gì
- Có bằng chứng thực nghiệm đầu tiên rằng Reflector không phân biệt nguyên nhân: tai nạn hay cấm đường được xử lý giống ngập.
- Có bằng chứng rằng ràng buộc theo chiều đi đang có tác dụng trong dữ liệu OSRM, và mọi lộ trình (cả đường vòng) đều do OSRM trả về nên tuân theo.

## Chưa khắc phục được (không được nói quá)
- Ca là tổng hợp, vùng đặt ngay trên đường ngắn nhất; chỉ chứng minh tầng định tuyến, không chứng minh hệ thống xử lý được tin sự cố thật.
- Perception chưa được thử với tin tai nạn hay cấm đường.
- Chênh lệch đường đi và về có thể do cách gán điểm vào đường hoặc cấm rẽ, không chỉ đường một chiều.
- Profile xe máy chưa thử; kẹt xe, thi công thật chưa có dữ liệu.

## Câu trả lời gợi ý cho hội đồng
"Tầng định tuyến dùng chung cho mọi vùng cần tránh: trên 10 ca sự cố tổng hợp, hệ thống né được 8/10. Em chưa thử đọc tin tai nạn hay cấm đường bằng Perception, và chưa thử profile xe máy."

## Tệp liên quan
- `KET_QUA_GIAO_THONG_KHAC.md`; dữ liệu thô `data/other_hazards_routing_20261215.json`; mã `scripts/other_hazards_routing.py`.
