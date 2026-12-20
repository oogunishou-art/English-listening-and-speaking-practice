"""2026-12-21a（自分専用：クセを前の文に足す patch.hbAdd・クセのタイルの並び hbs[].o）を、ヘッドレスのブラウザで確かめる
  python3 dev/test/features_1221a.py [index.html]   （公開する形。テスト用の鍵と、公開の音声を借りたテスト用の教材を3つその場で作る）
1 3つのファイル（クセなし／クセ A・B〈o つき〉と patch の hb／クセ C〈o で A と B のあいだ〉・A の sub を変える・patch の hbAdd）を開ける：
  hbAdd は、自分の hb がある文（3つめのファイルが2つめの文に）にも、patch の hb がついた文にも、クセのない文にも足す
2 読みこむ順がちがっても同じ結果（hb・クセの並び・sub。MEFILES のあとのファイルの sub）・文は id の順
3 えらんで聞く ＞ クセで選ぶ：o の順（ぜんぶのクセ → A → C → B）・あとのファイルの sub・件数
4 クセ C のタイル：hbAdd で足した前の文もふくめて、順番どおりに流れる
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
PASS = 'test pass phrase 1221a'

def make_bundles(site, keytext, work):
    s = read_full(os.path.join(site, 'index.html')); A = packlib.span(s, 'AUDIO')[0]; D = packlib.span(s, 'DATA')[0]
    ps = [p for p in D['phrases'] if all(k in A['index'] for k in ('e:' + p['id'], 'j:' + p['id'])) and len(p['en'].split()) >= 4][:10]
    os.makedirs(work, exist_ok=True)
    def bundle(rows, extra, cat):
        U = []; cl = {}
        for n, src, hb in rows:
            uid = f'me-{n:04d}'; p = ps[n]; u = {'id': uid, 'cat': cat, 'lv': 1, 'en': p['en'], 'ja': p['ja'], 'note': 'テスト', 'src': src}
            if hb: u['hb'] = hb
            U.append(u)
            for px in ('e:', 'j:'):
                f = os.path.join(work, px[0] + uid + '.mp3'); open(f, 'wb').write(packlib.clip(REPO, A, px + p['id'])); cl[px + uid] = {'path': f, 'ms': A['index'][px + p['id']][3]}
        return dict({'cats': [{'id': cat, 'name': 'テストの分類' + cat}], 'units': U, 'clips': cl, 'wt': {}}, **extra)
    M1 = bundle([(1, '2026-12-08', None), (2, '2026-12-08', None), (3, '2026-12-11', None)], {}, 'c1')
    M2 = bundle([(4, '2026-12-15', ['h-a']), (6, '2026-12-15', ['h-b'])],
                {'hbs': [{'id': 'h-a', 'name': 'テストのクセA', 'sub': '前の sub', 'o': 1}, {'id': 'h-b', 'name': 'テストのクセB', 'o': 3}],
                 'patch': [{'id': 'me-0001', 'hb': ['h-a']}]}, 'c2')
    M3 = bundle([(5, '2026-12-20', ['h-c'])],
                {'hbs': [{'id': 'h-a', 'name': 'テストのクセA', 'sub': 'あとの sub', 'o': 1}, {'id': 'h-c', 'name': 'テストのクセC', 'sub': '新しい', 'o': 2}],
                 'patch': [{'id': 'me-0001', 'hbAdd': ['h-c']}, {'id': 'me-0002', 'hbAdd': ['h-c']}, {'id': 'me-0004', 'hbAdd': ['h-c']}]}, 'c3')
    return mypack.build(M1, site, '20261221s', keytext), mypack.build(M2, site, '20261221t', keytext), mypack.build(M3, site, '20261221u', keytext)

async def wait(pg, js, n=120, dt=0.25):
    for _ in range(n):
        if await pg.evaluate(js): return True
        await asyncio.sleep(dt)
    return False
STATE = "({hb:ME.units.slice().sort((a,b)=>a.id<b.id?-1:1).map(u=>u.id+'='+meHb(u).join('+')),hbs:ME.hbs.map(t=>t.id+':'+(t.sub||'')),n:ME.units.length})"
EXP_HB = ['me-0001=h-a+h-c', 'me-0002=h-c', 'me-0003=', 'me-0004=h-a+h-c', 'me-0005=h-c', 'me-0006=h-b']
async def features(index):
    index = index or os.path.join(REPO, 'index.html')
    site = site_for(index); work = '/tmp/ge-me-test-1221a'
    ip = os.path.join(site, 'index.html'); t = open(ip, encoding='utf-8').read()
    t = re.sub(r'const MEKEY=(null|\{[^;]*\});', 'const MEKEY=null;', t, count=1); t = re.sub(r'const MEFILES=\[[^;]*\];', 'const MEFILES=[];', t, count=1)
    open(ip, 'w', encoding='utf-8').write(t); srv = serve(site, 9400); shutil.rmtree(work, ignore_errors=True)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
            ctx, pg, errs = await open_page(b, 9400, vp=(360, 760), ready=False)
            ev = pg.evaluate
            await wait(pg, "typeof A!=='undefined'&&A.ready", 480, 0.5); await ev("A.saveStop=true"); await wait(pg, "ME.state==='ready'", 200)
            await ev("go('me');render()"); await asyncio.sleep(0.3)
            await pg.fill('#meP1', PASS); await pg.fill('#meP2', PASS); await pg.click('[data-act="mecreate"]')
            await wait(pg, "!!ME.priv&&!!$('#meKey')")
            key = await ev("$('#meKey').value")
            f1, f2, f3 = make_bundles(site, key, work)
            res = []
            mypack.set_code(ip, key, f1 + f2 + f3)
            for k in range(2):
                if k:   # 1つめ・2つめのファイルを端末の保存から消す → 3つめ（保存あり）を先に、1つめ・2つめをあとで読む
                    names = [f['file'] for f in f1 + f2]
                    deleted = await ev("(async(ns)=>{let n=0;for(const k of await caches.keys()){const c=await caches.open(k);for(const r of await c.keys())if(ns.some(x=>r.url.includes(x))){await c.delete(r);n++;}}return n;})", names)
                await pg.reload(); await wait(pg, "typeof A!=='undefined'&&A.ready", 480, 0.5); await ev("A.saveStop=true")
                await wait(pg, "ME.state==='ready'&&ME.units.length>=6&&!ME.loading", 240)
                res.append(await ev(STATE))
            r = res[0]
            chk(r['n'] == 6 and r['hb'] == EXP_HB and r['hbs'] == ['h-a:あとの sub', 'h-c:新しい', 'h-b:'],
                f"1 hbAdd は自分の hb がある文・patch の hb の文・クセのない文に足す／o の順・あとの sub：{r}")
            chk(deleted >= 2 and res[1] == res[0], f"2 読みこむ順がちがっても同じ（保存から消した {deleted} → 3つめのファイルを先に読む）：{res[1]}")
            # ---------- 3 ----------
            await ev("store.fold={'l:MEP':1};Object.assign(store.me,{scope:'all',order:'seq'});save();MEP.rebuild(false);go('me');render();scrollTo(0,0)"); await asyncio.sleep(0.4)
            T = await ev("""[...view.querySelectorAll('.memenu .metile[data-arg^="hb:"]')].map(b=>b.dataset.arg+'|'+b.querySelector('.mtn').textContent+'|'+b.querySelector('.mtc').textContent)""")
            chk([x.split('|')[0] for x in T] == ['hb:*', 'hb:h-a', 'hb:h-c', 'hb:h-b'] and T[1].split('|')[2].startswith('2件') and 'あとの sub' in T[1]
                and T[2].split('|')[2].startswith('4件') and T[3].split('|')[2].startswith('1件') and T[0].split('|')[2].startswith('5件'),
                f"3 クセで選ぶ：o の順・件数・あとの sub {T}")
            # ---------- 4 ----------
            await pg.click('.memenu .metile[data-arg="hb:h-c"]'); await asyncio.sleep(0.6)
            r4 = await ev("({sc:store.me.scope,ids:MEP.units.map(u=>u.id),pl:PL.playing,prog:PL.prog===MEP})")
            chk(r4['sc'] == 'hb:h-c' and r4['ids'] == ['me-0001', 'me-0002', 'me-0004', 'me-0005'] and r4['pl'] and r4['prog'], f"4 クセ C：足した前の文もふくめて順番どおり {r4}")
            await ev("pausePL()")
            e = real_errors(errs); chk(not e, f"5 ページのエラー {e[:3]}")
            await b.close()
    finally:
        srv.terminate(); shutil.rmtree(work, ignore_errors=True)
    print(f'==== OK {len(ok)} ／ NG {len(ng)}')
    return not ng
if __name__ == '__main__':
    sys.exit(0 if asyncio.run(features(sys.argv[1] if len(sys.argv) > 1 else None)) else 1)
