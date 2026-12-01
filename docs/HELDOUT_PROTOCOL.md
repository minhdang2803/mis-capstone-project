# Giao thức chạy bộ held-out — đăng ký trước, viết 01/12/2026 (trước khi chạy)

Tài liệu này chốt **trước khi chạy**: chạy gì, báo cáo số nào, kiểm định gì, đọc kết quả thế nào. Mục
đích là không thể chọn con số có lợi sau khi đã thấy kết quả. Không sửa mục 3–5 sau khi đã chạy; nếu
phải đổi, ghi rõ ngày, lý do và giữ bản cũ.

## 1. Trạng thái

- Hệ thống: tag `rq1-frozen` (`aa3f393`). Không đổi `app/agents/`, `app/services/` trước hay sau lượt chạy.
- Bộ kịch bản: `data/scenarios_heldout.json`, 20 kịch bản (3 tin thật, 17 tổng hợp), dựng bằng
  `scripts/build_heldout.py`. **Chưa chạy lần nào.**
- Tách biệt với v2: không tên đường nào trùng; không vùng ngập nào chạm vùng ngập v2 (mép gần nhất 134 m).
- Tọa độ: hai kịch bản tin thật cờ `needs_review` (#1, #3) đã soát bằng OSRM `/nearest` — điểm nằm trên
  đúng đường được nêu (hẻm 444 Nguyễn Văn Quá; Tân Kỳ Tân Quý; hẻm 738/25 Quốc lộ 1). 7 điểm khác
  (#2, #6, #7, #9, #13, #17, #19) không thấy đường mang tên trong ~150–250 m quanh điểm; đây là đặc
  điểm của danh mục điểm ngập (một điểm mỗi đường), dùng chung cho Perception và bộ chấm nên không làm
  lệch so sánh.

## 2. Lệnh chạy (cần sếp duyệt quota)

```bash
docker compose up -d osrm
git checkout rq1-frozen        # hoặc kiểm: git diff rq1-frozen -- app/  phải rỗng
.venv/bin/python tests/run_rq1_experiment.py --scenarios data/scenarios_heldout.json \
    --systems B1_OSRM,B2_SINGLE_AGENT,PROPOSED,B1PLUS_ABLATION,B2PLUS_VERIFIER \
    --out data/results_rq1_heldout.csv
.venv/bin/python scripts/analyze_heldout.py --results data/results_rq1_heldout.csv
```

**Luôn có `--out` với tên mới.** Mặc định của script là `data/results_rq1.csv`, một tệp kết quả đã
có — quên `--out` là ghi đè.

| Phương án | Hệ thống | Lượt Gemini ước tính |
|---|---|---|
| Đủ (khuyến nghị) | B1, B2, PROPOSED, B1+, B2+ | 20 × (3 + 1 + 1 + 8) ≈ **260** |
| Tối thiểu | B1, PROPOSED, B2+ | 20 × (1 + 8) ≈ **180** |

Lỗi tạm thời của API (hết quota, mạng): chỉ chạy lại **đúng các kịch bản lỗi**, ghi ra tệp riêng, và
báo cáo việc này. Kết quả không lỗi không chạy lại.

## 3. Phân tích đăng ký trước (`scripts/analyze_heldout.py`)

1. Tỷ lệ né ngập mỗi hệ: toàn bộ, nhóm tin thật, nhóm tổng hợp. PROPOSED kèm khoảng tin cậy chính xác
   95% (Clopper–Pearson).
2. **Kiểm định chính:** PROPOSED so với B2+ trên held-out, McNemar chính xác hai phía, α = 0,05.
3. Phụ: PROPOSED–B2, PROPOSED–B1+, B2+–B2 (Bonferroni α = 0,05/3).
4. Phụ: PROPOSED–B2+ gộp 42 kịch bản v2 và 20 held-out (62).
5. Đường vòng trên kịch bản cả PROPOSED và B2+ cùng né được: trung vị và sign test.
6. Thất bại của PROPOSED chia hai nhóm: Perception bỏ sót vùng ngập, hoặc thấy đủ nhưng không sửa được.

Script đã thử trên dữ liệu v2 và tái tạo đúng các số đã báo cáo (35/42, 26/42, McNemar 12/3 p = 0,035,
trung vị đường vòng 0,68 so với 2,35 km).

## 4. Lực kiểm định — đọc trước khi chạy

Giả định khác biệt PROPOSED–B2+ trên held-out giống v2 (bất đồng ở 15/42 kịch bản, PROPOSED thắng 12/15):

| Số kịch bản | Lực kiểm định ở α = 0,05 |
|---|---|
| 20 (held-out) | **0,22** |
| 40 | 0,55 |
| 62 (gộp) | 0,79 |

Hệ quả: với 20 kịch bản, **"không có ý nghĩa thống kê" là kết quả có khả năng cao nhất kể cả khi
PROPOSED thật sự tốt hơn.** Không được đọc kết quả đó là "hai hệ như nhau".

## 5. Cách đọc kết quả (chốt trước)

- **Tổng quát hóa** (câu hỏi chính của held-out): tỷ lệ né của PROPOSED trên held-out và khoảng tin cậy
  95%. Nếu 83,3% (v2) nằm trong khoảng, nói kết quả v2 **không bị bác bỏ** trên dữ liệu mới. Nếu khoảng
  nằm hẳn dưới 83,3%, đó là một phát hiện và được báo cáo như vậy, không chỉnh hệ thống.
- **PROPOSED hơn B2+:** dựa trên kiểm định gộp 62 kịch bản (mục 3.4) cộng hai lợi thế đã vững trên v2:
  đường vòng ngắn hơn và 1 lượt LLM thay vì khoảng 8. Kiểm định chính trên 20 kịch bản vẫn báo cáo, kèm
  bảng lực ở mục 4.
- Nhóm tổng hợp chủ yếu kiểm phần định tuyến (Perception gần như chắc đúng với câu mẫu); nhóm tin thật
  chỉ có 3 kịch bản — báo cáo riêng, không suy rộng.

## 6. Việc cần sếp quyết trước khi chạy

- [ ] Chọn phương án quota (mục 2).
- [ ] Giữ kiểm định chính như mục 3.2, hay đổi sang kiểm định gộp (mục 3.4) làm kiểm định chính. Chỉ
      được đổi **trước** khi chạy.
- [ ] Có mở rộng held-out lên ~40 kịch bản không (còn 47 điểm ngập đủ điều kiện; thêm ~180 lượt cho
      PROPOSED + B2+). Lực tăng từ 0,22 lên 0,55, nhưng phần thêm là kịch bản tổng hợp.
