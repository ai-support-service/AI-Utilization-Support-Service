# 業種ページ20本と一覧（/gyoushu/）を作る。使い方：python3 _tools/build_gyoushu.py <キャプチャのフォルダ>
# キャプチャ：Drive「ai-lab｜業種ページ用キャプチャ」の 業種ID_1.png / 業種ID_2.png（Labが撮る）
import sys, os, json, html, re
from urllib.parse import quote
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from gyoushu_data import G, KITS, KOBETSU

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://ai-support-service.github.io/AI-Utilization-Support-Service/"
LINE = "https://line.me/R/ti/p/@974udygc"
BUNREI = {"seikotsu": '<a href="../../bunrei/seitai-denwa/">電話に出られないときの文例 →</a>\n', "trimming": '<a href="../../bunrei/trimming/">トリミングの案内の文例 →</a>\n'}   # 文例ページへの1行
H1 = {"benriya": 1066}   # 1枚目の切り取りの高さ（ふつうは960。キットの枠が長い業種だけ）
CAP = sys.argv[1] if len(sys.argv) > 1 else None
CSS = open(os.path.join(os.path.dirname(__file__), "page.css"), encoding="utf-8").read()

def esc(s): return html.escape(s, quote=True)
def plain(s): return re.sub(r"<[^>]+>", "", s)

GA = """<!-- GA4 -->
<script>
  window.addEventListener('load',function(){var go=function(){var s=document.createElement('script');s.async=true;s.src='https://www.googletagmanager.com/gtag/js?id=G-7K29K1LZTT';document.head.appendChild(s);};var done=false;var once=function(){if(done)return;done=true;go();};['scroll','touchstart','pointerdown','keydown'].forEach(function(e){window.addEventListener(e,once,{passive:true,once:true});});setTimeout(once,5000);});
</script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', 'G-7K29K1LZTT', { 'send_page_view': true, 'cookie_flags': 'SameSite=None;Secure' });
  function trackLineClick(){ gtag('event','click_line_consultation',{'event_category':'Engagement','event_label':'%s'}); }
  function trackMoushikomi(){ gtag('event','click_moushikomi',{'event_category':'Lead','event_label':'%s'}); }
</script>"""

def head(title, desc, url, depth, label, extra_ld=""):
    up = "../" * depth
    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
{GA % (label, label)}
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">
<link rel="canonical" href="{url}">
<link rel="icon" type="image/png" sizes="48x48" href="{up}favicon-48.png">
<link rel="icon" type="image/png" sizes="96x96" href="{up}favicon-96.png">
<link rel="apple-touch-icon" href="{up}apple-touch-icon.png">
<meta property="og:image" content="{BASE}og.png">
<meta name="twitter:card" content="summary_large_image">
<meta property="og:type" content="article">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:site_name" content="AI活用支援サービス">
<meta property="og:locale" content="ja_JP">
{extra_ld}
<link rel="preload" href="/AI-Utilization-Support-Service/fonts/mpr-800.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/AI-Utilization-Support-Service/fonts/mpr-400.woff2" as="font" type="font/woff2" crossorigin>
{CSS}
</head>
<body>
<header class="hdr">
  <a class="hdr-brand" href="{up}"><img class="logo-img" src="{up}logo.svg" width="160" height="52" alt="AI活用支援サービス" style="height:44px;width:auto;display:block"></a>
  <a href="{LINE}" class="btn-line sm" onclick="trackLineClick();">相談してみたい</a>
</header>
"""

def foot(depth, apply_href):
    up = "../" * depth
    return f"""<footer><a href="{up}">トップ</a><a href="{up}gyoushu/">業種から探す</a><a href="{up}price/">料金</a><a href="{up}about/">運営者情報</a><a href="{up}shindan.html">30秒診断</a><a href="{up}tokushoho.html">特定商取引法に基づく表記</a><br>© 2026 AI活用支援サービス（兵庫県）</footer>
<div class="sticky-line pre"><a href="{apply_href}" class="btn-apply" onclick="trackMoushikomi();">見てみたい</a><a href="{LINE}" class="btn-line" onclick="trackLineClick();">相談してみたい</a></div>
<script>
(function(){{var s=document.querySelector('.sticky-line');if(!s)return;
var gate=document.querySelector('.shots')||document.querySelector('.ggrid')||document.querySelector('.kgate');
var t=[].slice.call(document.querySelectorAll('.cta-box,.end-cta,footer'));
function upd(){{var past=!gate||gate.getBoundingClientRect().bottom<0;var vis=t.some(function(x){{var r=x.getBoundingClientRect();return r.top<innerHeight&&r.bottom>0;}});s.classList.toggle('pre',!past||vis);}}
addEventListener('scroll',upd,{{passive:true}});addEventListener('resize',upd);upd();}})();
</script>
</body>
</html>
"""

def images():
    os.makedirs(os.path.join(ROOT, "gyoushu", "img"), exist_ok=True)
    for g in G:
        for n, box in (("1", (0, 0, 780, H1.get(g["slug"], 960))), ("2", (0, 0, 780, 1100))):
            src = os.path.join(CAP, f"{g['slug']}_{n}.png")
            im = Image.open(src).convert("RGB").crop(box)
            im.save(os.path.join(ROOT, "gyoushu", "img", f"{g['slug']}_{n}.webp"), "WEBP", quality=72, method=6)
            im.save(os.path.join(ROOT, "gyoushu", "img", f"{g['slug']}_{n}.jpg"), "JPEG", quality=80, optimize=True, progressive=True)   # LINEで送る用（LINEは webp を受けない）

def thumbs():
    # 一覧とトップのカード用の小さい画像（480×591）。_1.webp から作るので、キャプチャが無くても作り直せる
    for g in G:
        im = Image.open(os.path.join(ROOT, "gyoushu", "img", f"{g['slug']}_1.webp")).convert("RGB").crop((0, 0, 780, 960))
        im.resize((480, 591), Image.LANCZOS).save(os.path.join(ROOT, "gyoushu", "img", f"{g['slug']}_t.webp"), "WEBP", quality=78, method=6)

def price_range(price):
    n = [int(x.replace(",", "")) for x in re.findall(r"[\d,]+", price)]
    return min(n), max(n)

def page(g, i):
    k = KITS[g["kit"]]; slug = g["slug"]; url = f"{BASE}gyoushu/{slug}/"
    # 押すとLINEのトークが開き、文が入った状態になる（送ると画面2枚と金額が返る。受けは一言相談.gs の moReceive_）
    apply = ask_url(g)
    title = f"{g['name']}の手間をAIとLINEで減らす｜兵庫県・{k['name']}"
    desc = f"兵庫県の{g['name']}向け。{plain(g['lead'])}{k['name']}は{k['price']}（税込・買い切り）。"
    mins = g["mins"]; hrs = round(mins * 22 / 60, 1); yen = round(mins * 22 / 60 * 2000 / 100) * 100
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in g["faq"]]}
    bc_ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "AI活用支援サービス", "item": BASE},
        {"@type": "ListItem", "position": 2, "name": "業種から探す", "item": BASE + "gyoushu/"},
        {"@type": "ListItem", "position": 3, "name": g["name"], "item": url}]}
    lo, hi = price_range(k["price"])
    sv_ld = {"@context": "https://schema.org", "@type": "Service", "name": f"{g['name']}向け {k['name']}",
        "serviceType": k["name"], "description": plain(g["lead"]), "url": url,
        "image": f"{BASE}gyoushu/img/{slug}_1.jpg",
        "areaServed": {"@type": "AdministrativeArea", "name": "兵庫県"},
        "audience": {"@type": "BusinessAudience", "audienceType": g["name"]},
        "provider": {"@type": "ProfessionalService", "name": "AI活用支援サービス", "url": BASE},
        "offers": {"@type": "AggregateOffer", "priceCurrency": "JPY", "lowPrice": lo, "highPrice": hi}}
    ld = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>\n' for x in (bc_ld, sv_ld, faq_ld))
    others = [x for x in G if x["slug"] != slug]
    rel = [others[(i + j) % len(others)] for j in range(3)]
    kit_link = ("../../" + k["url"]) if not k["url"].startswith("#") else "../../" + k["url"]
    h = head(title, desc, url, 2, f"Gyoushu_{slug}", ld)
    h += f"""<nav class="crumb" aria-label="パンくず"><a href="../../">トップ</a> ＞ <a href="../">業種から探す</a> ＞ {esc(g['name'])}</nav>
<main>
<article>
  <div class="eyebrow">兵庫の{esc(g['name'])}向け</div>
  <h1>{g['h1']}</h1>
  <p class="lead">{esc(g['lead'])}</p>
  <div class="shots">
    <figure><img src="../img/{slug}_1.webp" width="780" height="{H1.get(slug, 960)}" alt="{esc(g['name'])}向け{esc(k['name'])}のスマホ画面の見本"><figcaption>1枚目：{esc(k['name'])}の形</figcaption></figure>
    <figure><img src="../img/{slug}_2.webp" width="780" height="1100" alt="{esc(g['name'])}向けに画面を全部入れた場合のスマホ画面の見本"><figcaption>2枚目：キットに画面を足した形</figcaption></figure>
  </div>
  <p class="shot-note">※見本の画面です。お店は架空で、数字は見本の数字です。<span class="sp-only">横にめくると2枚目があります。</span></p>

  <h2>こんな手間、ありませんか</h2>
  <ul class="check">
{''.join(f'    <li>{esc(p)}</li>' + chr(10) for p in g['pains'])}  </ul>

  <h2>1日の流れ</h2>
  <ol class="steps">
{''.join(f'    <li>{esc(f)}</li>' + chr(10) for f in g['flow'])}  </ol>

  <h2>費用</h2>
  <div class="kit">
    <div class="kit-nm">1枚目の形：{esc(k['name'])}</div>
    <div class="kit-price">{esc(k['price'])}<small>（税込・買い切り）</small></div>
    <div class="kit-note">月額0円｜保守は希望時のみ月3,000円｜<a href="{kit_link}">{esc(k['name'])}のくわしい中身</a></div>
  </div>
  <div class="kit sub">
    <div class="kit-nm">2枚目の形：キットに画面を足す</div>
    <div class="kit-price sm">{esc(KOBETSU)}</div>
  </div>
  <p class="calc">試算：この手間が1日{mins}分あるとして、月22日で約{hrs}時間。時給2,000円で、月{yen:,}円分の手間です。</p>
  <div class="note">この仕組みでやらないこと：{esc(g['not_'])}</div>
  <div class="cta-box">
    <div class="cta-pair">
    <div class="cta-item"><a href="{apply}" class="btn-apply lg" onclick="trackMoushikomi();">見てみたい</a><p>画面2枚と金額がLINEに届く｜1分・名前なし</p></div>
    <div class="cta-item"><a href="{LINE}" class="btn-line lg" onclick="trackLineClick();">相談してみたい</a><p>困りごとを一言送るだけ｜すぐ自動で返事</p></div>
  </div>
  <p class="cta-after">届いても、頼まなければそれで終わりです。</p>
  </div>

  <h2>よくある質問</h2>
  <div class="faq">
{''.join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' + chr(10) for q, a in g['faq'])}  </div>

  <h2>ほかの業種</h2>
  <div class="related">
{BUNREI.get(slug, '')}{''.join(f'<a href="../{x["slug"]}/">{esc(x["name"])} →</a>' + chr(10) for x in rel)}<a href="../">すべての業種を見る →</a>
  </div>
  <div class="end-cta">
    <h2>うちの場合はどうなる？</h2>
    <div class="cta-pair">
    <div class="cta-item"><a href="{apply}" class="btn-apply lg" onclick="trackMoushikomi();">見てみたい</a><p>画面2枚と金額がLINEに届く｜1分・名前なし</p></div>
    <div class="cta-item"><a href="{LINE}" class="btn-line lg" onclick="trackLineClick();">相談してみたい</a><p>困りごとを一言送るだけ｜すぐ自動で返事</p></div>
  </div>
  <p class="cta-after">届いても、頼まなければそれで終わりです。</p>
  </div>
</article>
</main>
"""
    h += foot(2, apply)
    d = os.path.join(ROOT, "gyoushu", slug); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(h)

def index():
    url = BASE + "gyoushu/"
    title = "業種別のAI・LINE活用の見本20業種｜兵庫県の個人事業主・小さなお店"
    desc = "兵庫県の個人事業主・小さなお店向けに、整体・工務店・設備屋・トリミング・貸別荘・整備など20業種のAIとLINEの仕組みの見本の画面。業種ごとの手間と、買い切りのキットの費用が分かります。"
    cards = "".join(f"""  <a class="gcard" href="{g['slug']}/"><img src="img/{g['slug']}_t.webp" width="480" height="591" loading="lazy" alt="{esc(g['name'])}向けの見本の画面"><b>{esc(g['name'])}</b><span>{esc(g['short'])}</span></a>
""" for g in G)
    ld_bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "AI活用支援サービス", "item": BASE},
        {"@type": "ListItem", "position": 2, "name": "業種から探す", "item": url}]}
    ld_list = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "業種から探す", "url": url, "description": desc,
        "mainEntity": {"@type": "ItemList", "numberOfItems": len(G), "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": g["name"], "url": f"{url}{g['slug']}/"} for i, g in enumerate(G)]}}
    ld = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>\n' for x in (ld_bc, ld_list))
    h = head(title, desc, url, 1, "Gyoushu_index", ld)
    h += f"""<nav class="crumb" aria-label="パンくず"><a href="../">トップ</a> ＞ 業種から探す</nav>
<main>
<article>
  <h1>業種から探す</h1>
  <p class="lead">業種ごとの見本の画面です。お店は架空で、数字は見本の数字です。</p>
  <div class="ggrid">
{cards}  </div>
  <p class="lead" style="margin-top:20px">載っていない業種も作れます。</p>
  <div class="cta-box">
    <div class="cta-pair">
    <div class="cta-item"><a href="../moushikomi/" class="btn-apply lg" onclick="trackMoushikomi();">見てみたい</a><p>画面2枚と金額がLINEに届く｜1分・名前なし</p></div>
    <div class="cta-item"><a href="{LINE}" class="btn-line lg" onclick="trackLineClick();">相談してみたい</a><p>困りごとを一言送るだけ｜すぐ自動で返事</p></div>
  </div>
  <p class="cta-after">届いても、頼まなければそれで終わりです。</p>
  </div>
</article>
</main>
"""
    h += foot(1, "../moushikomi/")
    open(os.path.join(ROOT, "gyoushu", "index.html"), "w", encoding="utf-8").write(h)

def ask_url(g):
    return "https://line.me/R/oaMessage/%40974udygc/?" + quote(f"【見てみたい】\n商品：{KITS[g['kit']]['name']}\n業種：{g['name']}")

def line_page():
    # SNSのプロフィールのリンク先（InstagramはLINEのURLを直接置けないため）。業種を押すとLINEが開く
    url = BASE + "line/"
    title = "業種を選ぶと、LINEに画面と金額が届く｜AI活用支援サービス"
    desc = "業種を押すとLINEが開きます。そのまま送ると、その業種の見本の画面2枚と金額が届きます。"
    btns = "".join(f'  <a class="gbtn" href="{ask_url(g)}" onclick="pickGyo(\'{g["slug"]}\');">{esc(g["name"])}</a>\n' for g in G)
    h = head(title, desc, url, 1, "Line_index").replace("index,follow,max-image-preview:large,max-snippet:-1", "noindex,follow")
    h += f"""<style>.gbtns{{display:grid;grid-template-columns:repeat(2,1fr);gap:10px;margin:18px 0 22px;}}.gbtn{{display:flex;align-items:center;justify-content:center;text-align:center;min-height:58px;padding:8px 10px;background:var(--white);border:2px solid var(--ink2);border-radius:12px;color:var(--ink);font-weight:800;font-size:15px;line-height:1.4;text-decoration:none;}}.gbtn:active{{background:var(--amber-l);}}@media(min-width:769px){{.gbtns{{grid-template-columns:repeat(4,1fr);}}}}</style>
<script>function pickGyo(s){{if(window.gtag)gtag('event','send_moushikomi',{{event_category:'Lead',event_label:'Line_Pick',industry:s}});}}</script>
<main>
<article>
  <h1 style="word-break:keep-all;text-wrap:wrap">業種を選ぶと、<wbr>LINEに画面と<wbr>金額が届く</h1>
  <p class="lead">押すとLINEが開きます。そのまま送ると、見本の画面2枚と金額が届きます。</p>
  <div class="gbtns kgate">
{btns}  </div>
  <p class="shot-note">※見本の画面です。お店は架空で、数字は見本の数字です。届いても、頼まなければそれで終わりです。</p>
  <div class="cta-box">
    <div class="cta-item"><a href="{LINE}" class="btn-line lg" onclick="trackLineClick();">相談してみたい</a><p>載っていない業種の方も、困りごとを一言送るだけ</p></div>
  </div>
</article>
</main>
"""
    h += re.sub(r'<div class="sticky-line.*?</div>\n<script>.*?</script>\n', "", foot(1, "../moushikomi/"), flags=re.S)
    os.makedirs(os.path.join(ROOT, "line"), exist_ok=True)
    open(os.path.join(ROOT, "line", "index.html"), "w", encoding="utf-8").write(h)

if __name__ == "__main__":
    if CAP: images()
    thumbs()
    for i, g in enumerate(G): page(g, i)
    index()
    line_page()
    print("ok", len(G))
