# 02 · Kỹ thuật AI engineering trong repo

Mỗi mục: **vấn đề** → **cách làm ở đây** (có đường dẫn) → **vì sao / đánh đổi** → **ở production sẽ
làm thêm gì**. Số liệu chứng minh nằm ở `03_DANH_GIA_VA_SO_LIEU.md`.

---

## 1. Structured output thay vì parse văn bản tự do

- **Vấn đề:** LLM trả lời văn xuôi, code phía sau cần danh sách có trường rõ ràng.
- **Ở đây:** lược đồ Pydantic `FloodHazardEntity` / `FloodNewsExtraction` (`app/agents/perception.py:18`),
  gọi `model.with_structured_output(FloodNewsExtraction)`. Mỗi trường có `description` tiếng Việt kèm
  ví dụ — mô tả trường chính là một phần của prompt.
- **Đánh đổi:** trường tùy chọn (`Optional`) giảm lỗi validate nhưng để mô hình bỏ trống khi không
  chắc; prompt nói rõ "không có số đo thì để null" và "không tự bịa thêm tên đường hay số đo".
- **Production:** version lược đồ cùng prompt; log các lần validate thất bại.

## 2. Tách vai: LLM chỉ làm phần cần ngôn ngữ

- **Vấn đề:** một tác tử LLM tự đọc tin, tự gọi geocode, tự tìm đường (B2) vừa chậm vừa hay sai.
- **Ở đây:** Perception là lệnh gọi LLM duy nhất; Reasoning và Reflector là code tất định.
- **Vì sao:** việc kiểm tra "lộ trình có cắt vùng tròn không" là bài toán hình học có đáp án đúng.
  Giao nó cho LLM là đổi một phép tính chắc chắn lấy một phỏng đoán.
- **Bằng chứng:** Proposed 35/42, B2 4/42; Proposed 1 lượt LLM, B2+ khoảng 8 lượt.

## 3. Orchestration bằng đồ thị trạng thái (LangGraph)

- **Ở đây:** `StateGraph(AgentState)`, ba node, một `add_conditional_edges` cho vòng lặp
  (`app/services/workflow_service.py:17`). Trạng thái là `TypedDict` nên mọi bước đều thấy và ghi
  `logs`, `history`, `best_attempt`.
- **Đối chiếu:** `app/agents/single_agent.py` viết tay vòng tool calling (gửi messages → đọc
  `ai.tool_calls` → chạy tool → trả `ToolMessage`), giới hạn `max_steps`. Đọc cả hai để thấy framework
  làm gì cho bạn và vòng lặp agent thực chất đơn giản ra sao.
- **Bài học:** vòng lặp phải có **ngân sách** (`max_reflections`, `max_steps`) và **điều kiện dừng khi
  không cải thiện**, nếu không agent quay vô hạn.

## 4. Tool calling và tool thiết kế cho LLM

- **Ở đây:** `StructuredTool.from_function` với docstring làm mô tả tool; tool trả về dict có `error`
  thay vì ném exception, để LLM đọc được và tự sửa (`single_agent.py:59`).
- **B2+:** thêm `check_route_safety` trả về vi phạm kèm `closest_point`, tức là cho LLM *thông tin để
  sửa*, không chỉ "sai". Dù vậy B2+ vẫn kém Proposed và đi vòng dài hơn: có công cụ kiểm tra chưa đủ,
  cách *tìm* lối vòng mới là phần khó.
- **Bài học:** đầu ra của tool phải gọn (B2 chỉ trả `distance_m`, `duration_s`, `n_vertices`, không
  đổ cả polyline vào ngữ cảnh).

## 5. Bộ kiểm tra tất định (verifier) thay cho LLM-as-judge

- **Ở đây:** Reflector đo khoảng cách điểm–đoạn trên phép chiếu phẳng cục bộ (`app/core/geometry.py`).
  Đo tới **đoạn**, không tới đỉnh: lỗi kinh điển là polyline thưa có hai đỉnh ngoài vùng nhưng đoạn
  nối đi xuyên qua.
- **Vì sao:** khi có tiêu chí đúng/sai kiểm được bằng code, hãy dùng code. LLM-as-judge chỉ dành cho
  chỗ không có tiêu chí như vậy.

## 6. Self-correction có tìm kiếm, không chỉ "thử lại"

- **Ở đây:** Reflector v1 đặt một waypoint vuông góc; v2 quét 64 ứng viên quanh vùng, chấm cả lộ
  trình, ưu tiên vòng gần (`reflector.py:108`). Hàm chấm là bộ ba có thứ tự
  `(số vi phạm, độ lấn, quãng đường)` — so sánh tuple thay vì gộp thành một số có trọng số tùy tiện.
- **Bằng chứng:** với Perception hoàn hảo, v1 21/42, v2 38/42. Tăng v1 từ 2 lên 5 vòng chỉ từ 14 lên
  20: thiếu **không gian tìm kiếm**, không phải thiếu số lần thử. RQ2 xác nhận: 0→1 vòng tăng 12→34,
  thêm vòng nữa gần như không đổi.
- **Luôn giữ phương án tốt nhất** (`best_attempt`): hết ngân sách thì trả về tuyến ít vi phạm nhất và
  nói thật `is_safe=False`.

## 7. Grounding: từ tên trong văn bản tới tọa độ đáng tin

- **Ở đây:** `geocode_street` (`app/services/geocoding_service.py:80`): gazetteer nội bộ trước, rồi
  Nominatim, Photon. Kết quả ngoài chỉ được nhận nếu là đường đúng tên, nằm trong bbox TP.HCM, và hai
  dịch vụ (nếu cùng trả lời) cách nhau ≤ 2 km; lệch nhau thì **từ chối đoán**.
- **Bài học:** tên đúng chưa đủ — kịch bản #39 Perception đọc đúng tên nhưng định vị sai. Đo riêng
  *extraction recall* (đọc ra tên) và *grounding accuracy* (tọa độ trong 500 m của ground truth).

## 8. Fallback có kiểm soát và chế độ strict

- **Ở đây:** Gemini lỗi → so khớp gazetteer (`perception.py`, nhánh `gazetteer_fallback`); `strict=True`
  thì ném lỗi. Hết quota ngày (`LLMDailyQuotaExhausted`) **luôn** ném, không bao giờ âm thầm fallback.
  `perception_source` ghi rõ kết quả đến từ đâu.
- **Vì sao:** fallback âm thầm trong benchmark làm số liệu sai mà không ai biết. Benchmark chạy strict.

## 9. Gọi LLM bền vững: throttle, retry, quota

- **Ở đây:** `app/services/llm.py`: giãn cách tối thiểu giữa các lệnh gọi (quota theo phút), retry lũy
  thừa cho 503/429/500/timeout, nhận diện quota ngày qua chuỗi `PerDay` để dừng ngay. Thời gian chờ
  cộng vào `WAIT_S` để benchmark **trừ ra khỏi độ trễ đo được**.
- **Thực tế gặp:** đêm 07/12/2026 Gemini trả 503 bốn lần liền dù quota còn; lượt chạy thử RQ2 có 11/42
  dòng lỗi. Quy tắc rút ra: lượt có dòng lỗi thì so sánh không sạch, chạy lại chứ không báo cáo.

## 10. Cache theo nội dung (content-addressed)

- **Ở đây:** `app/services/perception_cache.py`. Khóa = sha256(tên model + toàn bộ prompt) — đổi model,
  đổi chữ trong prompt hay đổi bài báo đều là trượt, không bao giờ trúng nhầm bản cũ. Lưu **đầu ra
  thô của LLM trước geocoding**, nên các bước sau vẫn chạy thật. Ghi nguyên tử (`mkstemp` +
  `os.replace`), mục hỏng hay sai lược đồ thì coi như trượt; cache không bao giờ làm hỏng lượt chạy.
- **Dùng để làm gì:** thí nghiệm RQ2 đổi *chỉ* số vòng phản tư, nên Perception phải giống hệt ở mọi
  mức. Cache biến biến thiên của LLM thành hằng số và tiết kiệm quota. Độ trễ trung vị ở lượt ấm còn
  khoảng 0,1 s so với 2,0 s khi gọi Gemini.

## 11. Knowledge base có hạn dùng và cổng duyệt (một dạng retrieval)

- **Ở đây:** `app/services/knowledge_base.py`. Mỗi mục có nguồn, thời điểm đăng, độ tin cậy 1–3, hạn
  dùng (mưa 6 giờ, triều 12 giờ) và trạng thái `pending/approved/rejected`.
- **Quy tắc trúng:** luật trích ít nhất một đường và **mọi** đường đều có mục approved còn hạn; thiếu
  một đường thì cả truy vấn đi Gemini — không trộn hai nguồn.
- **Cổng chống hallucination khi nạp:** `validate_hazard` từ chối mục có tên đường không xuất hiện
  nguyên văn trong bài (bỏ dấu, không phân biệt hoa thường), tọa độ ngoài TP.HCM, bán kính ngoài
  (0, 2000] m.
- **Bài học lớn nhất (E2):** không có hạn dùng, KB kéo vùng ngập cũ vào 41/42 truy vấn (trung bình
  25,5 vùng cũ mỗi truy vấn). Với dữ liệu thời sự, **freshness quan trọng ngang relevance**. Và với
  hạn dùng thật, KB trúng 0/42 vì các bài cách nhau nhiều năm — KB chưa chứng minh được lợi ích trên
  dữ liệu này. Đây là kết quả âm, được báo cáo như vậy.
- **So với RAG thường:** không có embedding; khóa là tên đường đã chuẩn hóa (`fold_key`). Lỗi thật đã
  gặp: cắt tiền tố "đường" *sau* khi bỏ dấu làm họ "Dương" bị cắt nhầm — chuẩn hóa văn bản tiếng Việt
  phải làm đúng thứ tự.

## 12. Thu thập dữ liệu bằng luật, có đánh giá

- **Ở đây:** `app/ingestion/news_collector.py`: đọc RSS 10 đầu báo, lọc "ngập" theo nghĩa sự kiện (loại
  "rừng ngập mặn", "chống ngập", "nguy cơ ngập"), loại bài ở tỉnh khác, tôn trọng `robots.txt`, 1
  lượt/giây. Gắn `review_hints` thay vì tự loại khi luật không chắc.
- **Trung thực về số:** recall tên đường 0,889 là số **trên tập phát triển** (luật đã chỉnh khi nhìn
  chính 41 bài đó; trước khi chỉnh là 0,663). Đã dừng chỉnh để không làm số đẹp giả.
- **Giới hạn thật:** RSS chỉ giữ 7 giờ đến 3 ngày, nên chạy định kỳ vẫn bỏ sót. Bộ mở rộng phải đọc
  sitemap lưu trữ (`scripts/harvest_flood_archive.py`).

## 13. Đo hallucination trực tiếp

- **Ở đây:** `scripts/hallucination_metric.py` phát lại cache Perception (0 lượt Gemini) và kiểm từng
  thuộc tính có căn cứ trong bài không: tên đường, phường, độ sâu, khung giờ. Khoảng tin cậy Wilson.
- **Kết quả:** tên đường không có trong bài 1/80 vùng (CI 95% 0,2–6,8%); phường 1/6; độ sâu 1/4.
- **Bài học:** kiểm theo văn bản bắt được *bịa*, nhưng **không** bắt được *định vị sai* khi tên đúng
  (#39). Cần cả hai loại kiểm tra.

## 14. Làm việc với ít quota: chi phí là ràng buộc thiết kế

- Khoảng 500 lượt Gemini/ngày dùng chung. Mỗi kịch bản: Proposed và B1+ 1 lượt, B2 khoảng 3, B2+
  khoảng 8. `scripts/run_rq2_ablation.py` in kế hoạch và số lượt ước tính, chỉ chạy thật khi có `--yes`, và từ chối ghi đè tệp kết quả cũ; benchmark `tests/run_rq1_experiment.py` chạy kiểm tra kết nối (preflight) trước và dừng hẳn khi hết quota ngày.
- Các phân tích phụ (trần định tuyến, độ nhạy bán kính, sự cố khác, hallucination, E2) đều thiết kế
  để chạy **0 lượt Gemini**: đưa ground truth vào thay Perception (oracle), hoặc phát lại cache.
- `scripts/verify_frozen_results.py` chứng minh kết quả cũ vẫn mô tả đúng hệ đã đóng băng mà không
  cần chạy lại, nhờ chạy lại phần tất định (B1) và so từng dòng.

---

## Bảng tra nhanh: kỹ năng AI Application Engineer → nơi xem trong repo

| Kỹ năng | Xem ở |
|---|---|
| Prompt + structured output | `app/agents/perception.py` |
| Agent loop, tool calling | `app/agents/single_agent.py` |
| Multi-agent orchestration | `app/services/workflow_service.py` |
| Guardrail / verifier tất định | `app/agents/reflector.py`, `app/core/geometry.py` |
| Retry, rate limit, lỗi upstream | `app/services/llm.py`, `app/services/osrm_service.py`, `app/api/v1/endpoints/routing.py` |
| Caching | `app/services/perception_cache.py`, `app/services/osrm_service.py` |
| Knowledge base, freshness, human-in-the-loop | `app/services/knowledge_base.py`, `scripts/kb_build.py` |
| Data pipeline | `app/ingestion/news_collector.py`, `scripts/harvest_flood_archive.py`, `scripts/build_extended.py` |
| Evaluation harness | `app/services/evaluation.py`, `tests/run_rq1_experiment.py` |
| Thống kê cho đánh giá | `scripts/analyze_heldout.py`, `scripts/analyze_rq2.py`, `scripts/rq2_stats.py` |
| Test offline với mock | `tests/conftest.py`, `tests/test_*.py` |
| Đóng gói, triển khai | `Dockerfile`, `docker-compose*.yml` (bản prod chưa thử trên server thật) |
