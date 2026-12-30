# 文例ページ（/bunrei/<slug>/）を作る。使い方：python3 _tools/build_bunrei.py
# 文は bunrei_data.py。LINEに届く文（文例：◯◯）も同じデータから line_msgs() で出す（一言相談.gs に写す元）
import os, re, json
from urllib.parse import quote
from build_gyoushu import head, esc, plain, BASE, LINE, ROOT
from bunrei_data import P

SAVE = "https://line.me/R/oaMessage/%40974udygc/?"
STYLE = """<style>
.pt{background:var(--white);border-radius:16px;box-shadow:var(--shadow);padding:18px 20px;margin:0 0 8px;}
.pt b{display:block;font-size:16px;font-weight:800;margin-bottom:4px;}
.pt p{font-size:14.5px;margin:0;}
h1{word-break:keep-all;overflow-wrap:anywhere;text-wrap:wrap;}
.toc{display:flex;flex-wrap:wrap;gap:8px;margin:16px 0 0;font-size:13.5px;}
.toc a{display:inline-flex;align-items:center;min-height:40px;padding:6px 14px;background:var(--white);border:1px solid var(--border);border-radius:20px;font-weight:700;line-height:1.4;text-decoration:none;}
.bun{background:var(--white);border:1px solid var(--border);border-radius:16px;margin:0 0 14px;overflow:hidden;}
.bun-h{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:10px 10px 10px 16px;background:#F7F3EC;}
.bun-h h3{font-size:14.5px;margin:0;line-height:1.5;}
.copy{flex:none;font:inherit;font-size:14px;font-weight:800;color:#fff;background:var(--ink2);border:0;border-radius:10px;min-height:44px;padding:0 16px;cursor:pointer;}
.copy.ok{background:var(--line);color:var(--ink);}
.copy:focus-visible{outline:3px solid var(--amber);outline-offset:2px;}
.bun-t{padding:14px 16px 16px;font-size:15.5px;line-height:1.9;white-space:pre-line;}
.bun-t mark{background:var(--amber-l);color:var(--ink);border-radius:4px;padding:1px 2px;font-weight:700;}
.save{background:var(--white);border:2px solid var(--line);border-radius:18px;padding:22px 20px;margin:36px 0 0;text-align:center;}
.save h2{border:0;padding:0;margin:0 0 6px;font-size:20px;}
.save p{font-size:14px;}
.save .btn-line{width:100%;max-width:420px;}
.save small{display:block;font-size:12.5px;color:var(--muted);margin-top:12px;line-height:1.75;text-align:left;}
.kitline{font-size:14px;margin:28px 0 0;}
.live{display:inline-block;font-size:12px;font-weight:800;background:#D1FAE5;color:#065F46;border-radius:20px;padding:3px 11px;margin-bottom:10px;}
.talk{background:#8CABD9;border-radius:16px;padding:16px 14px;display:flex;flex-direction:column;gap:10px;}
.talk div{max-width:86%;border-radius:16px;padding:10px 14px;font-size:14px;line-height:1.75;background:#fff;white-space:pre-line;}
.talk .me{align-self:flex-end;background:#A6E88B;}
</style>"""
SHOT = """  <h2>実際に自動で返っている例</h2>
  <span class="live">自社で利用中</span>
  <div class="talk"><div class="me">電話に出られない</div><div>「電話・問い合わせ」のお悩みですね。

📌 電話が鳴りやまなかった予約受付を、LINEで24時間受け付ける形に変えた実例があります。

💴 費用の目安
LINE受付キット：2万5千〜3万円（買い切り）</div></div>
  <p class="shot-note" style="margin-top:8px">このサービスのLINEで、実際に返っている文の一部です。送られた言葉の中身を見て、合う返事を選んでいます。</p>
"""
JS = """<script>
(function(){
  function done(b){b.textContent='コピーしました';b.classList.add('ok');setTimeout(function(){b.textContent='コピー';b.classList.remove('ok');},1800);}
  function old(t,b){var a=document.createElement('textarea');a.value=t;a.style.position='fixed';a.style.opacity='0';document.body.appendChild(a);a.select();try{if(document.execCommand('copy'))done(b);}catch(e){}a.remove();}
  document.addEventListener('click',function(e){var b=e.target.closest('.copy');if(!b)return;
    var t=b.closest('.bun').querySelector('.bun-t').textContent;
    if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(t).then(function(){done(b);},function(){old(t,b);});else old(t,b);
    if(window.gtag)gtag('event','copy_bunrei',{event_category:'Engagement',event_label:b.dataset.l});});
})();
function trackSave(l){ if(window.gtag)gtag('event','save_bunrei',{event_category:'Lead',event_label:l}); }
</script>"""

def bun(t): return re.sub(r"(【[^】]*】)", r"<mark>\1</mark>", esc(t))
def count(p): return sum(len(x) for _, x in p["S"])

def line_msgs(p):
    best = [t[1] for _, x in p["S"] for t in x if t[2]]
    assert len(best) == 4, p["slug"]
    one = (f"AI活用支援サービスです。\n{p['crumb']}をお送りします。\n\nこのあとの4つは、長押しでそのままコピーできます。【　】の中だけ直して使ってください。\n\n"
           f"▼ 全部の文例（{count(p)}）\n{BASE}bunrei/{p['slug']}/\n\n{p['end']}")
    return [one] + best

def page(p):
    url = f"{BASE}bunrei/{p['slug']}/"; n = count(p); lab = p["key"]
    assert str(n) in p["title"] + p["desc"], (p["slug"], n)
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "AI活用支援サービス", "item": BASE},
        {"@type": "ListItem", "position": 2, "name": p["crumb"], "item": url}]}
    h = head(p["title"], p["desc"], url, 2, f"Bunrei_{p['slug']}", f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n' + STYLE)
    # page.css は head の最後に入るので、STYLE をうしろに移す
    h = h.replace(STYLE, "", 1).replace("</head>", STYLE + "\n</head>", 1)
    save = SAVE + quote("文例：" + lab, safe="")
    h += f"""<nav class="crumb" aria-label="パンくず"><a href="../../">トップ</a> ＞ {esc(p['crumb'])}</nav>
<main>
<article>
  <div class="eyebrow">そのまま貼れる文例</div>
  <h1>{p['h1']}</h1>
  <p class="lead">{esc(p['lead'])}</p>
  <div class="pt"><b>{esc(p['point'][0])}</b><p>{esc(p['point'][1])}</p></div>
  <nav class="toc" aria-label="場面">
{''.join(f'<a href="#s{i}">{esc(t)}</a>' + chr(10) for i, t in enumerate(p['toc'], 1))}  </nav>
"""
    for i, (t, x) in enumerate(p["S"], 1):
        h += f'\n  <h2 id="s{i}">{esc(t)}</h2>\n'
        for a, b, _ in x:
            h += f'  <div class="bun"><div class="bun-h"><h3>{esc(a)}</h3><button type="button" class="copy" data-l="{esc(lab)}：{esc(a)}">コピー</button></div><div class="bun-t">{bun(b)}</div></div>\n'
    if p.get("steps"):
        t, li, nt = p["steps"]
        h += f'\n  <h2>{esc(t)}</h2>\n  <ol class="steps">\n' + "".join(f"    <li>{esc(x)}</li>\n" for x in li) + f'  </ol>\n  <p class="shot-note">{esc(nt)}</p>\n'
    if p["shot"]: h += "\n" + SHOT
    rel = [x for x in P if x["slug"] != p["slug"]]
    h += f"""
  <h2>送る前に、気をつけること</h2>
  <ul class="check">
{''.join(f'    <li>{esc(x)}</li>' + chr(10) for x in p['tips'])}  </ul>
  <div class="note">{esc(p['note'])}</div>

  <div class="save">
    <h2>次に使うとき、探さなくてすむように</h2>
    <p>よく使う4つの文と、このページのURLがLINEに届きます。</p>
    <a href="{save}" class="btn-line lg" onclick="trackSave('{lab}');">LINEに保存する</a>
    <small>LINEの「中小企業 AI通信」（AI活用支援サービスの公式アカウント）が開きます。入っている文をそのまま送ってください。友だちになると、毎週水曜の朝に、AIの使い方が1通届きます。いらなくなったら、いつでもブロックできます。</small>
  </div>
  <p class="kitline">{esc(p['kit'][0])} → <a href="../../{p['kit'][1]}">{esc(p['kit'][2])}</a></p>

  <h2>ほかの文例</h2>
  <div class="related">
{''.join(f'<a href="../{x["slug"]}/">{esc(x["crumb"])} →</a>' + chr(10) for x in rel)}{'<a href="https://note.com/ai_support_hyogo/n/nf73582358695" target="_blank" rel="noopener">電話の予約をLINEで受ける方法（note） →</a>' + chr(10) if p['shot'] else ''}  </div>
</article>
</main>
<footer><a href="../../">トップ</a><a href="../../gyoushu/">業種から探す</a><a href="../../price/">料金</a><a href="../../about/">運営者情報</a><a href="../../shindan.html">30秒診断</a><a href="../../tokushoho.html">特定商取引法に基づく表記</a><br>© 2026 AI活用支援サービス（兵庫県）</footer>
{JS}
</body>
</html>
"""
    d = os.path.join(ROOT, "bunrei", p["slug"]); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(h)
    print(p["slug"], n, "文")

if __name__ == "__main__":
    for p in P: page(p)
