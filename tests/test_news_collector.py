"""Offline tests for the news collection layer: no network, fixed feed and article fixtures."""
import gzip
from datetime import datetime, timedelta

import pytest

from app.ingestion import news_collector as nc

RSS = """<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel>
<item><title>Mưa lớn, đường Nguyễn Hữu Cảnh ngập sâu</title>
  <link>https://example.vn/mua-lon-ngap.html?utm=rss</link>
  <description>&lt;p&gt;Nhiều tuyến đường ở TP.HCM ngập&lt;/p&gt;</description>
  <pubDate>Tue, 01 Dec 26 04:33:00 +0700</pubDate></item>
<item><title>Hà Nội dự kiến tận dụng camera AI để giám sát ngập úng</title>
  <link>https://example.vn/ha-noi.html</link><description>Hà Nội</description>
  <pubDate>12/1/2026 2:49:00 PM</pubDate></item>
<item><title>Không khí APEC ngập tràn thủ đô</title>
  <link>https://example.vn/apec.html</link><description></description>
  <pubDate>Thu, 16 Nov 2006 01:51:00 +07:00</pubDate></item>
</channel></rss>""".encode("utf-8")

ARTICLE = """<html><head>
<meta property="article:published_time" content="2026-11-30T18:05:00+07:00">
<script>var p = "<p>đường Giả Mạo ngập</p>";</script></head><body>
<p>Chiều 30-11, mưa lớn kéo dài khiến nhiều tuyến đường tại TP.HCM ngập sâu, giao thông ùn tắc.</p>
<p>Ghi nhận của phóng viên, đường Nguyễn Hữu Cảnh, Ung Văn Khiêm và Điện Biên Phủ ngập khoảng 40 cm. Quốc lộ 13 cũng ngập nhẹ.</p>
<p>Ngắn.</p>
</body></html>"""


class FakeFetcher:
    def __init__(self, pages):
        self.pages = pages
        self.calls = []

    def get(self, url, check_robots=True):
        self.calls.append(url)
        return self.pages[url]


def test_flood_filter_rejects_idioms_and_mangroves():
    assert nc.is_flood_text("Đường Nguyễn Hữu Cảnh ngập sâu sau mưa")
    assert nc.is_flood_text("Triều cường vượt báo động 3")
    assert not nc.is_flood_text("Không khí APEC ngập tràn thủ đô")
    assert not nc.is_flood_text("Bảo tồn rừng ngập mặn Cần Giờ")
    assert not nc.is_flood_text("Anh ấy ngập ngừng trả lời")
    assert not nc.is_flood_text("Dự án chống ngập 10.000 tỷ đồng vận hành thử")
    assert not nc.is_flood_text("Cảnh báo nguy cơ ngập úng cục bộ")
    assert nc.is_flood_text("Mưa lớn gây ngập nhiều tuyến đường")


def test_article_mentioning_hcmc_only_in_passing_is_rejected():
    item = {"title": "Quảng Ngãi ngập sâu sau mưa lũ", "link": "x", "summary": "",
            "published": datetime(2026, 11, 28, tzinfo=nc.VN_TZ)}
    art = nc.parse_article(
        "<p>Nhiều khu dân cư ở Quảng Ngãi ngập sâu sau mưa lớn kéo dài, người dân phải sơ tán.</p>"
        "<p>Đoàn cứu trợ từ TP.HCM đã có mặt tại địa phương để hỗ trợ bà con vùng lũ.</p>"
    )
    assert nc.build_candidate(item, "X", art, [], []) is None


def test_lead_naming_another_city_rejects_shared_street_names():
    item = {"title": "Đường ngập như sông, người dân đẩy ô tô chết máy", "link": "x", "summary": "",
            "published": datetime(2026, 11, 28, tzinfo=nc.VN_TZ)}
    art = nc.parse_article(
        "<p>Mưa lớn sáng 28/11 khiến nhiều tuyến đường ở khu vực Nha Trang (Khánh Hòa) ngập sâu.</p>"
        "<p>Nhiều đoạn tại đường Phạm Văn Đồng, 2 Tháng 4 và Điện Biên Phủ bị ngập khoảng nửa mét.</p>"
    )
    assert nc.build_candidate(item, "X", art, ["Điện Biên Phủ", "Phạm Văn Đồng"], []) is None


def test_review_hints_flag_forecasts_and_projects():
    item = {"title": "Triều cường tại TPHCM vượt báo động 3", "link": "x", "summary": "",
            "published": datetime(2026, 11, 22, tzinfo=nc.VN_TZ)}
    art = nc.parse_article("<p>Theo dự báo, triều cường tại TPHCM có thể gây ngập úng các khu vực trũng thấp ven sông.</p>")
    cand = nc.build_candidate(item, "X", art, [], [])
    assert [h.split(":")[0] for h in cand["review_hints"]] == ["forecast", "no_street"]


def test_flood_sentence_naming_a_blackspot_street_locates_the_article():
    item = {"title": "Mưa lớn chiều tối qua", "link": "x", "summary": "",
            "published": datetime(2026, 11, 28, tzinfo=nc.VN_TZ)}
    # the city is named in the article, but not in the sentence that places the flood
    art = nc.parse_article("<p>Mưa lớn khiến đoạn Kha Vạn Cân trước chợ Linh Đông ngập sâu hơn 30 cm.</p>"
                           "<p>Đây là một trong các điểm trũng thường xuyên được TPHCM đưa vào danh sách xử lý.</p>")
    cand = nc.build_candidate(item, "X", art, ["Kha Vạn Cân"], [])
    assert cand is not None and cand["streets"] == ["Kha Vạn Cân"]


def test_hcmc_filter():
    assert nc.mentions_hcmc("Mưa lớn ở TP.HCM")
    assert nc.mentions_hcmc("ngập tại quận 7")
    assert nc.mentions_hcmc("TPHCM")
    assert not nc.mentions_hcmc("Mưa lớn ở Hà Nội và Đà Nẵng")


def test_parse_feed_handles_entities_and_date_formats():
    items = nc.parse_feed(RSS)
    assert [i["title"][:8] for i in items] == ["Mưa lớn,", "Hà Nội d", "Không kh"]
    assert items[0]["summary"] == "Nhiều tuyến đường ở TP.HCM ngập"
    assert items[0]["published"].year == 2026 and items[0]["published"].day == 1
    assert items[1]["published"].month == 12 and items[1]["published"].day == 1  # m/d/Y feed format


def test_parse_feed_atom():
    atom = b"""<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>T</title>
    <link href="https://example.vn/a"/><updated>2026-11-30T10:00:00Z</updated><summary>S</summary></entry></feed>"""
    (item,) = nc.parse_feed(atom)
    assert item["link"] == "https://example.vn/a" and item["published"].hour == 10


def test_article_parser_skips_scripts_and_short_paragraphs():
    art = nc.parse_article(ARTICLE)
    assert len(art["paragraphs"]) == 2
    assert all("Giả Mạo" not in p for p in art["paragraphs"])
    assert art["published"].day == 30


def test_article_parser_reads_captions_and_bare_div_text_but_not_page_chrome():
    page = """<html><body>
    <nav><div>Thời sự - Mưa lớn gây ngập đường Menu Sai ở TPHCM hôm qua và hôm nay</div></nav>
    <h2 class="sapo">Mưa lớn chiều 1-10 khiến nhiều tuyến đường ở TPHCM ngập nặng, giao thông ùn ứ.</h2>
    <figure><figcaption>Đoạn giao giữa đường Nguyễn Lương Bằng và Hoàng Quốc Việt vẫn ngập sâu do triều cường</figcaption></figure>
    <table><tr><td><em><span class="fig">Các con đường gần đó như Ngô Tất Tố cũng ngập trong nước,</span></em></td></tr></table>
    <div><div>Ảnh: PV</div> Tương tự, tại đường Phạm Văn Đồng, TP Thủ Đức (TPHCM), nhiều đoạn bị ngập nước lênh láng.</div>
    <footer><p>Bản quyền thuộc về báo, ghi rõ nguồn khi phát hành lại thông tin này.</p></footer>
    </body></html>"""
    art = nc.parse_article(page)
    text = " | ".join(art["paragraphs"])
    assert "Hoàng Quốc Việt" in text and "Ngô Tất Tố" in text and "Phạm Văn Đồng" in text
    assert "Menu Sai" not in text and "Bản quyền" not in text
    assert art["lead"].startswith("Mưa lớn chiều 1-10")


def test_rule_streets_stop_at_punctuation_and_admin_words():
    assert nc.rule_streets("đường Nguyễn Duy Trinh (TP Thủ Đức) ngập") == ["Nguyễn Duy Trinh"]
    assert nc.rule_streets("đường Huỳnh Tấn Phát, Q.7 ngập") == ["Huỳnh Tấn Phát"]
    assert nc.rule_streets("giao lộ đường Tô Ngọc Vân/Phạm Văn Đồng ngập") == ["Tô Ngọc Vân", "Phạm Văn Đồng"]
    assert nc.rule_streets("tuyến Quốc lộ 22 ngập") == ["Quốc lộ 22"]


def test_rule_streets_lists_and_road_classes():
    s = "Đường Nguyễn Hữu Cảnh, Ung Văn Khiêm và Điện Biên Phủ ngập khoảng 40 cm. Quốc lộ 13 cũng ngập nhẹ."
    assert nc.rule_streets(s) == ["Nguyễn Hữu Cảnh", "Ung Văn Khiêm", "Điện Biên Phủ", "Quốc lộ 13"]
    assert nc.rule_streets("Đường số 7 ngập") == ["Đường số 7"]
    assert nc.rule_streets("nhiều tuyến đường ngập, ùn tắc") == []


def test_find_streets_only_from_flood_sentences_and_adds_gazetteer_names():
    sents = ["Đường Lê Lợi được trang trí đèn.", "Nước ngập trước chợ Thủ Đức, khu vực Kha Vạn Cân."]
    assert nc.find_streets(sents, ["Kha Vạn Cân", "Lê Lợi"]) == ["Kha Vạn Cân"]


def test_build_candidate_schema_and_verbatim_excerpt():
    item = nc.parse_feed(RSS)[0]
    cand = nc.build_candidate(item, "Example", nc.parse_article(ARTICLE), ["Ung Văn Khiêm"], ["Điện Biên Phủ"])
    assert cand["streets"] == ["Nguyễn Hữu Cảnh", "Ung Văn Khiêm", "Điện Biên Phủ", "Quốc lộ 13"]
    assert cand["streets_in_gazetteer"] == ["Ung Văn Khiêm"]
    assert cand["streets_already_in_scenarios"] == ["Điện Biên Phủ"]
    assert cand["excerpt"] in ARTICLE  # copied verbatim
    assert cand["event_date"] == "2026-11-30" and cand["published_date"] == "30/11/2026"  # article time wins
    assert cand["flood_type"] == "mưa" and cand["depth"] == "40 cm"
    assert not cand["verification"]["streets_checked_by_human"]


def test_build_candidate_rejects_non_hcmc_article():
    item = {"title": "Đà Nẵng ngập sâu", "link": "x", "summary": "", "published": None}
    art = nc.parse_article("<p>Đường Bạch Đằng ở Đà Nẵng ngập sâu sau mưa lớn kéo dài suốt đêm qua.</p>")
    assert nc.build_candidate(item, "X", art, [], []) is None


def test_collect_filters_window_topic_and_duplicates():
    hanoi = "<p>Hà Nội lắp 9.000 camera AI để giám sát các điểm ngập úng trong mùa mưa tới.</p>"
    fetcher = FakeFetcher({
        "feed": RSS,
        "https://example.vn/mua-lon-ngap.html?utm=rss": ARTICLE.encode("utf-8"),
        "https://example.vn/ha-noi.html": hanoi.encode("utf-8"),
    })
    since = datetime(2026, 11, 1, tzinfo=nc.VN_TZ)
    out = nc.collect(fetcher, [{"outlet": "Example", "url": "feed"}], [], [], [], [], since, log=lambda *_: None)
    assert len(out) == 1 and out[0]["outlet"] == "Example"  # Hà Nội rejected by the HCMC check on the page
    assert "https://example.vn/apec.html" not in fetcher.calls  # 2006 item outside the window

    again = nc.collect(FakeFetcher({"feed": RSS}), [{"outlet": "Example", "url": "feed"}], [], [],
                       seen_urls=["https://www.example.vn/mua-lon-ngap.html"], seen_titles=["Hà Nội dự kiến tận dụng camera AI để giám sát ngập úng"],
                       since=since, log=lambda *_: None)
    assert again == []


def test_fetcher_unpacks_headerless_gzip(monkeypatch):
    class Resp:
        content = gzip.compress(b"<rss/>")

        def raise_for_status(self):
            pass

    f = nc.Fetcher(interval_s=0)
    monkeypatch.setattr(f.session, "get", lambda url, timeout: Resp())
    assert f.get("https://example.vn/rss", check_robots=False) == b"<rss/>"


def test_canonical_url_ignores_query_www_and_trailing_slash():
    assert nc.canonical_url("https://www.Example.vn/a/?utm=1#x") == nc.canonical_url("https://example.vn/a")
