# RQ3: kết quả sơ bộ (14/12/2026, cập nhật 15/12/2026)

Mã: nhánh `claude/rq3-kb` (module `app/services/knowledge_base.py`, cờ `KB_ENABLED` mặc định tắt).
Không gọi Gemini (E2 có gọi 17 lượt, xem mục E2), không ghi đè `data/results_*`, `rq1-frozen` giữ nguyên. Thiết kế: `RQ3_KB_DESIGN.md` (nhánh
`claude/rq2-analysis-tools`). Đây là số **sơ bộ cho hội đồng 28/12**, chưa phải thí nghiệm đã đăng ký trước.

## Chạy lại

```bash
.venv/bin/python scripts/run_rq3_kb.py hitrate --out data/rq3_e1b_hitrate.json   # E1b
.venv/bin/python scripts/run_rq3_kb.py expiry --margin-m 1000 --out data/rq3_e3_expiry.json   # E3
```

## E1b — tỷ lệ trúng KB (42 kịch bản, 40 sự kiện)

| Cách nạp KB | Bộ trích cũ (14/12) | Bộ trích đã sửa (`45c04d9`, 15/12) | + giữ mã đường 2 ký tự (16/12) |
|---|---|---|---|
| Có cả sự kiện của chính truy vấn (cận trên) | 26/42 | 34/42 | 33/42 |
| **Bỏ sự kiện của chính truy vấn (leave-one-event-out)** | **14/42** | **17/42** | **17/42** |
| Bộ trích luật không tìm thấy đường nào | 8/42 | 0/42 | 0/42 |

Cột 2: `data/rq3_e1b_hitrate.json`; cột 3: `data/rq3_e1b_hitrate_c3extractor.json`; cột 4: `data/rq3_e1b_hitrate_c5extractor.json` (cả ba tệp giữ nguyên, mỗi lần một tệp mới). Cận trên giảm 34 xuống 33 vì ca #26 nêu "D2" mà vùng ngập chuẩn không liệt kê: bộ trích giờ thấy D2, KB không có, nên trượt đúng như thiết kế bảo thủ.
KB nạp từ vùng ngập chuẩn (ground truth) đã duyệt; tên đường của truy vấn lấy từ bộ trích luật. Bản sửa cho bộ
trích đọc mọi câu (không chỉ câu có chữ "ngập") và gỡ danh sách "đường như: A, B (quận X)".
Luật vẫn **lấy thêm đường không có trong KB** (ví dụ "Song Hành Xa", "Tây Bùi Viện", "Nguyễn Thị Thập"), nên
cận trên chưa đạt 42/42. Điều kiện trúng "mọi đường đều có mục" là bảo thủ có chủ ý: đường được nêu mà KB chưa biết
thì để Perception quyết định.
**Ý nghĩa:** con số trung thực là cột leave-one-event-out (17/42 ≈ 40%): tiêu chí thời gian chỉ có lợi trên chưa
đầy nửa số truy vấn khi KB chưa có sự kiện đó; phần còn lại vẫn chậm như RQ1. Bản sửa **được chỉnh trên chính 42
kịch bản này**, nên mức tăng là trên tập dev, không phải ngoài mẫu.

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

## E1 và E4 đã chạy ở máy nhà (15/12/2026)

Khóa Gemini giả (`cache-only`), cache Perception `.perception_cache_rq2`, OSRM cục bộ: **0 lượt Gemini**. KB nạp
từ cache bằng `scripts/kb_build.py` ngay trước khi chạy (77 mục; 1 mục bị bước kiểm tra nhập loại là kịch bản #7).

| Lần chạy | Tệp | Cấu hình | Trúng KB | An toàn (so `results_rq2c_k2.csv`) |
|---|---|---|---|---|
| c2 (00:17) | `data/results_rq3_c2_20261215.csv` | bộ trích cũ | 28/42 | 35/42, 0 ca khác |
| c3 (00:24) | `data/results_rq3_c3_20261215.csv` | bộ trích đã sửa | **36/42** | 35/42, 0 ca khác |
| c4 (15/12 23:40, sau `fold_key` sửa) | `data/results_rq3_c4_20261215.csv` | bộ trích đã sửa + `fold_key` giữ họ "Dương" | **36/42** | 35/42, 0 ca khác; từng ca giống hệt c3 |
| c5 (16/12, sau khi giữ mã đường 2 ký tự và các sửa KB) | `data/results_rq3_c5_20261216.csv` | bộ trích giữ "D2" | **36/42** | 35/42, 0 ca khác; giống c4 từng ca về nguồn, tuyến, an toàn |

- **E4 (không thoái lui):** đạt ở cả bốn lần (c2 đến c5), từng ca trùng khớp với `results_rq2c_k2.csv`. Đây là kiểm tra hồi quy,
  không phải bằng chứng KB tốt hơn: KB nạp từ chính cache của 42 ca. c2 và c3 là hai cấu hình khác nhau; c2 là lần
  chạy trước khi sửa bộ trích, c3 sau khi sửa (cần review diff `45c04d9` trước khi dùng c3).
- **E1 (độ trễ):** ca trúng KB c3: trung vị 106 ms (trung bình 199 ms, tối đa 1309 ms; 36 ca); ca không trúng: trung vị
  106 ms (6 ca). Ở c2: trúng 89 ms (28 ca), không trúng 134 ms (14 ca). **Không dùng cột "không trúng" như độ trễ
  Gemini:** các ca đó đọc từ cache Perception (`perception_source = gemini` là phát lại cache), nên độ trễ Gemini thật
  chưa được đo. Muốn đo cần khóa thật và đồng ý số lượt.
- **Ca còn trượt ở c3 (6/42):** #7 và #39 do dữ liệu cache (tên đường sai; 0 vùng), #19, #25, #27, #38 vì tin nêu
  một đường (Song Hành Xa, Nguyễn Thị Thập, Song Hành QL22, "Tây Bùi Viện") mà KB không có. Trượt ở nhóm sau là có chủ
  ý, không sửa.
- Ca #31 ở c3 đi tuyến khác bản gốc (overhead 1,74 km so với 4,29 km), vẫn an toàn và cùng biên 194,6 m. Giải thích hợp lý
  (theo review của Antigravity, mới kiểm một nửa): bộ trích luật của KB chỉ bắt "Tô Ngọc Vân" (đã chạy lại, đúng), còn lần chạy
  Gemini gốc còn trích thêm vùng "chợ Thủ Đức" (2 vùng, 2 vòng phản tư); trúng KB nên chỉ né 1 vùng. Tương tự #26: bộ trích bỏ "D2"
  vì điều kiện độ dài tên đường > 2 ký tự. Hai ca này là trúng KB mà thiếu một vùng, nên số "36/42" nên đọc kèm lưu ý đó.
- **c5 (16/12):** thêm các sửa còn lại của review (mã đường 2 ký tự chỉ khi tra KB; `radius_m = 0` bị từ chối; `now` không múi giờ đọc là UTC; dòng sai ngày/số/trạng thái bị bỏ khi nạp; `get_kb()` tự nạp lại khi tệp đổi). Chạy lại offline, 0 lượt Gemini: trúng 36/42, an toàn 35/42, từng ca giống c4. Khác biệt duy nhất: ca #26 giờ trích đủ "D2" (precision 1,0 xuống 0,857, bằng bản Gemini gốc); vẫn trúng vì seed có D2.
- **c4 (sau sửa `fold_key`):** chạy lại offline bằng cache, 0 lượt Gemini, KB 77 mục như c3 (1 mục bị chặn, #7). Kết quả giống c3 từng ca
  (trúng 36/42, an toàn 35/42, cùng tuyến, cùng độ trễ trung vị 106 ms), nên lỗi họ "Dương" không đổi số nào ở bộ 42 ca. Lưu ý: geocoder
  công cộng (Nominatim, Photon) không ổn định, có lần "D2" không định vị được và seed chỉ 76 mục; đã dựng lại seed cho đến khi đủ 77.

## E2 — phát lại 42 bài có ngày đăng (nhánh `claude/rq3-e2-replay`, commit `405b684`, đã merge `claude/rq3-kb`)

Báo cáo đầy đủ: `docs/RQ3_E2_REPLAY_2026-12-15.md` trên nhánh đó (chưa merge vào nhánh này). **17 lượt Gemini** (16 cho 41 bài, 1 cho bài N42 thêm sau; cả hai
đều đã được đồng ý), mức tập vùng tránh, không định tuyến. Excerpt của N42 chưa có người đối chiếu nguyên văn.

| Điều kiện | Truy vấn có vùng cũ | Bỏ sót đường nêu đích danh | Trúng KB |
|---|---|---|---|
| C0/C1 | 0 | 4/82 | không áp dụng |
| C2, TTL 6 h, 12 h, 72 h | 0 | 4/82 | 0/42 |
| C2, không hạn | 41/42 (TB 25,5 vùng, đã gộp mỗi đường một lần) | 4/82 | 10/42 (mục cũ 25–2738 ngày) |
| Gazetteer 118 điểm | 42/42 | 11/82 | không áp dụng |

**Đọc đúng:** 42 bài trải 2011–2026, chỉ 6 cặp cách nhau dưới 24 h (cùng sự kiện) và 2 cặp khác sự kiện dưới 72 h,
nên "0 vùng cũ, 0 lần trúng" ở TTL thật là hệ quả của dữ liệu, không chứng minh KB tốt. Điều E2 chỉ ra được: **không
có hạn dùng thì KB mang vùng đã hết ngập vào gần như mọi truy vấn**.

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
không lưu khi có lỗi. `kb_build.py` nạp 77/78 mục từ cache (lần chạy 15/12); mục bị từ chối là #7 nói trên.
