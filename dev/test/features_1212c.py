"""2026-12-12c（自分専用の教材も、版の更新のときにいっしょに保存する）を、ヘッドレスのブラウザで確かめる
  python3 dev/test/features_1212c.py [index.html]   （公開する形。テスト用の鍵と、公開の音声を借りたテスト用の教材を2つその場で作る）
1 update.json に me（MEFILES と同じファイル・大きさ）が入る（codefile.py pub）
2 新しい版の確認：自分専用を開いている端末では、まだ端末にない自分専用の教材の分だけ数える（保存済みは数えない）。確認の文に「＋自分専用の教材 約○MB」
3 更新（doUpdate）：新しい版の MEFILES のうち、まだないファイルを更新の中で保存する → 切りかえたあとは、自分専用の教材を通信なしで開ける（mypk の通信 0・読み込むカードなし）
4 ロックした端末（自分専用を開いていない端末）では数えない・保存しない
5 ページのエラー"""
import asyncio, sys, os, json, re, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(REPO, 'dev', 'tools')); sys.path.insert(0, os.path.join(REPO, 'dev', 'lib'))
from pwh import site_for, serve, open_page, real_errors
from playwright.async_api import async_playwright
import mypack, packlib
from codefile import read_full
ng = []; ok = []
def chk(c, m):
    (ok if c else ng).append(m); print(('OK ' if c else 'NG ') + m)
PASS = 'test pass phrase 1212c'

def bundle(site, keytext, work, uid, n, tag):
    s = read_full(os.path.join(site, 'index.html')); A = packlib.span(s, 'AUDIO')[0]; D = packlib.span(s, 'DATA')[0]
    p = [p for p in D['phrases'] if all(k in A['index'] for k in ('e:' + p['id'], 'j:' + p['id'])) and len(p['en'].split()) >= 4][n]
    os.makedirs(work, exist_ok=True); clips = {}
    for px in ('e:', 'j:'):
        f = os.path.join(work, px[0] + uid + '.mp3'); open(f, 'wb').write(packlib.clip(REPO, A, px + p['id'])); clips[px + uid] = {'path': f, 'ms': A['index'][px + p['id']][3]}
    M = {'cats': [{'id': 'say', 'name': 'テストの分類'}], 'units': [{'id': uid, 'cat': 'say', 'lv': 2, 'en': p['en'], 'ja': p['ja'], 'note': 'テスト', 'src': '2026-12-12'}], 'clips': clips, 'wt': {}}
    return mypack.build(M, site, tag, keytext)

def write_page(site, keytext, files, appv=None):
    ip = os.path.join(site, 'index.html'); mypack.set_code(ip, keytext, files)
    if appv:
        t = open(ip, encoding='utf-8').read(); t = re.sub(r"const APPV='[^']*';", f"const APPV='{appv}';", t, count=1); open(ip, 'w', encoding='utf-8').write(t)
        open(os.path.join(site, 'version.txt'), 'w').write(appv + '\n')
        u = json.load(open(os.path.join(site, 'update.json'))); u['appv'] = appv; u['me'] = files
        os.remove(os.path.join(site, 'update.json')) if os.path.islink(os.path.join(site, 'update.json')) else None
        open(os.path.join(site, 'update.json'), 'w').write(json.dumps(u))

async def wait(pg, js, n=120, dt=0.25):
    for _ in range(n):
        try:
            if await pg.evaluate(js): return True
        except Exception: pass
        await asyncio.sleep(dt)
    return False
async def features(index):
    index = index or os.path.join(REPO, 'index.html')
    # ---------- 1 ----------
    up = json.load(open(os.path.join(os.path.dirname(os.path.abspath(index)), 'update.json')))
    mf = json.loads(re.search(r'const MEFILES=(\[[^;]*\]);', open(index, encoding='utf-8').read()).group(1))
    chk(up.get('me') is not None and [f['file'] for f in up['me']] == [f['file'] for f in mf] and [f['size'] for f in up['me']] == [f['size'] for f in mf],
        f"1 update.json に自分専用の教材のファイル：{len(up.get('me') or [])}／MEFILES {len(mf)}")
    site = site_for(index); work = '/tmp/ge-me-test-1212c'
    ip = os.path.join(site, 'index.html'); t = open(ip, encoding='utf-8').read()
    t = re.sub(r'const MEKEY=(null|\{[^;]*\});', 'const MEKEY=null;', t, count=1); t = re.sub(r'const MEFILES=\[[^;]*\];', 'const MEFILES=[];', t, count=1)
    for f in ('index.html', 'update.json', 'version.txt'):
        q = os.path.join(site, f)
        if os.path.islink(q): d = open(q, encoding='utf-8').read(); os.remove(q); open(q, 'w', encoding='utf-8').write(d)
    open(ip, 'w', encoding='utf-8').write(t); srv = serve(site, 9377); shutil.rmtree(work, ignore_errors=True)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
            ctx, pg, errs = await open_page(b, 9377, vp=(360, 760), ready=False)
            ev = pg.evaluate; reqs = []
            pg.on('request', lambda r: reqs.append(r.url.split('/')[-1].split('?')[0]) if '/mypk-' in r.url else None)
            await wait(pg, "typeof A!=='undefined'&&A.ready", 480, 0.5); await ev("A.saveStop=true"); await wait(pg, "ME.state==='ready'", 200)
            await ev("go('me');render()"); await asyncio.sleep(0.3)
            await pg.fill('#meP1', PASS); await pg.fill('#meP2', PASS); await pg.click('[data-act="mecreate"]')
            await wait(pg, "!!ME.priv&&!!$('#meKey')")
            key = await ev("$('#meKey').value")
            fa = bundle(site, key, work, 'me-0001', 1, '20261212x'); fb = bundle(site, key, work, 'me-0002', 2, '20261212y')
            write_page(site, key, fa)
            await pg.reload(); await wait(pg, "typeof A!=='undefined'&&A.ready", 480, 0.5); await ev("A.saveStop=true")
            await wait(pg, "ME.state==='ready'&&ME.units.length>=1&&!ME.loading&&ME.need===0", 240)
            r0 = await ev("({n:ME.units.length,need:ME.need})")
            # ---------- 2 ----------
            both = fa + fb
            r2 = await ev(f"""(async()=>{{const L={json.dumps(both)};const b=await meUpdBytes(L);A.upd={{v:'2026-12-12z',page:1000000,data:0,files:[],add:0,me:b}};
              updAsk();await new Promise(r=>setTimeout(r,400));const t=($('#netBody')||{{}}).textContent||'';try{{$('#netDlg').close();}}catch(e){{}}return {{b,t}};}})()""")
            chk(r0['n'] == 1 and r2['b'] == fb[0]['size'] and '＋自分専用の教材 約' in r2['t'] and '通信なしで使えます' in r2['t'],
                f"2 まだないファイルだけ数える：{r2['b']}（B {fb[0]['size']}・保存済みの A は数えない）・確認の文「{r2['t'][:80]}…」")
            await ev("netQ=Promise.resolve()")
            # ---------- 3 ----------
            write_page(site, key, both, appv='2026-12-12z')
            n0 = len(reqs)
            await ev("A.upd=null;doUpdate()")
            ok_nav = await wait(pg, "typeof APPV!=='undefined'&&APPV==='2026-12-12z'", 480, 0.5)
            during = [x for x in reqs[n0:]]
            n1 = len(reqs)
            await wait(pg, "typeof A!=='undefined'&&A.ready", 480, 0.5); await ev("A.saveStop=true")
            await wait(pg, "typeof ME!=='undefined'&&ME.state==='ready'&&!ME.loading&&ME.units.length>=2", 240)
            await asyncio.sleep(1.5)
            r3 = await ev("({n:ME.units.length,need:ME.need,files:MEFILES.length,card:(go('me'),render(),!!view.querySelector('[data-act=\"meload\"]'))})")
            after = reqs[n1:]
            chk(ok_nav and fb[0]['file'] in during and r3['n'] == 2 and r3['need'] == 0 and not r3['card'] and not after,
                f"3 更新の中で B を保存（{during}）→ 切りかえたあと 教材 {r3['n']}・未保存 {r3['need']}・読み込むカード {r3['card']}・mypk の通信 {after}")
            # ---------- 4 ----------
            r4 = await ev(f"(async()=>{{await meLockNow();return {{priv:!!ME.priv,b:await meUpdBytes({json.dumps([{'file': 'mypk-20991231a-1-00000000.bin', 'size': 123}])})}};}})()")
            chk(not r4['priv'] and r4['b'] == 0, f"4 ロックした端末では数えない・保存しない：{r4}")
            e = real_errors(errs); chk(not e, f"5 ページのエラー {e[:3]}")
            await b.close()
    finally:
        srv.terminate(); shutil.rmtree(work, ignore_errors=True)
    print(f'==== OK {len(ok)} ／ NG {len(ng)}')
    return not ng
if __name__ == '__main__':
    sys.exit(0 if asyncio.run(features(sys.argv[1] if len(sys.argv) > 1 else None)) else 1)
