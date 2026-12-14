# Đoạn chữ đề xuất cho luận văn (bản nháp để tác giả duyệt)

Mọi con số bên dưới lấy từ kết quả đã đóng băng (`rq1-frozen`) hoặc từ phân tích ngày 14/12/2026 trên cache Perception.
Tác giả đọc và sửa trước khi dán; không có đoạn nào được tự đưa vào luận văn.

## A. Bổ sung cho Mục 6.3 (Hạn chế)

1. **Cỡ mẫu và dữ liệu dùng chung.** Bộ chính có 42 kịch bản và bộ giữ riêng có 20 kịch bản. Trên 42 kịch bản, Đề xuất
   hơn B2+ ở 12 kịch bản và kém ở 3 (p = 0,035), nên chỉ nên coi là xu hướng. Gộp 62 kịch bản cho p = 0,0015, nhưng
   42 kịch bản trong đó đã được dùng khi phát triển hệ thống nên con số gộp không độc lập. Trên bộ giữ riêng 20 kịch bản,
   Đề xuất đúng 17/20 (khoảng tin cậy 62,1 đến 96,8%), hơn B2+ ở 6 kịch bản và kém ở 0 (p = 0,031), nhưng lực kiểm định
   chỉ khoảng 0,22. Bảng lực kiểm định và cỡ mẫu cần thiết nằm ở Phụ lục.
2. **Nhãn do một người gán.** Vùng ngập chuẩn do tác giả gán, chưa có đo mức đồng thuận độc lập.
3. **Chỉ có ngập nặng, chưa kiểm được ngập nhẹ.** Trong 80 vùng ngập Perception đã trích từ 42 kịch bản, chỉ 4 vùng có độ
   sâu và không vùng nào mang nhãn "nhẹ". Hệ thống hiện trích độ sâu và mức nghiêm trọng nhưng quyết định né vẫn coi mọi
   vùng là hình tròn cấm đi hoàn toàn.
4. **Phạm vi giao thông.** Chỉ xử lý ngập; một mô hình, một thành phố, profile xe ô tô; chưa xử lý kẹt xe, tai nạn,
   cấm đường, xe máy, ràng buộc đường một chiều ngoài mặc định của OSRM.
5. **Dữ liệu tĩnh.** Tin được đưa vào theo từng kịch bản, chưa có luồng thời gian thực. Lớp thu thập tin có chạy nhưng
   chưa nối vào định tuyến (xem RQ3).
6. **Chưa đo scalability và availability.** Bản triển khai production mới là bản nháp.
7. **Độ trễ.** Trung vị 2,0 giây, p95 15,1 giây, 59,5% dưới 3,5 giây: chưa đạt mục tiêu 3,5 giây.

## B. Đoạn diễn giải hallucination (thêm vào Mục 6.4 hoặc 4.8)

Hệ thống kiểm soát hallucination bằng cấu trúc thay vì bằng kiểm tra sau: LLM chỉ xuất hiện ở Perception, đầu ra có
cấu trúc, tọa độ do mã tra bằng bảng 118 điểm và geocoding (không do LLM đưa ra), và mục không định vị chắc chắn bị bỏ.
Các chỉ số đã đo (precision 0,92, recall 0,95, grounding 0,95; B2 lần lượt 0,97, 0,80, 0,80) được diễn giải như thước đo
mức độ bám sát nội dung bài báo. Phân tích bổ sung trên 80 vùng đã trích cho thấy 1 vùng có tên đường không xuất hiện
trong bài (kịch bản 7, đã nằm trong nhóm 7 ca sai của RQ1). Kiểm tra này chưa bắt được trường hợp tên đường có trong bài
nhưng định vị sai (kịch bản 39). Luận văn không đo hallucination như một chỉ số riêng; đây là hướng phát triển.
