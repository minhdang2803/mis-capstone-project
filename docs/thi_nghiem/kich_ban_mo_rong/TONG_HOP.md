# Tổng hợp: bộ kịch bản mở rộng và phương pháp giai đoạn 2

Ngày 28/12/2026. Trạng thái: **ứng viên, chờ sếp duyệt.** Chưa chạy hệ thống nào trên bộ này, chưa gọi Gemini.

## 1. Kết quả

| | Đợt 1 | Đợt 2 | Tổng |
|---|---|---|---|
| Số ca | 130 | 135 | 265 |
| Tin thật | 130 | 135 | 265 |
| Ca khó (hai vùng ngập cách nhau tối đa 500 m) | 60 | 23 | 83 |
| Không trùng tên đường với bộ cũ | 25 | 17 | 42 |
| Không chạm vùng ngập của bộ cũ | 19 | 5 | 24 |

Đợt 1 gồm 130 trận ngập khác nhau, từ 2017 đến 2026, trên 105 tên đường. Không cần ca tổng hợp.

## 2. Cách làm

1. Lấy bài từ kho lưu trữ của 5 báo (Thanh Niên, Tuổi Trẻ, Dân trí, SGGP, VTC News): đọc 2.505 bài.
2. Lọc bằng luật: bỏ dự báo, dự án, nơi khác, trận đã dùng ở bộ cũ. Còn 2.260 câu.
3. Định vị đường, lấy tối đa 3 câu mỗi trận: còn 522 câu.
4. Claude đọc cả 522 câu, loại 207; mỗi câu bị loại có lý do trong `data/ext_dropped.json`.
5. Dựng chuyến đi bằng đúng luật của bộ 42, giữ tối đa 2 ca mỗi trận: còn 265 ca.
6. Kiểm tự động: không lỗi, không cảnh báo. Đoạn trích được so lại với bài gốc: 265/265 khớp.

## 3. Thay đổi so với giai đoạn 1

| | Giai đoạn 1 | Giai đoạn 2 |
|---|---|---|
| Dữ liệu | 42 ca, thêm 20 ca giữ riêng | Thêm 130 đến 265 ca, tất cả là tin thật |
| Ca khó | 9/42 và 0/20 | 83/265 |
| Ground truth | Mọi đường được nêu trong đoạn trích | Chỉ đường được nói là bị ngập |
| RQ2 | Chạy thử | Chạy trên tập con khó, chọn bằng hình học, không chọn theo số vòng phản tư |
| Kiểm định RQ2 | McNemar | Thêm kiểm định tương đương TOST, δ = 5 điểm % khi có từ 60 ca khó |
| RQ3 | Bản thử nghiệm | Đo độ trễ cập nhật, tin hết hạn, p95 kèm tỷ lệ trúng kho |

## 4. Hạn chế cần ghi trong báo cáo

- **Trùng đường nhiều:** 223/265 ca có ít nhất một đường trùng tên với bộ cũ. Bộ này kiểm tra trận ngập mới và chuyến đi mới, không phải khu vực hoàn toàn mới. Báo cáo cần tách nhóm.
- **Đợt 2 lặp đường hơn:** Trần Xuân Soạn có mặt ở 21 ca, Huỳnh Tấn Phát ở 19 ca. Các ca này không độc lập như đợt 1.
- **Một điểm cho mỗi đường:** vùng ngập là một hình tròn quanh một điểm, không phải đúng đoạn ngập.
- **Danh mục có tọa độ sai quận:** "Bà Triệu" đang ở Quận 5 trong khi bài báo nói Hóc Môn. Các ca này đã bị bỏ. Danh mục chưa sửa vì hệ thống cũng dùng nó; cần sếp quyết trước khi đóng băng.
- **Một người đọc:** Claude vừa viết công cụ vừa lọc câu. Bước duyệt của sếp là lần kiểm độc lập.

## 5. Chi phí nếu chạy

Đủ năm hệ thống tốn khoảng 13 lượt Gemini mỗi ca: đợt 1 khoảng 1.700 lượt, cả hai đợt khoảng 3.450 lượt (ít nhất 7 ngày với 500 lượt/ngày). Chưa tính các biến thể của RQ2.

**Đề xuất:** dùng đợt 1 làm bộ chính; giữ đợt 2 để thay ca bị loại, lấy theo thứ tự có sẵn.

## 6. Việc còn lại

1. Sếp duyệt đợt 1 bằng `docs/thi_nghiem/kich_ban_mo_rong/PHIEU_DUYET.html`.
2. Thầy đồng ý dùng bộ này thay cho bộ giữ riêng RQ2 đã hứa.
3. Antigravity review `scripts/harvest_flood_archive.py` và `scripts/build_extended.py`.
4. Đăng ký giao thức, đóng băng, rồi mới chạy.
