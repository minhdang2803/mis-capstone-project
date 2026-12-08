# Giao thức RQ2 (số vòng phản tư 0–3) — viết 07/12/2026, trước khi chạy

Chốt **trước khi chạy**: chạy gì, báo cáo số nào, kiểm định gì, đọc kết quả thế nào. Không sửa mục 3
sau khi đã có kết quả; nếu phải đổi, ghi ngày, lý do và giữ bản cũ.

## 1. Trạng thái

- Mã: `rq1-frozen` (`aa3f393`) cộng lớp cache Perception (`app/services/perception_cache.py`, nối vào
  `app/agents/perception.py`). Cache **tắt mặc định** (`PERCEPTION_CACHE_ENABLED=false`); với cache tắt,
  hành vi như bản đóng băng. Cần một tag mới trước khi chạy (việc của sếp: commit, rồi tag).
- Cache lưu **đầu ra thô của Gemini** (trước geocoding), khóa = sha256(model + toàn bộ prompt). Geocoding,
  Reasoning, Reflector luôn chạy thật. Hỏng hoặc đọc không được thì coi như trượt cache, không làm hỏng lượt chạy.
- Bộ kịch bản: `data/scenarios_v2.json` (42). Held-out **không** dùng cho RQ2.

## 2. Lệnh chạy (cần sếp duyệt quota Gemini)

```bash
docker compose up -d osrm
.venv/bin/python scripts/run_rq2_ablation.py --scenarios data/scenarios_v2.json          # chỉ in kế hoạch
.venv/bin/python scripts/run_rq2_ablation.py --scenarios data/scenarios_v2.json --yes    # chạy thật
```

Thứ tự: một lượt **lạnh** ở mức 2 trên cache rỗng (gọi Gemini 42 lần, đo độ trễ khi chưa có cache), rồi
bốn lượt **ấm** ở mức 0, 1, 2, 3 (toàn bộ trúng cache). Ước tính **47 lượt Gemini** (42 trích xuất + 5 lượt
kiểm tra kết nối đầu mỗi lượt chạy). Mọi mức được so trên cùng cache ấm nên độ trễ giữa các mức so sánh được.
Kết quả ghi ra `data/results_rq2_cold_k2.csv` và `data/results_rq2_k{0..3}.csv`; script từ chối ghi đè.

## 3. Phân tích (cố định trước)

`scripts/analyze_rq2.py --prefix data/results_rq2` và bản 40 kịch bản `--exclude 7,39` (hai ca Perception không trích được gì, nên mọi mức đều như nhau; báo cáo cả hai bản).

1. Tỷ lệ né ngập, quãng đường đi thêm, độ trễ (trung vị, p95), số vòng thực dùng, theo từng mức.
2. Ba so sánh liền kề 0–1, 1–2, 2–3 bằng McNemar chính xác hai phía, Bonferroni α/3 = 0,0167.
3. **H2 được ủng hộ khi** 0→1 có ý nghĩa **và** 1→2 lẫn 2→3 đều không. Nếu có dòng nào có lỗi thì so sánh
   không sạch: chạy lại, không báo cáo.
4. Kiểm tra nhất quán: mức 2 phải cho 35/42 như RQ1. Nếu khác, tìm nguyên nhân trước khi dùng số.
5. Ảnh hưởng của cache: độ trễ lượt lạnh so với lượt ấm ở mức 2, và số kịch bản có cùng kết quả.

## 4. Giới hạn đã biết

- Vì Perception dùng chung, RQ2 đo riêng tác dụng của số vòng phản tư, không đo biến thiên của Gemini.
- Cache chỉ rút ngắn độ trễ khi gặp lại cùng một đoạn tin; lượt đầu với tin mới vẫn chậm như cũ.
- Geocoding qua Nominatim/Photon không được cache; tên đường ngoài danh mục có thể làm hai lượt khác nhau.
