# RQ3: kết quả sơ bộ không cần OSRM (14/12/2026)

Mã: nhánh `claude/rq3-kb` (module `app/services/knowledge_base.py`, cờ `KB_ENABLED` mặc định tắt).
Không gọi Gemini, không đụng `data/results_*`, `rq1-frozen` giữ nguyên. Thiết kế: `RQ3_KB_DESIGN.md` (nhánh
`claude/rq2-analysis-tools`). Đây là số **sơ bộ cho hội đồng 28/12**, chưa phải thí nghiệm đã đăng ký trước.

## Chạy lại

```bash
.venv/bin/python scripts/run_rq3_kb.py hitrate --out data/rq3_e1b_hitrate.json   # E1b
.venv/bin/python scripts/run_rq3_kb.py expiry --margin-m 1000 --out data/rq3_e3_expiry.json   # E3
```

## E1b — tỷ lệ trúng KB (42 kịch bản, 40 sự kiện)

| Cách nạp KB | Trúng |
|---|---|
| Có cả sự kiện của chính truy vấn (cận trên) | 26/42 |
| **Bỏ sự kiện của chính truy vấn (leave-one-event-out)** | **14/42** |
| Bộ trích luật không tìm thấy đường nào | 8/42 |

KB nạp từ vùng ngập chuẩn (ground truth) đã duyệt; tên đường của truy vấn lấy từ bộ trích luật của lớp thu thập
tin. Luật hiện **lấy thêm đường không có trong KB** (ví dụ "Song Hành Xa", "Tây Bùi Viện", "Đường số 11"), nên
ngay cả khi KB đã có sự kiện thì chỉ 26/42 trúng. Điều kiện trúng "mọi đường đều có mục" là bảo thủ có chủ ý.
**Ý nghĩa:** tiêu chí thời gian chỉ có lợi trên khoảng 1/3 truy vấn nếu giữ định nghĩa này; phần còn lại vẫn
chậm như RQ1. Cải thiện hợp lý (chưa làm, cần duyệt): trích đường bằng KB thay vì luật chung, hoặc cho phép
trúng một phần.

## E3 — độ mới và hết hạn (đồng hồ giả lập, chế độ hành lang)

| Phép đo | Kết quả |
|---|---|
| Chưa duyệt thì không hiện | 42/42 |
| Vùng ngập thật trả về sau khi duyệt (biên hành lang 1 km) | **53/74** |
| Hết TTL (6 h) thì biến mất | 42/42 |
| Từ lúc duyệt đến lúc hiện, trong tiến trình | ~0,007 ms |

Độ nhạy theo biên hành lang (cùng KB chứa vùng ngập của cả 42 kịch bản, tức "KB bận"):

| Biên | Vùng thật trả về | Kịch bản bị thêm vùng không liên quan | Trung vị / tối đa số vùng thừa |
|---|---|---|---|
| 500 m | 49/74 | 19/42 | 0 / 5 |
| 1 km | 53/74 | 25/42 | 1 / 6 |
| 2 km | 59/74 | 36/42 | 4 / 8 |
| 3 km | 63/74 | 42/42 | 5 / 12 |

**Đọc đúng:** "hết hạn thì biến mất" và "độ trễ gần 0" đúng **theo cấu tạo**, không phải bằng chứng chất lượng. Độ
trễ cập nhật thật của hệ thống triển khai là độ trễ duyệt của con người cộng lưu trữ. Phát hiện có ý nghĩa là
**đánh đổi của hành lang**: biên nhỏ thì sót vùng thật (28% ở 1 km), biên lớn thì né nhầm vùng của sự kiện khác.
Dữ liệu 42 ca dồn vào cùng khu vực nên "vùng thừa" bị phóng đại so với thực tế.

## Còn phải chạy ở máy nhà (cần OSRM, 0 lượt Gemini nếu cache đủ)

```bash
docker compose up -d osrm
.venv/bin/python scripts/kb_build.py --out .knowledge_base/kb_seed.jsonl    # nạp KB từ .perception_cache_rq2
KB_ENABLED=true KB_PATH=.knowledge_base/kb_seed.jsonl PERCEPTION_CACHE_ENABLED=true \
  PERCEPTION_CACHE_DIR=.perception_cache_rq2 .venv/bin/python tests/run_rq1_experiment.py \
  --scenarios data/scenarios_v2.json --systems B1_OSRM,PROPOSED --max-reflections 2 --out data/results_rq3_c2.csv
```

Rồi so với `data/results_rq2c_k2.csv`: E4 (tỷ lệ né ngập, mong đợi 35/42 vì KB nạp từ chính các đầu ra đã cache,
nên là kiểm tra hồi quy chứ không phải bằng chứng chất lượng) và E1 (độ trễ ca `perception_source = kb` so với
các ca còn lại). Mục kiểm tra trên máy nhà: `kb_build.py` cần mạng để geocode tên đường ngoài danh mục.
Hạn dùng mặc định 6 h, nên nạp KB ngay trước khi chạy.

## Phân tích cache Perception (góp ý ngập nhẹ và hallucination)

`scripts/analyze_cached_extractions.py` → `data/rq3_cached_extractions.json`. Đọc 42 mục trong
`.perception_cache_rq2`; không gọi Gemini, không cần mạng.

| Phép đo | Kết quả |
|---|---|
| Vùng đã trích | 80 (trên 42 kịch bản) |
| Có độ sâu (`depth_cm`) | **4/80** (trung vị 75 cm) |
| Gắn nhãn "nhẹ" | **0/80**; 27 vùng không có mức nghiêm trọng; còn lại là chữ tự do ("ngập nặng" 17, "ngập sâu" 11, "ngập cục bộ" 8…) |
| Tên đường không xuất hiện nguyên văn trong bài | **1/80**: kịch bản #7, "Huỳnh Tấn Phát" (bài chỉ nêu cầu Ông Đội và đường Hoàng Quốc Việt) |

**Đọc đúng:**
- Góp ý "ngập nhẹ": bộ dữ liệu gồm toàn tin ngập nặng và hầu như không có độ sâu, nên chưa thể kiểm tra việc
  "bỏ qua ngập nhẹ" bằng dữ liệu này. Muốn làm thì phải có tập tin ngập nhẹ và nhãn độ sâu. Reflector hiện chỉ
  đọc lat, lon, radius.
- Hallucination: kiểm tra "tên đường có trong bài" chặn đúng ca #7 (một trong hai ca Perception hỏng đã biết của
  RQ1) và **không báo nhầm ca nào** trong 80 vùng. Đây là một mẫu nhỏ, và nó **không** bắt được #39 (tên có trong bài
  nhưng định vị sai). Tên viết tắt đúng cũng bị từ chối; người duyệt thêm tay.

## Kiểm tra khi nạp KB

`validate_hazard` (trong `app/services/knowledge_base.py`): có tên đường; tọa độ nằm trong khung TP.HCM; bán
kính trong (0, 2000] m; và nếu có văn bản nguồn thì tên đường phải xuất hiện trong đó. `add_pending` từ chối và
không lưu khi có lỗi. `kb_build.py` nạp 71/72 mục từ cache; mục bị từ chối là #7 nói trên.
