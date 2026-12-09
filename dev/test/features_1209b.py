"""2026-12-09b（自分専用：言いかえ〔難易度を選べる〕とカタカナの聞こえ方）を、ヘッドレスのブラウザで確かめる
  python3 dev/test/features_1209b.py [index.html]   （公開する形。テスト用の鍵と、公開の音声を借りたテスト用の教材をその場で作る）
1 教材を2つのファイルで入れる：1つ目＝元の文と音声、2つ目＝同じ id の文に聞こえ方（kana）と言いかえ（alts）を足した差しかえ（"update"）＋言いかえの音声
  ＋「やさしく言うと」などの合図（j:me-cue-…。どのファイルにも入る）→ 文は2つ目のもの、元の文の音声は1つ目のもの
2 設定：言いかえ（やさしい・ふつう・むずかしい。いくつでも選べる）・元の文・カタカナの聞こえ方、見出しに「言いかえ ぜんぶ」、
  ボタンの中で1文字だけの折り返しがない、360px ではみ出さない
3 ボード（止まっているとき）に「聞こえ方：…」、一覧に聞こえ方と「言いかえ n」（開くと言いかえの英語・聞こえ方・日本語）
4 流し方（日→間→英・英→間→日・英→日）：元の文のあとに、合図 → 言いかえ（やさしい→ふつう→むずかしい の順）。音声のない手順がない。
  考える間は元の文が think、言いかえは think＋alt、答えは ans（元の文だけ）・ans2（言いかえ）
5 難易度を外す：選んだ難易度だけ。元の文「流さない」で言いかえだけ。全部外すと元の文だけ（元の文「流さない」でも）
6 流す：むずかしいだけ・元の文なし → 合図・日本語・考える間、考える間の「次へ」で、その言いかえの英語へ。カラオケ表示、ボードに言いかえの聞こえ方
7 カタカナの聞こえ方を「表示しない」→ ボード・一覧から消える／「表示する」で戻る
8 mypack.py：差しかえのファイルは元の文の英語の音声がなくてもよい・言いかえの英語の音声がないと作らない
9 ページのエラー"""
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
PASS = 'test pass phrase 1209b'
KINDS = [('easy', 'やさしく言うと'), ('alt', 'ほかの言い方'), ('nat', 'こなれた言い方'), ('join', 'つなげて言うと')]

def make_bundles(site, keytext, work):
    """公開の教材の音声を借りて、テスト用の教材を2つのファイルにする（1つ目＝元の文、2つ目＝聞こえ方と言いかえを足した差しかえ）"""
    s = read_full(os.path.join(site, 'index.html')); A = packlib.span(s, 'AUDIO')[0]; D = packlib.span(s, 'DATA')[0]
    ps = [p for p in D['phrases'] if all(k in A['index'] for k in ('e:' + p['id'], 'f:' + p['id'], 'j:' + p['id'])) and ('e:' + p['id']) in D['wt'] and len(p['en'].split()) >= 4][:14]
    os.makedirs(work, exist_ok=True)
    def clip(px, pid, key, clips, wt):
        f = os.path.join(work, px[0] + pid + '.mp3'); open(f, 'wb').write(packlib.clip(REPO, A, px + pid))
        clips[key] = {'path': f, 'ms': A['index'][px + pid][3]}
        if px != 'j:' and (px + pid) in D['wt']: wt[key] = D['wt'][px + pid]
    u1, c1, w1 = [], {}, {}
    for n, p in enumerate(ps[:2], 1):
        uid = f'me-{n:04d}'; u1.append({'id': uid, 'cat': 'say', 'lv': 2, 'en': p['en'], 'ja': p['ja'], 'note': 'テストの文'})
        for px in ('e:', 'f:', 'j:'): clip(px, p['id'], px + uid, c1, w1)
    cats = [{'id': 'say', 'name': 'テストの分類'}]
    f1 = mypack.build({'cats': cats, 'units': u1, 'clips': c1, 'wt': w1}, site, '20261209t', keytext)
    u2, c2, w2 = [], {}, {}; q = iter(ps[2:])
    for n, u in enumerate(u1, 1):
        v = dict(u, kana='テスト ノ キコエカタ ' + str(n), alts=[])
        for m, (k, nm) in enumerate(KINDS if n == 1 else KINDS[:2], 1):
            p = next(q); aid = f"{u['id']}-a{m}"
            v['alts'].append({'id': aid, 'k': k, 'en': p['en'], 'ja': p['ja'], 'kana': f'イイカエ {n}-{m}', 'note': f'言いかえ {nm}', 'ipa': ''})
            for px in ('e:', 'f:', 'j:'): clip(px, p['id'], px + aid, c2, w2)
        u2.append(v)
    for k, nm in KINDS: clip('j:', ps[0]['id'], 'j:me-cue-' + k, c2, w2)
    M2 = {'cats': cats, 'units': u2, 'clips': c2, 'wt': w2, 'update': True}
    f2 = mypack.build(M2, site, '20261209u', keytext)
    # 8 mypack：言いかえの英語の音声がないと作らない／差しかえでないのに元の文の音声がないと作らない
    bad = json.loads(json.dumps(M2)); del bad['clips']['e:me-0001-a1']
    try: mypack.build(bad, work + '/x', 'x', keytext); e1 = False
    except AssertionError: e1 = True
    bad2 = json.loads(json.dumps(M2)); del bad2['update']
    try: mypack.build(bad2, work + '/x', 'x', keytext); e2 = False
    except AssertionError: e2 = True
    chk(e1 and e2, "8 mypack.py：言いかえの英語の音声がない・差しかえでないのに元の文の音声がない教材は作らない")
    mypack.set_code(os.path.join(site, 'index.html'), keytext, f1 + f2)
    return u2, f1, f2

WRAP = """(()=>{const bad=[];   // features_1208b と同じ見方：1文字だけの行があるボタン
 view.querySelectorAll('button').forEach(b=>{if(!b.offsetParent)return;const t=b.innerText.trim();if(t.length<2)return;
   const w=document.createTreeWalker(b,NodeFilter.SHOW_TEXT);const ps=[];let n;
   while(n=w.nextNode()){for(let i=0;i<n.length;i++){const ch=n.data[i];if(/\\s/.test(ch))continue;const r=document.createRange();r.setStart(n,i);r.setEnd(n,i+1);const rc=r.getClientRects()[0];if(!rc)continue;ps.push([rc.top+rc.height/2,ch]);}}
   ps.sort((a,b)=>a[0]-b[0]);const L=[];for(const p of ps){const l=L[L.length-1];if(l&&Math.abs(l.y-p[0])<6)l.c.push(p[1]);else L.push({y:p[0],c:[p[1]]});}
   if(L.length>1&&L.some(x=>x.c.length===1&&!/[0-9０-９.,、。）)」』…%]/.test(x.c[0])))bad.push(t.replace(/\\s+/g,' ').slice(0,24)+' | '+L.map(x=>x.c.join('')).join('/'));});
 return bad;})()"""
STEPS = """((id)=>{const u=ME.units.find(x=>x.id===id),s=meSteps(u,MEP),k=s.filter(x=>!/^s:/.test(x.key));
  return {keys:k.map(x=>x.key),miss:k.filter(x=>!AUDIO.index[x.key]).map(x=>x.key),th:s.filter(x=>x.think).map(x=>(x.alt?'alt-':'')+x.think),
    ans:s.filter(x=>x.ans).length,ans2:s.filter(x=>x.ans2).length};})"""

async def wait(pg, js, n=120, dt=0.25):
    for _ in range(n):
        if await pg.evaluate(js): return True
        await asyncio.sleep(dt)
    return False

async def features(index):
    index = index or os.path.join(REPO, 'index.html')
    site = site_for(index); work = '/tmp/ge-me-test-1209b'
    ip = os.path.join(site, 'index.html'); t = open(ip, encoding='utf-8').read()   # 本物の鍵の情報・教材は外して、テスト用の鍵で試す
    t = re.sub(r'const MEKEY=(null|\{[^;]*\});', 'const MEKEY=null;', t, count=1); t = re.sub(r'const MEFILES=\[[^;]*\];', 'const MEFILES=[];', t, count=1)
    open(ip, 'w', encoding='utf-8').write(t); srv = serve(site, 9371)
    shutil.rmtree(work, ignore_errors=True)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
            ctx, pg, errs = await open_page(b, 9371, vp=(360, 760), ready=False)
            ev = pg.evaluate
            await wait(pg, "typeof A!=='undefined'&&A.ready", 480, 0.5); await ev("A.saveStop=true"); await wait(pg, "ME.state==='ready'", 200)
            await ev("go('me');render()"); await asyncio.sleep(0.3)
            await pg.fill('#meP1', PASS); await pg.fill('#meP2', PASS); await pg.click('[data-act="mecreate"]')
            await wait(pg, "!!ME.priv&&!!$('#meKey')")
            key = await ev("$('#meKey').value")
            units, f1, f2 = make_bundles(site, key, work)
            await pg.reload()
            await wait(pg, "typeof A!=='undefined'&&A.ready", 480, 0.5); await ev("A.saveStop=true")
            await wait(pg, "ME.state==='ready'&&ME.units.length>0&&!ME.loading", 240)
            # ---------- 1 ----------
            r = await ev("""(()=>({n:ME.units.length,alts:ME.units.map(u=>(u.alts||[]).length),kana:ME.units.map(u=>u.kana||''),done:[...ME.done],
              cue:Object.keys(AUDIO.index).filter(k=>/^j:me-cue-/.test(k)).sort(),al:Object.keys(AUDIO.index).filter(k=>/^[efj]:me-\\d+-a\\d+$/.test(k)).length,
              base:['e:me-0001','f:me-0001','j:me-0001'].map(k=>(AUDIO.index[k]||[])[0]),alt0:(AUDIO.index['e:me-0001-a1']||[])[0],wt:Object.keys(DATA.wt).filter(k=>/-a\\d+$/.test(k)).length}))()""")
            chk(r['n'] == 2 and r['alts'] == [4, 2] and all(r['kana']) and len(r['done']) == 2, f"1 2つのファイルを開いて、文は差しかえの方（言いかえ {r['alts']}・聞こえ方あり）")
            chk(r['cue'] == ['j:me-cue-' + k for k, _ in sorted(KINDS)] and r['al'] == 18 and r['base'] == ['me0', 'me0', 'me0'] and r['alt0'] == 'me1' and r['wt'] >= 12,
                f"1 合図4つ・言いかえの音声 {r['al']}・元の文の音声は1つ目のファイル（{r['base']}）・言いかえは2つ目（{r['alt0']}）・語ごとの時刻 {r['wt']}")
            # ---------- 2 ----------
            await ev("store.fold={'l:MEP':1,'s:MEP':1};go('me');render();scrollTo(0,0)"); await asyncio.sleep(0.4)
            r = await ev("""(()=>({rows:[...view.querySelectorAll('.setrow>span')].map(x=>x.textContent),alt:[...view.querySelectorAll('[data-act=mealt]')].map(b=>b.textContent+':'+b.getAttribute('aria-pressed')),
              base:(view.querySelector('[data-key=base][aria-pressed=true]')||{}).textContent,kana:(view.querySelector('[data-key=kana][aria-pressed=true]')||{}).textContent,
              W:document.documentElement.clientWidth,SW:document.documentElement.scrollWidth}))()""")
            chk(all(x in r['rows'] for x in ('言いかえ', '元の文', 'カタカナの聞こえ方')) and r['alt'] == ['やさしい:true', 'ふつう:true', 'むずかしい:true'] and r['base'] == '流す' and r['kana'] == '表示する',
                f"2 設定の行（言いかえ {r['alt']}・元の文 {r['base']}・聞こえ方 {r['kana']}）")
            w = await ev(WRAP); chk(not w and r['SW'] <= r['W'], f"2 1文字だけの折り返しなし {w[:3]}・360px {r['SW']}/{r['W']}")
            await ev("store.fold['s:MEP']=0;render()"); await asyncio.sleep(0.3)
            sm = await ev("(view.querySelector('details.setp>summary .sps')||{}).textContent||''")
            chk('言いかえ ぜんぶ' in sm, f"2 閉じた設定の見出し「{sm}」")
            await ev("store.fold['s:MEP']=1;render();scrollTo(0,0)"); await asyncio.sleep(0.3)
            # ---------- 3 ----------
            r = await ev("""(()=>({note:($('#meNote')||{}).textContent,kn:[...view.querySelectorAll('.mekana')].map(x=>x.textContent),dets:[...view.querySelectorAll('.mealts>summary')].map(x=>x.textContent)}))()""")
            chk(r['note'].startswith('聞こえ方：テスト ノ キコエカタ 1') and len(r['kn']) == 2 and r['dets'] == ['言いかえ 4', '言いかえ 2'], f"3 ボード「{r['note'][:30]}」・一覧の聞こえ方 {len(r['kn'])}・{r['dets']}")
            await ev("view.querySelectorAll('.mealts').forEach(d=>d.open=true)"); await asyncio.sleep(0.2)
            r = await ev("""(()=>({k:[...view.querySelectorAll('.mealt .k')].map(x=>x.textContent),kn:view.querySelectorAll('.mealt .mekn').length,en:view.querySelectorAll('.mealt .en').length,
              W:document.documentElement.clientWidth,SW:document.documentElement.scrollWidth}))()""")
            chk(r['k'][:4] == ['やさしく', 'ほかの言い方', 'こなれた', 'つなげて'] and r['kn'] == 6 and r['en'] == 6 and r['SW'] <= r['W'], f"3 言いかえを開く {r['k'][:4]}・聞こえ方 {r['kn']}・360px {r['SW']}/{r['W']}")
            # ---------- 4 ----------
            for pat in ('jpe', 'epj', 'ej'):
                await ev(f"store.me.pat='{pat}';store.me.rep='2';store.me.alt='123';store.me.base='on'")
                r = await ev(STEPS + "('me-0001')")
                cues = [k for k in r['keys'] if ':me-cue-' in k]
                order = [re.search(r'-a(\d+)$', k).group(1) for k in r['keys'] if re.search(r'-a\d+$', k)]
                good = cues == ['j:me-cue-' + k for k, _ in KINDS] and r['keys'][0] in ('e:me-0001', 'j:me-0001') and order == sorted(order) and not r['miss']
                if pat == 'ej': good = good and r['th'] == [] and r['ans'] == 0 and r['ans2'] == 0
                else: good = good and r['th'] == [('p' if pat == 'jpe' else 'm')] + ['alt-' + ('p' if pat == 'jpe' else 'm')] * 4 and r['ans'] == 1 and r['ans2'] == 4
                chk(good, f"4 {pat}：合図 {len(cues)}・言いかえ {len(order)}（順 {''.join(order)}）・考える間 {r['th']}・ans {r['ans']}/ans2 {r['ans2']}・音声のない手順 {r['miss']}")
            # ---------- 5 ----------
            await ev("store.me.pat='jpe';render()"); await asyncio.sleep(0.2)
            await pg.click('[data-act=mealt][data-arg="1"]'); await asyncio.sleep(0.1)
            r = await ev("({alt:store.me.alt,sum:(view.querySelector('.setrow[data-sum]')||{}).dataset.sum,dets:[...view.querySelectorAll('.mealts>summary')].map(x=>x.textContent)})")
            s5 = await ev(STEPS + "('me-0001')")
            chk(r['alt'] == '23' and r['sum'] == 'ふつう・むずかしい' and r['dets'] == ['言いかえ 3', '言いかえ 1'] and not any(k.endswith('cue-easy') or k.endswith('-a1') for k in s5['keys']),
                f"5 やさしいを外す：{r['alt']}・{r['sum']}・一覧 {r['dets']}・手順にやさしいがない")
            await pg.click('[data-act=meset][data-key=base][data-arg=off]'); await asyncio.sleep(0.1)
            s5 = await ev(STEPS + "('me-0001')")
            chk(s5['keys'][0] == 'j:me-cue-alt' and 'e:me-0001' not in s5['keys'] and s5['th'][0] == 'alt-p', f"5 元の文「流さない」：言いかえだけ（はじめ {s5['keys'][0]}）")
            for a in ('2', '3'): await pg.click(f'[data-act=mealt][data-arg="{a}"]')
            s5 = await ev(STEPS + "('me-0001')")
            r = await ev("({alt:store.me.alt,sum:(view.querySelector('.setrow[data-sum]')||{}).dataset.sum,dets:view.querySelectorAll('.mealts').length})")
            chk(r['alt'] == '' and r['sum'] == 'なし' and r['dets'] == 0 and s5['keys'][:2] == ['j:me-0001', 'e:me-0001'] and not any('-a' in k or 'cue' in k for k in s5['keys']),
                f"5 全部外す：元の文だけ（{s5['keys'][:3]}）・一覧の言いかえなし")
            # ---------- 6 ----------
            await pg.click('[data-act=mealt][data-arg="3"]'); await asyncio.sleep(0.1)
            r6 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));store.settings.kara='on';store.me.pat='jpe';store.me.rep='2';save();
              MEP.rebuild(false);MEP.unitIdx=MEP.units.findIndex(u=>u.id==='me-0001');startProg(MEP);const ph=[];let kg=0,note='',who='',jumped=null,t0=0;
              for(let i=0;i<260;i++){await W(120);const st=PL.cst||{};if(st.phase&&ph[ph.length-1]!==st.phase)ph.push(st.phase);
                if(st.phase==='言ってみよう'&&jumped===null){await W(300);t0=performance.now();btnLearn(1);jumped=-1;}
                if(jumped===-1&&st.phase==='英語'){jumped=Math.round(performance.now()-t0);note=($('#meNote')||{}).textContent;who=($('#meCat')||{}).textContent;}
                if(jumped>=0&&document.querySelector('#meEn .kgc'))kg++;
                if(ph.includes('もう一度')&&kg>2)break;}
              pausePL();return {ph,kg,note,who,jumped};})()""")
            chk(r6['ph'][:3] == ['こなれた言い方', '日本語', '言ってみよう'] and 0 <= (r6['jumped'] or -1) < 2500 and 'こなれた言い方' in r6['who'],
                f"6 合図→日本語→考える間、「次へ」で英語へ（{r6['jumped']}ms）・{r6['who']}・手順 {r6['ph'][:6]}")
            chk(r6['kg'] > 0 and r6['note'].startswith('聞こえ方：イイカエ 1-3'), f"6 言いかえのカラオケ表示 {r6['kg']}・ボード「{r6['note']}」")
            # ---------- 7 ----------
            await ev("store.me.alt='123';store.me.base='on';save();render();scrollTo(0,0)"); await asyncio.sleep(0.3)
            await pg.click('[data-act=meset][data-key=kana][data-arg=off]'); await asyncio.sleep(0.2)
            r = await ev("({note:($('#meNote')||{}).textContent,kn:view.querySelectorAll('.mekana,.mealt .mekn').length,v:store.me.kana})")
            chk(r['v'] == 'off' and '聞こえ方' not in r['note'] and r['kn'] == 0, f"7 聞こえ方「表示しない」：ボード「{r['note'][:20]}」・一覧 {r['kn']}")
            await pg.click('[data-act=meset][data-key=kana][data-arg=on]'); await asyncio.sleep(0.2)
            r = await ev("({note:($('#meNote')||{}).textContent,kn:view.querySelectorAll('.mekana').length})")
            chk(r['note'].startswith('聞こえ方：') and r['kn'] == 2, "7 「表示する」で戻る")
            e = real_errors(errs); chk(not e, f"9 ページのエラー {e[:3]}")
            await b.close()
    finally:
        srv.terminate(); shutil.rmtree(work, ignore_errors=True)
    print(f'==== OK {len(ok)} ／ NG {len(ng)}')
    return not ng

if __name__ == '__main__':
    sys.exit(0 if asyncio.run(features(sys.argv[1] if len(sys.argv) > 1 else None)) else 1)
