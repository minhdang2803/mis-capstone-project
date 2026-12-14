# Góp ý 7: Ngập nhẹ vẫn đi được hay bỏ qua hết. Đã làm gì và khắc phục được gì

## Góp ý của thầy và nhược điểm của bài
Mỗi vùng ngập là một hình tròn cấm đi hoàn toàn. Perception có trích độ sâu và mức nghiêm trọng nhưng quyết định né chưa dùng chúng.

## Việc thực sự đã làm (14/12/2026, không gọi LLM)
1. Đọc mã xác nhận Reflector chỉ dùng vĩ độ, kinh độ và bán kính của vùng; độ sâu và mức nghiêm trọng chỉ được ghi log.
2. `scripts/analyze_cached_extractions.py` (nhánh `claude/rq3-kb`) phát lại cache Perception (42 kịch bản) và đếm những gì mô hình trích ra.

## Kết quả chính (80 vùng ngập trích ra)
- Chỉ 4/80 vùng có độ sâu (trung vị 75 cm); 27/80 không có nhãn mức nghiêm trọng; 0/80 mang nhãn "nhẹ".
- Nhãn mức nghiêm trọng thường gặp: "ngập nặng" (17), "ngập sâu" (11), "ngập cục bộ" (8), "ngập nửa bánh xe" (4).

## Khắc phục được gì
- Xác nhận bằng số liệu rằng hạn chế này là thật và nói được nguyên nhân: dữ liệu hiện có toàn tin ngập nặng và gần như không có độ sâu.
- Chỉ ra vì sao chưa thể làm thí nghiệm "bỏ qua vùng nhẹ": không có đủ ca nhẹ để đánh giá.

## Chưa khắc phục được
- Chưa làm quy tắc "ngập nhẹ vẫn đi được", vì làm vậy phải sửa `app/agents/` (cần bạn đồng ý và Antigravity review) và chưa có dữ liệu kiểm.
- Muốn làm cần thu thêm ca ngập nhẹ có độ sâu thật (giai đoạn 2).

## Tệp liên quan
- `rq3_cached_extractions.json` (bản sao, nguồn trên nhánh `claude/rq3-kb`).
- Mã: nhánh `claude/rq3-kb`: `scripts/analyze_cached_extractions.py`.
