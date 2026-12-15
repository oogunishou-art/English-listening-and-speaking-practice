"""2026-12-15b（自分専用：えらんで聞く ＞ クセで選ぶ）を、ヘッドレスのブラウザで確かめる
  python3 dev/test/features_1215b.py [index.html]   （公開する形。テスト用の鍵と、公開の音声を借りたテスト用の教材を2つその場で作る）
1 前の形のファイル（クセなし）と新しいファイル（クセ hbs・文の hb・前の文にクセを足す patch）を開ける。patch はクセのない文にだけ重なる
2 えらんで聞く：「クセで選ぶ」の見出しとタイル（ぜんぶのクセ〈横いっぱい〉→ データの順のクセ。文のないクセは出さない）、件数・聞いた数・データの sub
3 クセのタイルをタップ：そのクセの文（前の回の文もふくむ）だけを最初から流す。見出しの要約にクセの名前。「ぜんぶのクセ」はクセのついた文ぜんぶ
4 一覧：行のメタに「クセ：名前」、順番どおりなら日付の見出し
5 クセのないデータ（前の形だけ）では「クセで選ぶ」を出さない
6 360px ではみ出さない・ボタンの中で1文字だけの折り返しなし
7 mypack.py：クセ（hbs）は話題・patch と同じく1つめのファイルにだけ入る
8 ページのエラー"""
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
PASS = 'test pass phrase 1215b'
WRAP = open(os.path.join(HERE, 'features_1208b.py'), encoding='utf-8').read().split('WRAP = """', 1)[1].split('"""', 1)[0]
HBS = [{'id': 'h-a', 'name': 'テストのクセA', 'sub': '最優先'}, {'id': 'h-b', 'name': 'テストのクセB'}, {'id': 'h-z', 'name': '空のクセ'}]

def make_bundles(site, keytext, work):
    s = read_full(os.path.join(site, 'index.html')); A = packlib.span(s, 'AUDIO')[0]; D = packlib.span(s, 'DATA')[0]
    ps = [p for p in D['phrases'] if all(k in A['index'] for k in ('e:' + p['id'], 'j:' + p['id'])) and len(p['en'].split()) >= 4][:10]
    os.makedirs(work, exist_ok=True)
    def clips_for(pairs):
        cl = {}
        for px, pid, key in pairs:
            f = os.path.join(work, key.replace(':', '_') + '.mp3'); open(f, 'wb').write(packlib.clip(REPO, A, px + pid)); cl[key] = {'path': f, 'ms': A['index'][px + pid][3]}
        return cl
    U1 = []; P1 = []
    for n, src in enumerate(('2026-12-08', '2026-12-08', '2026-12-11', '2026-12-11'), 1):
        uid = f'me-{n:04d}'; p = ps[n]; U1.append({'id': uid, 'cat': 'say', 'lv': 2, 'en': p['en'], 'ja': p['ja'], 'note': 'テスト', 'src': src})
        P1 += [(px, p['id'], px + uid) for px in ('e:', 'j:')]
    M1 = {'cats': [{'id': 'say', 'name': 'テストの分類A'}], 'units': U1, 'clips': clips_for(P1), 'wt': {}}
    U2 = []; P2 = []
    for n, hb in enumerate((['h-a'], ['h-b'], ['h-a', 'h-b']), 5):
        uid = f'me-{n:04d}'; p = ps[n]; U2.append({'id': uid, 'cat': 'hab', 'hb': hb, 'lv': 1, 'en': p['en'], 'ja': p['ja'], 'note': 'テスト', 'src': '2026-12-15'})
        P2 += [(px, p['id'], px + uid) for px in ('e:', 'j:')]
    M2 = {'cats': [{'id': 'hab', 'name': 'テストの分類H'}], 'units': U2, 'clips': clips_for(P2), 'wt': {}, 'hbs': HBS,
          'patch': [{'id': 'me-0001', 'hb': ['h-a']}, {'id': 'me-0002', 'hb': ['h-b']}, {'id': 'me-0005', 'hb': ['h-b']}]}
    f1 = mypack.build(M1, site, '20261215s', keytext)
    old = mypack.MAXF; mypack.MAXF = 1   # 1文ずつのファイルに分ける（クセと patch が1つめにだけ入るか）
    try: f2 = mypack.build(M2, site, '20261215t', keytext)
    finally: mypack.MAXF = old
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.hazmat.primitives import serialization
    import base64
    pk = ec.generate_private_key(ec.SECP256R1()); pub = base64.b64encode(pk.public_key().public_bytes(serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint)).decode()
    mypack.MAXF = 1
    try: fx = mypack.build(M2, work + '/x', 'x', {'pub': pub})
    finally: mypack.MAXF = old
    J = [mypack.unseal(open(os.path.join(work, 'x', f['file']), 'rb').read(), pk)[0] for f in fx]
    chk(len(J) == 3 and len(J[0].get('hbs') or []) == 3 and len(J[0].get('patch') or []) == 3 and not any(j.get('hbs') or j.get('patch') for j in J[1:])
        and [u.get('hb') for j in J for u in j['units']] == [['h-a'], ['h-b'], ['h-a', 'h-b']],
        f"7 mypack.py：クセと patch は1つめのファイルにだけ・文の hb はそのまま（{[(len(j.get('hbs') or []), len(j.get('patch') or [])) for j in J]}）")
    return f1, f2

async def wait(pg, js, n=120, dt=0.25):
    for _ in range(n):
        if await pg.evaluate(js): return True
        await asyncio.sleep(dt)
    return False
TILES = """(()=>[...view.querySelectorAll('.memenu .metile')].map(b=>({a:b.dataset.arg,n:b.querySelector('.mtn').textContent,c:b.querySelector('.mtc').textContent,p:b.getAttribute('aria-pressed'),
  w:b.classList.contains('mewide'),wd:Math.round(b.getBoundingClientRect().width),sec:(b.closest('.metiles').previousElementSibling||{}).textContent||''})))()"""
async def features(index):
    index = index or os.path.join(REPO, 'index.html')
    site = site_for(index); work = '/tmp/ge-me-test-1215b'
    ip = os.path.join(site, 'index.html'); t = open(ip, encoding='utf-8').read()
    t = re.sub(r'const MEKEY=(null|\{[^;]*\});', 'const MEKEY=null;', t, count=1); t = re.sub(r'const MEFILES=\[[^;]*\];', 'const MEFILES=[];', t, count=1)
    open(ip, 'w', encoding='utf-8').write(t); srv = serve(site, 9396); shutil.rmtree(work, ignore_errors=True)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
            ctx, pg, errs = await open_page(b, 9396, vp=(360, 760), ready=False)
            ev = pg.evaluate
            await wait(pg, "typeof A!=='undefined'&&A.ready", 480, 0.5); await ev("A.saveStop=true"); await wait(pg, "ME.state==='ready'", 200)
            await ev("go('me');render()"); await asyncio.sleep(0.3)
            await pg.fill('#meP1', PASS); await pg.fill('#meP2', PASS); await pg.click('[data-act="mecreate"]')
            await wait(pg, "!!ME.priv&&!!$('#meKey')")
            key = await ev("$('#meKey').value")
            f1, f2 = make_bundles(site, key, work)
            # ---------- 5（前の形のファイルだけ）----------
            mypack.set_code(ip, key, f1)
            await pg.reload(); await wait(pg, "typeof A!=='undefined'&&A.ready", 480, 0.5); await ev("A.saveStop=true")
            await wait(pg, "ME.state==='ready'&&ME.units.length>=4&&!ME.loading", 240)
            await ev("store.fold={'l:MEP':1};Object.assign(store.me,{scope:'all',order:'seq'});save();MEP.rebuild(false);go('me');render();scrollTo(0,0)"); await asyncio.sleep(0.4)
            r0 = await ev("({hbs:ME.hbs.length,lab:[...view.querySelectorAll('.memenu .label')].map(x=>x.textContent),hb:view.querySelectorAll('.metile[data-arg^=\"hb:\"]').length})")
            chk(r0['hbs'] == 0 and 'クセで選ぶ' not in r0['lab'] and r0['hb'] == 0, f"5 クセのないデータでは「クセで選ぶ」を出さない：{r0}")
            # ---------- 1 ----------
            mypack.set_code(ip, key, f1 + f2)
            await pg.reload(); await wait(pg, "typeof A!=='undefined'&&A.ready", 480, 0.5); await ev("A.saveStop=true")
            await wait(pg, "ME.state==='ready'&&ME.units.length>=7&&!ME.loading", 240)
            r = await ev("({n:ME.units.length,hb:ME.units.map(u=>u.id+'='+meHb(u).join('+')),hbs:ME.hbs.map(t=>t.id),pt:Object.keys(ME.patch).length})")
            exp = ['me-0001=h-a', 'me-0002=h-b', 'me-0003=', 'me-0004=', 'me-0005=h-a', 'me-0006=h-b', 'me-0007=h-a+h-b']
            chk(r['n'] == 7 and r['hb'] == exp and r['hbs'] == ['h-a', 'h-b', 'h-z'] and r['pt'] == 3, f"1 2つの形のファイルを開ける・patch はクセのない文にだけ（me-0005 は自分のクセのまま）：{r}")
            # ---------- 2 ----------
            await ev("store.fold={'l:MEP':1};Object.assign(store.me,{scope:'all',order:'seq'});save();MEP.rebuild(false);go('me');render();scrollTo(0,0)"); await asyncio.sleep(0.4)
            T = await ev(TILES); hbt = [x for x in T if x['sec'] == 'クセで選ぶ']; byid = {x['a']: x for x in hbt}
            labs = await ev("[...view.querySelectorAll('.memenu .label')].map(x=>x.textContent)")
            chk([x['a'] for x in hbt] == ['hb:*', 'hb:h-a', 'hb:h-b'] and labs.index('クセで選ぶ') < labs.index('練習のしかたで選ぶ'),
                f"2 クセで選ぶ：{[x['a'] for x in hbt]}（空のクセは出さない）・見出しの並び {labs}")
            chk(byid['hb:*']['w'] and byid['hb:*']['n'] == 'ぜんぶのクセ' and byid['hb:*']['c'].startswith('5件・聞いた 0') and 'まぜて練習' in byid['hb:*']['c']
                and byid['hb:*']['wd'] > byid['hb:h-a']['wd'] * 1.6,
                f"2 ぜんぶのクセ：横いっぱい（{byid['hb:*']['wd']}px / {byid['hb:h-a']['wd']}px）「{byid['hb:*']['c']}」")
            chk(byid['hb:h-a']['n'] == 'テストのクセA' and byid['hb:h-a']['c'].startswith('3件・聞いた 0') and '最優先' in byid['hb:h-a']['c']
                and byid['hb:h-b']['c'].startswith('3件・聞いた 0') and byid['hb:h-b']['c'].rstrip().endswith('聞いた 0'),
                f"2 件数・聞いた数・データの sub：{byid['hb:h-a']['c']}／{byid['hb:h-b']['c']}")
            # ---------- 3 ----------
            await pg.click('.memenu .metile[data-arg="hb:h-a"]'); await asyncio.sleep(0.6)
            r3 = await ev("({sc:store.me.scope,ids:MEP.units.map(u=>u.id),prog:PL.prog===MEP,pl:PL.playing,idx:MEP.unitIdx,pr:(view.querySelector('.metile[aria-pressed=\"true\"]')||{}).dataset,sum:(view.querySelector('.memenu>summary .sps')||{}).textContent})")
            chk(r3['sc'] == 'hb:h-a' and r3['ids'] == ['me-0001', 'me-0005', 'me-0007'] and r3['prog'] and r3['pl'] and r3['idx'] == 0 and r3['pr'] and r3['pr'].get('arg') == 'hb:h-a'
                and (r3['sum'] or '').startswith('テストのクセA 3件'), f"3 クセのタイル → そのクセの文（前の回の文も）だけを最初から：{r3}")
            # ---------- 4 ----------
            await ev("pausePL()"); await asyncio.sleep(0.2)
            r4 = await ev("({hd:[...view.querySelectorAll('#meList .mehd')].map(x=>x.textContent),meta:[...view.querySelectorAll('#meList li.row .meta')].map(x=>x.textContent)})")
            chk(r4['hd'] == ['12月8日の分', '12月15日の分'] and all('クセ：テストのクセA' in m for m in r4['meta']) and 'クセ：テストのクセB' in r4['meta'][-1],
                f"4 一覧：日付の見出し {r4['hd']}・メタ {r4['meta']}")
            await pg.click('.memenu .metile[data-arg="hb:*"]'); await asyncio.sleep(0.6)
            r5 = await ev("({sc:store.me.scope,ids:MEP.units.map(u=>u.id),sum:(view.querySelector('.memenu>summary .sps')||{}).textContent})")
            chk(r5['sc'] == 'hb:*' and sorted(r5['ids']) == ['me-0001', 'me-0002', 'me-0005', 'me-0006', 'me-0007'] and (r5['sum'] or '').startswith('ぜんぶのクセ 5件'),
                f"3 ぜんぶのクセ：クセのついた文ぜんぶ {r5}")
            await ev("pausePL()")
            # ---------- 6 ----------
            await ev("store.fold={'l:MEP':1,'s:MEP':1};render();scrollTo(0,0)"); await asyncio.sleep(0.4)
            w = await ev(WRAP); r7 = await ev("({W:document.documentElement.clientWidth,SW:document.documentElement.scrollWidth})")
            chk(r7['SW'] <= r7['W'] and not w['bad'] and not w['ow'], f"6 360px：{r7['SW']}/{r7['W']}・1文字の折り返し {w['bad'][:3]}・はみ出し {w['ow']}")
            os.makedirs('/tmp/shots', exist_ok=True)
            await pg.locator('.memenu').screenshot(path='/tmp/shots/1215b_menu.png')
            e = real_errors(errs); chk(not e, f"8 ページのエラー {e[:3]}")
            await b.close()
    finally:
        srv.terminate(); shutil.rmtree(work, ignore_errors=True)
    print(f'==== OK {len(ok)} ／ NG {len(ng)}')
    return not ng
if __name__ == '__main__':
    sys.exit(0 if asyncio.run(features(sys.argv[1] if len(sys.argv) > 1 else None)) else 1)
