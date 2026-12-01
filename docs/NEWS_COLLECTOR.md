# Lớp thu thập tin (khoảng trống 2.5) — 01/12/2026

Lấp khâu duy nhất còn làm tay trong chuỗi tin → kịch bản: sinh ra `data/news_candidates.json`.
Không gọi LLM, không tốn quota Gemini. Không sửa `app/agents/` hay `app/services/` (bản đóng băng
`rq1-frozen` giữ nguyên); mã mới nằm ở `app/ingestion/`.

## Cách hoạt động

| Bước | Việc | Mã |
|---|---|---|
| 1 | Đọc RSS của 10 đầu báo (RSS 2.0 hoặc Atom; tự giải nén gzip thiếu header) | `parse_feed`, `Fetcher` |
| 2 | Giữ tin có chữ "ngập"/"triều cường" theo nghĩa sự kiện, trong cửa sổ thời gian | `is_flood_text` |
| 3 | Tải bài (tôn trọng `robots.txt`, 1 lượt/giây, User-Agent chung); chỉ giữ bài đặt vụ ngập ở TP.HCM | `build_candidate` |
| 4 | Trích tên đường bằng luật + danh mục điểm ngập; chép nguyên văn một câu làm đoạn trích | `find_streets`, `pick_excerpt` |
| 5 | Bỏ bài đã có (URL chuẩn hóa, tiêu đề); ghi tệp mới, không sửa tệp cũ | `collect`, `scripts/collect_news.py` |

Luật lọc chính và lý do (mỗi luật xuất phát từ một lỗi thấy được khi chạy thật ngày 01/12):

- "ngập tràn", "ngập ngừng", "rừng ngập mặn" không phải tin ngập; "chống/xóa/giảm/phòng ngập" là
  tin dự án, "nguy cơ ngập" là dự báo.
- Tiêu đề hoặc câu mở đầu nêu tỉnh khác mà không nêu TP.HCM thì loại: tên đường không đủ để định vị,
  vì Điện Biên Phủ, Phạm Văn Đồng… có ở nhiều thành phố (bài ngập Nha Trang 28/11 lọt ở bản đầu).
- Phải có ít nhất một câu nói về ngập mà nêu TP.HCM hoặc một đường trong danh mục điểm ngập.
- Tin hạ tầng và dự báo **không bị loại** mà được gắn `review_hints` để người duyệt lọc nhanh: luật
  không phân biệt chắc chắn được "tin về ngập" với "sự kiện ngập".

## Đánh giá trên 41 bài đã kiểm tay

`scripts/eval_news_collector.py` → `data/news_collector_eval_20261201.json`. Bỏ bước RSS (bài cũ không
còn trong feed), tải thẳng từng bài.

| Chỉ số | Giá trị |
|---|---|
| Bài tải được | 41/41 |
| Bài được nhận là tin ngập TP.HCM (recall bài) | **41/41 (1,00)** |
| Recall tên đường so với danh sách tay | **0,889** |
| Precision tên đường so với danh sách tay | 0,728 (cận dưới) |

Cách đọc đúng:

- **Đây là số trên tập phát triển.** Luật đã được chỉnh khi nhìn chính 41 bài này (thêm đọc chú thích
  ảnh, dừng tên đường ở dấu câu và từ hành chính). Trước khi chỉnh: recall đường 0,663, precision 0,704.
  Con số trên tin mới sẽ thấp hơn; đã dừng chỉnh để không làm số đẹp giả.
- Precision là cận dưới: danh sách tay chỉ ghi những đường người gán nhãn chọn, nên một phần đường
  "thừa" thực ra cũng ngập trong bài.
- Bài nào cũng tải được; chưa đo được precision ở mức bài vì cả 41 bài đều là tin ngập thật.

## Chạy thật 01/12/2026 (30 ngày gần nhất)

10 feed, khoảng 1.400 mục. Bản đầu nhận 8 bài, chỉ 3 bài ở TP.HCM (Hà Nội, Nha Trang, Quảng Ngãi lọt).
Bản cuối nhận 3 bài, cả 3 ở TP.HCM, nhưng không bài nào là sự kiện ngập có tên đường: cống ngăn triều,
vận hành hệ thống chống ngập, dự báo triều cường. Cả 3 được gắn `review_hints` đúng. Đây là cuối mùa
mưa; không có tin sự kiện là kết quả thật, không phải lỗi.

## Giới hạn

- **RSS chỉ phủ vài ngày đến vài tuần** (VietNamNet ~3 tuần, phần lớn đầu báo 1–3 ngày). Muốn lấy tin
  cũ phải đọc sitemap hoặc trang chuyên mục; chưa làm. Vì vậy lớp này phải chạy định kỳ.
- `event_date` lấy bằng ngày đăng bài (`event_date_assumed_equal_to_publication_date: true`).
- Trích tên đường bằng luật dựa vào chữ hoa; tên viết thường hoặc viết tắt lạ sẽ sót.
- VOH và Pháp Luật TP.HCM chưa có RSS dùng được (404); Nông nghiệp & Môi trường trả về HTML.
- Đầu ra là **ứng viên**, vẫn cần người duyệt tên đường trước khi thành kịch bản. Đây cũng là cách
  `news_candidates.json` hiện có được làm.

## Chạy định kỳ

```bash
.venv/bin/python scripts/collect_news.py                 # 30 ngày gần nhất, ghi data/news_collected/
.venv/bin/python scripts/collect_news.py --since-days 7 --outlets VnExpress,SGGP
```

Mỗi lần chạy ghi **một tệp mới** `data/news_collected/collected_<YYYYMMDD-HHMM>.json`, chỉ chứa bài
chưa từng thấy; không sửa tệp nào đã có.

**Đã cài cron ngày 02/12/2026, 6 giờ một lần** (sếp đồng ý):

```
0 */6 * * * cd ~/flood-news-collector && ~/flood-news-collector/.venv/bin/python scripts/collect_news.py >> data/news_collected/collect.log 2>&1
```

- **macOS chặn cron đọc `~/Documents`** (TCC): lần thử đầu, Python báo `PermissionError: Operation not
  permitted` khi đọc `.venv/pyvenv.cfg`. Vì vậy worktree của nhánh này được chuyển ra
  `~/flood-news-collector` (`git worktree move`) và có `.venv` riêng chỉ cài `requests`. Cách khác là cấp
  Full Disk Access cho `/usr/sbin/cron`, nhưng quyền đó rộng hơn cần thiết.
- Tin thu được nằm ở `~/flood-news-collector/data/news_collected/`, chưa vào git; chỉ commit các tệp
  `collected_*.json` sau khi đã duyệt.
- Dừng: `crontab -e` rồi xóa các dòng có chú thích "Flood news collector".
