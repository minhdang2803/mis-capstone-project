# Kế hoạch từng ngày 15/12 đến 27/12/2026 (hội đồng 28/12)

Phạm vi: các việc theo góp ý của thầy. Không gồm RQ3 trong văn bản (đã chốt) và các việc hành chính đã xong.
Giả định về thời gian của bạn: ngày thường khoảng 1,5 đến 2 giờ, cuối tuần 3 đến 4 giờ (theo PDF kế hoạch). Đây là giả định, sửa nếu khác.
Máy nhà bật OSRM: lệnh ở `docs/hoidong/LENH_CHAY_O_NHA.md`. Không lệnh nào gọi Gemini trừ mục E2 (cần bạn đồng ý số lượt).

| Ngày | Bạn làm | Claude làm | Góp ý |
|---|---|---|---|
| T3 15/12 | Chạy mục 1 (kiểm 4 ca, 45 phút). Gửi 2 phiếu cho người duyệt thứ hai (15 phút) | Soạn lại lệnh nếu có lỗi khi chạy | 2, 3 |
| T4 16/12 | Chạy mục 2 (E1 và E4, 1 đến 1,5 giờ) | Đọc kết quả mục 1, ghi lý do từng ca vào `docs/hoidong` | 2, 5, 8 |
| T5 17/12 | Gửi file kết quả E1/E4. Nghỉ nếu mệt | Phân tích E1/E4, cập nhật `docs/RQ3_PRELIM`, nêu rõ giới hạn (E4 là kiểm tra không thoái lui) | 5, 8 |
| T6 18/12 | Chạy script độ nhạy bán kính (khoảng 1 giờ) | Viết script độ nhạy bán kính 250/350/500 m (không sửa `app/`), test ở máy ảo trước | 3 |
| T7 19/12 | Nhận phiếu người duyệt, đưa mình file | Phân tích bán kính; chấm phiếu bằng `score_review.py` | 3 |
| CN 20/12 | Quyết định chạy E2 hay không (41 lượt Gemini) | Kiểm tra bộ thu thập có đủ bài mới không; báo số bài dùng được | 1, 5 |
| T2 21/12 | Nếu đồng ý E2: duyệt số lượt, chạy | Phân tích E2 (độ trễ cập nhật tin theo ngày bài) | 5 |
| T3 22/12 | Dự phòng, bù việc trễ | Tổng hợp mọi số liệu vào một tài liệu `docs/hoidong/KET_QUA_BO_SUNG.md` | tất cả |
| T4 23/12 | Đọc và sửa tài liệu tổng hợp (1 giờ) | Sửa theo góp ý của bạn | tất cả |
| T5 24/12 | Duyệt câu hỏi dự kiến (1 giờ) | Soạn 11 câu hỏi và trả lời dự kiến theo 11 góp ý của thầy | 1 đến 11 |
| T6 25/12 | Tập trả lời 11 câu | Kiểm tra lại số liệu so với file kết quả | 6 |
| T7 26/12 | Slide kiến trúc và slide kết quả bổ sung (nếu bạn muốn quay lại slide) | Hỗ trợ nội dung slide; Canva cần bạn duyệt trước khi lưu | 10 |
| CN 27/12 | Dự phòng, tập trình bày | Rà lại nhánh `claude/hoi-dong-28-12`, báo việc chưa xong | tất cả |
| T2 28/12 | Hội đồng | | |

## Nếu trễ, cắt theo thứ tự
1. E2 và thêm ca mới (dời sang giai đoạn 2).
2. Slide.
3. Độ nhạy bán kính.
Giữ đến cùng: kiểm 4 ca, E1/E4 (kèm giới hạn), người duyệt thứ hai, câu hỏi dự kiến.

## Việc chỉ bạn quyết hoặc làm được
- Push nhánh, merge, đồng ý số lượt Gemini, nhờ người duyệt, và nộp bất cứ thứ gì: mình không làm thay.
