"""2026-12-09a（自分専用：持ち主の鍵の情報と、ログから作った第1回の教材を入れた版）を、ヘッドレスのブラウザで確かめる
  python3 dev/test/features_1209a.py [index.html]   （公開する形。横に mypk-*.bin があること）
  ※ パスワードは知らないので、教材を解いて開くところは試せない（それは features_1208a.py がテスト用の鍵で試す）。
1 鍵の情報 MEKEY が入っていて形が正しい（mypack.parse_key）、教材のファイル MEFILES がある
2 自分専用の画面は「パスワードを入れる」画面（パスワードを決める画面・鍵の情報を送るカードは出ない）、360px ではみ出さない
3 教材のファイルを読める（大きさ・sha256 が MEFILES と同じ、先頭が GEMY0001）。読み込むボタンに通信の量
4 ちがうパスワードでは開かない（教材・音声は入らない）
5 教材の文はページに書いていない（暗号化してある）・ページのエラー"""
import asyncio, sys, os, json, re
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(REPO, 'dev', 'tools'))
from pwh import site_for, serve, open_page, real_errors
from playwright.async_api import async_playwright
import mypack
ng = []; ok = []
def chk(c, m):
    (ok if c else ng).append(m); print(('OK ' if c else 'NG ') + m)
async def wait(pg, js, n=200, dt=0.25):
    for _ in range(n):
        if await pg.evaluate(js): return True
        await asyncio.sleep(dt)
    return False

async def features(index):
    index = index or os.path.join(REPO, 'index.html')
    site = site_for(index); srv = serve(site, 9369)
    try:
        page = open(os.path.join(site, 'index.html'), encoding='utf-8').read()
        k = mypack.parse_key(os.path.join(site, 'index.html'))
        files = json.loads(re.search(r'const MEFILES=(\[[^;]*\]);', page).group(1))
        chk(k['pub'] and k['it'] >= 100000 and len(files) >= 1 and all(re.match(r'^mypk-\d{8}[a-z]-\d+-[0-9a-f]{8}\.bin$', f['file']) for f in files), f"1 鍵の情報（作った時刻 {k['t']}）と教材のファイル {[f['file'] for f in files]}")
        async with async_playwright() as p:
            b = await p.chromium.launch()
            ctx, pg, errs = await open_page(b, 9369, vp=(360, 760), ready=False)
            ev = pg.evaluate
            await wait(pg, "typeof A!=='undefined'&&A.ready", 480, 0.5); await ev("A.saveStop=true")
            await wait(pg, "ME.state&&ME.state!=='init'&&ME.state!=='check'", 120)
            await ev("go('me');render();scrollTo(0,0)"); await asyncio.sleep(0.4)
            r = await ev("""(()=>({st:ME.state,p1:!!$('#meP1'),p2:!!$('#meP2'),un:!!document.querySelector('[data-act="meunlock"]'),cr:!!document.querySelector('[data-act="mecreate"]'),
              keybox:!!$('#meKey'),pub:(MEKEY||{}).pub,n:MEFILES.length,W:document.documentElement.clientWidth,SW:document.documentElement.scrollWidth,txt:view.textContent}))()""")
            chk(r['pub'] == k['pub'] and r['n'] == len(files), "2 ページの MEKEY・MEFILES")
            chk(r['p1'] and not r['p2'] and r['un'] and not r['cr'] and not r['keybox'] and r['SW'] <= r['W'], f"2 「パスワードを入れる」画面（決める画面・鍵の情報のカードは出ない）・360px {r['SW']}/{r['W']}（{r['st']}）")
            for f in files:
                r = await ev("""(async f=>{const res=await fetch(f.file+'?t='+Date.now());const b=new Uint8Array(await res.arrayBuffer());
                  const h=[...new Uint8Array(await crypto.subtle.digest('SHA-256',b))].map(x=>x.toString(16).padStart(2,'0')).join('');
                  return {st:res.status,n:b.length,sha:h,mg:String.fromCharCode(...b.slice(0,8))};})""", f)
                chk(r['st'] == 200 and r['n'] == f['size'] and r['sha'] == f['sha'] and r['mg'] == 'GEMY0001', f"3 {f['file']} を読める（{r['n']} バイト・sha が同じ・{r['mg']}）")
            await pg.fill('#meP1', 'this is not the password 0000'); await pg.click('[data-act="meunlock"]'); await asyncio.sleep(2.5)
            r = await ev("({m:($('#meMsg')||{}).textContent||'',priv:!!ME.priv,n:ME.units.length,ix:Object.keys(AUDIO.index).filter(k=>/:me-/.test(k)).length})")
            chk('ちがいます' in r['m'] and not r['priv'] and r['n'] == 0 and r['ix'] == 0, f"4 ちがうパスワードでは開かない（{r['m']}）")
            chk('me-0001' not in page and 'brush my teeth' not in page, "5 教材の文はページに書いていない")
            e = real_errors(errs); chk(not e, f"ページのエラー {e[:3]}")
            await b.close()
    finally:
        srv.terminate()
    print(f'==== OK {len(ok)} ／ NG {len(ng)}')
    return not ng

if __name__ == '__main__':
    sys.exit(0 if asyncio.run(features(sys.argv[1] if len(sys.argv) > 1 else None)) else 1)
