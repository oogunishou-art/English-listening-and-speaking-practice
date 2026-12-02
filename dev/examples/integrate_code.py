"""見本：画面や動きだけを変える（音声は変えない）ときの組み込み方。コピーして使う。

いまのやり方（2026-11-29a から）
・コードは直接書きかえる。index.html は DATA・AUDIO の2行が大きいので、先に「コードだけのファイル」を作って書きかえる。
    python3 dev/tools/codefile.py split index.html code.html
  code.html の中の、直したい関数そのものを書きかえる。関数を包む・あとから置きかえる・toString() の書きかえ、はしない。
  CSS は <head> の <style> に足す。新しい画面・機能は、似たものの近く（同じ節）に置く。
・版の名前 APPV（例 '2026-11-29b'）を上げ、WHATSNEW（ホームの「お知らせ」）の先頭に1件足す。
  アプリは起動時に index.html?appv=... で新しい版を確かめ、上がっていたら読み込み直す。
使い方: python3 dev/examples/integrate_code.py code.html 新しい版 お知らせ.txt → out/index.html
  お知らせ.txt：  {v:'%V%',d:'11月29日',t:'（見出し）',s:'（説明）',w:'（場所）',go:'tab:home'},
  （%V% は版に置きかわる。go は開く場所：'tab:タブid' など）
12/02a から：join はひとつのファイルの形（out/full.html）を作り、pub で公開する形（out/pub：index.html・ge-data-*.js・ge-audio-*.js・
version.txt・update.json）にする。コードだけ直した版は、ge-*.js の名前が前と同じになる（更新の通信はページの分だけ）。
確かめ方: python3 dev/test/smoke.py --index out/pub/index.html。大きく整理したときは dev/test/snap.py で前と後の画面をくらべる。
公開：out/pub の5つをリポジトリにコピー → python3 dev/tools/codefile.py prune out/pub（使わなくなった ge-*.js を消す）→ commit・push。"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
from codefile import join, pub, REPO
code, APPV, wn = sys.argv[1], sys.argv[2], sys.argv[3]
join(code, REPO + '/index.html', 'out/full.html', appv=APPV, wn=wn)
pub('out/full.html', 'out/pub')
