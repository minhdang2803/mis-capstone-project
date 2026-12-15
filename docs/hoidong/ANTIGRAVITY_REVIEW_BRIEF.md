# Phiếu giao việc review cho Antigravity (15/12/2026)

Cấu hình đã chọn: model **neon**, mức suy luận **xhigh**. Chỉ review, không sửa code, không push, không merge, không xóa nhánh, không gọi Gemini, không chạy lại held-out. Tác giả không tự review; bạn (Lê Minh Đăng) là người quyết định merge.

## Bối cảnh
Luận văn RQ1 đã nộp 14/12/2026 (kết quả đóng băng ở tag `rq1-frozen`, commit `aa3f393`). Hội đồng 28/12/2026. Hai nhánh dưới đây chỉ thêm công cụ phân tích và một knowledge base thử nghiệm; mục tiêu review là chắc chắn chúng **không làm đổi hành vi RQ1 đã đóng băng** và các con số báo cáo đúng với mã.

## Nhánh 1: `claude/rq2-analysis-tools` (so với `rq1_luanvan_final`, 4 commit, chỉ thêm tệp, không đụng `app/`)
Commit: `55c483b`, `bf1ec69`, `ecf3011`, `a72c536`.
Kiểm tra:
1. `scripts/rq2_stats.py` (tương đương, Holm, Cochran's Q) và `scripts/rq2_power.py`, `scripts/rq_sample_size.py`: công thức McNemar chính xác hai phía, lực kiểm định; so với `tests/test_rq2_stats.py`. Bảng lực trong luận văn: tại tỷ lệ quan sát (0,286/0,071) n=100 cho 0,95; n=140 cho 0,99.
2. `scripts/make_review_sample.py`, `scripts/score_review.py`: mẫu 12 ca có hạt giống, phân tầng; tính độ đồng thuận. Kiểm tra phiếu mù (`docs/review/review_20261214_step1_blind.csv`, `_step2_verify.csv`) không lộ đáp án; tệp `ANSWER_KEY_author_only.csv` nằm cùng nhánh, chỉ người tác giả giữ, **không gửi cho người duyệt thứ hai**.
3. `docs/RQ3_KB_DESIGN.md`: các điều kiện C0-C2 và thí nghiệm E1-E5 có nhất quán với mã ở nhánh 2 không.

## Nhánh 2: `claude/rq3-kb` (so với `rq1_luanvan_final`; local đi trước origin: origin ở `5a08409`, local ở `a4ce45e`)
Commit: `d0cc2b0`, `1df994a`, `9559845`, `5a08409`, `45c04d9` (sửa bộ trích xuất), `f384f99` (merge cục bộ `claude/rq3-kb-extractor`), `b9e38cf`, `a4ce45e` (dữ liệu c2/c3).
Phần **bắt buộc** soi kỹ vì chạm `app/`:
1. `app/agents/perception.py` (+13): khối `if settings.KB_ENABLED:` chạy trước Gemini. Xác nhận khi `KB_ENABLED` tắt (mặc định) thì đường chạy y hệt bản đóng băng, kể cả `perception_source`, `strict`, bộ nhớ đệm và thứ tự log. Đây là thay đổi trong `app/agents/` sau khi đóng băng, cần được chấp thuận rõ ràng.
2. `app/core/settings.py` (+8): các biến `KB_*` mặc định; không đổi biến cũ.
3. `app/ingestion/news_collector.py`: `find_streets(..., flood_only=True)` mặc định giữ nguyên hành vi bộ thu thập tin. Kiểm tra mọi nơi gọi.
4. `app/services/knowledge_base.py` (mới, 312 dòng): điều kiện trúng (mọi đường trong tin phải có mục còn hạn và đã duyệt), TTL, trạng thái duyệt, chặn khi nạp (`kb_build.py` lưu 71/72, chặn #7), xử lý múi giờ, ghi tệp.
5. Bản sửa `45c04d9`: đọc mọi câu, gỡ danh sách "đường như: A, B (quận X)". Câu hỏi riêng: bản sửa có làm hỏng ca nào đã trúng ở c2 không, và có làm tăng trúng sai (hit nhầm KB trong khi tin có đường không có trong KB) không. Kết quả báo: c2 trúng 28/42, c3 trúng 36/42, cùng an toàn 35/42.
6. `scripts/kb_build.py`, `scripts/run_rq3_kb.py`, `scripts/analyze_cached_extractions.py` và `tests/test_knowledge_base.py`.

Cảnh báo trung thực cần giữ trong mọi nhận xét: E4 mang tính vòng tròn (KB nạp từ chính cache của 42 ca); độ trễ c2/c3 đo khi cache ấm, chưa có lời gọi Gemini thật; E1b leave-one-event-out là 14/42.

## Nhánh 3: `claude/rq3-e2-replay` (so với `claude/rq3-kb`; commit mới nhất `9020594`; các commit gồm `8919a2c`, `156cdd8`, `16beef7` thêm bài N42, `9020594` cập nhật báo cáo; không đụng `app/`)
Lưu ý: bản mới có 42 bài (N42 thêm sau, 1 lượt Gemini, đã được đồng ý). Tổng 17 lượt Gemini. Excerpt của N42 chưa có người đối chiếu nguyên văn.
Kiểm tra `scripts/run_rq3_e2_replay.py` và `tests/test_rq3_e2_replay.py`: định nghĩa "vùng cũ" (khác `event_group` và đường không thuộc bài), "bỏ sót nêu đích danh", TTL áp đồng nhất ghi đè TTL theo nguyên nhân, trần Gemini (`--max-calls`, mặc định 45; lần chạy 41 bài đặt 16, lần chạy N42 đặt 1) và chế độ chạy khô (mặc định, không có cờ `--dry-run`; phải thêm `--execute` mới gọi Gemini), từ chối ghi đè. Đối chiếu bảng trong `docs/RQ3_E2_REPLAY_2026-12-15.md` (bản 42 bài) với `data/results_rq3_e2_n42_20261215.json` (bản 42 bài; tệp `data/results_rq3_e2_20261215.json` là lần chạy 41 bài đầu tiên, giữ nguyên để so; số 42 bài: C2 không hạn 41/42 truy vấn có vùng cũ, trung bình 37,5; C2 TTL ≤72 giờ: 0 vùng cũ, 0/42 lần trúng; bỏ sót nêu đích danh 4/82; mục cũ 10/42). Hỏi riêng: có chỗ nào kết quả "0" là do lỗi đo thay vì do dữ liệu không.

## Con số cần đối chiếu với tệp kết quả
- RQ1: 42 ca, Proposed 35 (83,3%), B2+ 26, B1+ 12, B2 4, B1 0; McNemar vs B2+: 12/3, p=0,035. Held-out 20 ca: Proposed 17, B2+ 11, 6/0, p=0,031.
- RQ3 thử nghiệm: `data/results_rq3_c2_20261215.csv` và `_c3_`.

## Cách trả kết quả
Mỗi phát hiện: tệp:dòng, mức (chặn merge / nên sửa / ghi chú), vì sao, đề xuất sửa. Cuối cùng một dòng kết luận cho từng nhánh: nên merge / chưa nên merge, kèm điều kiện. Không sửa gì thay tác giả.
