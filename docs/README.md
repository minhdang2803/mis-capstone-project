# Tài liệu kỹ thuật — nhánh `claude/ai-eng-study`

Nhánh này dùng để **học AI Application Engineering** từ một hệ thống thật: backend đa tác tử đọc tin
ngập lụt tiếng Việt, đổi thành vùng nguy hiểm trên bản đồ, tìm đường tránh bằng OSRM, rồi kiểm tra lộ
trình bằng hình học. Nhánh chỉ giữ code, dữ liệu, kết quả đo và tài liệu kỹ thuật; phần hành chính của
luận văn (slide, kế hoạch, nhật ký, câu hỏi hội đồng) đã bỏ. Toàn bộ lịch sử vẫn nằm trong git.

Nhánh gộp mọi nhánh làm việc tới ngày 29/12/2026: RQ1 (hệ thống chính), RQ2 (số vòng phản tư),
RQ3 (knowledge base có hạn dùng), lớp thu thập tin và bộ kịch bản mở rộng. Một số phần là **thử
nghiệm, bật bằng cờ, mặc định tắt** (cache Perception, knowledge base); tài liệu ghi rõ chỗ nào.

## Đọc theo thứ tự

| # | Tệp | Học được gì |
|---|---|---|
| 1 | [`01_KIEN_TRUC.md`](01_KIEN_TRUC.md) | Hệ thống gồm những phần nào, dữ liệu chảy ra sao, đọc code từ đâu |
| 2 | [`02_KY_THUAT_AI.md`](02_KY_THUAT_AI.md) | 14 kỹ thuật AI engineering dùng trong repo: mỗi kỹ thuật giải quyết vấn đề gì, nằm ở đâu, đánh đổi gì |
| 3 | [`03_DANH_GIA_VA_SO_LIEU.md`](03_DANH_GIA_VA_SO_LIEU.md) | Cách đánh giá một hệ LLM cho trung thực, và mọi con số chính kèm tệp gốc |
| 4 | [`04_DU_LIEU.md`](04_DU_LIEU.md) | Các bộ dữ liệu, lược đồ, nguồn gốc, chất lượng |
| 5 | [`05_BAI_TAP.md`](05_BAI_TAP.md) | Bài tập tự làm và câu hỏi phỏng vấn rút từ chính hệ thống này |

## Tài liệu thí nghiệm gốc (`thi_nghiem/`)

Viết trong lúc làm, có ngày tháng; số liệu trong đó là bản gốc. Khi lệch với các tệp `01`–`05`, tệp
gốc kèm dữ liệu thô trong `data/` là chuẩn.

| Tệp | Nội dung |
|---|---|
| `HELDOUT_PROTOCOL.md` | Giao thức đăng ký trước cho bộ giữ riêng (chạy đúng một lần) |
| `RQ2_PROTOCOL.md` | Giao thức thí nghiệm số vòng phản tư 0–3 |
| `RQ3_KB_DESIGN.md`, `RQ3_PRELIM_2026-12-14.md`, `RQ3_E2_REPLAY_2026-12-15.md` | Thiết kế và kết quả knowledge base |
| `NEWS_COLLECTOR.md` | Lớp thu thập tin RSS bằng luật, không dùng LLM |
| `HALLUCINATION.md` | Đo hallucination trực tiếp trên đầu ra của Gemini |
| `DO_NHAY_BAN_KINH.md` | Độ nhạy của kết quả theo bán kính vùng ngập |
| `CA_DINH_TUYEN_THAT_BAI.md`, `BAN_DO_4_CA.html` | Phân tích 4 ca định tuyến thất bại, kèm bản đồ |
| `SU_CO_KHAC_VA_DUONG_MOT_CHIEU.md` | Tầng định tuyến với sự cố ngoài ngập và đường một chiều |
| `DUYET_NHAN_BANG_AI.md` | Kiểm tra chéo nhãn dữ liệu bằng một phiên AI đọc mù |
| `LUC_KIEM_DINH_CO_MAU.md` | Lực kiểm định và cỡ mẫu cần thiết |
| `TIEU_CHI_KICH_BAN_MO_RONG.md`, `kich_ban_mo_rong/` | Tiêu chí và quy trình dựng 265 kịch bản mở rộng |

Khác: `demo/` (bản đồ Leaflet của 42 kịch bản), `hinh/` (hình Reflector v1/v2, bản đồ 4 ca),
`review/` (phiếu duyệt nhãn cho người thứ hai).

## Chạy nhanh

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt pytest
.venv/bin/python -m pytest -q          # offline, OSRM và Gemini đều được mock: 198 passed, 2 skipped
```

Chạy hệ thống thật cần OSRM (Docker) và khóa Gemini: xem `README.md` ở thư mục gốc.
