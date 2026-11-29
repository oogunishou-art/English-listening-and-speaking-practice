"""index.html のコードを直接書きかえるための道具（2026-11-29a から。前の「つぎ足しのパッチ」はやめた）

index.html は教材データ DATA と音声の目次 AUDIO の2行だけで 8MB ほどあり、そのままではエディタで開きにくい。
そこで、その2行を目印に置きかえた「コードだけのファイル」を作って書きかえ、あとで元に戻す。

  python3 dev/tools/codefile.py split [index.html] [code.html]
      → code.html（DATA・AUDIO の行が /*@@DATA@@*/ /*@@AUDIO@@*/ になったもの。7,400行ほど）
  python3 dev/tools/codefile.py join code.html [データの入った index.html] out/index.html [--appv 新しい版 --wn お知らせ.txt]
      → out/index.html と out/version.txt・out/update.json（--appv を付けると APPV を上げ、--wn の1行を WHATSNEW の先頭に入れる。%V% は版に置きかわる）
      ※ version.txt と update.json は index.html といっしょに必ず commit する（アプリはまず version.txt で新しい版を確かめ、update.json で更新の通信量を出す）

書きかえ方
・直したい関数そのものを書きかえる（関数を包む・あとから置きかえる・toString() を書きかえる、はしない）。
・CSS は <head> の <style> に書く（JavaScript から <style> を足さない）。
・新しい画面・機能は、似たものの近く（同じ節）に置く。節の見出しは /* ===================== ○○ ===================== */。
・整理する前と後で画面が同じか確かめるには dev/test/snap.py（全タブ＋1段目のボタンの画面の HTML をくらべる）。"""
import re, sys, os, json
M_D, M_A = '/*@@DATA@@*/', '/*@@AUDIO@@*/'
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))

def split(src, dst):
    L = open(src, encoding='utf-8').read().split('\n')
    d = [i for i, l in enumerate(L) if l.startswith('const DATA=')]; a = [i for i, l in enumerate(L) if l.startswith('const AUDIO=')]
    assert len(d) == 1 and len(a) == 1, 'DATA・AUDIO の行が見つからない'
    L[d[0]] = M_D; L[a[0]] = M_A
    open(dst, 'w', encoding='utf-8').write('\n'.join(L)); print('ok', dst, len(L), '行')

def join(code, src, out, appv=None, wn=None):
    S = open(src, encoding='utf-8').read().split('\n')
    d = [l for l in S if l.startswith('const DATA=')]; a = [l for l in S if l.startswith('const AUDIO=')]
    assert len(d) == 1 and len(a) == 1
    F = open(code, encoding='utf-8').read()
    assert F.count(M_D) == 1 and F.count(M_A) == 1, '目印の行がない（split で作ったファイルか確かめる）'
    F = F.replace(M_D, d[0]).replace(M_A, a[0])
    if appv:
        old = re.search(r"const APPV='([^']*)';", F).group(1); assert appv > old, ('版は前より新しく', old)
        F = F.replace(f"const APPV='{old}';", f"const APPV='{appv}';")
        if wn:
            line = open(wn, encoding='utf-8').read().strip('\n').replace('%V%', appv) + '\n'
            assert F.count('const WHATSNEW=[\n') == 1; F = F.replace('const WHATSNEW=[\n', 'const WHATSNEW=[\n' + line)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    open(out, 'w', encoding='utf-8').write(F); print('ok', out, len(F))
    # version.txt：アプリが起動時に新しい版があるかを確かめる小さいファイル（index.html と同じ場所に置いて、いっしょに commit する）
    v = re.search(r"const APPV='([^']*)';", F).group(1)
    open(os.path.join(os.path.dirname(os.path.abspath(out)), 'version.txt'), 'w').write(v + '\n'); print('ok version.txt', v)
    write_update(out)

def write_update(out):
    """update.json：新しい版があるとき、アプリが「更新すると何MBの通信か」を出すのに使う（11/30a から。version.txt といっしょに commit する）。
    {appv, page（index.html のバイト数）, packs:[{file, size}]（音声ファイルの一覧）}"""
    F = open(out, encoding='utf-8').read(); v = re.search(r"const APPV='([^']*)';", F).group(1)
    A = json.JSONDecoder().raw_decode(F[F.index('const AUDIO=') + len('const AUDIO='):])[0]
    u = {'appv': v, 'page': os.path.getsize(out), 'packs': [{'file': p['file'], 'size': p['size']} for p in A['packs']]}
    open(os.path.join(os.path.dirname(os.path.abspath(out)), 'update.json'), 'w').write(json.dumps(u, separators=(',', ':')) + '\n'); print('ok update.json', len(u['packs']), 'packs')

if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit()
    if a[0] == 'split': split(a[1] if len(a) > 1 else REPO + '/index.html', a[2] if len(a) > 2 else 'code.html')
    elif a[0] == 'join':
        kw = {}
        if '--appv' in a: i = a.index('--appv'); kw['appv'] = a[i + 1]; del a[i:i + 2]
        if '--wn' in a: i = a.index('--wn'); kw['wn'] = a[i + 1]; del a[i:i + 2]
        code = a[1]; src = a[2] if len(a) > 3 else REPO + '/index.html'; out = a[-1]
        join(code, src, out, **kw)
    else: print(__doc__)
