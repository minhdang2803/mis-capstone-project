# 04 · Dữ liệu

## Các bộ kịch bản

| Tệp | Số ca | Nguồn | Dùng cho |
|---|---|---|---|
| `data/scenarios_v2.json` | 42 | Tin thật đã kiểm tay (`news_candidates.json`) + kịch bản cũ đã sửa | **Bộ chính** RQ1, RQ2, RQ3 |
| `data/scenarios_heldout.json` | 20 | 3 tin thật + 17 tổng hợp từ điểm ngập chưa dùng | Bộ giữ riêng, chạy đúng một lần |
| `data/scenarios_ext.json` | 265 | Tin thật từ kho lưu trữ 5 báo, 2017–2026 | Bộ mở rộng, **chưa chạy** |
| `data/scenarios.json` | 20 | Bộ gốc đầu tiên | Tham khảo; 5 ca không thắng được, 10 ca không phân biệt |
| `data/scenarios_extended.json` | 40 | 20 gốc + 20 **tổng hợp** | Tham khảo; báo cáo tách riêng |

### Lược đồ một kịch bản

```json
{
  "id": 1,
  "user_query": "Tìm đường từ Phạm Văn Đồng sang Kha Vạn Cân né đoạn suối Linh Tây ngập dốc",
  "news_context": "Mưa lớn chiều tối 18-9 khiến ... đường Lý Tế Xuyên và Linh Đông ngập nặng ...",
  "source_url": "https://tuoitre.vn/...",
  "origin": {"name": "...", "lat": 10.8601, "lon": 106.7523},
  "destination": {"name": "...", "lat": 10.849, "lon": 106.754},
  "ground_truth_hazards": [
    {"street": "Lý Tế Xuyên", "lat": 10.8535, "lon": 106.751, "radius_m": 300},
    {"street": "Linh Đông", "lat": 10.852, "lon": 106.7525, "radius_m": 250}
  ],
  "source_type": "news"
}
```

Hệ thống chỉ thấy `news_context`, `origin`, `destination`; `ground_truth_hazards` chỉ dành cho bộ chấm.

### Mỗi kịch bản phải

- **khả thi:** điểm đi và đến nằm ngoài mọi vùng ground truth;
- **phân biệt được:** OSRM thuần đi xuyên ít nhất một vùng (nếu không, mọi hệ đều "thắng");
- **có căn cứ:** mọi đường trong ground truth xuất hiện trong `news_context`.

Kiểm bằng `scripts/validate_scenarios.py`. Bộ v2 đã bỏ tay 6 ca `needs_review` (tọa độ chỉ một geocoder
xác nhận) và các đường ground truth mà đoạn tin không nhắc tới.

## Danh mục điểm ngập (gazetteer)

`data/hcmc_flood_blackspots.json`: 118 điểm (78 gốc + 40 thêm bằng `scripts/expand_gazetteer.py`).
Mỗi điểm là **một tọa độ trên đường**, không phải đoạn ngập — đây là nguồn giới hạn độ phân giải lớn
nhất của cả hệ. 19 đường chỉ một geocoder xác nhận hoặc khớp sai nằm riêng ở
`data/gazetteer_unresolved.json`. Đã biết ít nhất một tọa độ sai quận ("Bà Triệu").

## Mô hình vùng ngập

Hình tròn quanh một điểm, mặc định 350 m (bán kính gốc của 74 vùng ở bộ chính: 150–500 m, phần lớn
350 m). Đơn giản, kiểm được bằng hình học, nhưng không biểu diễn được đoạn ngập dài, mức ngập nhẹ, hay
hướng dòng chảy. Trong 80 vùng Perception trích ra, chỉ 4 có độ sâu, 0 có nhãn "ngập nhẹ".

## Kết quả đã lưu

| Mẫu tên | Nội dung |
|---|---|
| `results_rq1_v2_reflector2.csv` + `_summary.json` | RQ1 bộ chính: B1, B2, B1+, Proposed (168 dòng) |
| `results_rq1_v2_b2plus.csv` | B1 và B2+ trên bộ chính |
| `results_rq1_heldout.csv` | Bộ giữ riêng, 5 hệ, 100 dòng, 0 lỗi |
| `results_rq1_v2.csv`, `results_rq1_v2_run2.csv` | Lượt Reflector v1 và lượt lặp (lịch sử) |
| `results_rq2c_k{0..3}.csv`, `rq2c_summary_{40,42}.json` | RQ2: 0–3 vòng phản tư |
| `results_rq3_c{2..5}_*.csv`, `rq3_*.json`, `results_rq3_e2_*.json` | RQ3: knowledge base |
| `routing_ceiling_*.json`, `radius_sensitivity_*.json`, `detour_search_4cases_*.json`, `other_hazards_routing_*.json` | Phân tích oracle, 0 lượt Gemini |
| `hallucination_cached_20261215.json`, `rq3_cached_extractions.json` | Phân tích đầu ra Perception từ cache |
| `news_collector_eval_20261201.json` | Đánh giá lớp thu thập tin |

Cột của CSV kết quả RQ1: `scenario_id`, `run`, `system`, `feasible`, `judge_safe` (phán quyết của bộ
chấm chung), `violated`, `min_margin_m`, `distance_km`, `overhead_km`, `latency_ms`, `reflections`,
`tool_calls`, `perception_source`, `extraction_precision`, `extraction_recall`, `grounding_accuracy`,
`error`.

## Bộ mở rộng (giai đoạn 2)

Quy trình (`thi_nghiem/kich_ban_mo_rong/TONG_HOP.md`): đọc 2.505 bài từ sitemap 5 báo → lọc bằng luật
còn 2.260 câu → định vị đường, tối đa 3 câu/trận còn 522 câu → Claude đọc cả 522 câu, loại 207 (lý do
từng câu trong `data/ext_dropped.json`) → dựng chuyến đi bằng đúng luật bộ 42, tối đa 2 ca/trận → 265
ca; đoạn trích so lại với bài gốc 265/265 khớp. 83/265 là ca khó (hai vùng cách nhau ≤ 500 m).

Hạn chế: 223/265 ca trùng ít nhất một tên đường với bộ cũ; đợt 2 lặp đường nhiều (Trần Xuân Soạn 21
ca); người lọc câu cũng là người viết công cụ.

## Không có trong git

`.env` (khóa API), `osrm/` (dữ liệu bản đồ, dựng bằng `scripts/setup_osrm.sh`), `.route_cache/`,
`.perception_cache*/`, `.knowledge_base/`. Thiếu cache Perception thì các phân tích "0 lượt Gemini"
dựa trên cache (hallucination, E2) không chạy lại được; kết quả của chúng đã lưu trong `data/`.
