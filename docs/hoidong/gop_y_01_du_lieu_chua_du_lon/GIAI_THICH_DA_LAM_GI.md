# Góp ý 1: Dữ liệu chưa đủ lớn. Đã làm gì và khắc phục được gì

## Góp ý của thầy và nhược điểm của bài
Bộ chính có 42 kịch bản và bộ giữ riêng có 20 kịch bản. Trên bộ giữ riêng, khoảng tin cậy 95% của tỷ lệ né ngập (17/20) là 62,1% đến 96,8% và lực kiểm định chỉ khoảng 0,22. Luận văn đã ghi cỡ mẫu mục tiêu "100 đến 140" nhưng chưa có cơ sở định lượng cho con số đó.

## Việc thực sự đã làm (15/12/2026, không gọi Gemini)
1. Viết công cụ tính lực kiểm định McNemar chính xác (`mcnemar_power` trong `scripts/rq2_stats.py`) và công cụ tính số kịch bản cần để đạt lực 80% (`scripts/rq_sample_size.py`). Cả hai nằm trên nhánh `claude/rq2-analysis-tools`, có test.
2. Kiểm tra công cụ bằng cách tái tạo số của luận văn: với tỷ lệ quan sát, lực ở n = 20 ra 0,22, khớp luận văn.
3. Tính lực ở n = 100, 120, 140 và số kịch bản cần ở nhiều giả định về chênh lệch thật giữa Đề xuất và B2+ (bảng đầy đủ ở `BANG_LUC_KIEM_DINH.md`).

## Kết quả chính
- Nếu chênh lệch thật gần số đã quan sát: cần khoảng 64 kịch bản (α = 0,05) hoặc 92 (α = 0,01); với 100 đến 140 ca lực đạt 0,95 đến 0,99.
- Nếu chênh lệch thật nhỏ hơn (các mức "thận trọng", là giả định của tác giả): cần 182 đến 300 kịch bản; 140 ca chỉ cho lực 0,6 đến 0,7. Ở mức chênh lệch gần như không có, thêm ca không giúp.

## Khắc phục được gì
- Biến con số "100 đến 140" từ một ước lượng cảm tính thành một kết quả có điều kiện: nó chỉ đủ nếu chênh lệch thật gần số đã quan sát.
- Nói rõ vì sao bộ giữ riêng 20 ca có p = 0,031 nhưng lực thấp: kết quả có thể đúng nhưng chưa được đảm bảo lặp lại.

## Chưa khắc phục được (nói thẳng với hội đồng)
- Chưa thêm một kịch bản nào. Dữ liệu vẫn là 42 + 20.
- Phép gộp 62 ca (p = 0,0015) không độc lập hoàn toàn vì 42 ca đã dùng khi thiết kế. Bằng chứng độc lập là bộ giữ riêng 20 ca.
- Mở rộng dữ liệu để giai đoạn 2, chạy một lần và đóng băng quy tắc kiểm định trước khi chạy.

## Câu trả lời gợi ý cho hội đồng
"Em đã tính lại: với chênh lệch như quan sát, khoảng 100 ca là đủ; nếu chênh lệch thật nhỏ hơn thì cần trên 180 ca. Hiện em báo cáo p của bộ giữ riêng 20 ca làm bằng chứng độc lập, còn 62 ca chỉ bổ trợ."

## Tệp liên quan
- `BANG_LUC_KIEM_DINH.md` (bảng lực và cỡ mẫu).
- Mã: nhánh `claude/rq2-analysis-tools`: `scripts/rq2_stats.py`, `scripts/rq_sample_size.py`, `tests/test_rq2_stats.py`.
