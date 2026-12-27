# Checklist trước hội đồng 28/12/2026 (cập nhật 14/12/2026, 23:40)

Đánh dấu `[x]` khi xong. Chi tiết theo ngày: `KE_HOACH_TUNG_NGAY_15_27_12.md`. Lệnh chạy: `LENH_CHAY_O_NHA.md`.

## Nhóm 1: Kỹ thuật

### Đã xong
- [x] Công cụ thống kê RQ2 (Newcombe, tương đương, Cochran Q, Holm) và bảng cỡ mẫu RQ1 (nhánh `claude/rq2-analysis-tools`)
- [x] Mẫu 12 ca cho người duyệt thứ hai và script chấm `score_review.py` (nhánh `claude/rq2-analysis-tools`)
- [x] Phân tích cache Perception: 4/80 vùng có độ sâu, 0/80 nhãn nhẹ, 1/80 tên không có trong bài (nhánh `claude/rq3-kb`)
- [x] KB bản thử nghiệm: module, kiểm tra khi nạp, E1b, E3, test (nhánh `claude/rq3-kb`, chưa review)
- [x] Script độ nhạy bán kính 250/350/500 m + test, chưa chạy với OSRM (`scripts/radius_sensitivity.py`, nhánh này)
- [x] Bảng lực kiểm định, ghi chú Hạn chế và hallucination (đã đối chiếu: phần lớn có sẵn trong luận văn)
- [x] Thước đo trực tiếp hallucination trên cache (góp ý 9): 1/80 tên đường, 1/6 phường, 1/4 độ sâu, 0/29 khung giờ không có trong bài (`scripts/hallucination_metric.py`)

### Việc của bạn (máy nhà, cần OSRM)
- [x] Bật OSRM (`docker compose up -d osrm`)
- [x] Chạy kiểm 4 ca #1, #8, #16, #42 (`routing_ceiling.py`, `--out` mới)
- [x] Chạy độ nhạy bán kính (`radius_sensitivity.py`, `--out` mới)
- [x] Chạy E1 và E4 (nhánh `claude/rq3-kb`, nạp KB ngay trước khi chạy): 35/42 như cũ, trúng KB 28/42
- [x] Chạy script sự cố khác + một chiều (mục 5 trong `LENH_CHAY_O_NHA.md`, góp ý 4)
- [x] (Không có người duyệt; thay bằng kiểm tra chéo bằng AI 27/12) Gửi 2 phiếu cho người duyệt thứ hai, nhận lại bản đã điền (bộ `review_20261215_*`, PDF tách bước 1 và 2 ở `gop_y_03`; hẹn gửi 22/12)
- [x] E2 phát lại 42 bài (nhánh `claude/rq3-e2-replay`, 17 lượt Gemini): KB không hạn 41/42 truy vấn có vùng cũ; KB có hạn 0 vùng cũ nhưng trúng 0/42

### Việc của Claude (sau khi bạn gửi kết quả)
- [x] Đọc kết quả 4 ca, ghi lý do từng ca
- [x] Phân tích độ nhạy bán kính
- [x] Phân tích E1/E4 (trong `gop_y_05` và `gop_y_08`); còn lại: cập nhật `docs/RQ3_PRELIM_2026-12-14.md` trên nhánh `claude/rq3-kb`
- [x] Chấm phiếu (bản AI): `gop_y_03_du_lieu_co_dung_khong/KET_QUA_DUYET_AI_20261227.md`
- [x] Kiểm tra bộ thu thập tin có đủ bài mới không (RSS chỉ giữ 7 giờ đến 3 ngày, không đủ; E2 dùng 42 bài đã chọn tay)
- [x] Tổng hợp `docs/hoidong/KET_QUA_BO_SUNG.md` (bản nháp 21/12, bạn đọc và sửa)

### Quy trình và dự phòng
- [x] Antigravity review (2 vòng, cả ba nhánh) hai nhánh `claude/rq2-analysis-tools` và `claude/rq3-kb` (chạm `app/agents/perception.py`)
- [ ] Bạn quyết định merge (không có merge hay push khi chưa có bạn đồng ý)
- [ ] (Nếu còn thời gian) thêm ca mới hoặc nối `near()` vào luồng: nếu trễ thì dời sang giai đoạn 2

## Nhóm 2: Thuyết trình và slide

- [ ] Slide kiến trúc tổng thể: thành phần, luồng dữ liệu, nơi gọi LLM (góp ý 10)
- [ ] Slide kết quả bổ sung: 4 ca, bán kính, người duyệt thứ hai, E1/E4
- [ ] Slide hạn chế và hướng phát triển (góp ý 1, 4, 7)
- [ ] Slide KB và RQ3, ghi rõ là bản thử nghiệm
- [ ] Câu hỏi dự kiến 11 câu theo 11 góp ý của thầy, kèm câu trả lời (Claude soạn, bạn duyệt) — bản nháp: `CAU_HOI_DU_KIEN_11_GOP_Y.md` (21/12), chờ bạn duyệt
- [ ] Câu trả lời cho phép gộp 62 ca (p riêng của bộ giữ riêng 20 ca là bằng chứng độc lập, 62 ca chỉ bổ trợ) — đã soạn ở câu 6 của `CAU_HOI_DU_KIEN_11_GOP_Y.md`, cần đưa lên slide
- [ ] Nhấn mạnh bộ giữ riêng chỉ chạy một lần (góp ý 6) — đã soạn ở câu 6 của `CAU_HOI_DU_KIEN_11_GOP_Y.md`, cần đưa lên slide
- [ ] Rà lại số liệu trên slide với file kết quả
- [ ] Canva: duyệt 20 slide đã viết lại (chưa lưu), xóa slide mẫu 29 và 30
- [ ] Tập trình bày, đo thời gian

Ghi chú: bạn đã bảo tạm bỏ qua slide ở 23:01. Nhóm này vẫn đặt ở đây để theo dõi, làm sau nhóm kỹ thuật.
