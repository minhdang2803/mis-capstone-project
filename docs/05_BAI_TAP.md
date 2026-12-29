# 05 · Bài tập và câu hỏi tự kiểm tra

Làm trên một nhánh riêng tách từ nhánh này. Bài có đánh dấu **[0 Gemini]** làm được không tốn quota;
bài khác ghi số lượt ước tính. Đừng ghi đè tệp trong `data/`: luôn dùng `--out` với tên mới.

## Mức 1 — đọc và chạy

1. **[0 Gemini]** Chạy `pytest -q`. Mở `tests/conftest.py` và `tests/test_workflow.py`: OSRM và Gemini
   được giả lập thế nào? Viết thêm một test cho trường hợp OSRM trả về đúng một lộ trình (không có
   lộ trình thay thế).
2. **[0 Gemini]** Bật OSRM, chạy `scripts/routing_ceiling.py --out ...`. So số ca né được của `ring` và
   `perpendicular` với bảng ở `03_DANH_GIA_VA_SO_LIEU.md` mục 3.
3. **[0 Gemini]** Mở `docs/demo/demo.html`. Chọn ca #42 và giải thích vì sao không có đường vòng.
4. Vẽ lại đồ thị LangGraph trên giấy, ghi rõ trường nào của `AgentState` mỗi node đọc và ghi.

## Mức 2 — sửa có đo

5. **[0 Gemini] Hàm chấm.** Reflector chấm lộ trình bằng tuple `(số vi phạm, độ lấn, quãng đường)`.
   Thử đổi thành tổng có trọng số `1000·vi_phạm + độ_lấn + quãng_đường`. Chạy trần định tuyến lại.
   Kết quả đổi ở ca nào? Tuple có lợi gì so với tổng có trọng số?
6. **[0 Gemini] Không gian tìm kiếm.** Đổi `DETOUR_BEARINGS` từ 16 thành 8 và 32 qua biến môi trường.
   Vẽ đường cong "số ca né / số lần gọi OSRM / độ trễ p95". Lưu ý: đây là chỉnh tham số trên chính bộ
   kiểm tra — số đẹp hơn ở đây không phải bằng chứng cho dữ liệu mới. Giải thích vì sao.
7. **[0 Gemini] Hai waypoint.** #1, #8, #16, #42 thất bại với một điểm vòng. Thử cho ring search ghép
   hai ứng viên. Có ca nào thoát không, và chi phí OSRM tăng bao nhiêu lần?
8. **[0 Gemini] Vùng không tròn.** Thay hình tròn bằng một "ống" bao quanh đoạn đường (polyline +
   bán kính). Cần sửa `find_violations`, ground truth, và bộ chấm thế nào cho công bằng giữa các hệ?
9. **[0 Gemini] KB.** Viết test cho lỗi `fold_key` đã gặp: "Dương Đình Hội" phải thành
   `duong dinh hoi`, còn "Đường Nguyễn Văn Linh" phải thành `nguyen van linh`. Rồi tìm thêm một họ khác
   dễ bị cắt nhầm.

## Mức 3 — mở rộng hệ thống

10. **Mô hình thứ hai (~42 lượt/mô hình).** Cho Perception chạy được với một LLM khác (đổi lớp chat
    model, giữ lược đồ Pydantic). So recall, precision, hallucination trên 42 ca. Dùng cache: khóa
    đã gồm tên model nên không lẫn.
11. **[0 Gemini] Embedding cho KB.** Thay khớp tên đường chính xác bằng tìm kiếm ngữ nghĩa trên câu
    trích. Thiết kế phép đo trước khi code: cái gì là "trúng đúng", cái gì là "trúng sai" (vùng cũ)?
    Kết quả E2 cho thấy rủi ro chính là gì?
12. **[0 Gemini] Perception bằng luật.** Lớp thu thập tin đã có bộ trích tên đường bằng luật
    (`rule_streets`). Thay Gemini bằng nó trong Perception và chạy 42 ca bằng `--allow-fallback`. Mất
    bao nhiêu điểm né ngập? Đó là "giá trị" của LLM trong hệ này.
13. **Độ trễ.** Mục tiêu 3,5 s chưa đạt (p95 15,1 s). Đề xuất ba cách và ước tính mỗi cách cải thiện
    bao nhiêu từ số liệu đã có (gợi ý: RQ2 cho độ trễ khi cache ấm; Perception gọi geocoding tuần tự).
14. **Production.** `docker-compose.prod.yml` chưa từng chạy trên server. Liệt kê những gì còn thiếu:
    geocoder tự host (Nominatim công cộng cấm dùng nhiều), giám sát quota, log có cấu trúc, xử lý
    tin trùng, theo dõi drift của định dạng đầu ra LLM.

## Câu hỏi phỏng vấn rút từ dự án

Trả lời được bằng số liệu trong repo thì mới tính là trả lời được.

1. Vì sao không để LLM tự kiểm tra lộ trình của chính nó? Số liệu nào ủng hộ?
2. B2 đạt 9,5%, Proposed 83,3%. Vì sao con số này chưa đủ để kết luận "đa tác tử tốt hơn"? (B2+.)
3. Khác nhau giữa trần định tuyến 38/42 và tỷ lệ 35/42? Con số nào được báo cáo là kết quả?
4. Tăng số vòng phản tư từ 1 lên 3 không giúp. Vì sao, và điều đó nói gì về thiết kế agent loop?
5. p = 0,035 với 12/3 ca bất đồng. Vì sao không qua ngưỡng, và bạn sẽ làm gì tiếp?
6. Cache theo sha256(model + prompt) tránh được lỗi gì mà cache theo `scenario_id` không tránh được?
7. KB không hạn dùng làm gì sai? Ở hệ RAG bạn từng làm, cái gì tương đương "hạn dùng"?
8. Đo hallucination 1/80 nghĩa là gì và không nghĩa là gì? Lỗi nào phép đo này bỏ sót?
9. Vì sao recall 0,889 của bộ thu thập tin không phải con số để quảng cáo?
10. Fallback âm thầm sang gazetteer khi Gemini lỗi thì sao? Bạn thiết kế chế độ strict thế nào?
11. Với 500 lượt LLM/ngày, bạn thiết kế thí nghiệm thế nào để vẫn tin được kết quả?
12. Bộ giữ riêng 20 ca có lực 0,22. Sao vẫn chạy, và đọc kết quả "không ý nghĩa" ra sao?
