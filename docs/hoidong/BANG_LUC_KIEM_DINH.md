# Bảng lực kiểm định và cỡ mẫu (Đề xuất so với B2+)

Soạn 14/12/2026. Nguồn: `scripts/rq2_stats.py` (`mcnemar_power`) và `scripts/rq_sample_size.py` trên nhánh
`claude/rq2-analysis-tools`. Kiểm định McNemar chính xác, hai phía, ghép cặp theo kịch bản.
Mọi mức "thận trọng" là **giả định của tác giả**, không phải số đo.

## Lực kiểm định (α = 0,05)

| Giả định về chênh lệch thật (chỉ-Đề-xuất-đúng / chỉ-B2+-đúng) | n = 20 | n = 42 | n = 100 | n = 120 | n = 140 |
|---|---|---|---|---|---|
| Như quan sát trên 42 ca (0,286 / 0,071) | 0,22 | 0,58 | 0,95 | 0,98 | 0,99 |
| Như gộp 62 ca (18/62 / 3/62) | - | - | 0,99 | 1,00 | 1,00 |
| Thận trọng A (0,20 / 0,086) | - | - | 0,50 | 0,59 | 0,67 |
| Thận trọng B (0,175 / 0,075) | - | - | 0,44 | 0,52 | 0,61 |
| Thận trọng C (0,12 / 0,08) | - | - | 0,10 | 0,11 | 0,13 |

Dấu "-" là ô chưa tính. Các ô n = 20 và n = 42 lấy từ lần chạy trước (tỷ lệ quan sát).

## Số kịch bản cần để đạt lực 80%

| Giả định | α = 0,05 | α = 0,01 |
|---|---|---|
| Tỷ lệ quan sát 42 ca | 64 | 92 |
| Tỷ lệ gộp 62 ca | 47 | 67 |
| Thận trọng A | 182 | 264 |
| Thận trọng B | 207 | 300 |
| Thận trọng C | không đạt trong 600 | - |

## Cách đọc
- Nếu chênh lệch thật gần số đã quan sát, 100 ca là đủ. Nếu nhỏ hơn, 140 ca vẫn chỉ cho lực 0,6 đến 0,7.
- Tăng số ca chỉ giúp khi các ca mới đa dạng (sự kiện khác nhau, có ca khó). Ca dễ làm cả hai hệ thống cùng đúng và pha loãng chênh lệch.
- Chạy bộ mới đúng một lần, đóng băng quy tắc kiểm định trước khi chạy.
