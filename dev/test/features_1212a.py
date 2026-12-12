"""2026-12-12a（自分専用：えらんで聞く・話題・日付・シャッフル）を、ヘッドレスのブラウザで確かめる
  python3 dev/test/features_1212a.py [index.html]   （公開する形。テスト用の鍵と、公開の音声を借りたテスト用の教材を2つその場で作る）
1 前の形のファイル（話題なし）と新しいファイル（話題 tps・前の文に話題を足す patch）を開ける。patch は話題のない文にだけ重なる
2 えらんで聞く：開いた箱に「順番」とタイル（ぜんぶ・まだ聞いていない・要復習・新しく入った分／話題／練習のしかた（会話で練習は最後）／日付）、件数と聞いた数
3 順番：画面の「シャッフル」で store.me.order と並びが変わる（同じ文の集まり）、見出しの要約にも出る。「順番どおり」で戻る
4 タイルをタップ：その範囲だけを最初から流す（話題・日付）。流しているタイルをもう一度押しても最初に戻らない。空のタイルは押せない
5 一覧：順番どおりでは日付の見出し、シャッフルでは見出しなし。行に話題の名前。設定の箱には範囲のチップと順番の行がない
6 360px ではみ出さない・ボタンの中で1文字だけの折り返しなし。箱を閉じると覚える
7 mypack.py：話題と patch は1つめのファイルにだけ入る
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
PASS = 'test pass phrase 1212a'
WRAP = open(os.path.join(HERE, 'features_1208b.py'), encoding='utf-8').read().split('WRAP = """', 1)[1].split('"""', 1)[0]

def make_bundles(site, keytext, work):
    s = read_full(os.path.join(site, 'index.html')); A = packlib.span(s, 'AUDIO')[0]; D = packlib.span(s, 'DATA')[0]
    ps = [p for p in D['phrases'] if all(k in A['index'] for k in ('e:' + p['id'], 'f:' + p['id'], 'j:' + p['id'])) and len(p['en'].split()) >= 4][:12]
    os.makedirs(work, exist_ok=True)
    def clips_for(pairs):
        cl = {}
        for px, pid, key in pairs:
            f = os.path.join(work, key.replace(':', '_') + '.mp3'); open(f, 'wb').write(packlib.clip(REPO, A, px + pid)); cl[key] = {'path': f, 'ms': A['index'][px + pid][3]}
        return cl
    U1 = []; P1 = []
    for n, (cat, src) in enumerate((('say', '2026-12-08'), ('say', '2026-12-08'), ('fix', '2026-12-11'), ('fix', '2026-12-11')), 1):
        uid = f'me-{n:04d}'; p = ps[n]; U1.append({'id': uid, 'cat': cat, 'lv': 2, 'en': p['en'], 'ja': p['ja'], 'note': 'テスト', 'src': src})
        P1 += [(px, p['id'], px + uid) for px in ('e:', 'j:')]
    M1 = {'cats': [{'id': 'say', 'name': 'テストの分類A'}, {'id': 'fix', 'name': 'テストの分類B'}], 'units': U1, 'clips': clips_for(P1), 'wt': {}}
    U2 = []; P2 = []
    for n, (cat, tp) in enumerate((('say', 'tp-b'), ('pron', 'tp-b')), 5):
        uid = f'me-{n:04d}'; p = ps[n]; U2.append({'id': uid, 'cat': cat, 'tp': tp, 'lv': 1, 'en': p['en'], 'ja': p['ja'], 'note': 'テスト', 'src': '2026-12-12'})
        P2 += [(px, p['id'], px + uid) for px in ('e:', 'j:')]
    p = ps[7]; U2.append({'id': 'me-0007', 'cat': 'me-conv', 'tp': 'tp-a', 'lv': 2, 't': 'テストの会話', 'sit': 'テストの場面', 'en': p['en'], 'ja': 'テストの会話', 'note': '会話', 'src': '2026-12-12',
                          'ls': [{'s': 'q', 'en': ps[8]['en'], 'ja': ps[8]['ja']}, {'s': 'a', 'en': p['en'], 'ja': p['ja'], 'kana': 'テスト'}]})
    P2 += [('f:', ps[8]['id'], 'f:me-0007-0'), ('j:', ps[8]['id'], 'j:me-0007-0'), ('e:', p['id'], 'e:me-0007-1'), ('j:', p['id'], 'j:me-0007-1'), ('j:', p['id'], 'j:me-0007t')]
    M2 = {'cats': [{'id': 'me-conv', 'name': '会話で練習'}, {'id': 'pron', 'name': 'テストの分類C'}, {'id': 'say', 'name': 'テストの分類A'}], 'units': U2, 'clips': clips_for(P2), 'wt': {},
          'tps': [{'id': 'tp-a', 'name': 'テストの話題A'}, {'id': 'tp-b', 'name': 'テストの話題B'}, {'id': 'tp-z', 'name': '空の話題'}],
          'patch': [{'id': 'me-0001', 'tp': 'tp-a'}, {'id': 'me-0002', 'tp': 'tp-a'}, {'id': 'me-0003', 'tp': 'tp-b'}, {'id': 'me-0005', 'tp': 'tp-a'}]}
    f1 = mypack.build(M1, site, '20261212s', keytext)
    old = mypack.MAXF; mypack.MAXF = 1   # 1文ずつのファイルに分ける（話題と patch が1つめにだけ入るか）
    try: f2 = mypack.build(M2, site, '20261212t', keytext)
    finally: mypack.MAXF = old
    # 7：テスト用の鍵（Python の中だけ）で同じ教材を作って開き、話題と patch が1つめのファイルにだけあるか
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.hazmat.primitives import serialization
    import base64
    pk = ec.generate_private_key(ec.SECP256R1()); pub = base64.b64encode(pk.public_key().public_bytes(serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint)).decode()
    mypack.MAXF = 1
    try: fx = mypack.build(M2, work + '/x', 'x', {'pub': pub})
    finally: mypack.MAXF = old
    J = [mypack.unseal(open(os.path.join(work, 'x', f['file']), 'rb').read(), pk)[0] for f in fx]
    chk(len(J) == 3 and len(J[0].get('tps') or []) == 3 and len(J[0].get('patch') or []) == 4 and not any(j.get('tps') or j.get('patch') for j in J[1:]),
        f"7 mypack.py：話題と patch は1つめのファイルにだけ（{[(len(j.get('tps') or []), len(j.get('patch') or [])) for j in J]}）")
    mypack.set_code(os.path.join(site, 'index.html'), keytext, f1 + f2)
    return f1, f2

async def wait(pg, js, n=120, dt=0.25):
    for _ in range(n):
        if await pg.evaluate(js): return True
        await asyncio.sleep(dt)
    return False
TILES = """(()=>[...view.querySelectorAll('.memenu .metile')].map(b=>({a:b.dataset.arg,n:b.querySelector('.mtn').textContent,c:b.querySelector('.mtc').textContent,p:b.getAttribute('aria-pressed'),d:b.disabled,
  sec:(b.closest('.metiles').previousElementSibling||{}).textContent||''})))()"""
async def features(index):
    index = index or os.path.join(REPO, 'index.html')
    site = site_for(index); work = '/tmp/ge-me-test-1212a'
    ip = os.path.join(site, 'index.html'); t = open(ip, encoding='utf-8').read()
    t = re.sub(r'const MEKEY=(null|\{[^;]*\});', 'const MEKEY=null;', t, count=1); t = re.sub(r'const MEFILES=\[[^;]*\];', 'const MEFILES=[];', t, count=1)
    open(ip, 'w', encoding='utf-8').write(t); srv = serve(site, 9375); shutil.rmtree(work, ignore_errors=True)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
            ctx, pg, errs = await open_page(b, 9375, vp=(360, 760), ready=False)
            ev = pg.evaluate
            await wait(pg, "typeof A!=='undefined'&&A.ready", 480, 0.5); await ev("A.saveStop=true"); await wait(pg, "ME.state==='ready'", 200)
            await ev("go('me');render()"); await asyncio.sleep(0.3)
            await pg.fill('#meP1', PASS); await pg.fill('#meP2', PASS); await pg.click('[data-act="mecreate"]')
            await wait(pg, "!!ME.priv&&!!$('#meKey')")
            key = await ev("$('#meKey').value")
            f1, f2 = make_bundles(site, key, work)
            await pg.reload(); await wait(pg, "typeof A!=='undefined'&&A.ready", 480, 0.5); await ev("A.saveStop=true")
            await wait(pg, "ME.state==='ready'&&ME.units.length>=7&&!ME.loading", 240)
            # ---------- 1 ----------
            r = await ev("({n:ME.units.length,tp:ME.units.map(u=>u.id+'='+(u.tp||'')),tps:ME.tps.map(t=>t.id),pt:Object.keys(ME.patch).length})")
            exp = ['me-0001=tp-a', 'me-0002=tp-a', 'me-0003=tp-b', 'me-0004=', 'me-0005=tp-b', 'me-0006=tp-b', 'me-0007=tp-a']
            chk(r['n'] == 7 and r['tp'] == exp and r['tps'] == ['tp-a', 'tp-b', 'tp-z'] and r['pt'] == 4, f"1 2つの形のファイルを開ける・patch は話題のない文にだけ（me-0005 は自分の話題のまま）：{r}")
            # ---------- 2 ----------
            await ev("store.fold={'l:MEP':1};Object.assign(store.me,{scope:'all',order:'seq'});save();MEP.rebuild(false);go('me');render();scrollTo(0,0)"); await asyncio.sleep(0.4)
            T = await ev(TILES)
            names = [x['n'] for x in T]; byid = {x['a']: x for x in T}; nw = next((x for x in T if x['n'] == '新しく入った分'), {})
            r2 = await ev("({open:!!view.querySelector('details.memenu[open]'),ord:!!view.querySelector('.memenu .meord [data-act=\"order\"][data-arg=\"shuffle\"]'),sum:(view.querySelector('.memenu>summary .sps')||{}).textContent})")
            chk(r2['open'] and r2['ord'] and names[:4] == ['ぜんぶ', 'まだ聞いていない', '要復習', '新しく入った分'] and nw.get('a') == 'dt:2026-12-12' and nw['c'].startswith('3件') and '12月12日' in nw['c'],
                f"2 はじめの4つ：{names[:4]}・新しく入った分「{nw.get('c')}」・順番 {r2['ord']}・開いている {r2['open']}")
            chk(byid['all']['c'].startswith('7件・聞いた 0') and byid['review']['d'] and 'tp:tp-z' not in byid and byid['tp:tp-a']['c'].startswith('3件') and byid['tp:tp-b']['c'].startswith('3件'),
                f"2 件数と聞いた数・空の話題は出さない・要復習0件は押せない：{byid['all']['c']}・{byid['tp:tp-a']['c']}・{byid['tp:tp-b']['c']}")
            cats = [x['a'] for x in T if x['sec'] == '練習のしかたで選ぶ']; days = [x['n'] for x in T if x['sec'] == '日付で選ぶ']
            chk(cats[-1] == 'me-conv' and set(cats) == {'say', 'fix', 'pron', 'me-conv'} and days == ['12月8日', '12月11日', '12月12日'], f"2 練習のしかた（会話で練習は最後）{cats}・日付 {days}")
            # ---------- 3 ----------
            base = await ev("MEP.units.map(u=>u.id)")
            sh = None
            for _ in range(6):
                await pg.click('.memenu .meord [data-arg="shuffle"]'); await asyncio.sleep(0.25)
                sh = await ev("({o:store.me.order,ids:MEP.units.map(u=>u.id),sum:view.querySelector('.memenu>summary .sps').textContent,hd:view.querySelectorAll('#meList .mehd').length})")
                if sh['ids'] != base: break
                await pg.click('.memenu .meord [data-arg="seq"]'); await asyncio.sleep(0.2)
            chk(sh['o'] == 'shuffle' and sorted(sh['ids']) == sorted(base) and sh['ids'] != base and 'シャッフル' in sh['sum'], f"3 シャッフル：{sh['ids']}・要約「{sh['sum']}」")
            chk(sh['hd'] == 0, f"5 シャッフルでは日付の見出しなし（{sh['hd']}）")
            await pg.click('.memenu .meord [data-arg="seq"]'); await asyncio.sleep(0.25)
            sq = await ev("({o:store.me.order,ids:MEP.units.map(u=>u.id),hd:[...view.querySelectorAll('#meList .mehd')].map(x=>x.textContent),meta:(view.querySelector('#meList li.row .meta')||{}).textContent})")
            chk(sq['o'] == 'seq' and sq['ids'] == base, f"3 順番どおりに戻る：{sq['ids']}")
            chk(sq['hd'] == ['12月8日の分', '12月11日の分', '12月12日の分'] and (sq['meta'] or '').startswith('テストの話題A'), f"5 日付の見出し {sq['hd']}・行に話題「{sq['meta']}」")
            # ---------- 4 ----------
            await pg.click('.memenu .metile[data-arg="tp:tp-b"]'); await asyncio.sleep(0.6)
            r4 = await ev("({sc:store.me.scope,ids:MEP.units.map(u=>u.id),prog:PL.prog===MEP,pl:PL.playing,idx:MEP.unitIdx,pr:(view.querySelector('.metile[aria-pressed=\"true\"]')||{}).dataset})")
            chk(r4['sc'] == 'tp:tp-b' and r4['ids'] == ['me-0003', 'me-0005', 'me-0006'] and r4['prog'] and r4['pl'] and r4['idx'] == 0 and r4['pr'] and r4['pr'].get('arg') == 'tp:tp-b',
                f"4 話題のタイル → その話題だけを最初から流す：{r4}")
            await ev("jumpPL(1)"); await asyncio.sleep(0.4); i1 = await ev("MEP.unitIdx")
            await pg.click('.memenu .metile[data-arg="tp:tp-b"]'); await asyncio.sleep(0.4); i2 = await ev("({i:MEP.unitIdx,pl:PL.playing})")
            chk(i1 == 1 and i2['i'] == 1 and i2['pl'], f"4 流しているタイルをもう一度押しても最初に戻らない（{i1} → {i2}）")
            await pg.click('.memenu .metile[data-arg="dt:2026-12-08"]'); await asyncio.sleep(0.5)
            r5 = await ev("({sc:store.me.scope,ids:MEP.units.map(u=>u.id),hd:view.querySelectorAll('#meList .mehd').length,dis:!!view.querySelector('.metile[data-arg=\"review\"]:disabled')})")
            chk(r5['sc'] == 'dt:2026-12-08' and r5['ids'] == ['me-0001', 'me-0002'] and r5['hd'] == 0 and r5['dis'], f"4 日付のタイル：{r5}")
            await ev("pausePL()")
            # ---------- 5 ----------
            r6 = await ev("""(()=>{const sp=view.querySelector('details.setp');return {chips:!!(sp&&sp.querySelector('[data-act="scope"]')),ord:!!(sp&&sp.querySelector('[data-act="order"]')),anyScope:view.querySelectorAll('[data-act="scope"]').length};})()""")
            chk(not r6['chips'] and not r6['ord'] and r6['anyScope'] == 0, f"5 設定の箱に範囲のチップ・順番の行がない：{r6}")
            # ---------- 6 ----------
            await ev("store.fold={'l:MEP':1,'s:MEP':1};render();scrollTo(0,0)"); await asyncio.sleep(0.4)
            w = await ev(WRAP); r7 = await ev("({W:document.documentElement.clientWidth,SW:document.documentElement.scrollWidth})")
            chk(r7['SW'] <= r7['W'] and not w['bad'] and not w['ow'], f"6 360px：{r7['SW']}/{r7['W']}・1文字の折り返し {w['bad'][:3]}・はみ出し {w['ow']}")
            await ev("view.querySelector('details.memenu').open=false"); await asyncio.sleep(0.2); await ev("render()"); await asyncio.sleep(0.3)
            r8 = await ev("({f:store.fold['m:me'],open:view.querySelector('details.memenu').open})")
            chk(r8['f'] == 0 and not r8['open'], f"6 箱を閉じると覚える：{r8}")
            e = real_errors(errs); chk(not e, f"8 ページのエラー {e[:3]}")
            await b.close()
    finally:
        srv.terminate(); shutil.rmtree(work, ignore_errors=True)
    print(f'==== OK {len(ok)} ／ NG {len(ng)}')
    return not ng
if __name__ == '__main__':
    sys.exit(0 if asyncio.run(features(sys.argv[1] if len(sys.argv) > 1 else None)) else 1)
