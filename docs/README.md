# RQ1 ở mức luận văn — nhánh `rq1_luanvan_final`

Nhánh này nâng RQ1 từ đồ án MIS lên mức luận văn. Report đồ án MIS đã chốt ngày 11/11/2026 và
không sửa thêm. Mọi thay đổi ở đây chỉ đi vào chương RQ1 của luận văn, viết trong 7–15/12/2026.

Chi tiết từng việc ở [`RQ1_LUANVAN_PLAN.md`](RQ1_LUANVAN_PLAN.md); báo cáo B2+ ở
[`PROGRESS_2026-11-10.md`](PROGRESS_2026-11-10.md).

## Hai tài liệu, hai phiên bản

| | Report đồ án MIS | Chương RQ1 luận văn |
|---|---|---|
| Trạng thái | Chốt 11/11/2026 | Viết 7–15/12/2026 |
| Hệ thống | v2, benchmark ngày 30/10/2026 | Bản đóng băng sau buổi gặp thầy (dự kiến 17–22/11) |
| Baseline | B1, B2, B1+ (ablation) | B1, B2, B2+, B1+ (B2++ nếu thầy yêu cầu) |
| Số liệu | `data/results_rq1_v2_reflector2.csv` (168 dòng) | Chạy lại toàn bộ trên bản đóng băng, cộng held-out |
| Nơi viết | [Doc Claude Docs](https://claude.ai/artifact/JgNiYTXcuEiq1Z46xk8kzz) | Bản sao mới của doc MIS — không sửa lên bản đã nộp |

## Cập nhật 09/12/2026 — nhánh cuối của giai đoạn 1

- **`rq1_luanvan_final` là nhánh cuối cùng của luận văn giai đoạn 1** (sếp chốt 09/12). Đã gộp
  `claude/perception-cache` sau hai lượt review của Antigravity (lượt 1: 3 lỗi trung bình, 4 lỗi thấp;
  sửa ở `367cd2a`, `b0c75c8`; lượt 2: merge được). Test: 113 passed, 2 skipped.
- `app/agents` và `app/services` chỉ khác `rq1-frozen` ở lớp cache Perception, **mặc định tắt**; khi tắt,
  Perception chạy giống hệt bản đóng băng.
- Tag nộp bài (dự kiến `luanvan-2026-12-14`) gắn lên commit cuối của nhánh này khi sếp chốt bản nộp.
- **Pilot RQ2 chưa có số dùng được:** lượt lạnh 08/12 có 11/42 dòng lỗi Gemini 503, lượt k = 0 ngày 09/12
  còn 5/42 (#9, 20, 21, 29, 36). Cache có 37/42. Hai tệp kết quả lỗi (`results_rq2_cold_k2*`,
  `results_rq2b_k0*`) không commit, không báo cáo. Lượt tiếp: k = 0–3 với `--reuse-cache` và tiền tố mới
  (khoảng 9 lượt Gemini, cần sếp duyệt); driver nay tự dừng nếu một lượt có lỗi.

## Cập nhật 07/12/2026 — RQ2 sẵn sàng, chưa chạy

Nhánh `claude/perception-cache` (tách từ `rq1_luanvan_final`), tag `rq2-run` (`21c8c49`), đã push.
Chưa được Antigravity review, chưa merge.

- **Đã có:** cache Perception (`app/services/perception_cache.py`, mặc định tắt nên hành vi như
  `rq1-frozen`), `scripts/run_rq2_ablation.py`, `scripts/analyze_rq2.py`, test (102 passed, 2 skipped).
  Giao thức chốt trước khi chạy: [`RQ2_PROTOCOL.md`](RQ2_PROTOCOL.md).
- **Sếp đã duyệt** khoảng 47 lượt Gemini (tối đa khoảng 53 nếu lượt ping bị lỗi).
- **Đêm 07/12 chưa chạy được:** 4 lần thử (23:10–23:55) đều dừng ở bước ping vì Gemini trả `503
  UNAVAILABLE` ("high demand"). Lỗi do máy chủ Google quá tải, không phải do quota: AI Studio cho thấy
  lượt dùng hôm đó gần 0; đỉnh 299/500 là ngày 01/12 (giờ Mỹ), tức lượt held-out. Chưa ghi tệp kết quả
  hay cache nào. Quyết định: giữ `gemini-3.1-flash-lite`, không đổi mô hình (đổi thì mất phép kiểm tra
  35/42 với RQ1).

**Việc sáng 08/12:**

```bash
git checkout claude/perception-cache          # code giống hệt tag rq2-run; sau tag chỉ thêm docs
docker compose up -d osrm
ls data/results_rq2* .perception_cache_rq2    # phải không có gì
.venv/bin/python -u scripts/run_rq2_ablation.py --scenarios data/scenarios_v2.json --yes
.venv/bin/python scripts/analyze_rq2.py --prefix data/results_rq2 --exclude 7,39   # bản 40 kịch bản
```

Nếu vẫn 503: thử lại sau 20–30 phút. Nếu đến khoảng 10/12 vẫn không chạy được: nộp RQ1, báo trước với
thầy rằng RQ2 sẽ có ở đợt sau. Sau khi có số: viết mục RQ2 vào luận văn, sửa Mục 7.2; Antigravity
review nhánh; sếp quyết định merge vào `rq1_luanvan_final`.

**Kế hoạch RQ2 đầy đủ cho giai đoạn 2:** [`RQ2_LUANVAN_PLAN.md`](RQ2_LUANVAN_PLAN.md). Lượt 08/12 là pilot, chưa đủ lực để kết luận H2.

## Cập nhật 03/12/2026 — RQ1 xong

Hạn nộp: **14/12/2026**. `rq1_luanvan_final` là nhánh chuẩn của RQ1 luận văn: tách từ `rq1_final_project`, đã gộp
`claude/no-quota-prep` và `claude/news-collector`. `rq1_final_project` giữ nguyên bản đồ án MIS đã nộp (`aa3f393`). `app/agents/` và `app/services/` vẫn trùng `rq1-frozen`.

- **Held-out đã chạy một lần** ngày 02/12 trên `rq1-frozen`, đúng giao thức `docs/HELDOUT_PROTOCOL.md`:
  `data/results_rq1_heldout.csv` (100 dòng, 0 lỗi). Proposed 17/20 (85%, KTC 95% 62,1–96,8%), B2+ 11/20,
  B1+ 5/20, B2 1/20, B1 0/20. Kiểm định chính Proposed–B2+: McNemar 6/0, p = 0,031. Gộp 62 kịch bản:
  18/3, p = 0,0015. Phân tích: `scripts/analyze_heldout.py --results data/results_rq1_heldout.csv`.
- **Trần định tuyến held-out (phân tích sau, không đổi hệ thống):** `data/routing_ceiling_heldout_posthoc.json`,
  ring 18/20, chưa giải #12, #15.
- **Chương RQ1 trong [doc luận văn](https://claude.ai/artifact/9WHRRBw7rz1fbL2ZnisLas) đã viết xong:**
  Mục 5.8 held-out, Tóm tắt/Abstract/Chương 5–7 cập nhật, hình 3.4, 3.5, 4.1, 4.2, 4.5 vẽ lại, nguồn
  Chương 2 đã đối chiếu. Còn chờ người dùng: duyệt Lời cam đoan; đọc Sprague, Shim, Li, de Faria qua thư viện.
- **Không làm ở RQ1** (ghi là hạn chế trong luận văn): `temperature > 0`, mô hình thứ hai, cặp đi–đến thật.
- Từ 04/12: RQ2.

## Cập nhật 01/12/2026

Hạn làm việc: trường chưa thông báo; tạm coi đợt 1 kết thúc **10/12/2026**.

- **Đã đóng băng** ở commit `aa3f393`, tag `rq1-frozen` — chính bản đã nộp thầy. Perception chưa sửa
  cho #7, #39; hai ca này (cùng #34) được báo cáo như hạn chế đã biết.
- **Kết quả hiện có là kết quả của bản đóng băng, không cần chạy lại 42 kịch bản** (tiết kiệm ~350
  lượt Gemini). Bằng chứng: (1) từ commit chạy v2 (`3db9f66`) đến `rq1-frozen`, `app/` chỉ đổi
  `single_agent.py` bằng cờ `verify` mặc định tắt (B2 giữ nguyên); (2) chạy lại B1 tất định khớp
  42/42 dòng ở cả `reflector2`, `run2`, `b2plus` (quãng đường, phán quyết, biên) —
  `scripts/verify_frozen_results.py`; (3) trần 38/42 tái tạo đúng. Phần còn có thể khác là Gemini
  (nhiệt độ 0, cùng tên mô hình); kiểm thử nhanh 5 kịch bản (~5 lượt) nếu muốn chắc.
- **Trần định tuyến:** `scripts/routing_ceiling.py` → `data/routing_ceiling_v2.json`: v1 21/42,
  v2 38/42, chưa giải #1, #8, #16, #42 — khớp nhật ký 30/10. Bỏ được chú thích "script chưa có".
- **Held-out dựng xong, chưa chạy:** `data/scenarios_heldout.json`, 20 kịch bản (3 tin thật + 17 tổng
  hợp). Không tên đường nào trùng v2 và không vùng ngập nào chạm vùng v2 (mép gần nhất 134 m). Bản dựng
  đầu có 7/20 vùng chồng lên v2 dưới tên khác nên đã dựng lại trước khi chạy. Hai kịch bản tin thật
  (#1, #3) có tọa độ `needs_review`, đã soát bằng OSRM: nằm đúng đường. Nhóm tổng hợp chủ yếu kiểm
  định tuyến, không kiểm Perception — báo cáo tách hai nhóm. **Giao thức đăng ký trước:**
  `docs/HELDOUT_PROTOCOL.md` (lệnh chạy, ~260 lượt, kiểm định chính; lực kiểm định chỉ 0,22 với 20 kịch bản).
- **Cặp đi–đến thật:** `scripts/build_real_pair_scenarios.py` ghép chuyến thật với sự kiện ngập v2 mà
  tuyến thường đi xuyên qua. Chờ điền `data/real_pairs.json` từ `data/real_pairs_template.json`.
- **Lớp thu thập tin (§2.5):** nhánh `claude/news-collector`, xem `docs/NEWS_COLLECTOR.md` trên nhánh
  đó. Trên 41 bài đã kiểm tay: nhận 41/41 bài, recall tên đường 0,889, precision ≥ 0,728 (số trên
  tập phát triển).
- **Chương 2:** `docs/CHUONG2_DAN_Y.md` — 19 tài liệu đã xác minh nơi xuất bản (5 định tuyến tránh ngập,
  2 TP.HCM, 2 tác tử LLM, 3 giới hạn tự kiểm định, 3 geoparsing, 4 DSS/khoa học thiết kế) cộng bản arXiv
  của Zheng et al. **Trích dẫn "Zheng et al. (2024), IEEE T-ITS" trong đề cương chưa xác minh được** — xem file.

## Sáu khoảng trống và trạng thái

Sắp theo ưu tiên của kế hoạch, không theo thứ tự trong nhận xét gốc. Held-out chạy sau cùng,
trên bản đã đóng băng.

| Ưu tiên | Khoảng trống | Việc làm | Trạng thái | Kế hoạch |
|---|---|---|---|---|
| 1 | B2 có thể là baseline yếu | B2+: B2 có thêm công cụ `check_route_safety` (phép kiểm tra hình học của Reflector) | **Xong 10/11** | §2.1 |
| 2 | Chưa có bộ kiểm tra giữ riêng | 15–20 kịch bản từ 61 điểm ngập và 13 bài báo chưa dùng; chạy **một lần** | **Chạy 02/12**: 17/20 vs B2+ 11/20, p = 0,031 | §2.2 |
| 3 | Tổng quan tài liệu mỏng | Mở rộng Chương 2 | Đang làm — 19 tài liệu đã xác minh | §2.3 |
| 4 | Một LLM, chưa đo `temperature > 0` | 3 lượt `temperature > 0` và một mô hình thứ hai | Không làm ở RQ1 — ghi là hạn chế | §2.4 |
| 5 | Chưa tự động thu thập tin | Lớp lấy tin RSS cho 10 đầu báo | **Xong 01/12**, đã gộp vào nhánh này 03/12 | §2.5 |
| 6 | Cặp điểm đi–đến do dựng | 10–15 cặp đi–đến thật | Script xong; chờ điền cặp | §2.6 |

## Kết quả B2+ (42 kịch bản, chạy 10/11/2026)

| Hệ thống | Né ngập | Recall trích xuất | Lượt LLM / kịch bản |
|---|---|---|---|
| B2 | 4/42 (9,5%) | 0,80 | ~3 |
| B1+ | 12/42 (28,6%) | 0,95 | 1 |
| B2+ | 26/42 (61,9%) | 0,92 | ~8 |
| Proposed | 35/42 (83,3%) | 0,95 | 1 |

- **B2 đúng là baseline yếu.** B2+ hơn B2 ở 22 kịch bản, kém ở 0 (McNemar p = 4,8×10⁻⁷).
- **Proposed hơn B2+ nhưng chưa có ý nghĩa thống kê.** 12/3, p = 0,035, không qua ngưỡng
  Bonferroni α/4 = 0,0125 mà report MIS dùng (thêm B2+ thì thành α/5 = 0,01). Trên 37 kịch bản
  B2+ đọc đủ tin, p = 0,146.
- **Lợi thế vững là đường vòng và chi phí.** Trên 23 kịch bản cả hai cùng giải, trung vị đường
  vòng là 0,68 km (Proposed) so với 2,35 km (B2+); B2+ dài hơn ở 20/23 (sign test p = 4,9×10⁻⁴).
  Proposed gọi LLM 1 lần, B2+ khoảng 8 lần.
- **B2+ giải được 3 kịch bản Proposed không giải được.** #7 và #39: Perception không nhận tên
  địa điểm phi tên đường. #34: có đường vòng sạch 3,95 km nằm ngoài tầm ring search.

Chạy lại (tốn khoảng 350 lượt Gemini; cần OSRM đang chạy):

```bash
docker compose up -d osrm
.venv/bin/python tests/run_rq1_experiment.py --scenarios data/scenarios_v2.json \
    --systems B1_OSRM,B2PLUS_VERIFIER --out data/results_rq1_v2_b2plus.csv
.venv/bin/python scripts/compare_b2plus.py
```

## Viết lại gì khi chuyển report MIS thành chương RQ1

- [ ] Tạo bản sao doc MIS làm doc mới; bản đã nộp giữ nguyên.
- [ ] Thay toàn bộ số liệu Chương 5 bằng kết quả trên bản đóng băng; held-out thành một mục riêng.
- [ ] Viết lại các câu "B2 dùng chung công cụ" ở Mục 2.3, Mục 3.2 (đoạn trước Bảng 3.1 và chuỗi
      so sánh) và Mục 4.6; thêm B2+ vào Bảng 3.1. Gạch đầu dòng "B2 không có bước kiểm định
      hình học" ở Mục 6.4 của report MIS được B2+ trả lời, nên chuyển từ giới hạn sang kết quả.
- [ ] Chốt với thầy B2+ là baseline chính hay phân tích phụ. Nếu là baseline chính thì H1 với
      B2+ hiện chưa đạt (p = 0,035); lập luận phải dựa trên đường vòng và chi phí LLM, hoặc cần
      thêm kịch bản để đủ lực kiểm định.
- [ ] Viết lại câu kết luận "Perception chuyên trách nâng recall từ 0,80 lên 0,95": B2+ đạt 0,92
      mà không có tác tử Perception riêng, nên phần lớn mức tăng có thể đến từ việc buộc tác tử
      đọc hết tin chứ không hẳn từ việc tách vai.
- [ ] Đóng góp (Tóm tắt, Mục 1.6, Kết luận): giữ ý "kiểm định bằng hình học thay vì bằng LLM",
      chuyển trọng tâm sang "tách việc kiểm tra và sửa lộ trình ra khỏi LLM".
- [x] Trần 38/42 ở Mục 5.4: viết lại `routing_ceiling.py`, commit, chạy lại, rồi bỏ chú thích
      "script chưa có trong mã nguồn".
- [ ] Mục 6.3–6.4: giới hạn nào đã lấp (held-out, `temperature > 0`, mô hình thứ hai, cặp điểm
      thật, thu thập tin) thì chuyển thành kết quả; giới hạn còn lại giữ nguyên.
- [ ] Chương 2: tổng quan tài liệu mở rộng (ưu tiên 3).

## Mốc thời gian

| Thời gian | Việc |
|---|---|
| ~16–17/11 | Gặp thầy: chốt §2.5, mô hình thứ hai, B2++, mức yêu cầu cho §2.6 |
| 17–22/11 | Sửa hệ thống (Perception cho #7, #39; cache Perception), chạy lại 42 kịch bản, **đóng băng** |
| 23–29/11 | RQ2 trên bản đóng băng; lớp thu thập tin; dựng (chưa chạy) held-out |
| 30/11–6/12 | Held-out chạy một lần; `temperature > 0`; mô hình thứ hai |
| 7–15/12 | Viết chương RQ1 và dự phòng cho vòng sửa của thầy |

Đến 15/12/2026: RQ1 hoàn chỉnh, RQ2 đạt 70–80% (định nghĩa cụ thể ở §5 của kế hoạch).

## Tệp trên nhánh này

| Tệp | Nội dung |
|---|---|
| `docs/RQ1_LUANVAN_PLAN.md` | Kế hoạch chi tiết sáu khoảng trống, thứ tự thực hiện, RQ2 |
| `docs/PROGRESS_2026-11-10.md` | Báo cáo B2+: thiết kế, kết quả, câu trả lời khi bảo vệ |
| `app/agents/single_agent.py` | B2 và B2+ (`verify=True`) |
| `tests/run_rq1_experiment.py` | Hệ `B2PLUS_VERIFIER`, chỉ chạy khi gọi tên qua `--systems` |
| `tests/test_single_agent.py` | Kiểm thử B2 và B2+ |
| `scripts/compare_b2plus.py` | So sánh B2+ với B2, B1+, Proposed |
| `data/results_rq1_v2_b2plus.csv`, `..._summary.json` | Kết quả B2+ |
