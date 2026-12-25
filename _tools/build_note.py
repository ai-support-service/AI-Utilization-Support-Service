#!/usr/bin/env python3
"""トップの「今日から使える、AIの頼み方」（noteの記事の欄）を作り直す。
使い方：
  記事を足す  python3 _tools/build_note.py add <番号> <日付yyyy-MM-dd> "<題>" "<一言>" <noteの記事URL> <見出し画像.png>
  作り直すだけ python3 _tools/build_note.py
やること：_tools/note_data.json に記事を足す → kiji/note_NN.webp（800px）→ index.html の NOTE:START〜NOTE:END を最新3本で書きかえる → 足りない字があればフォントを作り直す。
index.html のほかの所と、ほかのページは触らない。
要る物：pip の pillow・fonttools・brotli。フォントの元は google/fonts から取る。"""
import sys, json, re, html, pathlib, glob, urllib.request, tempfile
R = pathlib.Path(__file__).resolve().parent.parent
DATA = R / '_tools/note_data.json'
S, E = '<!-- NOTE:START（_tools/build_note.py が作る。手で直さない） -->', '<!-- NOTE:END -->'
TTF = 'https://raw.githubusercontent.com/google/fonts/main/ofl/mplusrounded1c/MPLUSRounded1c-%s.ttf'

def add(no, date, title, sub, url, img):
    from PIL import Image
    assert re.fullmatch(r'\d{4}-\d\d-\d\d', date), '日付は yyyy-MM-dd'
    assert re.fullmatch(r'https://note\.com/ai_support_hyogo/n/n[0-9a-z]+', url), 'noteの記事のURLではない'
    d = json.loads(DATA.read_text(encoding='utf-8'))
    if any(x['url'] == url for x in d): print('もう入っている記事です'); return
    assert all(x['no'] != int(no) for x in d), '同じ番号がある'
    save_img(int(no), img)
    d.append({'no': int(no), 'date': date, 'title': title, 'sub': sub, 'url': url})
    DATA.write_text('[\n' + ',\n'.join('  ' + json.dumps(x, ensure_ascii=False) for x in d) + '\n]\n', encoding='utf-8')

def save_img(no, img):
    from PIL import Image
    im = Image.open(img).convert('RGB'); assert im.size == (1280, 670), '見出し画像は 1280×670'
    (R / 'kiji').mkdir(exist_ok=True); im.resize((800, 419), Image.LANCZOS).save(R / f'kiji/note_{no:02d}.webp', quality=84, method=6)

def section(d):
    e = html.escape; d = sorted(d, key=lambda x: (x['date'], x['no']), reverse=True)[:3]
    c = '\n'.join(f'''<a class="gcard ncard" href="{e(x['url'])}" target="_blank" rel="noopener" onclick="trackNote();"><img src="kiji/note_{x['no']:02d}.webp" width="800" height="419" alt="" loading="lazy"><b>{e(x['title'])}</b><span>{e(x['sub'])}</span></a>''' for x in d)
    return f'''{S}
<section class="strip" id="kiji">
  <div class="strip-in">
    <div class="strip-h"><h2>今日から使える、AIの頼み方</h2><a href="https://note.com/ai_support_hyogo" target="_blank" rel="noopener" onclick="trackNote();">記事をすべて見る →</a></div>
    <p class="strip-note">そのまま貼れる文つき。無料で読めます（noteの記事が開きます）。</p>
    <div class="hscroll{' one' if len(d) == 1 else ''}">
{c}
    </div>
  </div>
</section>
{E}'''

def fonts():
    from fontTools import subset
    from fontTools.ttLib import TTFont
    txt = ''.join(open(f, encoding='utf-8').read() for f in glob.glob(str(R / '**/*.html'), recursive=True)
                  if not re.search(r'/(demo|_tools)/|mue|kendai', f[len(str(R)):]))
    want = {ord(c) for c in txt if ord(c) >= 32}
    for name, w in (('mpr-400', 'Regular'), ('mpr-800', 'ExtraBold')):
        p = R / f'fonts/{name}.woff2'; have = set(TTFont(p).getBestCmap())
        t = pathlib.Path(tempfile.gettempdir()) / f'{w}.ttf'
        if not t.exists(): urllib.request.urlretrieve(TTF % w, t)
        full = set(TTFont(t).getBestCmap()); need = (want & full) - have
        if not need: print(name, '字は足りている', len(have)); continue
        o = subset.Options(); o.flavor = 'woff2'; o.layout_features = ['*']
        f = subset.load_font(str(t), o); s = subset.Subsetter(o); s.populate(unicodes=have | (want & full)); s.subset(f); subset.save_font(f, str(p), o)
        print(name, '足した字', ''.join(map(chr, sorted(need))), len(have), '→', len(TTFont(p).getBestCmap()))

if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'add': add(*a[1:])
    p = R / 'index.html'; s = p.read_text(encoding='utf-8')
    assert s.count(S) == 1 and s.count(E) == 1, '印が無い'
    d = json.loads(DATA.read_text(encoding='utf-8'))
    i, j = s.index(S), s.index(E) + len(E)
    p.write_text(s[:i] + section(d) + s[j:], encoding='utf-8'); print('記事', len(d), '本'); fonts()
