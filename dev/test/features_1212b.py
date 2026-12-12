"""2026-12-12b（自分専用の「大切な言葉」を毎日のセット練習のはじめに）を、ヘッドレスのブラウザで確かめる
  python3 dev/test/features_1212b.py [index.html]   （公開する形。テスト用の鍵と、公開の音声を借りたテスト用の教材をその場で作る）
1 core:1 の文2つ・ふつうの文1つ・合図 j:me-cue-core の教材を開ける。meCore() は2つ
2 えらんで聞く：一番上に「大切な言葉」のタイル（横いっぱい・★）、練習のしかたには出さない。タップで2つだけを流す
3 セット練習：1セットでも3セットでも、毎回のはじめ（go・nx のすぐあと）に 合図 → 大切な言葉2つ。見通しに「大切な言葉 2」
4 手順：セットの中は言いかえなし・自分専用の流し方（日→間→英なら 日本語 → 考える間 → 英語）。自分専用の画面では言いかえも流れる
5 記録（そのセットの項目・記録）には入れない。設定「はじめに大切な言葉」を「流さない」にすると入らない。設定の行は大切な言葉があるときだけ
6 教材がまだ開いていないときに組んだ項目は外さず（並びが変わらない）、短い間だけにする。合図の音声がなければ大切な言葉は入れない
7 流す：セット練習 → 大切な言葉 → 日本語 → 英語で言ってみよう、ボードに「大切な言葉」、いまのセットの一覧に見出し
8 360px ではみ出さない・1文字だけの折り返しなし（自分専用・セット練習）、ページのエラー"""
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
PASS = 'test pass phrase 1212b'
WRAP = open(os.path.join(HERE, 'features_1208b.py'), encoding='utf-8').read().split('WRAP = """', 1)[1].split('"""', 1)[0]

def make_bundle(site, keytext, work):
    s = read_full(os.path.join(site, 'index.html')); A = packlib.span(s, 'AUDIO')[0]; D = packlib.span(s, 'DATA')[0]
    ps = [p for p in D['phrases'] if all(k in A['index'] for k in ('e:' + p['id'], 'f:' + p['id'], 'j:' + p['id'])) and len(p['en'].split()) >= 4][:8]
    os.makedirs(work, exist_ok=True); clips = {}
    def clip(px, pid, key):
        f = os.path.join(work, key.replace(':', '_') + '.mp3'); open(f, 'wb').write(packlib.clip(REPO, A, px + pid)); clips[key] = {'path': f, 'ms': A['index'][px + pid][3]}
    units = []
    for n, (cat, core) in enumerate((('me-core', 1), ('me-core', 1), ('say', 0)), 1):
        uid = f'me-{n:04d}'; p = ps[n]; u = {'id': uid, 'cat': cat, 'lv': 2, 'en': p['en'], 'ja': p['ja'], 'note': 'テスト', 'src': '2026-12-12', 'kana': 'テスト'}
        if core: u['core'] = 1
        for px in ('e:', 'j:'): clip(px, p['id'], px + uid)
        units.append(u)
    q = ps[5]; units[0]['alts'] = [{'id': 'me-0001-a1', 'k': 'easy', 'en': q['en'], 'ja': q['ja'], 'kana': 'テスト'}]
    for px in ('e:', 'j:'): clip(px, q['id'], px + 'me-0001-a1')
    clip('j:', ps[6]['id'], 'j:me-cue-core'); clip('j:', ps[6]['id'], 'j:me-cue-easy')
    M = {'cats': [{'id': 'me-core', 'name': '大切な言葉'}, {'id': 'say', 'name': 'テストの分類'}], 'units': units, 'clips': clips, 'wt': {}}
    f = mypack.build(M, site, '20261212u', keytext); mypack.set_code(os.path.join(site, 'index.html'), keytext, f)

async def wait(pg, js, n=120, dt=0.25):
    for _ in range(n):
        if await pg.evaluate(js): return True
        await asyncio.sleep(dt)
    return False
ITEMS = "(store.wset.items||[]).map(it=>it.k==='a'?'a:'+it.sec:it.k==='me'?'me:'+it.id:'x')"
async def features(index):
    index = index or os.path.join(REPO, 'index.html')
    site = site_for(index); work = '/tmp/ge-me-test-1212b'
    ip = os.path.join(site, 'index.html'); t = open(ip, encoding='utf-8').read()
    t = re.sub(r'const MEKEY=(null|\{[^;]*\});', 'const MEKEY=null;', t, count=1); t = re.sub(r'const MEFILES=\[[^;]*\];', 'const MEFILES=[];', t, count=1)
    open(ip, 'w', encoding='utf-8').write(t); srv = serve(site, 9376); shutil.rmtree(work, ignore_errors=True)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
            ctx, pg, errs = await open_page(b, 9376, vp=(360, 760), ready=False)
            ev = pg.evaluate
            await wait(pg, "typeof A!=='undefined'&&A.ready", 480, 0.5); await ev("A.saveStop=true"); await wait(pg, "ME.state==='ready'", 200)
            # ---------- 5（大切な言葉がないとき） ----------
            await ev("store.wset.study=false;store.wset.mins=3;go('ws');render()"); await asyncio.sleep(0.4)
            r0 = await ev("({row:[...view.querySelectorAll('.setrow>span')].some(x=>x.textContent==='はじめに大切な言葉'),core:meCore().length})")
            chk(not r0['row'] and r0['core'] == 0, f"5 大切な言葉がないときは、設定の行を出さない：{r0}")
            await ev("go('me');render()"); await asyncio.sleep(0.3)
            await pg.fill('#meP1', PASS); await pg.fill('#meP2', PASS); await pg.click('[data-act="mecreate"]')
            await wait(pg, "!!ME.priv&&!!$('#meKey')")
            key = await ev("$('#meKey').value")
            make_bundle(site, key, work)
            await pg.reload(); await wait(pg, "typeof A!=='undefined'&&A.ready", 480, 0.5); await ev("A.saveStop=true")
            await wait(pg, "ME.state==='ready'&&ME.units.length>=3&&!ME.loading", 240)
            # ---------- 1 ----------
            r = await ev("({n:ME.units.length,core:meCore().map(u=>u.id),cue:!!AUDIO.index['j:me-cue-core'],cat:meCoreCat()})")
            chk(r['n'] == 3 and r['core'] == ['me-0001', 'me-0002'] and r['cue'] and r['cat'] == 'me-core', f"1 教材を開ける：{r}")
            # ---------- 2 ----------
            await ev("store.fold={};Object.assign(store.me,{scope:'all',order:'seq',pat:'jpe',alt:'123',base:'on'});save();MEP.rebuild(false);go('me');render();scrollTo(0,0)"); await asyncio.sleep(0.4)
            r2 = await ev("""(()=>{const t=[...view.querySelectorAll('.memenu .metile')];const c=view.querySelector('.memenu .metile.mecore');
              return {first:t[0]&&t[0].classList.contains('mecore'),name:c&&c.querySelector('.mtn').textContent,sub:c&&c.querySelector('.mtc').textContent,
                wide:c?Math.round(c.getBoundingClientRect().width):0,half:t[1]?Math.round(t[1].getBoundingClientRect().width):0,
                inCats:t.filter(x=>(x.closest('.metiles').previousElementSibling||{}).textContent==='練習のしかたで選ぶ').map(x=>x.dataset.arg)};})()""")
            chk(r2['first'] and r2['name'] == '大切な言葉' and r2['sub'].startswith('2件') and '毎日' in r2['sub'] and r2['wide'] > r2['half'] * 1.6 and 'me-core' not in r2['inCats'],
                f"2 一番上に大切な言葉（横いっぱい）・練習のしかたには出さない：{r2}")
            await pg.click('.memenu .metile.mecore'); await asyncio.sleep(0.6)
            r3 = await ev("({sc:store.me.scope,ids:MEP.units.map(u=>u.id),pl:PL.playing&&PL.prog===MEP})"); await ev("pausePL()")
            chk(r3['sc'] == 'me-core' and r3['ids'] == ['me-0001', 'me-0002'] and r3['pl'], f"2 タップで2つだけを流す：{r3}")
            # ---------- 4 ----------
            a = await ev("""(()=>{const u=ME.units.find(x=>x.id==='me-0001'),k=s=>s.filter(x=>!/^s:/.test(x.key)).map(x=>x.key);
              const w=k(WS.build({kind:'me',id:'me-0001',u,sec:'core'})),m=k(meSteps(u,MEP));return {w,m};})()""")
            chk(a['w'][0] == 'j:me-0001' and 'e:me-0001' in a['w'] and not any('-a1' in x for x in a['w']) and 'e:me-0001-a1' in a['m'],
                f"4 セットの中は言いかえなし・日→間→英（{a['w'][:3]}）、自分専用では言いかえも（{len(a['m'])}手順）")
            # ---------- 3 ----------
            await ev("store.wset.core='on';save();wsBuild(1)")
            i1 = await ev(ITEMS)
            await ev("wsBuild(3)"); i3 = await ev(ITEMS)
            heads = [i for i, x in enumerate(i3) if x in ('a:go', 'a:nx')]
            okall = all(i3[h + 1:h + 4] == ['a:core', 'me:me-0001', 'me:me-0002'] for h in heads)
            pv = await ev("(WSP.sig='',wsPlanText(wsPreview()))")
            chk(i1[:4] == ['a:go', 'a:core', 'me:me-0001', 'me:me-0002'] and len(heads) == 3 and okall and pv.startswith('大切な言葉 2'),
                f"3 毎回のはじめに：1セット {i1[:4]}・3セットのはじめ {[i3[h:h + 4] for h in heads][:2]}…・見通し「{pv}」")
            # ---------- 5 ----------
            r5 = await ev("""(()=>{const U=WS.units,ids=wsSetIds(0);const h=wsRecord(0);store.wset.hist.shift();
              return {ids:ids.filter(x=>/^me-/.test(x)),rec:[...h.rv,...h.nw,...h.ck,...h.fin].filter(x=>/^me-/.test(x))};})()""")
            chk(not r5['ids'] and not r5['rec'], f"5 そのセットの項目・記録には入れない：{r5}")
            await ev("store.wset.core='off';save();wsBuild(1)"); off = await ev(ITEMS)
            await ev("store.wset.core='on';save();go('ws');render()"); await asyncio.sleep(0.4)
            row = await ev("[...view.querySelectorAll('.setrow>span')].some(x=>x.textContent==='はじめに大切な言葉')")
            chk(not any(x.startswith('me:') or x == 'a:core' for x in off) and row, f"5 「流さない」なら入らない（{off[:3]}）・設定の行がある {row}")
            # ---------- 6 ----------
            r6 = await ev("""(()=>{const sv=ME.units;ME.units=[];const items=[{k:'a',sec:'go'},{k:'a',sec:'core'},{k:'me',id:'me-0001',sec:'core'},{k:'x',id:'zz',sec:'rv'},{k:'a',sec:'ok'}];
              const us=items.map(wsUnit),me=us[2],st=WS.build(me),noc=wsCompose(wsCtx(),true).items.filter(it=>it.k==='me').length;ME.units=sv;
              const cue=AUDIO.index['j:me-cue-core'];delete AUDIO.index['j:me-cue-core'];const nocue=wsCompose(wsCtx(),true).items.filter(it=>it.k==='me'||it.sec==='core').length;AUDIO.index['j:me-cue-core']=cue;
              return {kept:!!me&&me.kind==='me',steps:st.map(x=>x.key),noc,nocue};})()""")
            chk(r6['kept'] and r6['steps'] == ['s:100'] and r6['noc'] == 0 and r6['nocue'] == 0, f"6 教材が開く前の項目は外さず短い間だけ・開いていなければ入れない・合図がなければ入れない：{r6}")
            # ---------- 7 ----------
            await ev("Object.assign(store.me,{pat:'jpe',mim:'on'});store.wset.core='on';save();go('ws');render()"); await asyncio.sleep(0.3)
            r7 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));PL.cst=null;ACT.wsgo(1);const ph=[];let cat='',hd='';
              for(let i=0;i<300;i++){await W(120);const st=PL.cst||{};if(PL.prog===WS&&st.phase&&ph[ph.length-1]!==st.phase)ph.push(st.phase);
                if(WS.units[WS.unitIdx]&&WS.units[WS.unitIdx].kind==='me'&&!cat)cat=($('#wsCat')||{}).textContent||'';if(ph.includes('英語で言ってみよう'))break;}
              hd=[...document.querySelectorAll('#wsList .wssub')].map(x=>x.textContent)[0]||'';pausePL();return {ph:ph.slice(0,5),cat,hd};})()""")
            chk(r7['ph'][:4] == ['セット練習', '大切な言葉', '日本語', '英語で言ってみよう'] and r7['cat'] == 'セット練習｜自分専用｜大切な言葉' and r7['hd'] == '大切な言葉',
                f"7 流す：{r7['ph']}・ボード「{r7['cat']}」・一覧の見出し「{r7['hd']}」")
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
