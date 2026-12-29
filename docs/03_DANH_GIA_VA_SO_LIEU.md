# 03 · Đánh giá và số liệu

Phần này quan trọng nhất cho người học: phần lớn hệ LLM thất bại không phải vì code mà vì **đo sai rồi
tin vào số đo**. Mọi con số dưới đây có tệp gốc trong `data/`; mô hình `gemini-3.1-flash-lite`,
`temperature=0`, OSRM chạy cục bộ, 1 lượt chạy mỗi hệ trừ khi ghi khác.

## 1. Nguyên tắc đo đã áp dụng

| Nguyên tắc | Cách làm trong repo |
|---|---|
| Một trọng tài chung | Mọi hệ chấm theo `ground_truth_hazards` của kịch bản (`app/services/evaluation.py`), **không bao giờ** theo vùng mà chính hệ đó tự đọc ra |
| Kịch bản phải phân biệt được | `scripts/validate_scenarios.py`: loại ca không thắng được (điểm đi/đến nằm trong vùng) và ca OSRM thuần đã né sẵn |
| Tách oracle khỏi đầu-cuối | Trần định tuyến (đưa ground truth vào hệ) chỉ dùng để chọn thuật toán; tỷ lệ báo cáo lấy từ benchmark đầu-cuối |
| Chốt tham số trước | 16 hướng × 4 vòng của ring search chốt trước benchmark, không chỉnh theo 42 ca |
| Đăng ký trước | `thi_nghiem/HELDOUT_PROTOCOL.md`, `thi_nghiem/RQ2_PROTOCOL.md`: viết lệnh chạy, kiểm định, cách đọc **trước khi có kết quả** |
| Bộ giữ riêng chạy một lần | 20 kịch bản không trùng tên đường, mép vùng gần nhất cách bộ chính 134 m; chạy 02/12/2026 trên hệ đã đóng băng, không chỉnh hệ sau đó |
| Kiểm định cặp | Cùng kịch bản cho mọi hệ → McNemar chính xác (chỉ đếm ca bất đồng), không so hai tỷ lệ độc lập |
| Báo cáo lực kiểm định | Với 20 ca, lực chỉ 0,22: "không có ý nghĩa" là kết quả dễ xảy ra nhất kể cả khi hệ thật sự tốt hơn |
| Lỗi hạ tầng không phải kết quả | Lượt có dòng lỗi (503) thì chạy lại, không báo cáo |
| Không ghi đè kết quả | Mỗi lần chạy ghi tệp mới bằng `--out` |

## 2. RQ1: hệ đề xuất so với baseline

### Bộ chính 42 kịch bản

Nguồn: `data/results_rq1_v2_reflector2_summary.json` (B1, B2, B1+, Proposed),
`data/results_rq1_v2_b2plus_summary.json` (B2+).

| Hệ | Né ngập | Recall trích xuất | Precision | Độ trễ TB | p95 | % dưới 3,5 s | Lượt LLM/ca |
|---|---|---|---|---|---|---|---|
| B1 OSRM | 0/42 (0%) | – | – | 6 ms | 8 ms | 100% | 0 |
| B2 single-agent | 4/42 (9,5%) | 0,80 | 0,97 | 18,3 s | 47,9 s | 19,0% | ~3 |
| B1+ (Perception + tuyến thay thế) | 12/42 (28,6%) | 0,95 | 0,92 | 5,9 s | 23,9 s | 73,8% | 1 |
| B2+ (B2 + tool kiểm tra) | 26/42 (61,9%) | 0,92 | 0,98 | 21,7 s | 62,3 s | 4,8% | ~8 |
| **Proposed** | **35/42 (83,3%)** | 0,95 | 0,92 | 5,6 s | 15,1 s | 59,5% | 1 |

Độ trễ trung vị của Proposed là 2,0 s; mục tiêu 3,5 s **chưa đạt** ở p95 và gần như toàn bộ thời gian
là Gemini (phần định tuyến v2 có p95 0,7 s).

Đọc đúng:

- **B2 là baseline yếu**: B2+ hơn B2 ở 22 ca, kém 0 (McNemar p = 4,8×10⁻⁷). Nếu chỉ so với B2, kết
  luận "đa tác tử tốt hơn" sẽ bị thổi phồng.
- **Proposed so với B2+**: 12 ca chỉ Proposed thắng, 3 ca chỉ B2+ thắng, p = 0,035 — chưa qua ngưỡng
  Bonferroni. Lợi thế vững là **đường vòng**: trên 23 ca cả hai cùng giải, trung vị 0,68 km so với
  2,35 km, B2+ dài hơn ở 20/23 (sign test p = 4,9×10⁻⁴); và **chi phí**: 1 lượt LLM so với ~8.
- **Recall 0,95 không hẳn nhờ tách vai**: B2+ đạt 0,92 không cần tác tử Perception riêng, nên phần lớn
  mức tăng so với B2 (0,80) đến từ việc buộc mô hình đọc hết tin.
- **Cột "đi thêm" trung bình gây hiểu sai** khi các hệ né được số ca rất khác nhau (B1+ 0,13 km vì
  hầu như không đi vòng). Trên 12 ca cả Proposed và B1+ cùng giải, đi vòng trung bình bằng nhau
  (0,46 km). Luôn so trên **tập ca chung**.

### Bộ giữ riêng 20 kịch bản (chạy một lần)

Nguồn: `data/results_rq1_heldout.csv`, `data/results_rq1_heldout_summary.json`;
phân tích `scripts/analyze_heldout.py`.

| Hệ | Né ngập | Độ trễ TB | p95 |
|---|---|---|---|
| B1 | 0/20 | 11 ms | 17 ms |
| B2 | 1/20 | 61,2 s | 245,1 s |
| B1+ | 5/20 | 16,6 s | 92,6 s |
| B2+ | 11/20 | 129,1 s | 300,9 s |
| **Proposed** | **17/20 (85%, CI 95% Clopper–Pearson 62,1–96,8%)** | 8,8 s | 25,3 s |

- Kiểm định chính Proposed–B2+: 6/0, McNemar p = 0,031. Gộp 62 ca: 18/3, p = 0,0015 (chỉ bổ trợ,
  vì 42 ca đã dùng khi thiết kế).
- Đường vòng trên 11 ca cả hai cùng giải: trung vị 1,09 km (Proposed) so với 3,00 km (B2+), B2+ dài
  hơn ở 11/11 (sign test p = 0,001). Thất bại của Proposed: #1 do Perception bỏ sót, #12 và #15 thấy đủ
  vùng nhưng không sửa được lộ trình.
- 83,3% của bộ chính nằm trong khoảng tin cậy → kết quả **không bị bác bỏ** trên dữ liệu mới.
- 17/20 ca giữ riêng là tổng hợp từ danh mục điểm ngập, chủ yếu kiểm phần định tuyến; chỉ 3 ca là
  tin thật. Không suy rộng cho Perception.

## 3. Trần định tuyến và phân tích thất bại (0 lượt Gemini)

Nguồn: `data/routing_ceiling_v2.json`, `scripts/routing_ceiling.py`. Ground truth đưa thẳng vào hệ,
tức Perception hoàn hảo.

| Chiến lược | Né /42 |
|---|---|
| Tuyến thay thế OSRM (như B1+) | 12 |
| Reflector v1 vuông góc, 2 vòng | 14 |
| v1, 5 vòng | 20 |
| v1 + tuyến thay thế | 21 |
| **v2 ring search** | **38** |

Thất bại của Proposed chia hai nhóm — luôn tách như vậy khi phân tích pipeline nhiều bước:

1. **Perception** (#7, #39, #34 giáp ranh): #7 bịa một đường không có trong bài; #39 bỏ sót vì địa điểm
   không phải tên đường; #34 thiếu 8,6 m, nhỏ hơn độ phân giải của mô hình vùng tròn.
2. **Định tuyến** (#1, #8, #16, #42): tìm rộng tới 288 điểm vòng trong 3 km vẫn không ca nào thoát
   (`data/detour_search_4cases_20261221.json`). Nguyên nhân là cách đặt kịch bản: điểm đi/đến chỉ
   cách mép vùng 122–700 m ở hai phía, #42 là bán đảo hai bên sông. Xem `thi_nghiem/BAN_DO_4_CA.html`.

Độ nhạy bán kính (`data/radius_sensitivity_v2_20261215.json`): đặt mọi vùng 250 / 350 / 500 m cho
36/42, 37/42, 29/38 ca khả thi. Đoán bán kính **nhỏ hơn** thực tế nguy hiểm: lộ trình lập ở 250 m chỉ
16/42 qua được bán kính gốc.

Sự cố ngoài ngập (`data/other_hazards_routing_20261215.json`): 10 vùng sự cố tổng hợp, né 8/10.
Chỉ chứng minh tầng định tuyến; Perception chưa thử với tin tai nạn hay cấm đường.

## 4. RQ2: cần bao nhiêu vòng phản tư?

Nguồn: `data/results_rq2c_k{0..3}.csv`, `data/rq2c_summary_42.json`; cache Perception ấm nên mọi mức
có cùng đầu vào.

| Số vòng | Né /42 | Đi thêm TB (km) | Trễ trung vị | p95 |
|---|---|---|---|---|
| 0 | 12 | 0,13 | 25 ms | 2,19 s |
| 1 | 34 | 0,98 | 106 ms | 1,44 s |
| 2 | 35 | 1,14 | 108 ms | 1,28 s |
| 3 | 35 | 1,13 | 106 ms | 1,60 s |

- 0→1: 22 ca tốt lên, 0 ca xấu đi, p = 4,8×10⁻⁷. 1→2: 1/0, p = 1. 2→3: 0/0. Giả thuyết "một vòng là
  đủ, thêm vòng không giúp" được ủng hộ theo quy tắc đã chốt trước.
- Mức 2 cho 35/42, khớp RQ1 → cache không làm đổi kết quả.
- Đây là **chạy thử** (pilot): "không khác biệt" giữa 1, 2, 3 vòng chưa phải bằng chứng tương đương;
  giai đoạn sau cần kiểm định tương đương TOST trên tập ca khó.

## 5. RQ3: knowledge base (thử nghiệm)

Nguồn: `data/rq3_*.json`, `data/results_rq3_*`; tài liệu `thi_nghiem/RQ3_PRELIM_2026-12-14.md`,
`thi_nghiem/RQ3_E2_REPLAY_2026-12-15.md`.

| Thí nghiệm | Kết quả | Đọc thế nào |
|---|---|---|
| E1b tỷ lệ trúng (bỏ sự kiện của chính truy vấn) | 17/42 | Phần còn lại đi Gemini |
| E1b cận trên (KB đã có sự kiện) | 33/42 | Giới hạn của bộ trích tên đường bằng luật |
| E4 không thoái lui | 35/42 an toàn, 0 ca khác bản không KB | KB nạp từ chính cache: chỉ chứng minh không làm hỏng |
| E1 độ trễ cache ấm | 88,8 ms (KB) so với 134,2 ms (cache) | **Không** phải so với Gemini thật |
| E3 hết hạn | Chưa duyệt: không hiện 42/42; quá hạn: biến mất 42/42 | Đúng theo cấu tạo |
| E2 phát lại 42 bài theo ngày, không hạn | 41/42 truy vấn mang vùng cũ, TB 25,5 vùng cũ | Hạn dùng là bắt buộc |
| E2 với TTL 6/12/72 giờ | 0 vùng cũ, nhưng trúng 0/42 | Bài cách nhau nhiều năm; chưa thấy lợi ích |
| Gazetteer tĩnh 118 điểm (so sánh) | 42/42 truy vấn mang vùng cũ, TB 113,9 | Tại sao danh mục tĩnh không đủ |

KB không cứu được lỗi Perception (bỏ sót 4/82 đường nêu đích danh ở mọi điều kiện).

## 6. Hallucination và chất lượng nhãn

- Hallucination (`data/hallucination_cached_20261215.json`): tên đường không có trong bài 1/80 vùng
  (CI 95% 0,2–6,8%); phường 1/6; độ sâu 1/4; khung giờ 0/29. Chỉ đo hệ đề xuất.
- Thu thập tin (`data/news_collector_eval_20261201.json`): nhận 41/41 bài, recall tên đường 0,889,
  precision ≥ 0,728 — trên tập phát triển.
- Nhãn ground truth do **một người** gán. Kiểm tra chéo bằng một phiên AI chưa xem đáp án
  (`thi_nghiem/DUYET_NHAN_BANG_AI.md`): tìm lại 19/20 đường, chỉ ra một đường tác giả bỏ sót, 18/20
  vùng có nguồn rõ. Đây **không** phải đồng thuận giữa hai người; phiếu cho người duyệt thứ hai ở
  `docs/review/`, chấm bằng `scripts/score_review.py`.

## 7. Cỡ mẫu

`scripts/rq_sample_size.py`, `thi_nghiem/LUC_KIEM_DINH_CO_MAU.md`: với chênh lệch như quan sát (12 so 3),
cần khoảng 64 ca để đạt lực 80% (α = 0,05); nếu chênh lệch thật nhỏ hơn thì 182–300 ca, và giả định thận trọng nhất không đạt trong 600 ca. Đó là lý do có bộ mở
rộng 265 ca tin thật (`data/scenarios_ext.json`, **chưa chạy hệ nào trên bộ này**).

## 8. Tái lập

```bash
docker compose up -d osrm
# 0 lượt Gemini
.venv/bin/python scripts/routing_ceiling.py --out data/routing_ceiling_lan_moi.json
.venv/bin/python scripts/verify_frozen_results.py
.venv/bin/python scripts/analyze_heldout.py --results data/results_rq1_heldout.csv
.venv/bin/python scripts/analyze_rq2.py --prefix data/results_rq2c
# Tốn Gemini (~1 lượt/ca cho Proposed, ~8 cho B2+): luôn đặt --out tên mới
.venv/bin/python tests/run_rq1_experiment.py --scenarios data/scenarios_v2.json --out data/results_lan_moi.csv
```
