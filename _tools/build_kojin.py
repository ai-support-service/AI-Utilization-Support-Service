# 個人事業主向けのページ（/kojin/）を作る。使い方：python3 _tools/build_kojin.py
# 金額は gyoushu_data.py の KITS から出す（料金の正本を変えたら KITS を直して、build_gyoushu.py とこれを実行）
import os, json
from build_gyoushu import head, foot, esc, BASE, LINE, ROOT, price_range
from gyoushu_data import KITS

URL = BASE + "kojin/"
TITLE = "個人事業主のAI活用｜記帳・問い合わせ・顧客管理を買い切り1万円〜（兵庫県）"
DESC = "兵庫県の個人事業主向け。1人で回す仕事の手間（レシートの記帳・電話やDMの問い合わせ・お客さん管理）を、AIとLINEの小さな仕組みで減らします。1万円から買い切り・月額0円。運営者が毎日使っている実例つき。"
APPLY = "../moushikomi/?item=kicho"

KITROWS = [
    ("kicho", "レシートの記帳", "レシートを撮ってLINEで送るだけ。日付・お店・金額をAIが読んで表に入れ、月ごとに集計します。"),
    ("uketsuke", "電話やDMの問い合わせ", "作業中・接客中の問い合わせをLINEで24時間受け、よくある質問には自動で返します。届くのは要件だけ。"),
    ("daicho", "お客さんの管理", "前回いつ来て何をしたか、売上はいくらか。お客さんごとの履歴を、スマホで1人1枚に。"),
]
JITSUREI = [
    ("🧾", "レシートの記帳", "撮ってLINEで送るだけで、表に入って月の合計が出る。"),
    ("💬", "LINEの一言相談", "困りごとを送ると、似た実例と費用の目安がすぐ返る。"),
    ("📅", "予約メールを予定表に", "確認メールを読んで、予定表に自動で入れる。"),
    ("📄", "紙の書類の取り込み", "撮って取り込み、整理して残す。"),
]
FAQ = [
    ("1人でやっていても頼めますか？", "はい。1人で回している方のための仕組みです。フォームでは人数を選びますが、名前は聞きません。"),
    ("パソコンやAIに詳しくなくても使えますか？", "大丈夫です。入れるところは、画面を見ながら一緒にやります。そのあとは、普段のLINEやスマホの操作だけで使えます。"),
    ("確定申告までやってもらえますか？", "いいえ。記帳キットは記録と集計の仕組みです。税務の判断や申告書の作成は行いません（税理士の領域です）。"),
]

def build():
    lo = min(price_range(KITS[k]["price"])[0] for k, _, _ in KITROWS)
    hi = max(price_range(KITS[k]["price"])[1] for k, _, _ in KITROWS)
    lds = [
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "AI活用支援サービス", "item": BASE},
            {"@type": "ListItem", "position": 2, "name": "個人事業主の方へ", "item": URL}]},
        {"@context": "https://schema.org", "@type": "Service", "name": "個人事業主向けのAIとLINEの仕組みづくり",
         "serviceType": "AI活用支援", "description": DESC, "url": URL,
         "areaServed": {"@type": "AdministrativeArea", "name": "兵庫県"},
         "audience": {"@type": "BusinessAudience", "audienceType": "個人事業主"},
         "provider": {"@type": "ProfessionalService", "name": "AI活用支援サービス", "url": BASE},
         "offers": {"@type": "AggregateOffer", "priceCurrency": "JPY", "lowPrice": lo, "highPrice": hi}},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]},
    ]
    ld = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>\n' for x in lds)
    pair = f"""<div class="cta-pair">
    <div class="cta-item"><a href="{APPLY}" class="btn-apply lg" onclick="trackMoushikomi();">見てみたい</a><p>画面2枚と金額がLINEに届く｜1分・名前なし</p></div>
    <div class="cta-item"><a href="{LINE}" class="btn-line lg" onclick="trackLineClick();">相談してみたい</a><p>困りごとを一言送るだけ｜すぐ自動で返事</p></div>
  </div>
  <p class="cta-after">届いても、頼まなければそれで終わりです。</p>"""
    kits = "".join(f"""  <div class="kit">
    <div class="kit-nm">{esc(t)}：{esc(KITS[k]['name'])}</div>
    <div class="kit-price">{esc(KITS[k]['price'])}<small>（税込・買い切り）</small></div>
    <p class="kit-note">{esc(d)}</p>
    <div class="kit-note"><a href="../{KITS[k]['url']}">{esc(KITS[k]['name'])}のくわしい中身 →</a></div>
  </div>
""" for k, t, d in KITROWS)
    jit = "".join(f"<li>{i} <b>{esc(n)}</b>：{esc(d)}</li>\n" for i, n, d in JITSUREI)
    h = head(TITLE, DESC, URL, 1, "Kojin", ld)
    h += f"""<nav class="crumb" aria-label="パンくず"><a href="../">トップ</a> ＞ 個人事業主の方へ</nav>
<main>
<article>
  <div class="eyebrow">兵庫県の個人事業主の方へ</div>
  <h1>個人事業主のAI活用は、<br>1人で回す「手間」から。</h1>
  <p class="lead">記帳・問い合わせ・お客さん管理。1人で全部やっている仕事のうち、人がやらなくていい所を、AIとLINEの小さな仕組みに任せます。1万円から買い切り・月額0円。</p>

  <h2>1人で回していると、こんな手間が残る</h2>
  <ul class="check kgate">
    <li>レシートがたまり、確定申告の前にまとめて入力している</li>
    <li>作業中・接客中に電話やDMが来て、出られない</li>
    <li>お客さんの前回の内容を、毎回思い出すのに時間がかかる</li>
  </ul>

  <h2>手間ごとの仕組みと費用</h2>
{kits}  <div class="note">月額0円｜保守は希望時のみ月3,000円｜仕組みもデータも、あなたのGoogleとLINEに置いて納品します。</div>

  <div class="cta-box">
  {pair}
  </div>

  <h2>運営者が毎日使っている実例</h2>
  <ul class="check">
{jit}  </ul>
  <p class="cta-after">この4つは、運営者が自分の仕事で毎日使っているものです。</p>

  <h2>よくある質問</h2>
  <div class="faq">
{''.join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' + chr(10) for q, a in FAQ)}  </div>

  <h2>業種から探す</h2>
  <div class="related">
<a href="../gyoushu/">17業種の見本の画面を見る →</a>
<a href="../price/">料金はこれだけです →</a>
  </div>

  <div class="end-cta">
    <h2>うちの場合はどうなる？</h2>
  {pair}
  </div>
</article>
</main>
"""
    h += foot(1, APPLY)
    d = os.path.join(ROOT, "kojin"); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(h)
    print("ok kojin")

if __name__ == "__main__":
    build()
