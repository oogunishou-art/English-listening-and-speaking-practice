"""2026-12-11a（自分専用：会話で練習）を、ヘッドレスのブラウザで確かめる
  python3 dev/test/features_1211a.py [index.html]   （公開する形。テスト用の鍵と、公開の音声を借りたテスト用の教材をその場で作る）
1 ふつうの文1つと会話2つ（題 j:<id>t・相手 f:・あなた e:・意味 j:。2つ目の会話は相手の女性の声がなく男性の声）の教材を開ける
2 手順：日→間→英（題 → 相手 → 意味 → 日本語 → 考える間 → お手本 → まねする、考える間＝答えの数・1つ目 think:p＋ans・2つ目から alt＋ans2・最後に通して）、
  英→間→日（英語 → 考える間 → 意味 → もう一度）、英→日、まねする間なし、相手の女性の声がないときは男性の声、音声のない手順がない
3 一覧：「会話を読む（n行）」を開くと 相手／あなた・英語・聞こえ方・日本語、会話の文で検索できる、360px ではみ出さない・1文字だけの折り返しなし
4 流す：題 → 相手 → 相手の言葉の意味 → 日本語 → 考える間、2つ目の考える間の「次へ」でお手本へ・カラオケ表示・ボードに聞こえ方
5 mypack.py：会話の自分の行の英語の音声がないと作らない
6 ページのエラー"""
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
PASS = 'test pass phrase 1211a'
WRAP = open(os.path.join(HERE, 'features_1208b.py'), encoding='utf-8').read().split('WRAP = """', 1)[1].split('"""', 1)[0]

def make_bundle(site, keytext, work):
    s = read_full(os.path.join(site, 'index.html')); A = packlib.span(s, 'AUDIO')[0]; D = packlib.span(s, 'DATA')[0]
    ps = [p for p in D['phrases'] if all(k in A['index'] for k in ('e:' + p['id'], 'f:' + p['id'], 'j:' + p['id'])) and ('e:' + p['id']) in D['wt'] and len(p['en'].split()) >= 4][:12]
    os.makedirs(work, exist_ok=True); clips, wt = {}, {}
    def clip(px, pid, key):
        f = os.path.join(work, key.replace(':', '_') + '.mp3'); open(f, 'wb').write(packlib.clip(REPO, A, px + pid))
        clips[key] = {'path': f, 'ms': A['index'][px + pid][3]}
        if px != 'j:' and (px + pid) in D['wt']: wt[key] = D['wt'][px + pid]
    units = [{'id': 'me-0001', 'cat': 'say', 'lv': 2, 'en': ps[0]['en'], 'ja': ps[0]['ja'], 'note': 'テストの文', 'kana': 'テスト'}]
    for px in ('e:', 'f:', 'j:'): clip(px, ps[0]['id'], px + 'me-0001')
    q = iter(ps[1:])
    for cid, shape, fq in (('me-0002', 'qaaqa', True), ('me-0003', 'qa', False)):
        L = []
        for i, sh in enumerate(shape):
            p = next(q); L.append({'s': sh, 'en': p['en'], 'ja': p['ja']} | ({'kana': f'カイワ {cid[-1]}-{i}'} if sh == 'a' else {}))
            if sh == 'q': clip('f:' if fq else 'e:', p['id'], ('f:' if fq else 'e:') + f'{cid}-{i}')
            else: clip('e:', p['id'], f'e:{cid}-{i}')
            clip('j:', p['id'], f'j:{cid}-{i}')
        clip('j:', ps[0]['id'], f'j:{cid}t')
        units.append({'id': cid, 'cat': 'me-conv', 'lv': 2, 't': 'テストの会話' + cid[-1], 'sit': 'テストの場面', 'en': L[0]['en'], 'ja': 'テストの会話', 'note': '会話', 'ls': L})
    cats = [{'id': 'say', 'name': 'テストの分類'}, {'id': 'me-conv', 'name': '会話で練習'}]
    M = {'cats': cats, 'units': units, 'clips': clips, 'wt': wt}
    bad = json.loads(json.dumps(M)); del bad['clips']['e:me-0002-1']
    try: mypack.build(bad, work + '/x', 'x', keytext); e1 = False
    except AssertionError: e1 = True
    chk(e1, '5 mypack.py：会話の自分の行の英語の音声がない教材は作らない')
    f = mypack.build(M, site, '20261211t', keytext); mypack.set_code(os.path.join(site, 'index.html'), keytext, f)
    return units
STEPS = """((id,o)=>{const old=Object.assign({},store.me);Object.assign(store.me,o||{});const u=ME.units.find(x=>x.id===id),s=meSteps(u,MEP);Object.assign(store.me,old);
  const k=s.filter(x=>!/^s:/.test(x.key));return {keys:k.map(x=>x.key),ph:s.map(x=>x.phase).filter(Boolean),miss:k.filter(x=>!AUDIO.index[x.key]).map(x=>x.key),
  th:s.filter(x=>x.think).map(x=>(x.alt?'alt-':'')+x.think),ans:s.filter(x=>x.ans).length,ans2:s.filter(x=>x.ans2).length,mim:s.filter(x=>x.mim).length};})"""
async def wait(pg, js, n=120, dt=0.25):
    for _ in range(n):
        if await pg.evaluate(js): return True
        await asyncio.sleep(dt)
    return False
async def features(index):
    index = index or os.path.join(REPO, 'index.html')
    site = site_for(index); work = '/tmp/ge-me-test-1211a'
    ip = os.path.join(site, 'index.html'); t = open(ip, encoding='utf-8').read()
    t = re.sub(r'const MEKEY=(null|\{[^;]*\});', 'const MEKEY=null;', t, count=1); t = re.sub(r'const MEFILES=\[[^;]*\];', 'const MEFILES=[];', t, count=1)
    open(ip, 'w', encoding='utf-8').write(t); srv = serve(site, 9374); shutil.rmtree(work, ignore_errors=True)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
            ctx, pg, errs = await open_page(b, 9374, vp=(360, 760), ready=False)
            ev = pg.evaluate
            await wait(pg, "typeof A!=='undefined'&&A.ready", 480, 0.5); await ev("A.saveStop=true"); await wait(pg, "ME.state==='ready'", 200)
            await ev("go('me');render()"); await asyncio.sleep(0.3)
            await pg.fill('#meP1', PASS); await pg.fill('#meP2', PASS); await pg.click('[data-act="mecreate"]')
            await wait(pg, "!!ME.priv&&!!$('#meKey')")
            key = await ev("$('#meKey').value")
            make_bundle(site, key, work)
            await pg.reload(); await wait(pg, "typeof A!=='undefined'&&A.ready", 480, 0.5); await ev("A.saveStop=true")
            await wait(pg, "ME.state==='ready'&&ME.units.length>0&&!ME.loading", 240)
            r = await ev("({n:ME.units.length,conv:ME.units.filter(u=>u.ls).map(u=>u.ls.length),cat:(ME.cats||[]).map(c=>c.name)})")
            chk(r['n'] == 3 and r['conv'] == [5, 2], f"1 教材を開ける：{r}")
            # ---------- 2 ----------
            a = await ev(STEPS + "('me-0002',{pat:'jpe',mim:'on'})")
            exp = ['j:me-0002t', 'f:me-0002-0', 'j:me-0002-0', 'j:me-0002-1', 'e:me-0002-1']
            tail = a['keys'][a['keys'].index('j:c-dyall') + 1:] if 'j:c-dyall' in a['keys'] else []
            chk(a['keys'][:5] == exp and a['th'] == ['p', 'alt-p', 'alt-p'] and a['ans'] == 1 and a['ans2'] == 2 and a['mim'] == 3 and len(tail) == 5 and not a['miss'],
                f"2 日→間→英：{a['keys'][:5]}・考える間 {a['th']}・ans {a['ans']}/ans2 {a['ans2']}・まねする {a['mim']}・通して {len(tail)}・音声のない手順 {a['miss']}")
            a2 = await ev(STEPS + "('me-0002',{pat:'epj'})"); a3 = await ev(STEPS + "('me-0002',{pat:'ej',mim:'off'})"); a4 = await ev(STEPS + "('me-0003',{pat:'jpe'})")
            i = a2['keys'].index('e:me-0002-1')
            chk(a2['keys'][i:i + 3] == ['e:me-0002-1', 'j:me-0002-1', 'e:me-0002-1'] and a2['th'][0] == 'm', f"2 英→間→日：{a2['keys'][i:i + 3]}・{a2['th']}")
            chk(not a3['th'] and not a3['mim'] and a3['keys'].index('e:me-0002-1') < a3['keys'].index('j:me-0002-1'), "2 英→日・まねする間なし")
            chk(a4['keys'][1] == 'e:me-0003-0' and not a4['miss'], f"2 相手の女性の声がないときは男性の声：{a4['keys'][:3]}")
            # ---------- 3 ----------
            await ev("store.fold={'l:MEP':1,'s:MEP':1};go('me');render();scrollTo(0,0)"); await asyncio.sleep(0.4)
            await ev("view.querySelectorAll('.mealts').forEach(d=>d.open=true)"); await asyncio.sleep(0.2)
            r = await ev("""(()=>({sum:[...view.querySelectorAll('.mealts>summary')].map(x=>x.textContent),k:[...view.querySelectorAll('.mealt .k')].map(x=>x.textContent).slice(0,5),
              kn:view.querySelectorAll('.mealt .mekn').length,W:document.documentElement.clientWidth,SW:document.documentElement.scrollWidth}))()""")
            w = await ev(WRAP)
            chk(r['sum'] == ['会話を読む（5行）', '会話を読む（2行）'] and r['k'] == ['相手', 'あなた', 'あなた', '相手', 'あなた'] and r['kn'] == 4 and r['SW'] <= r['W'] and not w['bad'] and not w['ow'],
                f"3 一覧：{r['sum']}・{r['k']}・聞こえ方 {r['kn']}・360px {r['SW']}/{r['W']} {w['bad'][:2]}")
            ln = await ev("ME.units.find(u=>u.id==='me-0002').ls[3].en.split(' ').slice(0,3).join(' ')")
            await ev(f"pl.q.MEP={json.dumps(ln)};document.getElementById('meList').innerHTML=pickListHTML(MEP)"); await asyncio.sleep(0.2)
            hit = await ev("[...document.querySelectorAll('#meList li.row')].map(li=>li.dataset.idx)")
            await ev("pl.q.MEP='';render()")
            chk(len(hit) >= 1, f"3 会話の文で検索できる（{ln} → {len(hit)}件）")
            # ---------- 4 ----------
            r4 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));store.settings.kara='on';Object.assign(store.me,{pat:'jpe',mim:'on',scope:'all',order:'seq'});save();
              MEP.rebuild(false);MEP.unitIdx=MEP.units.findIndex(u=>u.id==='me-0002');startProg(MEP);const ph=[];let nth=0,jumped=-2,t0=0,kg=0,note='';
              for(let i=0;i<600;i++){await W(120);const st=PL.cst||{};if(st.phase&&ph[ph.length-1]!==st.phase){ph.push(st.phase);if(st.phase==='英語で言ってみよう')nth++;}
                if(nth===2&&jumped===-2&&st.phase==='英語で言ってみよう'){await W(300);t0=performance.now();btnLearn(1);jumped=-1;}
                if(jumped===-1&&st.phase==='お手本'){jumped=Math.round(performance.now()-t0);note=($('#meNote')||{}).textContent;}
                if(jumped>=0&&document.querySelector('#meEn .kgc'))kg++;
                if(jumped>=0&&kg>2)break;}
              pausePL();return {ph:ph.slice(0,6),jumped,kg,note};})()""")
            chk(r4['ph'][:5] == ['テストの会話2', '相手', '相手の言葉の意味', '日本語', '英語で言ってみよう'] and 0 <= r4['jumped'] < 2500 and r4['kg'] > 0 and r4['note'].startswith('聞こえ方：カイワ'),
                f"4 流す：{r4['ph']}・2つ目の考える間の「次へ」→ お手本（{r4['jumped']}ms）・カラオケ {r4['kg']}・ボード「{r4['note']}」")
            e = real_errors(errs); chk(not e, f"6 ページのエラー {e[:3]}")
            await b.close()
    finally:
        srv.terminate(); shutil.rmtree(work, ignore_errors=True)
    print(f'==== OK {len(ok)} ／ NG {len(ng)}')
    return not ng
if __name__ == '__main__':
    sys.exit(0 if asyncio.run(features(sys.argv[1] if len(sys.argv) > 1 else None)) else 1)
