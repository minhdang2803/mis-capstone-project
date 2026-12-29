# Kiểm tra nhãn vùng ngập bằng AI, 27/12/2026 (không thay thế người duyệt thứ hai)

**Đây không phải đồng thuận giữa hai người.** Tác giả không có người duyệt thứ hai. Phiếu 12 ca (bộ `review_20261215`, seed 20261214,
phân tầng) được điền như sau:
- **Bước 1 (mù):** một phiên AI mới (Claude), chưa từng thấy đáp án, chỉ nhận 12 đoạn trích, không được dùng công cụ hay đọc tệp.
- **Bước 2 (a):** một phiên AI mới khác, chỉ nhận đoạn trích và tên nơi tác giả gán, trả lời "đúng / sai / chưa rõ".
- **Bước 2 (b), ghim có nằm trên đường không:** đo bằng OSRM chạy trên máy: khoảng cách từ ghim tới đoạn đường gần nhất mang đúng tên đó.
  Quy tắc: tối đa 50 m là "có", 50 đến 150 m là "chưa rõ", trên 150 m là "không".
- Sau khi chấm, đọc bài gốc của hai ca còn mơ hồ (#3, #9) để phân xử.

Tệp: `docs/review/review_20261215_ai_*.csv` (nhánh `claude/rq2-analysis-tools`), chấm bằng `scripts/score_review.py`.
AI dùng chung kiểu sai với Perception (cũng là LLM, dù khác họ mô hình), nên đây là kiểm tra chéo, không phải đo độ tin cậy giữa người với người.

## Kết quả chấm máy

| Chỉ số | Kết quả (khoảng tin cậy 95% Wilson) |
|---|---|
| Bước 1: độ phủ đường của tác giả | 19/20 = 95% (76% đến 99%) |
| Bước 1: độ chính xác đường AI tìm | 19/22 = 86% (67% đến 95%) |
| Bước 2 (a): "đúng" theo đoạn trích | 13/20 = 65% (43% đến 82%); 7 "chưa rõ", **0 "sai"** |
| Bước 2 (b): ghim nằm trên đường (≤ 50 m) | 6/20 = 30% (15% đến 52%) |

## Đọc từng chênh lệch
- **#39 (CityLand):** AI ghi "CityLand", tác giả ghi "Khu đô thị CityLand (Đường số 7)". Cùng một nơi, khác cách viết, nên độ phủ thực là 20/20.
  Nhưng đoạn trích chỉ nói hầm biệt thự bị ngập, không có "Đường số 7": phần đó là suy diễn của tác giả.
- **#19:** AI thêm "Song Hành Xa lộ Hà Nội", đoạn trích nói rõ đường này ngập nặng. **Tác giả bỏ sót một đường.**
- **#9 (5 dòng "chưa rõ"):** đoạn trích bị cắt trước động từ. Bài gốc (VTC News, 10/5/2025) nói cả năm đường bị ngập. Đọc bài thì **đúng**.
- **#3 (Xô Viết Nghệ Tĩnh):** đoạn trích không có chữ "ngập", chỉ nói nước thoát không kịp và kẹt xe. Link trong kịch bản mở ra video ngày 25/9
  về khu Nguyễn Văn Khối – Lê Văn Thọ; câu về Hàng Xanh và Xô Viết Nghệ Tĩnh nằm ở phần giới thiệu một video khác (22/9). **Nhãn của ca #3 không
  được nguồn hỗ trợ rõ.** Kết quả đóng băng không sửa; ghi là một ca có nguồn yếu.

Sau phân xử bằng bài gốc, bước 2 (a): **18/20 đúng**, 1 chưa rõ (#39, "Đường số 7"), 1 không được hỗ trợ (#3).

## Ghim và bán kính vùng
- 6/20 ghim nằm trên đường; 8/20 cách 55 đến 135 m; 6/20 cách 218 đến 415 m (Nguyễn Hữu Cảnh 218 m hai lần, Lê Văn Thọ 233 m, Nguyễn Oanh 266 m,
  Ung Văn Khiêm 220 m, Phan Huy Ích 415 m).
- Ghim là tâm vùng ngập, không phải điểm trên tim đường. Ở cả 19 vùng có tên đường, vòng tròn vẫn chạm tới con đường đó. Nhưng ở hai vùng,
  vòng chỉ vừa chạm: Lê Văn Thọ (233 m so với bán kính 250 m) và Phan Huy Ích (415 m so với 450 m). Một lộ trình đi dọc hai đường này gần như
  không bị coi là vào vùng ngập.

## Nói với hội đồng
"Em không có người duyệt thứ hai. Em cho một phiên AI chưa xem đáp án đọc mù 12 ca: nó tìm lại 19 trên 20 đường em gán, và chỉ ra em bỏ sót
một đường ở kịch bản 19. Đọc bài gốc, 18 trên 20 vùng có nguồn hỗ trợ rõ; kịch bản 3 có nguồn yếu. Về vị trí, ghim là tâm vùng nên 6 trên 20 ghim
nằm đúng trên đường, nhưng vòng tròn vẫn phủ tới con đường ở cả 19 vùng có tên đường. Đây là kiểm tra bằng AI, không thay cho đồng thuận giữa
hai người, và em ghi đó là hạn chế."
