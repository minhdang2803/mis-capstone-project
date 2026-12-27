# Phiếu giao việc: dựng 130 kịch bản mới

Ghi ngày 27/12/2026. Sếp giao vào ngày **30/12/2026** (sếp xong giai đoạn 1 ngày 29/12, thi ngày 30/12).

## Việc phải làm
1. Làm theo `docs/TIEU_CHI_KICH_BAN_MO_RONG.md`. Nếu tệp còn ghi "bản nháp" thì hỏi sếp trước khi dựng.
2. Tìm tin ngập TP.HCM (kể cả tin lưu trữ), đối chiếu đoạn trích với bài gốc, ghi đúng đường dẫn.
3. Dựng 130 kịch bản ứng viên ra tệp mới (không sửa `scenarios_v2.json`, `scenarios_heldout.json`), kiểm bằng `scripts/validate_scenarios.py`. Đánh dấu "chờ sếp duyệt".
4. Viết bản tổng hợp: thay đổi so với giai đoạn 1, phương pháp mới (RQ2, RQ3, bộ mở rộng), số ca thật và tổng hợp, ca trùng đường, việc còn thiếu.

## Ràng buộc
- Không chạy hệ thống nào trên bộ mới trước khi đóng băng và đăng ký giao thức.
- Không gọi Gemini nếu sếp chưa đồng ý số lượt.
- Không đủ tin thật hay ca khó thì bù ca tổng hợp theo tiêu chí, báo đúng tỷ lệ, không nới tiêu chí.

## Đọc trước
`docs/KE_HOACH_GIAI_DOAN_2_RUT_GON.md`, `docs/HELDOUT_PROTOCOL.md`, `scripts/build_heldout.py`.
