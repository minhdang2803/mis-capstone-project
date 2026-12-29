# RQ3 — thiết kế knowledge base (bản nháp 14/12/2026)

Trạng thái: **bản nháp để sếp và thầy duyệt**, chưa có dòng code nào. Các ngưỡng và giá trị mặc định dưới
đây là đề xuất, đánh dấu **[cần duyệt]**; chốt xong mới ghi vào giao thức đăng ký trước.
Khung đã viết vào luận văn (tab V2, Mục 7.2): RQ3 là chất lượng vận hành với hai tiêu chí, **dữ liệu thời
gian thực** và **thời gian tính toán**.

## 0. Bản thử nghiệm đã dựng khác thiết kế ở đâu (cập nhật 21/12/2026)

Tài liệu dưới đây là thiết kế gốc ngày 14/12. Bản thử nghiệm (nhánh `claude/rq3-kb`, E2 ở `claude/rq3-e2-replay`) khác ở năm điểm;
mã là chuẩn, tài liệu này chỉ ghi ý định. Phần chưa dựng để lại cho giao thức `RQ3_PROTOCOL.md` của giai đoạn 2.

| Thiết kế ghi | Bản thử nghiệm làm | Ghi chú |
|---|---|---|
| Mục 2: trượt KB thì gọi Gemini rồi đưa kết quả vào hàng chờ `pending` | Trượt KB chỉ gọi Gemini; **không** tự đưa vào hàng chờ | Nạp KB bằng `scripts/kb_build.py` (từ cache, người duyệt giả lập `experiment-seed`) |
| E3 đo độ trễ tới lúc tuyến đổi và độ nhạy theo TTL | E3 (`scripts/run_rq3_kb.py`) kiểm hành vi hết hạn bằng đồng hồ giả lập và đo đánh đổi của truy vấn hành lang `near()` | `near()` chưa nối vào luồng định tuyến |
| Mục 5: điều kiện C0, C1, C2 | E1/E4 chạy qua `tests/run_rq1_experiment.py`, tên lần chạy c2 đến c5 (`KB_ENABLED` và cache Perception cùng bật) | c2 bộ trích cũ; c3 bộ trích mới; c4 sửa `fold_key`; c5 sửa các lỗi sau review vòng 1 |
| E2: 41 bài, đo km đi vòng, TTL theo nguyên nhân | E2 42 bài (thêm N42), ở mức tập vùng tránh, **không định tuyến**; TTL đồng nhất 6/12/72 giờ và không hạn | Báo cáo `docs/thi_nghiem/RQ3_E2_REPLAY_2026-12-15.md` |
| `scripts/run_rq3_kb.py` chạy E1, E1b, E3, E4 | Script đó chỉ chạy E1b và E3; E1 và E4 chạy qua `tests/run_rq1_experiment.py` | Lệnh ở `docs/thi_nghiem/RQ3_PRELIM_2026-12-14.md` |

## 1. Vì sao cần KB (đối chiếu với RQ1)

| Lỗ hổng của RQ1 | KB xử lý thế nào |
|---|---|
| Độ trễ trung vị 2,0 s, p95 15,1 s, chỉ 59,5% dưới 3,5 s; mục tiêu < 3,5 s chưa đạt. Perception là lệnh gọi LLM duy nhất | Trúng KB thì bỏ lệnh gọi Gemini |
| Tin đã duyệt không được lưu: mỗi truy vấn trích lại từ đầu | KB là nơi lưu tin đã duyệt, có nguồn và thời điểm |
| Tin cũ không bao giờ hết hạn: vùng đã hết ngập vẫn bị né | Mỗi mục có hạn dùng; hết hạn thì không dùng |

Không giải quyết (ghi là hạn chế): độ chính xác của Perception (#7, #39), bốn ca định tuyến chưa giải.

## 2. Vị trí trong hệ thống

Chỉ đổi **Perception**. Reasoning và Reflector giữ nguyên, nhận cùng định dạng `avoid_points`.

```
tin (news_context) ──► rule trích tên đường (đã có ở app/ingestion)
                         │
          mọi đường đều có mục còn hạn, đã duyệt?
             │ có (trúng KB)                  │ không (trượt)
             ▼                                ▼
   avoid_points từ KB                 Gemini như RQ1 (perception_source = gemini)
   (perception_source = kb)           └► kết quả vào hàng chờ duyệt, KHÔNG dùng ngay
             └──────────────► Reasoning ► Reflector
```

- **Định nghĩa trúng KB (ghi trước):** rule trích ít nhất một đường và **mọi** đường được trích đều có mục
  `approved` còn hạn. Một đường lạ thì cả truy vấn đi đường Gemini; không trộn hai nguồn trong một truy vấn.
- Mục chưa duyệt (`pending`) không bao giờ ảnh hưởng truy vấn. Đây là điểm an toàn chống hallucination.
- Cờ `KB_ENABLED` mặc định **tắt**: tắt thì hành vi như `rq1-frozen` (giống cách cache Perception đang làm).

## 3. Lược đồ một mục

| Trường | Nguồn | Ghi chú |
|---|---|---|
| `id`, `street`, `ward`, `district` | Perception (Gemini) hoặc nhập tay | Chuẩn hóa tên đường như gazetteer |
| `lat`, `lon`, `radius_m` | Geocoding (gazetteer, Nominatim, Photon) | `radius_m` mặc định 350 như mô hình RQ1 |
| `depth_cm`, `severity`, `reason` | Perception | Có thể rỗng |
| `source_url`, `outlet`, `excerpt` | `data/news_candidates.json` / lớp thu thập tin | `excerpt` chép nguyên văn |
| `posted_at` | ngày đăng bài | Lớp thu thập ghi `event_date = ngày đăng` (hạn chế đã biết) |
| `reliability` | người duyệt | 1 = cơ quan chức năng hoặc ≥ 2 nguồn; 2 = một đầu báo lớn; 3 = mạng xã hội hoặc chưa kiểm |
| `expires_at` | tính từ `posted_at` + TTL theo `reason` | TTL mặc định **[cần duyệt]**: mưa 6 h, triều cường 12 h; kiểm độ nhạy ở E3 |
| `review_status` | người duyệt | `pending` / `approved` / `rejected`; ghi cả `reviewer`, `reviewed_at` |

Lưu trữ: một tệp JSON Lines hoặc SQLite cục bộ; chưa cần dịch vụ ngoài. Truy vấn theo tên đường chuẩn hóa.
`reliability` chỉ dùng để **lọc** theo ngưỡng cấu hình (mặc định nhận 1 và 2); không biến thành xác suất.

## 4. Ba điều kiện so sánh

| | Mô tả | Code mới? |
|---|---|---|
| **C0** | Không dùng KB, không cache: như RQ1 | Không |
| **C1** | Chỉ cache Perception theo hash của tin (`PERCEPTION_CACHE_ENABLED=true`, đã có từ RQ2) | Không |
| **C2** | KB đầy đủ: tra theo tên đường, có hạn dùng, có độ tin cậy, có duyệt | Có |

Phần chênh C1 và C2 mới là đóng góp của KB. C1 đã nhanh sẵn khi gặp lại **đúng** văn bản; C2 còn trúng khi một
tin **khác** nhắc cùng đường còn hạn, và là chỗ duy nhất biết hết hạn. Nếu không có tách này thì không phân
biệt được "KB nhanh" với "cache nhanh".

## 5. Thí nghiệm và đầu ra

| | Đo gì | Cách làm | Gemini |
|---|---|---|---|
| **E1** độ trễ | trung vị và p95, **tách ca trúng và ca trượt**, kèm tỷ lệ trúng | 42 kịch bản × C0, C1, C2. Nạp KB từ cache Perception đã có (`.perception_cache_rq2`, 42 mục) | 0 nếu chỉ dùng cache |
| **E1b** tỷ lệ trúng trung thực | tỷ lệ trúng khi **bỏ sự kiện của chính truy vấn** (leave-one-event-out) | Nạp KB từ mọi sự kiện trừ sự kiện đang hỏi, đếm trúng | 0 |
| **E2** phát lại | số lần né vùng đã hết ngập (và km đi vòng thừa), số lần bỏ sót vùng mới, so C0, C1, C2 và gazetteer tĩnh | Phát lại 41 bài có ngày đăng theo thứ tự thời gian | ≤ 41, cần duyệt |
| **E3** cập nhật và hết hạn | độ trễ từ lúc duyệt đến lúc tuyến đổi; tỷ lệ tin hết hạn bị bỏ đúng | Chuỗi tin mô phỏng, đồng hồ giả lập | 0 |
| **E4** không thụt lùi | tỷ lệ né ngập trên 42 kịch bản ở C2 so với 35/42 | Chạy lại, so từng ca | 0 nếu dùng cache |
| **E5** (tùy chọn) | số tọa độ sai mà KB chặn nhờ yêu cầu hai nguồn | Cần dữ liệu có nhãn | cần duyệt |

Ngưỡng đề xuất **[cần duyệt]**: p95 ≤ 3,5 s trên ca trúng KB; E4 ≥ 35/42; tin hết hạn không còn bị né: 100%
trên chuỗi mô phỏng.

## 6. Giới hạn phải ghi thẳng trong báo cáo

1. **Tiêu chí thời gian gần như đúng theo cấu tạo** trên ca trúng: bỏ lệnh gọi LLM thì chỉ còn định tuyến
   (p95 ≈ 0,7 s ở RQ1). Vì vậy báo cáo cả đường trượt (vẫn chậm như RQ1) và tỷ lệ trúng; con số tỷ lệ trúng
   mới là phần thông tin.
2. **E4 mang tính vòng tròn** nếu KB nạp từ chính các tin của 42 kịch bản: kết quả là kiểm tra hồi quy, không
   phải bằng chứng chất lượng. Gọi đúng tên là "kiểm tra không thụt lùi".
3. **Bộ held-out 20 ca không được chạy lại.** Mọi thí nghiệm RQ3 dùng 42 kịch bản và 41 bài; số liệu RQ1 giữ
   nguyên ở tag `rq1-frozen`.
4. `posted_at` thay cho thời điểm ngập thật; TTL là giả định, nên E3 báo cáo độ nhạy theo TTL.
5. 41 bài là tập nhỏ; E2 là phân tích mô tả, không có kiểm định thống kê mạnh.
6. Quy trình duyệt do một người thực hiện; ghi rõ trong hạn chế.

## 7. Việc cần làm, theo thứ tự

1. Sếp và thầy duyệt: định nghĩa trúng KB, TTL, ngưỡng, và phạm vi E1–E4 (E5 có làm không).
2. Nhánh `claude/rq3-kb` tách từ `rq1_luanvan_final`: module `app/services/knowledge_base.py` sau cờ
   `KB_ENABLED` mặc định tắt, nối vào Perception; test chứng minh cờ tắt thì kết quả như cũ. **Đụng
   `app/agents/` nên cần sếp đồng ý (luật 4 của AGENTS.md); Antigravity review.**
3. Nạp KB từ cache + `news_candidates.json`; viết `scripts/run_rq3_kb.py` (E1, E1b, E3, E4), từ chối ghi đè.
4. Chạy thử sơ bộ trên máy nhà (cần Docker/OSRM) cho hội đồng 28/12; ghi rõ là sơ bộ.
5. Giao thức đăng ký trước `RQ3_PROTOCOL.md`, đóng băng bằng tag `rq3-frozen` trước lượt chạy chính.
