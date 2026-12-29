"""Offline review page for data/scenarios_ext.json. Decisions stay in the browser; the button copies them as JSON."""
import html
import json
import sys

src, out = sys.argv[1], sys.argv[2]
cases = json.load(open(src, encoding="utf-8"))
e = lambda s: html.escape(str(s), quote=True)
rows = []
for s in cases:
    zones = " · ".join(
        f'<a target="_blank" rel="noopener" href="https://www.google.com/maps?q={h["lat"]},{h["lon"]}">{e(h["street"])}</a>'
        f' ({h["radius_m"]:.0f} m)' for h in s["ground_truth_hazards"])
    o, d = s["origin"], s["destination"]
    trip = f'https://www.google.com/maps/dir/{o["lat"]},{o["lon"]}/{d["lat"]},{d["lon"]}'
    tags = [f'Đợt {s["batch"]}', *(["Ca khó"] if s["hard"] else []), *([] if s["new_street"] else ["Trùng tên đường bộ cũ"])]
    rows.append(f'''<section data-id="{s["id"]}" data-batch="{s["batch"]}"><h2>#{s["id"]} · ngày ngập {e(s["event_date"])}</h2>
<p class="t">{" · ".join(tags)}</p><blockquote>{e(s["news_context"])}</blockquote>
<p>Bài gốc: <a target="_blank" rel="noopener" href="{e(s["source_url"])}">{e(s["title"])}</a>, {e(s["source_outlet"])}</p>
<p>Vùng ngập: {zones}</p><p><a target="_blank" rel="noopener" href="{trip}">Xem chuyến đi</a></p>
<p><button data-v="dat">Đạt</button> <button data-v="loai">Loại</button> <input placeholder="Lý do, ghi chú" aria-label="Ghi chú ca {s["id"]}"></p></section>''')
page = '''<!DOCTYPE html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Phiếu duyệt kịch bản mở rộng</title>
<style>body{font:16px/1.5 system-ui;max-width:820px;margin:auto;padding:0 16px 60px;color:#1b1b1b;background:#fff}header{position:sticky;top:0;background:#fff;padding:10px 0;border-bottom:1px solid #999}
section{border-bottom:1px solid #ccc;padding:12px 0}h2{font-size:18px;margin:0}.t{color:#555;margin:2px 0}blockquote{margin:8px 0;padding-left:12px;border-left:3px solid #888}
button{font:inherit;padding:4px 14px}button.on{background:#14532d;color:#fff}button.on[data-v=loai]{background:#991b1b}input{font:inherit;width:50%}p{margin:6px 0}</style>
<header><b>Phiếu duyệt kịch bản</b> <span id="n"></span><br><label><input type="checkbox" id="b1" checked style="width:auto"> Chỉ hiện đợt 1</label>
<label><input type="checkbox" id="todo" style="width:auto"> Chỉ hiện ca chưa duyệt</label> <button id="c">Chép kết quả</button></header>
<p>Mỗi ca kiểm ba điều: đoạn trích đúng với bài gốc; đường được nêu thật sự bị ngập ở TP.HCM; điểm trên bản đồ nằm đúng đường và đúng quận.</p>''' + "\n".join(rows) + '''
<script>const K="duyet-ext",S=JSON.parse(localStorage[K]||"{}"),A=[...document.querySelectorAll("section")],$=i=>document.getElementById(i);
function draw(){let n=0;for(const s of A){const r=S[s.dataset.id]||{};if(r.v)n++;s.querySelectorAll("button").forEach(b=>b.classList.toggle("on",b.dataset.v===r.v));
s.hidden=($("b1").checked&&s.dataset.batch!=="1")||($("todo").checked&&!!r.v)}$("n").textContent=`đã duyệt ${n}/${A.length}`;localStorage[K]=JSON.stringify(S)}
for(const s of A){const i=s.dataset.id,t=s.querySelector("input");t.value=(S[i]||{}).note||"";s.querySelectorAll("button").forEach(b=>b.onclick=()=>{S[i]={...S[i],v:b.dataset.v};draw()});t.onchange=()=>{S[i]={...S[i],note:t.value};draw()}}
$("b1").onchange=$("todo").onchange=draw;$("c").onclick=async()=>{const x=JSON.stringify(S);try{await navigator.clipboard.writeText(x);$("c").textContent="Đã chép"}catch{prompt("Chép dòng này:",x)}};draw()</script></html>'''
open(out, "w", encoding="utf-8").write(page)
