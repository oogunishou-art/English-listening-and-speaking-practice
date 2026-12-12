"""index.html のコードを直接書きかえるための道具（2026-11-29a から。前の「つぎ足しのパッチ」はやめた）と、
公開用の3つのファイルへの分け方（2026-12-02a から）。

■ 公開する形（12/02a から）：ページ（コードだけ・約0.8MB）と、教材データ・音声の目次を別のファイルにする
    index.html          … コード。<script src="ge-data-….js"> と <script src="ge-audio-….js"> を先に読む
    ge-data-<sha8>.js   … const DATA={…};（教材データ。約6.6MB）
    ge-audio-<sha8>.js  … const AUDIO={…};（音声の目次。約4.3MB）
  ファイル名は中身のハッシュなので、中身が変わらなければ同じ名前のまま＝更新のときに読み直さない
  （コードだけ直した版なら、更新の通信は約0.8MB）。sw.js が3つとも端末に保存し、電波がなくても開ける。
  index.html の <head> には、前の版（12/01c まで）のアプリが更新のときに読む「音声ファイルの一覧」（コメントの中）を入れる。
  version.txt・update.json（{appv, page＝3つの合計, code＝index.html, files:[{file,size}], packs, me＝自分専用の教材のファイル（12/12c〜）, dict＝英和辞書のファイル（12/12d〜）}）もいっしょに書く。

■ 作業する形（ひとつのファイル）：DATA と AUDIO の行がページの中にある index.html（12/01c までの形）。
  dev の道具（packlib.span・pdf_fonts など）とテストは、この形を使う。公開する形からは full で作れる。

  python3 dev/tools/codefile.py full [公開した index.html] full.html
      → ひとつのファイルの形（リポジトリの index.html と ge-*.js から）
  python3 dev/tools/codefile.py split [index.html] [code.html]
      → code.html（DATA・AUDIO の行が /*@@DATA@@*/ /*@@AUDIO@@*/ になったもの。どちらの形の index.html からでもよい）
  python3 dev/tools/codefile.py join code.html [データの入った index.html] out/full.html [--appv 新しい版 --wn お知らせ.txt]
      → ひとつのファイルの形（--appv を付けると APPV を上げ、--wn の1行を WHATSNEW の先頭に入れる。%V% は版に置きかわる）
  python3 dev/tools/codefile.py pub out/full.html 公開用のフォルダ
      → index.html・ge-data-*.js・ge-audio-*.js・version.txt・update.json
      ※ この5つ（と新しい .bin）をリポジトリにコピーして、いっしょに commit する。
        リポジトリにある前の ge-data-*.js・ge-audio-*.js は、新しい版とひとつ前の版で使うものだけ残す（prune）。
  python3 dev/tools/codefile.py prune 公開用のフォルダ
      → リポジトリの ge-*.js のうち、新しい版（公開用のフォルダの index.html）とリポジトリのいまの index.html の
        どちらも使っていないものを消す（音声の .bin は消さない）

書きかえ方
・直したい関数そのものを書きかえる（関数を包む・あとから置きかえる・toString() を書きかえる、はしない）。
・CSS は <head> の <style> に書く（JavaScript から <style> を足さない）。
・新しい画面・機能は、似たものの近く（同じ節）に置く。節の見出しは /* ===================== ○○ ===================== */。
・整理する前と後で画面が同じか確かめるには dev/test/snap.py（全タブ＋1段目のボタンの画面の HTML をくらべる）。"""
import re, sys, os, json, hashlib, shutil
M_D, M_A = '/*@@DATA@@*/', '/*@@AUDIO@@*/'
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
GEJS = re.compile(r'<script src="(ge-(data|audio)-[0-9a-f]{8}\.js)"></script>\n')
STUB_HEAD = '<!-- 前の版（2026-12-01c まで）のアプリが更新のときに読む「音声ファイルの一覧」（前の版は、ページの中でいちばん先にある AUDIO の行を読む）。消さない\n'

def files_of(html):
    """公開する形の index.html が読むファイル（ge-data・ge-audio）"""
    return [m.group(1) for m in GEJS.finditer(html)]

def read_full(path):
    """index.html（どちらの形でも）→ ひとつのファイルの形の文字列"""
    s = open(path, encoding='utf-8').read()
    if '\nconst DATA=' in s: return s
    d = os.path.dirname(os.path.abspath(path)); F = {}
    for m in GEJS.finditer(s): F[m.group(2)] = open(os.path.join(d, m.group(1)), encoding='utf-8').read()
    assert set(F) == {'data', 'audio'}, ('ge-data・ge-audio のファイルが見つからない', path)
    s = GEJS.sub('', s)
    i = s.index(STUB_HEAD); j = s.index('-->\n', i) + 4; s = s[:i] + s[j:]
    m = re.search(r"\nconst APPV='[^']*';\n", s); assert m
    return s[:m.end()] + F['data'] + F['audio'] + s[m.end():]

def _lines(s):
    L = s.split('\n')
    d = [i for i, l in enumerate(L) if l.startswith('const DATA=')]; a = [i for i, l in enumerate(L) if l.startswith('const AUDIO=')]
    assert len(d) == 1 and len(a) == 1, 'DATA・AUDIO の行が見つからない'
    return L, d[0], a[0]

def split(src, dst):
    L, d, a = _lines(read_full(src))
    L[d] = M_D; L[a] = M_A
    open(dst, 'w', encoding='utf-8').write('\n'.join(L)); print('ok', dst, len(L), '行')

def join(code, src, out, appv=None, wn=None):
    S, d, a = _lines(read_full(src))
    F = open(code, encoding='utf-8').read()
    assert F.count(M_D) == 1 and F.count(M_A) == 1, '目印の行がない（split で作ったファイルか確かめる）'
    F = F.replace(M_D, S[d]).replace(M_A, S[a])
    if appv:
        old = re.search(r"const APPV='([^']*)';", F).group(1); assert appv > old, ('版は前より新しく', old)
        F = F.replace(f"const APPV='{old}';", f"const APPV='{appv}';")
        if wn:
            line = open(wn, encoding='utf-8').read().strip('\n').replace('%V%', appv) + '\n'
            assert F.count('const WHATSNEW=[\n') == 1; F = F.replace('const WHATSNEW=[\n', 'const WHATSNEW=[\n' + line)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    open(out, 'w', encoding='utf-8').write(F); print('ok', out, len(F), '（ひとつのファイルの形。公開するときは pub）')

def pub(full, outdir):
    """ひとつのファイルの形 → 公開する形（index.html・ge-data・ge-audio・version.txt・update.json）"""
    s = read_full(full); L, d, a = _lines(s)
    assert a == d + 1 and L[d - 1].startswith("const APPV='"), 'DATA・AUDIO の行は APPV の行のすぐあと'
    os.makedirs(outdir, exist_ok=True)
    names = {}
    for kind, i in (('data', d), ('audio', a)):
        body = L[i] + '\n'; h = hashlib.sha256(body.encode('utf-8')).hexdigest()[:8]
        names[kind] = f'ge-{kind}-{h}.js'; open(os.path.join(outdir, names[kind]), 'w', encoding='utf-8').write(body)
    A = json.loads(L[a][len('const AUDIO='):].rstrip(';'))
    stub = STUB_HEAD + 'const AUDIO=' + json.dumps({'build': A['build'], 'packs': A['packs']}, separators=(',', ':')) + ';\n-->\n'
    body = L[:d] + L[a + 1:]
    k = max(i for i in range(d) if body[i] == '<script>')         # コードの <script>（DATA の行の上でいちばん近いもの）
    body[k:k] = [f'<script src="{names["data"]}"></script>', f'<script src="{names["audio"]}"></script>']
    h = '\n'.join(body); i = h.index('<head>') + len('<head>\n'); assert h[i - 1] == '\n'
    h = h[:i] + stub + h[i:]
    # 前の版のアプリは、いちばん先の 'const AUDIO=' の行を JSON として読む（doUpdate）。それがこの一覧になっていることを確かめる
    i0 = h.index('const AUDIO='); j0 = h.index('\n', i0)
    assert i0 > h.index(STUB_HEAD) and json.loads(h[i0 + 12:j0].strip().rstrip(';'))['packs'] == A['packs'] and 'const DATA=' not in h
    open(os.path.join(outdir, 'index.html'), 'w', encoding='utf-8').write(h)
    assert read_full(os.path.join(outdir, 'index.html')) == s, '元に戻せることの確かめ'
    v = re.search(r"const APPV='([^']*)';", h).group(1)
    open(os.path.join(outdir, 'version.txt'), 'w').write(v + '\n')
    sz = lambda f: os.path.getsize(os.path.join(outdir, f))
    code = sz('index.html'); files = [{'file': names[k], 'size': sz(names[k])} for k in ('data', 'audio')]
    # page：前の版（12/01c まで）のアプリは、ページと2つのファイルを全部読むので合計。12/02a からは code と files で、端末にないファイルの分だけ数える
    u = {'appv': v, 'page': code + sum(f['size'] for f in files), 'code': code, 'files': files,
         'packs': [{'file': p['file'], 'size': p['size']} for p in A['packs']]}
    m = re.search(r'const MEFILES=(\[[^;]*\]);', h)   # 12/12c：自分専用の教材のファイル（暗号化）。自分専用を開いている端末は、更新のときにいっしょに保存する
    if m: u['me'] = [{'file': f['file'], 'size': f['size'], 'sha': f.get('sha', '')} for f in json.loads(m.group(1))]
    m = re.search(r'const DICTF=(\{[^;]*\});', h)   # 12/12d：英和辞書のファイル。辞書を保存してある端末は、更新のときに新しい辞書も保存する
    if m: d = json.loads(m.group(1)); u['dict'] = {'file': d['file'], 'size': d['size'], 'sha': d.get('sha', '')}
    open(os.path.join(outdir, 'update.json'), 'w').write(json.dumps(u, separators=(',', ':')) + '\n')
    print('ok', outdir, 'index.html', code, '/', ' '.join(f"{f['file']} {f['size']}" for f in files), '/ version', v, '/ packs', len(A['packs']))

def prune(outdir):
    keep = set(files_of(open(os.path.join(outdir, 'index.html'), encoding='utf-8').read()))
    try: keep |= set(files_of(open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()))
    except FileNotFoundError: pass
    for f in os.listdir(REPO):
        if re.fullmatch(r'ge-(data|audio)-[0-9a-f]{8}\.js', f) and f not in keep: os.remove(os.path.join(REPO, f)); print('消した', f)

def write_update(out):
    """（11/30a〜12/01c の形の update.json。いまは pub が書く。残しているのは前の見本のため）"""
    F = open(out, encoding='utf-8').read(); v = re.search(r"const APPV='([^']*)';", F).group(1)
    A = json.JSONDecoder().raw_decode(F[F.index('const AUDIO=') + len('const AUDIO='):])[0]
    u = {'appv': v, 'page': os.path.getsize(out), 'packs': [{'file': p['file'], 'size': p['size']} for p in A['packs']]}
    open(os.path.join(os.path.dirname(os.path.abspath(out)), 'update.json'), 'w').write(json.dumps(u, separators=(',', ':')) + '\n'); print('ok update.json', len(u['packs']), 'packs')

if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit()
    if a[0] == 'split': split(a[1] if len(a) > 1 else REPO + '/index.html', a[2] if len(a) > 2 else 'code.html')
    elif a[0] == 'full':
        src = a[1] if len(a) > 2 else REPO + '/index.html'; out = a[-1]
        open(out, 'w', encoding='utf-8').write(read_full(src)); print('ok', out)
    elif a[0] == 'join':
        kw = {}
        if '--appv' in a: i = a.index('--appv'); kw['appv'] = a[i + 1]; del a[i:i + 2]
        if '--wn' in a: i = a.index('--wn'); kw['wn'] = a[i + 1]; del a[i:i + 2]
        code = a[1]; src = a[2] if len(a) > 3 else REPO + '/index.html'; out = a[-1]
        join(code, src, out, **kw)
    elif a[0] == 'pub': pub(a[1], a[2])
    elif a[0] == 'prune': prune(a[1])
    else: print(__doc__)
