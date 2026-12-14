# Giao việc cho Claude Code: E2 (phát lại 41 bài có ngày đăng)

Dán nguyên mục "Lời nhắn" vào Claude Code, chạy ở máy nhà, thư mục `/Users/minhdang2803/Documents/final_capstone_project`.

## Lời nhắn

Đọc `AGENTS.md` (Luật bảo vệ dự án) và `docs/RQ3_KB_DESIGN.md` (mục 5, dòng E2) trước. Việc: viết và chạy thí nghiệm E2 cho RQ3, **không đổi `app/`**.

**Nhánh:** tạo `claude/rq3-e2-replay` từ nhánh `claude/rq3-kb` **local** (đã có bản sửa bộ trích xuất `45c04d9`). Dùng worktree mới trong `.worktrees/`. Không push, không merge, không xóa nhánh. Không đụng held-out. Không sửa hay ghi đè tệp kết quả cũ; đầu ra dùng `--out` mới và script phải từ chối ghi đè.

**Dữ liệu:** `data/news_candidates.json` (41 bài, có `event_date`, `published_date`, `excerpt`, `streets`, `flood_type`, `event_group`). Lưu ý: 41 bài trải từ 2011 đến 2026, nên hầu hết các sự kiện cách nhau nhiều năm; chỉ các bài cùng `event_group` hoặc cùng ngày mới nằm trong cùng TTL. Báo con số này trong kết quả (bao nhiêu cặp bài nằm trong 6 h, 12 h, 24 h), vì nó quyết định thí nghiệm có nói được gì.

**Giao thức (đã chốt, đừng đổi nếu không báo lại):**
1. Sắp 41 bài theo thời gian đăng (`published_date`, hòa thì `id`). Mỗi bài là một truy vấn tại thời điểm đó. Văn bản đầu vào là `excerpt`.
2. Perception (Gemini, cấu hình RQ1, nhiệt độ 0) chạy trên từng `excerpt`. Dùng bộ nhớ đệm riêng `PERCEPTION_CACHE_DIR=.perception_cache_e2` để chạy lại không tốn lượt. Geocoding như RQ1.
3. Tại mỗi truy vấn i, tập vùng tránh của từng điều kiện:
   - **C0/C1:** chỉ các vùng trích từ chính bài i.
   - **C2 (KB, có hạn):** vùng của chính bài i cộng mọi mục của các bài trước đã được duyệt (nạp qua `kb_build`/module KB hiện có) mà `expires_at` còn sau thời điểm bài i. Chạy ba mức TTL: 6 h, 12 h (mặc định của dự án) và 72 h làm độ nhạy.
   - **C2-không-hạn:** như C2 nhưng không bao giờ hết hạn.
   - **Gazetteer tĩnh:** toàn bộ 118 điểm của gazetteer, luôn bật.
4. Số đo mỗi điều kiện, trên cả 41 truy vấn: (a) **vùng cũ** = vùng nằm trong tập tránh nhưng đến từ một sự kiện khác (khác `event_group`) và không hề thuộc bài i; báo số truy vấn có ≥ 1 vùng cũ và trung bình số vùng cũ mỗi truy vấn; (b) **bỏ sót** = đường trong bài i mà tập tránh không có; (c) với C2, số lần trúng KB so với số lần phải gọi Gemini.
5. Không định tuyến, không tính km đi vòng: các bài không có cặp điểm đi-đến, nên E2 ở mức tập vùng tránh. Ghi rõ giới hạn này trong báo cáo.

**Gemini, bắt buộc theo AGENTS.md:** viết script và test offline (Perception giả) trước. Sau đó chạy `--dry-run` để in **số lượt Gemini chính xác sẽ tốn** (bài chưa có trong bộ nhớ đệm), rồi **dừng và chờ tôi gõ "đồng ý" trong cuộc trò chuyện này**. Chỉ khi tôi đồng ý mới chạy thật, trần cứng 45 lượt, dừng ngay nếu vượt trần hoặc hết quota. Không thử lại vòng vo để lách trần.

**Đầu ra:** `data/results_rq3_e2_20261215.json` (từng truy vấn, từng điều kiện) và `docs/RQ3_E2_REPLAY_2026-12-15.md` ngắn: mục đích, giao thức, bảng số, và **giới hạn nói thẳng** (sự kiện cách nhau nhiều năm nên hết hạn gần như hiển nhiên; `posted_at` thay thời điểm ngập thật; TTL là giả định; 41 bài chỉ để mô tả, không kiểm định; không có định tuyến; các tin chưa được người duyệt thật). Thêm test cho script. Chạy cả bộ test. Commit trên nhánh với thông điệp rõ ràng, không bao giờ commit `.env`. Báo lại: số lượt Gemini đã dùng, đường dẫn tệp, tên commit. Antigravity sẽ review, không tự review.
