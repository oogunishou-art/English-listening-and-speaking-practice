"""2026-12-13a（自分専用：core:1 の文を、自分専用で再生を始めるときにいつも最初に流す。セット練習には入れない）を、ヘッドレスのブラウザで確かめる
  python3 dev/test/features_1213a.py [index.html]   （公開する形。テスト用の鍵と、公開の音声を借りたテスト用の教材をその場で作る）
1 core:1 の文2つ・ふつうの文2つ・合図 j:me-cue-core の教材を開ける
2 並び：どの範囲でも core の文が先頭（シャッフルしても先頭のまま）。core の分類だけを選んだときは、ふつうに並べる（先頭に足さない）
3 手順：先頭の1つめの前に合図、先頭の文は言いかえなし。core の分類を選んだときは言いかえも
4 再生を始めるとき：続きの位置が後ろなら、先頭の文 → 続きの位置へ（nextIndex・advanceUnit）。先頭の文のあいだは store.me.pos を書きかえない
5 セット練習には入れない（項目・見通し・設定の行）。前の版でセットに入った項目は外し、位置を合わせる（wsDropMe）
6 えらんで聞く：一番上のタイル「いつも最初に流れます」、一覧の見出し「いつも最初に流れる文」
7 公開のページに、教材の名前（テスト用の名前）が出ていない
8 360px ではみ出さない・1文字だけの折り返しなし、ページのエラー"""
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
PASS = 'test pass phrase 1213a'
WRAP = open(os.path.join(HERE, 'features_1208b.py'), encoding='utf-8').read().split('WRAP = """', 1)[1].split('"""', 1)[0]

def make_bundle(site, keytext, work):
    s = read_full(os.path.join(site, 'index.html')); A = packlib.span(s, 'AUDIO')[0]; D = packlib.span(s, 'DATA')[0]
    ps = [p for p in D['phrases'] if all(k in A['index'] for k in ('e:' + p['id'], 'f:' + p['id'], 'j:' + p['id'])) and len(p['en'].split()) >= 4][:8]
    os.makedirs(work, exist_ok=True); clips = {}
    def clip(px, pid, key):
        f = os.path.join(work, key.replace(':', '_') + '.mp3'); open(f, 'wb').write(packlib.clip(REPO, A, px + pid)); clips[key] = {'path': f, 'ms': A['index'][px + pid][3]}
    units = []
    for n, (cat, core, src) in enumerate((('lead', 1, '2026-12-12'), ('lead', 1, '2026-12-12'), ('say', 0, '2026-12-08'), ('say', 0, '2026-12-11')), 1):
        uid = f'me-{n:04d}'; p = ps[n]; u = {'id': uid, 'cat': cat, 'lv': 2, 'en': p['en'], 'ja': p['ja'], 'note': 'テスト', 'src': src, 'kana': 'テスト'}
        if core: u['core'] = 1
        for px in ('e:', 'j:'): clip(px, p['id'], px + uid)
        units.append(u)
    q = ps[5]; units[0]['alts'] = [{'id': 'me-0001-a1', 'k': 'easy', 'en': q['en'], 'ja': q['ja'], 'kana': 'テスト'}]
    for px in ('e:', 'j:'): clip(px, q['id'], px + 'me-0001-a1')
    clip('j:', ps[6]['id'], 'j:me-cue-core'); clip('j:', ps[6]['id'], 'j:me-cue-easy')
    M = {'cats': [{'id': 'lead', 'name': 'テストの先頭分類'}, {'id': 'say', 'name': 'テストの分類'}], 'units': units, 'clips': clips, 'wt': {}}
    f = mypack.build(M, site, '20261213u', keytext); mypack.set_code(os.path.join(site, 'index.html'), keytext, f)

async def wait(pg, js, n=120, dt=0.25):
    for _ in range(n):
        if await pg.evaluate(js): return True
        await asyncio.sleep(dt)
    return False
ITEMS = "(store.wset.items||[]).map(it=>it.k==='a'?'a:'+it.sec:it.k==='me'?'me:'+it.id:'x')"
async def features(index):
    index = index or os.path.join(REPO, 'index.html')
    site = site_for(index); work = '/tmp/ge-me-test-1213a'
    ip = os.path.join(site, 'index.html'); t = open(ip, encoding='utf-8').read()
    t = re.sub(r'const MEKEY=(null|\{[^;]*\});', 'const MEKEY=null;', t, count=1); t = re.sub(r'const MEFILES=\[[^;]*\];', 'const MEFILES=[];', t, count=1)
    open(ip, 'w', encoding='utf-8').write(t); srv = serve(site, 9379); shutil.rmtree(work, ignore_errors=True)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
            ctx, pg, errs = await open_page(b, 9379, vp=(360, 760), ready=False)
            ev = pg.evaluate
            await wait(pg, "typeof A!=='undefined'&&A.ready", 480, 0.5); await ev("A.saveStop=true"); await wait(pg, "ME.state==='ready'", 200)
            await ev("go('me');render()"); await asyncio.sleep(0.3)
            await pg.fill('#meP1', PASS); await pg.fill('#meP2', PASS); await pg.click('[data-act="mecreate"]')
            await wait(pg, "!!ME.priv&&!!$('#meKey')")
            key = await ev("$('#meKey').value")
            make_bundle(site, key, work)
            await pg.reload(); await wait(pg, "typeof A!=='undefined'&&A.ready", 480, 0.5); await ev("A.saveStop=true")
            await wait(pg, "ME.state==='ready'&&ME.units.length>=4&&!ME.loading", 240)
            # ---------- 1 ----------
            r = await ev("({n:ME.units.length,core:meCore().map(u=>u.id),cue:!!AUDIO.index['j:me-cue-core'],cat:meCoreCat()})")
            chk(r['n'] == 4 and r['core'] == ['me-0001', 'me-0002'] and r['cue'] and r['cat'] == 'lead', f"1 教材を開ける：{r}")
            # ---------- 2 ----------
            R = "(sc,o)=>{Object.assign(store.me,{scope:sc,order:o,pos:0});MEP.rebuild(false);return {ids:MEP.units.map(u=>u.id),n:MEP.nCore};}"
            a1 = await ev(f"({R})('all','seq')"); a2 = await ev(f"({R})('say','shuffle')"); a3 = await ev(f"({R})('lead','seq')"); a4 = await ev(f"({R})('dt:2026-12-08','seq')")
            chk(a1['ids'] == ['me-0001', 'me-0002', 'me-0003', 'me-0004'] and a1['n'] == 2 and a2['ids'][:2] == ['me-0001', 'me-0002'] and sorted(a2['ids'][2:]) == ['me-0003', 'me-0004']
                and a3 == {'ids': ['me-0001', 'me-0002'], 'n': 0} and a4['ids'] == ['me-0001', 'me-0002', 'me-0003'],
                f"2 先頭に：ぜんぶ {a1['ids']}・シャッフル {a2['ids']}・その分類だけ {a3}・日付 {a4['ids']}")
            # ---------- 3 ----------
            await ev(f"({R})('all','seq')")
            k = await ev("""(()=>{const K=s=>s.filter(x=>!/^s:/.test(x.key)).map(x=>x.key);const a=K(meSteps(MEP.units[0],MEP)),b=K(meSteps(MEP.units[1],MEP));
              store.me.scope='lead';MEP.rebuild(false);const c=K(meSteps(MEP.units[0],MEP));store.me.scope='all';MEP.rebuild(false);return {a,b,c};})()""")
            chk(k['a'][0] == 'j:me-cue-core' and not any('-a1' in x for x in k['a']) and k['b'][0] != 'j:me-cue-core' and 'e:me-0001-a1' in k['c'] and k['c'][0] != 'j:me-cue-core',
                f"3 合図 → 先頭の文（言いかえなし）{k['a'][:3]}・2つめに合図なし・その分類だけなら言いかえあり {len(k['c'])}手順")
            # ---------- 4 ----------
            r4 = await ev("""(()=>{Object.assign(store.me,{scope:'all',order:'seq',pos:3,pat:'jpe'});MEP.rebuild(false);const before=MEP.unitIdx;startProg(MEP);pausePL();
              const a={before,start:MEP.unitIdx,skip:MEP.skipTo&&MEP.skipTo.slice(),nx:nextIndex(MEP),pos0:store.me.pos};
              advanceUnit(MEP,1);a.i1=MEP.unitIdx;a.nx1=nextIndex(MEP);a.pos1=store.me.pos;advanceUnit(MEP,1);a.i2=MEP.unitIdx;a.pos2=store.me.pos;a.skip2=MEP.skipTo;
              startProg(MEP);pausePL();a.again=MEP.unitIdx;return a;})()""")
            chk(r4['before'] == 3 and r4['start'] == 0 and r4['skip'] == [1, 3] and r4['nx'] == 1 and r4['i1'] == 1 and r4['nx1'] == 3 and r4['i2'] == 3 and r4['pos0'] == 3 and r4['pos1'] == 3 and r4['pos2'] == 3 and r4['skip2'] is None and r4['again'] == 0,
                f"4 続きの位置 3 → 先頭の文 0・1 → 3（pos は 3 のまま）、もう一度始めても先頭から：{r4}")
            # ---------- 5 ----------
            await ev("store.wset.study=false;store.wset.mins=3;save();wsBuild(1)")
            it = await ev("(store.wset.items||[]).filter(it=>it.k==='me'||it.sec==='core').length")
            pv = await ev("(WSP.sig='',wsPlanText(wsPreview()))")
            await ev("go('ws');render()"); await asyncio.sleep(0.3)
            row = await ev("[...view.querySelectorAll('.setrow>span')].map(x=>x.textContent).filter(t=>/最初|はじめに/.test(t))")
            mg = await ev("""(()=>{store.wset.items=[{k:'a',sec:'go'},{k:'a',sec:'core'},{k:'me',id:'me-0001',sec:'core'},{k:'me',id:'me-0002',sec:'core'},{k:'x',id:'zz',sec:'rv'},{k:'a',sec:'ok'}];store.wset.idx=4;store.wset.core='on';
              wsDropMe();return {items:store.wset.items.map(x=>x.sec),idx:store.wset.idx,core:'core' in store.wset};})()""")
            chk(it == 0 and 'テスト' not in pv and not row and mg['items'] == ['go', 'rv', 'ok'] and mg['idx'] == 1 and not mg['core'],
                f"5 セット練習には入れない：項目 {it}・見通し「{pv}」・設定の行 {row}・前の版の項目を外す {mg}")
            # ---------- 6 ----------
            await ev("store.fold={'l:MEP':1};Object.assign(store.me,{scope:'all',order:'seq',pos:0});MEP.rebuild(false);go('me');render();scrollTo(0,0)"); await asyncio.sleep(0.4)
            r6 = await ev("""(()=>{const t=[...view.querySelectorAll('.memenu .metile')];const c=view.querySelector('.memenu .metile.mecore');
              return {first:t[0]&&t[0].classList.contains('mecore'),name:c&&c.querySelector('.mtn').textContent,sub:c&&c.querySelector('.mtc').textContent,
                hd:[...view.querySelectorAll('#meList .mehd')].map(x=>x.textContent)};})()""")
            chk(r6['first'] and r6['name'] == 'テストの先頭分類' and 'いつも最初に流れます' in r6['sub'] and r6['hd'][:2] == ['いつも最初に流れる文', '12月8日の分'],
                f"6 一番上のタイル「{r6['name']}｜{r6['sub']}」・一覧の見出し {r6['hd']}")
            # ---------- 7 ----------
            pub = open(index, encoding='utf-8').read()
            chk('テストの先頭分類' not in pub and 'テストの分類' not in pub and 'me-0001' not in pub, "7 公開のページに、教材の名前・文の番号が出ていない")
            # ---------- 8 ----------
            res = []
            for tab in ('me', 'ws'):
                await ev(f"store.fold={{'l:MEP':1,'s:MEP':1}};go('{tab}');render();scrollTo(0,0)"); await asyncio.sleep(0.4)
                w = await ev(WRAP); d = await ev("({W:document.documentElement.clientWidth,SW:document.documentElement.scrollWidth})")
                res.append((tab, d['SW'] <= d['W'] and not w['bad'] and not w['ow'], w['bad'][:2]))
            chk(all(x[1] for x in res), f"8 360px：{res}")
            e = real_errors(errs); chk(not e, f"8 ページのエラー {e[:3]}")
            await b.close()
    finally:
        srv.terminate(); shutil.rmtree(work, ignore_errors=True)
    print(f'==== OK {len(ok)} ／ NG {len(ng)}')
    return not ng
if __name__ == '__main__':
    sys.exit(0 if asyncio.run(features(sys.argv[1] if len(sys.argv) > 1 else None)) else 1)
