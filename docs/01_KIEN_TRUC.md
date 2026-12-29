# 01 · Kiến trúc hệ thống

## Bài toán

Đầu vào: một đoạn tin tiếng Việt ("Mưa lớn chiều 18-9 khiến đường Lý Tế Xuyên và Linh Đông ngập nặng…"),
một điểm đi và một điểm đến ở TP.HCM. Đầu ra: lộ trình ô tô **không đi vào vùng ngập** mà tin nhắc tới,
kèm cờ `is_safe` cho biết hệ thống có chắc không.

Cái khó nằm ở chỗ nối hai thế giới: văn bản tự do (việc của LLM) và hình học trên mạng đường (việc của
thuật toán). OSRM tìm đường rất giỏi nhưng không biết gì về ngập; LLM đọc tin giỏi nhưng không đáng tin
khi tự tính lộ trình.

## Luồng chính (LangGraph `StateGraph`)

```
news_context ─► Perception ─► Reasoning ─► Reflector ─┬─ an toàn / hết ngân sách ─► END
               (Gemini +      (OSRM)       (hình học, │
                geocoding)       ▲          không LLM) │ vi phạm
                                 └──── waypoint vòng ──┘
```

| Tác tử | Tệp | Việc | Có gọi LLM? |
|---|---|---|---|
| Perception | `app/agents/perception.py:62` | Trích danh sách đường ngập (structured output), geocode thành tâm + bán kính | **Có, 1 lần** |
| Reasoning | `app/agents/reasoning.py:5` | Gọi OSRM; vòng đầu lấy cả lộ trình thay thế và giữ tuyến ít vi phạm nhất | Không |
| Reflector | `app/agents/reflector.py:226` | Kiểm từng **đoạn** polyline với từng vùng; vi phạm thì tìm waypoint vòng và trả về Reasoning | Không |

Đồ thị dựng ở `app/services/workflow_service.py:17`: ba node, một cạnh có điều kiện
(`_after_reflector`) quay lại Reasoning khi `should_retry` bật. Trạng thái chung là một `TypedDict`
(`app/models/state.py`), mỗi node đọc và ghi vào đó.

**Ý tưởng thiết kế cốt lõi:** LLM chỉ làm đúng một việc nó giỏi (đọc tin), còn kiểm tra và sửa lộ trình
là code tất định. Kết quả: 1 lượt LLM mỗi truy vấn, lỗi tái lập được, và bước kiểm tra không thể
"hallucinate" rằng lộ trình an toàn.

## Từng bước chi tiết

### 1. Perception

1. (Tùy chọn, `KB_ENABLED`) Tra knowledge base: nếu **mọi** đường trong tin đều có mục đã duyệt còn
   hạn thì dùng luôn, không gọi LLM.
2. Dựng prompt tiếng Việt kèm tin, gọi `ChatGoogleGenerativeAI(...).with_structured_output(FloodNewsExtraction)`
   với `temperature=0`. Lược đồ Pydantic `FloodHazardEntity` có `street`, `ward`, `district`,
   `depth_cm`, `time_window`, `severity`, `reason`.
3. (Tùy chọn, `PERCEPTION_CACHE_ENABLED`) Trước khi gọi, tra cache theo sha256(model + prompt).
4. Geocode từng đường: gazetteer 118 điểm đen → Nominatim → Photon; dịch vụ ngoài phải trả về đúng
   một con đường mang tên đó trong bbox TP.HCM, và nếu cả hai trả lời thì phải cách nhau ≤ 2 km.
5. Lỗi LLM: chế độ thường rơi về so khớp gazetteer; chế độ `strict` ném `PerceptionError`. Hết quota
   ngày luôn ném lỗi, không bao giờ giả làm kết quả gazetteer. `perception_source` ghi lại nguồn.

### 2. Reasoning

Không có waypoint: xin OSRM các lộ trình thay thế, chấm từng tuyến bằng bộ ba
`(số vùng vi phạm, tổng độ lấn vào vùng, quãng đường)` và lấy tuyến nhỏ nhất. Có waypoint: đi qua
chúng theo thứ tự chiếu trên đường thẳng đi–đến.

### 3. Reflector

- `find_violations` (`reflector.py:15`) đo khoảng cách từ tâm vùng tới **từng đoạn** của polyline
  (`app/core/geometry.py:46`), không chỉ tới các đỉnh — một đoạn dài có thể cắt ngang vùng trong khi
  cả hai đỉnh đều ở ngoài.
- Có vi phạm và còn ngân sách: **ring search** (v2, mặc định, `reflector.py:108`) đặt 16 hướng × 4
  vòng (bán kính + 150/300/600/1000 m) quanh mỗi vùng vi phạm, snap vào đường bằng OSRM `/nearest`, bỏ
  điểm xa đường > 200 m hoặc nằm trong vùng khác, gọi OSRM cho từng ứng viên, chấm **cả lộ trình** với
  **mọi** vùng. Duyệt vòng trong trước, dừng ngay khi có vòng cho tuyến sạch.
- Hết ngân sách (mặc định 2 vòng) hoặc không cải thiện được: trả về **lộ trình ít vi phạm nhất đã
  thấy** với `is_safe=False`. Hệ thống không bao giờ nói dối là an toàn.
- v1 `perpendicular` (`reflector.py:45`) giữ lại để so sánh: một waypoint vuông góc với hướng đi.

## Các hệ so sánh (baseline)

| Hệ | Tệp | Mô tả |
|---|---|---|
| B1 | `app/services/baselines.py:8` | OSRM thuần, không biết ngập |
| B1+ | `app/services/baselines.py:13` | Perception + lộ trình thay thế của OSRM, không phản tư (ablation) |
| B2 | `app/agents/single_agent.py:35` | Một tác tử Gemini tự gọi tool `geocode_street`, `get_route` |
| B2+ | như trên, `verify=True` | B2 thêm tool `check_route_safety` (chính phép kiểm của Reflector) |
| Proposed | `app/services/workflow_service.py:33` | Perception → Reasoning ⇄ Reflector |

B2+ trả lời câu hỏi quan trọng nhất của thiết kế: B2 thua vì *thiếu bộ kiểm tra* hay vì *một tác tử
làm mọi việc*? (Đáp án ở `03_DANH_GIA_VA_SO_LIEU.md`.)

## Các phần phụ

| Phần | Tệp | Ghi chú |
|---|---|---|
| API FastAPI | `app/main.py`, `app/api/v1/endpoints/routing.py` | Lỗi OSRM/Perception thành HTTP 503, không crash |
| Bọc gọi LLM | `app/services/llm.py` | Throttle, retry lũy thừa, phân biệt quota phút và quota ngày |
| Cache Perception | `app/services/perception_cache.py` | Khóa theo nội dung, ghi nguyên tử, hỏng thì coi như trượt |
| Cache OSRM | `app/services/osrm_service.py` | Cache đĩa theo sha256(URL + tham số), retry HTTP |
| Knowledge base | `app/services/knowledge_base.py` | Mục có nguồn, độ tin cậy, hạn dùng, trạng thái duyệt |
| Thu thập tin | `app/ingestion/news_collector.py` | RSS + luật, tôn trọng robots.txt, không LLM |
| Chấm điểm | `app/services/evaluation.py` | Một trọng tài chung cho mọi hệ, chấm theo ground truth |
| Benchmark | `tests/run_rq1_experiment.py` | Chạy mọi hệ trên cùng kịch bản, ghi CSV + summary JSON |
| Phân tích | `scripts/analyze_*.py`, `scripts/rq2_stats.py` | McNemar, Clopper–Pearson, Wilson, Newcombe, TOST, Holm |

## Cấu hình (`app/core/settings.py`)

Mọi tham số đọc từ biến môi trường, có mặc định. Đáng chú ý: `DEFAULT_HAZARD_RADIUS_M=350`,
`DEFAULT_MAX_REFLECTIONS=2`, `DETOUR_BEARINGS=16`, `DETOUR_RING_OFFSETS_M=(150,300,600,1000)`,
`GEMINI_MODEL=gemini-3.1-flash-lite`, các cờ `PERCEPTION_CACHE_ENABLED`, `KB_ENABLED` (mặc định tắt).
Tham số ring search được **chốt trước khi chạy benchmark** để không tinh chỉnh theo chính bộ kiểm tra.

## Đọc code theo thứ tự nào

1. `app/models/state.py` — trạng thái chung.
2. `app/services/workflow_service.py` — đồ thị.
3. `app/agents/perception.py` — prompt, lược đồ, fallback.
4. `app/core/geometry.py` rồi `app/agents/reflector.py` — phần thuật toán.
5. `app/agents/single_agent.py` — vòng tool calling viết tay, để so với LangGraph.
6. `app/services/evaluation.py` rồi `tests/run_rq1_experiment.py` — cách đo.
7. `tests/test_reflector.py`, `tests/test_workflow.py` — cách mock OSRM và Gemini để test offline.
