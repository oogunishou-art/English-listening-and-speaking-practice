"""2026-12-31a（シャドーイング：練習と判定の回数・前回・最高・平均と矢印・苦手リストの PDF とテキスト・苦手だけ・無料枠の目安）を確かめる
  python3 dev/test/features_1231a.py [index.html]
にせの SpeechSDK・にせのマイクは features_1229a と同じもの。
1 カードの上の帯：練習・判定・前回・最高・平均と、前の回より・それまでの平均より の矢印。判定していない教材は「はじめての教材です」
2 判定すると：練習 +1・判定 +1・「今回」・前の回の点（hist.q）・帯がヘッダーのすぐ下で、総合点 → 英文の順。語を押すと、その語の回数と点数（weak.b・weak.q）
3 前からの記録を読みこむと：練習の回数・前の回の点・語の最高点を、記録から入れる
4 無料枠の目安：右上（今日・今月・棒）、開くと残り・1日あたり・ペース・14日の割合と 1日の目安の設定。目安・8割・枠に届いたら1回だけ知らせる。練習中の下の帯にも。記録のまとめの今月に「/ 300分」
5 今日のシャドーイング：判定の声の見積もり。「苦手だけ」は平均が合格ラインに届かないもの（点の低い順）と苦手な語で、押すと始まる
6 苦手リスト：数・テキスト（AI へのお願い・音・語・文・ファイルとメモ）・コピー（できないときは選べる欄）・PDF（字形が入り、文字が読める）
7 記録を消すと練習の回数も消える
8 360px ではみ出さない・ボタンの字が1文字で折り返さない
9 お知らせ・版・ページのエラー"""
import asyncio, sys, os, base64, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
from pwh import site_for, serve, open_page, real_errors
from features_1229a import FAKE, MIC, LONE, OPEN
from features_1230a import SEGS
from playwright.async_api import async_playwright
ng = []; ok = []
def chk(c, m):
    (ok if c else ng).append(m); print(('OK ' if c else 'NG ') + m)
async def wait_ready(pg):
    for _ in range(1200):
        if await pg.evaluate("typeof A!=='undefined'&&A.ready&&typeof DS!=='undefined'&&!!DS.base"): break
        await asyncio.sleep(0.5)
    for _ in range(60):
        if await pg.evaluate("typeof ME!=='undefined'&&!!ME.state"): break
        await asyncio.sleep(0.5)
async def features(index):
    index = index or os.path.join(REPO, 'index.html')
    site = site_for(index); srv = serve(site, 9422)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
            # ---------- 3（前からの記録）----------
            old = {'pn': {'hist': {'base-x1': {'b': 70, 'l': 60, 'n': 3, 's': 190, 't': 1}}, 'weak': {'think': {'n': 2, 's': 90, 'l': 50, 't': 1}},
                          'log': [{'t': 1, 'k': 'base-x1', 's': 55, 'w': [['think', 40]]}, {'t': 2, 'k': 'base-x1', 's': 60, 'w': [['Think', 50]]}]}}
            ctx0, pg0, e0 = await open_page(b, 9422, vp=(360, 760), store=old, ready=False)
            r3 = await pg0.evaluate("(()=>{const P=store.pn;return {pc:P.pc['base-x1'],q:P.hist['base-x1'].q,b:P.weak.think.b,wq:P.weak.think.q,v:P.v31a,dg:P.dg};})()")
            chk(r3 == {'pc': 3, 'q': 55, 'b': 50, 'wq': 40, 'v': 1, 'dg': 10}, f"3 前からの記録 {r3}")
            await ctx0.close()
            ctx, pg, errs = await open_page(b, 9422, vp=(360, 760), ready=False)
            ev = pg.evaluate
            await wait_ready(pg)
            await ev("A.saveStop=true;A.netOK=true;localStorage.setItem('ge-azkey','abcd-test-key-1234')")
            await ev(OPEN); await ev(FAKE); await ev(MIC)
            await ev("""(()=>{Object.assign(store.sh,{unit:'s',src:{base:1},lev:0,ord:'seq',sp:1,listen:0,mode:'rp',reps:1,judge:'last',line:80,retry:0,auto:'off',gap:1,qs:1,grace:3,en:'show',grp:'',cue:'off',dm:10});
              store.pn.ask='never';Object.assign(store.pn,{hist:{},weak:{},phs:{},days:{},log:[],tot:0,file:{},rv:{},phd:{},pc:{},dg:10,mon:new Date().toISOString().slice(0,7),sec:0});store.shtm={};
              store.sh.i={};store.sh.at={};SH.pool=null;const P=shPool();
              window.__i0=Math.max(0,P.findIndex(x=>pnRef(x.en).split(' ').filter(t=>shNorm(t)).length>=4&&x.ps.length===1));shSetIdx(__i0);
              const k=P[__i0].k;store.pn.hist[k]={b:78,l:66,n:4,s:260,q:58,t:Date.now()-9e6,u:P[__i0].u,ty:'s'};store.pn.pc[k]=6;
              window.__toasts=[];const T=window.toast;window.toast=m=>{__toasts.push(String(m));try{T(m);}catch(e){}};render();})()""")
            # ---------- 1 ----------
            r1 = await ev("""(()=>{const s=document.getElementById('shStat'),cells=[...s.querySelectorAll('.shs1')].map(c=>[c.querySelector('small').textContent,c.querySelector('b').textContent]);
              const cmp=s.querySelector('.shcmp').textContent,P=shPool();shSetIdx(__i0+1);render();const s2=document.getElementById('shStat');const fresh=s2.querySelector('.shcmp').textContent;shSetIdx(__i0);render();
              return {cells,cmp,fresh,before:!!(s.compareDocumentPosition(document.getElementById('shRes'))&Node.DOCUMENT_POSITION_FOLLOWING)};})()""")
            chk(r1['cells'] == [['練習', '6回'], ['判定', '4回'], ['前回', '66▲'], ['最高', '78'], ['平均', '65']] and '前の回より ▲+8' in r1['cmp'] and 'それまでの平均より ▲+1' in r1['cmp'] and r1['fresh'] == 'はじめての教材です' and r1['before'],
                f"1 帯 {r1['cells']}・{r1['cmp']}・まだのもの「{r1['fresh']}」")
            # ---------- 2 ----------
            r2 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));""" + SEGS + """const k=shCur().k;
              document.querySelector('#shCard [data-sh="go"]').click();for(let j=0;j<200;j++){await W(100);if(SH.waiting&&SH.res)break;}await W(800);
              const h=store.pn.hist[k],s=document.getElementById('shStat'),res=document.getElementById('shRes'),txt=document.querySelector('#shCard .shtext');
              const cells=[...s.querySelectorAll('.shs1')].map(c=>[c.querySelector('small').textContent,c.querySelector('b').textContent]);
              const top=document.querySelector('.top').getBoundingClientRect().bottom,st=s.getBoundingClientRect().top;
              const o={pc:store.pn.pc[k],n:h.n,q:h.q,l:h.l,cells,cmp:s.querySelector('.shcmp').textContent,st:Math.round(st),hdr:Math.round(top),sct:Math.round((res.querySelector('.shscore')||res).getBoundingClientRect().top),order:!!(s.compareDocumentPosition(res)&4)&&!!(res.compareDocumentPosition(txt)&4),score:!!res.querySelector('.shscore'),
                bar:(document.getElementById('shBarUse')||{}).textContent||''};
              const i=SH.res.words.findIndex(w=>w.e!=='Omission');document.querySelector('#shCard .shwd[data-i="'+i+'"]').click();await W(100);
              o.wl=(document.querySelector('#shPh .shwst')||{}).textContent||'';const w=SH.res.words[i].w.toLowerCase();o.wb=store.pn.weak[w].b;o.wq=store.pn.weak[w].q;
              document.querySelector('#shBar [data-sh="wagain"]').click();for(let j=0;j<40&&SH.waiting;j++)await W(100);for(let j=0;j<200;j++){await W(100);if(SH.waiting&&SH.res)break;}await W(300);
              o.pc2=store.pn.pc[k];o.wq2=store.pn.weak[w].q;o.wl2=store.pn.weak[w].l;o.q2=store.pn.hist[k].q;shStop();return o;})()""")
            chk(r2['pc'] == 7 and r2['n'] == 5 and r2['q'] == 66 and r2['cells'][2][0] == '今回' and r2['cells'][0] == ['練習', '7回'] and r2['cells'][1] == ['判定', '5回']
                and '前の回より' in r2['cmp'] and (r2['hdr'] - 2 <= r2['st'] <= r2['hdr'] + 40 or r2['hdr'] - 2 <= r2['sct'] <= r2['hdr'] + 40) and r2['order'] and r2['score'] and '今日' in r2['bar'] and '/10分' in r2['bar'] and '/300分' in r2['bar']
                and r2['wl'].startswith('この語：判定 1回') and '今回' in r2['wl'] and r2.get('wb') is not None and r2.get('wq') is None and r2['pc2'] == 8 and r2['wq2'] == r2['wl2'] and r2['q2'] == r2['l'],
                f"2 判定のあと 練習 {r2['pc']}→{r2['pc2']}・判定 {r2['n']}・前の回 {r2['q']}・帯 {r2['cells']}・{r2['cmp']}・帯の位置 {r2['st']}・総合点 {r2['sct']}（ヘッダー {r2['hdr']}）・下の帯「{r2['bar']}」・語「{r2['wl']}」")
            # ---------- 4 ----------
            r4 = await ev("""(()=>{const P=store.pn,d=dayKey();P.sec=8*60;P.days[d]=[5,400,9.4*60];store.shtm[d]=1200;render();
              const u=document.getElementById('shUse'),o={corner:!!u&&!u.open&&getComputedStyle(u).float==='right',sum:u.querySelector('summary').textContent.replace(/\\s+/g,' ').trim(),bars:u.querySelectorAll('.shum i').length};
              u.open=true;o.det=document.getElementById('shUseD').textContent.replace(/\\s+/g,' ');o.dgRow=!!document.querySelector('#shUseD [data-act="pnset"][data-key="dg"]');
              __toasts.length=0;let u0=shUseNow();P.days[d][2]=10.2*60;shUseCheck(u0);o.t1=__toasts.slice();
              __toasts.length=0;u0=shUseNow();P.days[d][2]=10.5*60;shUseCheck(u0);o.t2=__toasts.length;
              __toasts.length=0;u0=shUseNow();P.sec=241*60;shUseCheck(u0);o.t3=__toasts.slice();
              __toasts.length=0;u0=shUseNow();P.sec=300*60;shUseCheck(u0);o.t4=__toasts.slice();o.bad=document.getElementById('shUse').className;
              document.querySelector('#shUseD [data-act="pnset"][data-key="dg"][data-arg="15"]').click();o.dg=store.pn.dg;o.sum2=document.querySelector('#shUse summary').textContent.replace(/\\s+/g,' ');
              P.sec=8*60;store.pn.dg=10;u.open=false;ACT.mesub('rec');o.tile=[...document.querySelectorAll('#view .shtile')].map(x=>x.textContent).find(t=>t.includes('今月'))||'';ACT.mesub('sh');return o;})()""")
            chk(r4['corner'] and '今日 9.4/10分' in r4['sum'] and '今月 8.0/300分' in r4['sum'] and r4['bars'] == 2 and '無料の枠 300分' in r4['det'] and '残り' in r4['det'] and '練習 10分あたり' in r4['det'] and r4['dgRow']
                and len(r4['t1']) == 1 and '目安の10分' in r4['t1'][0] and r4['t2'] == 0 and len(r4['t3']) == 1 and '8割' in r4['t3'][0] and len(r4['t4']) == 1 and '枠（300分）に届きました' in r4['t4'][0] and 'bad' in r4['bad']
                and r4['dg'] == 15 and '/15分' in r4['sum2'] and '/ 300分' in r4['tile'],
                f"4 無料枠 右上 {r4['corner']}「{r4['sum']}」・目安 {r4['t1']}・2回目 {r4['t2']}・8割 {len(r4['t3'])}・枠 {len(r4['t4'])}・目安15 {r4['dg']}・まとめ「{r4['tile'][:30]}」")
            # ---------- 5 ----------
            r5 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));const P=shPool(),H=store.pn.hist;
              for(let j=20;j<26;j++)H[P[j].k]={b:70,l:40+j,n:2,s:2*(40+j),t:Date.now(),u:P[j].u,ty:'s'};H[P[30].k]={b:95,l:95,n:2,s:190,t:Date.now(),u:P[30].u,ty:'s'};
              store.pn.weak['think']={n:3,s:120,l:40,t:Date.now()};render();const card=document.querySelector('#view .shtoday'),o={js:/判定の声 約[0-9.]+分/.test(card.textContent)};
              const wp=shWeakPlan();o.n=wp.items.length;o.first=wp.items[0]?wp.items[0].why:'';o.sorted=wp.items.filter(x=>x.why.startsWith('苦手・')).every((x,i,a)=>!i||parseInt(a[i-1].why.match(/\\d+/)[0])<=parseInt(x.why.match(/\\d+/)[0]));
              o.noPass=!wp.items.some(x=>x.k===P[30].k);o.word=wp.items.some(x=>x.why.startsWith('苦手な語'));
              const btn=card.querySelector('[data-sh="weak"]');o.btn=!!btn&&btn.textContent.includes('苦手だけ');btn.click();await W(300);o.list=SH.list&&SH.list.name;o.run=SH.running;shStop();document.querySelector('[data-sh="lend"]').click();return o;})()""")
            chk(r5['js'] and r5['n'] >= 3 and r5['sorted'] and r5['noPass'] and r5['word'] and r5['btn'] and r5['list'] == '苦手だけ' and r5['run'],
                f"5 今日のシャドーイング 判定の声の見積もり {r5['js']}・苦手だけ {r5['n']}こ（はじめ「{r5['first']}」・低い順 {r5['sorted']}・合格は入らない {r5['noPass']}・語 {r5['word']}）・押して始まる {r5['list']}")
            # ---------- 6 ----------
            r6 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));store.pn.phs={'θ':{n:9,s:400,r:5,alt:{s:3}},'ɹ':{n:4,s:300,r:1}};store.pn.weak['think'].ph={'θ':[3,105]};
              store.pn.file={'w:think':{c:'r',s:40,t:Date.now(),memo:'舌先を歯に'}};ACT.mesub('rec');const box=document.getElementById('shExp'),o={box:!!box,cnt:box.querySelector('small').textContent};
              const D=shExpData(),t=shExpText(D);o.t=['AI へのお願い','## 苦手な音','/θ/','## 苦手な語','think','## 苦手な文','## ファイルとメモ','舌先を歯に'].filter(x=>!t.includes(x));
              let got=null;navigator.clipboard.writeText=s=>{got=s;return Promise.resolve();};box.querySelector('[data-sh="xtxt"]').click();await W(100);o.copy=got===t;
              navigator.clipboard.writeText=s=>Promise.reject(new Error('no'));box.querySelector('[data-sh="xtxt"]').click();await W(100);const ta=document.querySelector('#shExpOut .shxta');o.ta=!!ta&&ta.value===t;
              box.querySelector('[data-sh="xpdf"]').click();for(let j=0;j<300&&(SHX.busy||!SHX.last);j++){await W(100);if(SHX.err)break;}
              o.err=SHX.err;const r=SHX.last;if(r){o.pages=r.pages;o.name=r.name;o.btns=[...document.querySelectorAll('#shExpOut [data-sh]')].map(b=>b.dataset.sh);
                const buf=new Uint8Array(await r.blob.arrayBuffer());let s='';for(let i=0;i<buf.length;i+=32768)s+=String.fromCharCode(...buf.subarray(i,i+32768));o.b64=btoa(s);}
              return o;})()""")
            txt = ''; fonts = ''
            if r6.get('b64'):
                fn = os.path.join(tempfile.gettempdir(), 'ge1231a.pdf'); open(fn, 'wb').write(base64.b64decode(r6['b64']))
                txt = subprocess.run(['pdftotext', fn, '-'], capture_output=True, text=True).stdout; fonts = subprocess.run(['pdffonts', fn], capture_output=True, text=True).stdout
            chk(r6['box'] and '苦手' in r6['cnt'] and not r6['t'] and r6['copy'] and r6['ta'] and not r6['err'] and r6.get('pages', 0) >= 1 and r6.get('name', '').endswith('.pdf')
                and 'xdl' in r6.get('btns', []) and 'xopen' in r6.get('btns', []) and all(x in txt for x in ['苦手な語', 'think', '/θ/', 'AI へのお願い', '舌先を歯に']) and 'NotoSansCJKjp' in fonts and 'DejaVuSans' in fonts,
                f"6 苦手リスト {r6['cnt']}・テキストに足りないもの {r6['t']}・コピー {r6['copy']}・選べる欄 {r6['ta']}・PDF {r6.get('pages')}ページ {r6.get('name')}（文字 {len(txt)}）{r6['err']}")
            # ---------- 7 ----------
            r7 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));const pr=ACT.pnclear();await W(200);const b=document.querySelector('#netDlg [data-net="ok"]');if(b)b.click();await pr;return Object.keys(store.pn.pc).length;})()""")
            chk(r7 == 0, f"7 記録を消すと練習の回数も {r7}")
            # ---------- 8 ----------
            bad = []; sw = []
            for js in ["ACT.mesub('sh');document.getElementById('shUse').open=false", "document.getElementById('shUse').open=true", "document.getElementById('shUse').open=false;document.querySelectorAll('#view details.setp').forEach(d=>d.open=true)",
                       "document.getElementById('shUse').open=false;ACT.mesub('rec');document.querySelector('[data-sh=xtxt]')", "ACT.mesub('sh')"]:
                r = await ev("(()=>{" + js + ";" + LONE + """const S=document.documentElement;
                  return {sw:[S.scrollWidth,S.clientWidth],bad:[...document.querySelectorAll('#view button,#view .shs1 b,#view .shuse summary span')].filter(x=>x.offsetParent&&lone(x)).map(x=>x.textContent.trim()).slice(0,4)};})()""")
                bad += r['bad']; sw.append(r['sw'][0] <= r['sw'][1])
            chk(all(sw) and not bad, f"8 360px はみ出し {all(sw)}・1文字 {bad[:5]}")
            # ---------- 9 ----------
            r9 = await ev("(()=>{const w=WHATSNEW.find(x=>x.v==='2026-12-31a');return {wn:!!w&&/苦手リスト/.test(w.t)&&w.go==='act:shgo',appv:APPV,n:WHATSNEW.filter(x=>x.v==='2026-12-30a').length};})()")
            e = [x for x in real_errors(errs) if 'speech' not in x.lower() and 'websocket' not in x.lower()]
            chk(r9['wn'] and r9['appv'] >= '2026-12-31a' and r9['n'] == 1 and not e, f"9 お知らせ {r9['wn']}・版 {r9['appv']}・12/30a は1つ {r9['n']}・ページのエラー {e[:3]}")
            await b.close()
    finally:
        srv.terminate()
    print(f'==== OK {len(ok)} ／ NG {len(ng)}')
    return not ng
if __name__ == '__main__':
    sys.exit(0 if asyncio.run(features(sys.argv[1] if len(sys.argv) > 1 else None)) else 1)
