# Lệnh chạy ở máy nhà (cần OSRM) cho các góp ý của thầy

Chỉ chạy trên máy nhà (không dùng máy công ty). Không lệnh nào gọi Gemini nếu cache đủ. Không ghi đè file kết quả cũ:
mỗi lệnh dùng `--out` mới. Đặt `R=/Users/minhdang2803/Documents/final_capstone_project` (repo chính, có `.venv` và `.env`).

## 0. Bật OSRM (một lần)
```
cd $R && docker compose up -d osrm
```

## 1. Góp ý 2: kiểm 4 ca định tuyến #1, #8, #16, #42 (không gọi LLM)
```
cd $R   # đang ở nhánh claude/hoi-dong-28-12
$R/.venv/bin/python scripts/routing_ceiling.py --scenarios data/scenarios_v2.json \
    --out data/routing_ceiling_v2_recheck_20261215.json
```
Chỉ xem 4 ca trên trong file kết quả: còn đường vòng không, và dùng chiến lược nào (`perpendicular` hay `ring`).
`data/routing_ceiling_v2.json` cũ không bị đụng.

## 2. Góp ý 5 và 8: E1 (độ trễ khi trúng/trượt KB) và E4 (42 ca qua KB, so 35/42)
Chạy trong worktree của nhánh `claude/rq3-kb` (chứa module KB; chưa review, chưa merge):
```
cd /Users/minhdang2803/Documents/final_capstone_project
R=$(pwd)
cd $R/.worktrees/rq3-kb
$R/.venv/bin/python scripts/kb_build.py --cache-dir $R/.perception_cache_rq2 --out .knowledge_base/kb_seed_20261215.jsonl
GOOGLE_API_KEY=cache-only GEMINI_API_KEY=cache-only \
  KB_ENABLED=true KB_PATH=.knowledge_base/kb_seed_20261215.jsonl PERCEPTION_CACHE_ENABLED=true \
  PERCEPTION_CACHE_DIR=$R/.perception_cache_rq2 \
  $R/.venv/bin/python tests/run_rq1_experiment.py --scenarios data/scenarios_v2.json --allow-fallback \
  --systems B1_OSRM,PROPOSED --max-reflections 2 --out data/results_rq3_c2_20261215.csv
```
- `--cache-dir` bắt buộc vì worktree không có thư mục cache (nó nằm ở thư mục gốc repo).
- `--allow-fallback` chỉ để bỏ bước kiểm tra Gemini đầu chương trình (khóa giả không qua được). Hệ quả: nếu một ca không có trong cache và không trúng KB thì hệ thống rơi về bảng 118 điểm thay vì báo lỗi. Cột `perception_source` trong CSV cho biết: `kb` (trúng KB), `gemini` (đọc từ cache), `gazetteer_fallback` (trượt cache: kết quả ca đó không dùng được).
- Khóa giả `cache-only`: Google từ chối khóa, nên không tiêu lượt Gemini nào.
- Nạp KB ngay trước khi chạy vì TTL mặc định 6 giờ.
- So với `data/results_rq2c_k2.csv` (ngân sách 2, cache ấm, 35/42).
- Lưu ý khi đọc: KB nạp từ chính cache của 42 ca nên E4 chỉ là kiểm tra không thoái lui, không chứng minh KB tốt hơn.
- `kb_build.py` cần mạng để geocode tên đường ngoài bảng 118 điểm.

## 3. Góp ý 3: độ nhạy bán kính vùng ngập 250/350/500 m (không gọi LLM)
```
cd $R   # nhánh claude/hoi-dong-28-12
$R/.venv/bin/python scripts/radius_sensitivity.py --scenarios data/scenarios_v2.json \
    --radii 250,350,500 --out data/radius_sensitivity_v2_20261218.json
```
Đây là phép đo oracle (đưa vùng ngập chuẩn cho Reasoning + Reflector, chỉ đổi bán kính), không đo chất lượng Perception.
Kết quả có hai cách chấm: theo bán kính đang thử (`matched`) và theo bán kính gốc (`vs_std`).

## 4. Người duyệt thứ hai (không cần máy)
Gửi hai phiếu `docs/review/review_20261215_step1_blind.csv` và `review_20261215_step2_verify.csv` (nhánh
`claude/rq2-analysis-tools`). Giữ lại file `_ANSWER_KEY_author_only.csv`. Không gửi bộ `review_20261214_*` (đã gỡ vì lộ đáp án).
Bản in: `gop_y_03_du_lieu_co_dung_khong/PHIEU_NGUOI_DUYET_20261215_buoc1.pdf` gửi trước; `..._buoc2.pdf` chỉ gửi sau khi người duyệt
trả bước 1 (bước 2 có tên đường của tác giả). Không gửi `PHIEU_NGUOI_DUYET_20261214.pdf` (có cột điểm đi/đến lộ đáp án, gộp hai bước).
Nếu người duyệt điền trên giấy, chép câu trả lời vào hai tệp CSV rồi chấm:
`.venv/bin/python scripts/score_review.py --prefix docs/review/review_20261215` (nhánh `claude/rq2-analysis-tools`; nhận cả
"đúng/sai/chưa rõ", "có/không"; câu trả lời lạ được liệt kê riêng, không tính). Khi có phiếu đã điền: `scripts/score_review.py`.

## 5. Góp ý 4: sự cố khác ngoài ngập và ràng buộc một chiều (không gọi LLM)
```
cd $R   # nhánh claude/hoi-dong-28-12
$R/.venv/bin/python scripts/other_hazards_routing.py --scenarios data/scenarios_v2.json --n 10 \
    --out data/other_hazards_routing_20261215.json
```
Phần 1: 10 vùng sự cố TỔNG HỢP (tai nạn 150 m, cấm đường 250 m, đều là giả định) đặt ở giữa đường ngắn nhất, chỉ kiểm tầng định tuyến.
Phần 2: so đường A→B với B→A cho 42 kịch bản để xem OSRM có áp dụng đường một chiều không.
