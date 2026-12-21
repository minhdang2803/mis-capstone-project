# Phiếu giao việc review cho Antigravity (15/12/2026)

Cấu hình đã chọn: model **neon**, mức suy luận **xhigh**. Chỉ review, không sửa code, không push, không merge, không xóa nhánh, không gọi Gemini, không chạy lại held-out. Tác giả không tự review; bạn (Lê Minh Đăng) là người quyết định merge.

## Bối cảnh
Luận văn RQ1 đã nộp 14/12/2026 (kết quả đóng băng ở tag `rq1-frozen`, commit `aa3f393`). Hội đồng 28/12/2026. Hai nhánh dưới đây chỉ thêm công cụ phân tích và một knowledge base thử nghiệm; mục tiêu review là chắc chắn chúng **không làm đổi hành vi RQ1 đã đóng băng** và các con số báo cáo đúng với mã.

## Nhánh 1: `claude/rq2-analysis-tools` (so với `rq1_luanvan_final`, 9 commit, chỉ thêm tệp (cộng `requirements.txt`), không đụng `app/`; đã push, `9914102`)
Commit: `55c483b`, `bf1ec69`, `ecf3011`, `a72c536`.
Kiểm tra:
1. `scripts/rq2_stats.py` (tương đương, Holm, Cochran's Q) và `scripts/rq2_power.py`, `scripts/rq_sample_size.py`: công thức McNemar chính xác hai phía, lực kiểm định; so với `tests/test_rq2_stats.py`. Bảng lực trong luận văn: tại tỷ lệ quan sát (0,286/0,071) n=100 cho 0,95; n=140 cho 0,99.
2. `scripts/make_review_sample.py`, `scripts/score_review.py`: mẫu 12 ca có hạt giống, phân tầng; tính độ đồng thuận. Kiểm tra phiếu mù (bộ mới `docs/review/review_20261215_step1_blind.csv`, `_step2_verify.csv`; bộ cũ `review_20261214_*` đã lộ đáp án qua cột origin/destination và không được gửi) không lộ đáp án; tệp `ANSWER_KEY_author_only.csv` nằm cùng nhánh, chỉ người tác giả giữ, **không gửi cho người duyệt thứ hai**.
3. `docs/RQ3_KB_DESIGN.md`: các điều kiện C0-C2 và thí nghiệm E1-E5 có nhất quán với mã ở nhánh 2 không.

## Nhánh 2: `claude/rq3-kb` (so với `rq1_luanvan_final`; đã push, origin và local cùng ở `58eba0c`)
Commit: `d0cc2b0`, `1df994a`, `9559845`, `5a08409`, `45c04d9` (sửa bộ trích xuất), `f384f99` (merge cục bộ `claude/rq3-kb-extractor`), `b9e38cf`, `a4ce45e` (dữ liệu c2/c3), `a14e907`, `6683131`, `f385cae` (báo cáo sơ bộ), `6129005` (`fold_key` cắt tiền tố trước khi bỏ dấu), `8b5378e` (dữ liệu c4 sau bản sửa `fold_key`: giống c3 từng ca), `58eba0c` (các sửa KB còn lại, xem mục "Đã sửa"; dữ liệu c5 và E1b c5).
Phần **bắt buộc** soi kỹ vì chạm `app/`:
1. `app/agents/perception.py` (+13): khối `if settings.KB_ENABLED:` chạy trước Gemini. Xác nhận khi `KB_ENABLED` tắt (mặc định) thì đường chạy y hệt bản đóng băng, kể cả `perception_source`, `strict`, bộ nhớ đệm và thứ tự log. Đây là thay đổi trong `app/agents/` sau khi đóng băng, cần được chấp thuận rõ ràng.
2. `app/core/settings.py` (+8): các biến `KB_*` mặc định; không đổi biến cũ.
3. `app/ingestion/news_collector.py`: `find_streets(..., flood_only=True)` mặc định giữ nguyên hành vi bộ thu thập tin. Kiểm tra mọi nơi gọi.
4. `app/services/knowledge_base.py` (mới, 312 dòng): điều kiện trúng (mọi đường trong tin phải có mục còn hạn và đã duyệt), TTL, trạng thái duyệt, chặn khi nạp (`kb_build.py` lưu 71/72, chặn #7), xử lý múi giờ, ghi tệp.
5. Bản sửa `45c04d9`: đọc mọi câu, gỡ danh sách "đường như: A, B (quận X)". Câu hỏi riêng: bản sửa có làm hỏng ca nào đã trúng ở c2 không, và có làm tăng trúng sai (hit nhầm KB trong khi tin có đường không có trong KB) không. Kết quả báo: c2 trúng 28/42, c3 trúng 36/42, cùng an toàn 35/42.
6. `scripts/kb_build.py`, `scripts/run_rq3_kb.py`, `scripts/analyze_cached_extractions.py` và `tests/test_knowledge_base.py`.

Cảnh báo trung thực cần giữ trong mọi nhận xét: E4 mang tính vòng tròn (KB nạp từ chính cache của 42 ca); độ trễ c2/c3 đo khi cache ấm, chưa có lời gọi Gemini thật; E1b leave-one-event-out là 14/42.

## Nhánh 3: `claude/rq3-e2-replay` (so với `claude/rq3-kb`; commit mới nhất `405b684`, đã push; đã merge cục bộ `claude/rq3-kb` (`a1886c0`) nên có bản sửa `fold_key`; các commit gồm `8919a2c`, `156cdd8`, `16beef7` thêm bài N42, `9020594` cập nhật báo cáo, `fd89e25` gộp mỗi đường một lần và chạy lại từ cache, `d1e3f0c` test cho nửa thứ hai, `405b684` chạy lại sau merge; không đụng `app/`)
Lưu ý: bản mới có 42 bài (N42 thêm sau, 1 lượt Gemini, đã được đồng ý). Tổng 17 lượt Gemini. Excerpt của N42 chưa có người đối chiếu nguyên văn.
Kiểm tra `scripts/run_rq3_e2_replay.py` và `tests/test_rq3_e2_replay.py`: định nghĩa "vùng cũ" (khác `event_group` và đường không thuộc bài), "bỏ sót nêu đích danh", TTL áp đồng nhất ghi đè TTL theo nguyên nhân, trần Gemini (`--max-calls`, mặc định 45; lần chạy 41 bài đặt 16, lần chạy N42 đặt 1) và chế độ chạy khô (mặc định, không có cờ `--dry-run`; phải thêm `--execute` mới gọi Gemini), từ chối ghi đè. Đối chiếu bảng trong `docs/RQ3_E2_REPLAY_2026-12-15.md` (bản 42 bài) với **`data/results_rq3_e2_n42_dedup_fold_20261216.json`** (bản chính, chạy sau khi merge `fold_key`; kết quả giống hệt `data/results_rq3_e2_n42_dedup_20261215.json`; 0 lượt Gemini, chạy lại từ cache sau khi gộp trùng; hai tệp cũ giữ nguyên để so: `data/results_rq3_e2_n42_20261215.json` còn đếm trùng, `data/results_rq3_e2_20261215.json` là lần chạy 41 bài; số bản chính: C2 không hạn 41/42 truy vấn có vùng cũ, trung bình 25,5 (bản đếm trùng ghi 37,5); C2 TTL ≤72 giờ: 0 vùng cũ, 0/42 lần trúng; bỏ sót nêu đích danh 4/82; mục cũ 10/42). Hỏi riêng: có chỗ nào kết quả "0" là do lỗi đo thay vì do dữ liệu không.

## Đã sửa sau vòng review đầu (15/12/2026), hãy kiểm xem bản sửa đúng chưa
- Phiếu mù lộ đáp án (nhánh 1, `d55a23a`): bỏ cột origin/destination, xuất bộ `review_20261215_*`, `score_review.py` đọc cột theo tên và cắt tiền tố trước khi bỏ dấu.
- `fold_key` làm hỏng họ "Dương" (nhánh 2, `6129005`), kèm test; chạy lại E1/E4 thành c4, kết quả giống c3.
- E2 đếm trùng đường (nhánh 3, `fd89e25`): `_newest_per_street`, bản chạy lại `n42_dedup`; thêm test cho việc bỏ mục KB trùng với đường bài đã trích (`d1e3f0c`, đã kiểm test đỏ khi tắt bản sửa); chạy lại sau merge `fold_key` (`405b684`): kết quả giống hệt.
- Công thức Newcombe thiếu −n/2 (nhánh 1, `e63a102`): đã kiểm lỗi có thật (bảng 15/0/0/15 cho khoảng [0, 0]; độ phủ n=40, b=c=0,1 là 92,9% so với 96,2% sau sửa) và sửa trong `rq2_stats.py` kèm test. Cận cỡ mẫu tối thiểu cho tương đương (né 83%): δ = 5 điểm từ 33 lên 47, δ = 10 điểm từ 15 lên 22. Môi trường thiếu `scipy` nên chỉ chạy được 6 test liên quan (bằng `scipy` giả); 3 test dùng `binom`/`chi2` thật chưa chạy.
- `scipy` (nhánh 1, `7700b28`): đã khai báo `scipy>=1.14.1` trong `requirements.txt` và cài vào `.venv`; toàn bộ `pytest` nhánh 1 xanh bằng `scipy` thật (131 passed, 2 skipped). McNemar khớp số đã công bố (p = 0,03516 và 0,03125), lực kiểm định 0,217 / 0,952 / 0,992 ở n = 20 / 100 / 140.
- `score_review.fold()` chuẩn hóa NFC (nhánh 1, `95a66a7`); dòng `Usage:` trỏ bộ `review_20261215` (`9914102`).
- Nhánh 2, `58eba0c`: `radius_m = 0` bị từ chối (chỉ giá trị thiếu nhận 350); `now` không múi giờ đọc là UTC; `_load()` bỏ dòng sai ngày, số hoặc trạng thái; `get_kb()` tự nạp lại khi tệp đổi; mã đường 2 ký tự (như "D2") chỉ giữ khi tra KB (`flood_only=False`), hành vi mặc định của bộ thu thập tin không đổi; test cache tìm `.perception_cache_rq2` ở cả thư mục chính. Chạy lại offline (0 lượt Gemini): c5 giống c4 từng ca (trúng 36/42, an toàn 35/42), ca #26 giờ trích đủ "D2"; E1b c5: leave-one-event-out 17/42, cận trên 33/42.
- Số "52 đường" đã sửa thành 51 (nhánh 3).
- **Chưa sửa (cố ý, cần ý kiến của bạn):** liên từ "hay" và mẫu "đường ở khu vực … như A, B" ở `news_collector.py` (đổi hành vi bộ thu thập tin đang chạy cron; chỉ làm sai 2/10 lần "trúng KB" ở C2 không hạn của E2, không đổi số E1/E4); `RQ3_KB_DESIGN.md` còn lệch mã (E3 dùng `near()`, tên lần chạy c2 đến c5, E2 42 bài); độ phân giải ngày của E2 và thứ tự N09/N41; các ghi chú nhỏ (`make_real_perceive` không `try/finally`, `write_new` kiểm từng tệp, docstring `extended()`, `needed()` in `None`).

## Con số cần đối chiếu với tệp kết quả
- RQ1: 42 ca, Proposed 35 (83,3%), B2+ 26, B1+ 12, B2 4, B1 0; McNemar vs B2+: 12/3, p=0,035. Held-out 20 ca: Proposed 17, B2+ 11, 6/0, p=0,031.
- RQ3 thử nghiệm: `data/results_rq3_c2_20261215.csv`, `_c3_`, `_c4_` và `data/results_rq3_c5_20261216.csv` (c4 và c5 giống c3 về số trúng và an toàn từng ca).

## Cách trả kết quả
Mỗi phát hiện: tệp:dòng, mức (chặn merge / nên sửa / ghi chú), vì sao, đề xuất sửa. Cuối cùng một dòng kết luận cho từng nhánh: nên merge / chưa nên merge, kèm điều kiện. Không sửa gì thay tác giả.

## Sau vòng 2 (21/12/2026, chưa review)
- Nhánh 1 (`fa393df`): gỡ bộ phiếu `review_20261214_*` (`bc20d20`); `score_review.py` đọc câu trả lời tiếng Việt, CSV dấu chấm phẩy, mã "42.0", "và" giữa tên đường, in từng ca (`1e6f6bc`); `make_review_sample.py` kiểm cả ba tệp trước khi ghi, `mcnemar_power` từ chối xác suất âm, `rq_sample_size.py` in ">600", docstring `extended()`, và `RQ3_KB_DESIGN.md` thêm mục 0 ghi năm điểm khác thiết kế (`fa393df`).
- Nhánh 2 (`2fd1586`): chỉ sửa tài liệu `RQ3_PRELIM` (tham chiếu commit E2).
- Nhánh hội đồng: `scripts/detour_search_4cases.py` + test (tìm vòng 3 km cho #1, #8, #16, #42; chỉ OSRM, không dùng `app/`).

