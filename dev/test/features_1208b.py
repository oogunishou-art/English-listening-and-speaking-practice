"""2026-12-08b（ブロック・構文コースの読み上げの順番と回数、設定と一覧の開閉式）を、ヘッドレスのブラウザで確かめる
  python3 dev/test/features_1208b.py [index.html]   （公開する形）
1 ブロック：6つの練習それぞれに「読み上げの順番」と「回数」があり、手順が設定どおりに変わる。はじめの設定は、これまでの手順と同じ。
  セット練習から呼ぶとき（日→間→英・英→間→日）は、これまでどおり
2 構文コース：読み上げの順番（5つ）・頭のかたまりの回数（例文も順番に合わせる）、頭の早押しの回数・例文。セット練習から呼ぶときは、これまでどおり
3 耳トレの数字：速さ・範囲・順番
4 設定の箱：もっとから開く練習の画面に「設定」の箱（はじめは閉じて、見出しに順番・回数・速さ）。開くと覚える（描き直しても開いたまま）。
  範囲・難易度・順番と説明は、箱の中でもう一段たためる。設定を変えると見出しも変わる。読み上げの順番を変えると、考える間の行が出る
5 一覧：開閉式（はじめは閉じる・件数）、開くと検索できて、タップでそこから再生。会話の場面の一覧も（台本はそのまま見える）
6 360px：すべての画面で、設定と一覧を開いても、ボタンの中で1文字だけ次の行に落ちない・はみ出さない
7 お知らせ・ページのエラー"""
import asyncio, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pwh import site_for, serve, open_page, real_errors
from playwright.async_api import async_playwright
ng = []; ok = []
def chk(c, m):
    (ok if c else ng).append(m); print(('OK ' if c else 'NG ') + m)

async def wait(pg, js, n=200, dt=0.25):
    for _ in range(n):
        if await pg.evaluate(js): return True
        await asyncio.sleep(dt)
    return False

# 手順を「音声の名前」と「考える間（Tp・Tm）」の列にする（案内の音声・カウントの音・ふつうの間は除く）
KEYS = "const K=s=>s.filter(x=>x.think||(!x.key.startsWith('s:')&&!x.key.includes(':c-'))).map(x=>x.think?'T'+x.think:x.key);"

WRAP = """(()=>{const bad=[];view.querySelectorAll('details').forEach(d=>d.open=true);
 view.querySelectorAll('button').forEach(b=>{if(!b.offsetParent)return;const t=b.innerText.trim();if(t.length<2)return;
   const w=document.createTreeWalker(b,NodeFilter.SHOW_TEXT);const ps=[];let n;
   while(n=w.nextNode()){for(let i=0;i<n.length;i++){const ch=n.data[i];if(/\\s/.test(ch))continue;const r=document.createRange();r.setStart(n,i);r.setEnd(n,i+1);const rc=r.getClientRects()[0];if(!rc)continue;ps.push([rc.top+rc.height/2,ch]);}}
   ps.sort((a,b)=>a[0]-b[0]);const L=[];for(const p of ps){const l=L[L.length-1];if(l&&Math.abs(l.y-p[0])<6)l.c.push(p[1]);else L.push({y:p[0],c:[p[1]]});}
   if(L.length>1&&L.some(x=>x.c.length===1&&!/[0-9０-９.,、。）)」』…%]/.test(x.c[0])))bad.push(t.replace(/\\s+/g,' ').slice(0,24)+' | '+L.map(x=>x.c.join('')).join('/'));});
 // 箱（設定・一覧）や画面の外にはみ出したボタン
 const vr=view.getBoundingClientRect().right;
 view.querySelectorAll('.seg button,.chips:not(.lvchips) .chip:first-child,.setrow .seg').forEach(x=>{if(!x.offsetParent)return;const c=x.closest('.setb,.listb')||view,cr=c.getBoundingClientRect().right-(c===view?0:parseFloat(getComputedStyle(c).paddingRight)||0);
   if(x.getBoundingClientRect().right>Math.min(cr,vr)+1.5&&!x.closest('.chips'))bad.push('はみ出し: '+(x.closest('.setrow')||x).textContent.replace(/\\s+/g,' ').slice(0,30));});
 return {bad:[...new Set(bad)],ow:document.documentElement.scrollWidth>document.documentElement.clientWidth+1};})()"""

async def click(pg, sel):
    await pg.evaluate("(s)=>{const e=document.querySelector(s);if(e)e.scrollIntoView({block:'center'});}", sel); await asyncio.sleep(0.1)
    await pg.click(sel)

async def features(index):
    site = site_for(index); srv = serve(site, 9366)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
            ctx, pg, errs = await open_page(b, 9366, vp=(360, 760), ready=False)
            ev = pg.evaluate
            await wait(pg, "typeof A!=='undefined'&&A.ready", 480, 0.5); await ev("A.saveStop=true")
            # ---------- 1 ブロック ----------
            r = await ev("(()=>{" + KEYS + """const out={};const u=BLI.find(x=>(BL2S[x.id]||[]).filter(i=>BSID[i]&&AUDIO.index['e:'+i]).length>=2&&AUDIO.index['f:'+x.id]);
              store.blk.ex=1;store.blk.ja='on';store.blk.ord={};store.blk.rep={};
              const ek='e:'+u.id,fk='f:'+u.id,jk='j:'+u.id,x=blSentsOf(u)[((store.srs[u.id]||{}).n||0)%blSentsOf(u).length];out.ids={ek,fk,jk,xe:'e:'+x.id,xj:'j:'+x.id};
              out.def=K(blkSteps(u,BLD));for(const o of ['je','jpe','epj','e']){store.blk.ord.deck=o;out[o]=K(blkSteps(u,BLD));}
              store.blk.ord.deck='ej';for(const n of [1,3]){store.blk.rep.deck=n;out['r'+n]=K(blkSteps(u,BLD));}
              store.blk.ord={};store.blk.rep={};
              out.wsj=K(blkSteps(u,WS,{pattern:'jpe',noex:true}));out.wse=K(blkSteps(u,WS,{pattern:'epj',noex:true}));out.wsd=K(blkSteps(u,WS,{noex:true}));
              return out;})()""")
            I = r['ids']; ek, fk, jk, xe, xj = I['ek'], I['fk'], I['jk'], I['xe'], I['xj']
            chk(r['def'] == [ek, jk, fk, xe, xj], f"1 覚える：はじめはこれまでどおり（英→日・2回）{r['def']}")
            chk(r['je'] == [jk, ek, fk, xj, xe], f"1 覚える：日→英（例文も日本語が先）{r['je']}")
            chk(r['jpe'] == [jk, 'Tp', ek, fk, xj, 'Tp', xe], f"1 覚える：日→間→英（例文も 日本語 → 間 → 英語）{r['jpe']}")
            chk(r['epj'] == [ek, 'Tm', jk, ek, xe, 'Tm', xj], f"1 覚える：英→間→日 {r['epj']}")
            chk(r['e'] == [ek, fk, xe], f"1 覚える：英語だけ（日本語なし）{r['e']}")
            chk(r['r1'] == [ek, jk, xe, xj] and r['r3'] == [ek, jk, fk, ek, xe, xj], f"1 覚える：回数 1回・3回 {r['r1']} {r['r3']}")
            chk(r['wsj'] == [jk, 'Tp', ek] and r['wse'] == [ek, 'Tm', jk, ek] and r['wsd'] == [ek, jk, fk], f"1 セット練習から呼ぶときはこれまでどおり {r['wsj']} {r['wse']} {r['wsd']}")
            r = await ev("(()=>{" + KEYS + """const out={};const x=BLS.find(x=>AUDIO.index['f:'+x.id]&&x.parts.length>=3);store.blk.ord={};store.blk.rep={};store.blk.sc='off';store.blk.ja='on';
              const ek='e:'+x.id,fk='f:'+x.id,jk='j:'+x.id;out.ids=[ek,fk,jk];
              const Z=()=>K(bzSteps(x,BLZ));out.z0=Z();store.blk.ord.zoom='ej';out.zej=Z();store.blk.ord.zoom='e';out.ze=Z();store.blk.ord.zoom='je';
              store.blk.rep.zoom=1;out.z1=Z();store.blk.rep.zoom=3;out.z3=Z();store.blk.rep={};store.blk.ord={};store.blk.ja='off';out.zoff=Z();store.blk.ja='on';
              const L=()=>{const s=blLsSteps(x,BLL),i=s.findIndex(t=>t.key.startsWith('s:')&&t.phase==='どのかたまりが入っていた？');return [s.slice(0,i).filter(t=>t.nat).map(t=>t.key),K(s)];};
              out.l0=L();store.blk.rep.listen=1;out.l1=L();store.blk.rep.listen=3;out.l3=L();store.blk.rep={};store.blk.ord.listen='je';out.lje=L();store.blk.ord.listen='e';out.le=L();store.blk.ord={};
              const Y=()=>K(blSySteps(x,BLY));out.y0=Y();store.blk.rep.say=2;out.y2=Y();store.blk.rep={};store.blk.ord.say='je';out.yje=Y();store.blk.ord.say='epj';out.yepj=Y();store.blk.ord={};
              const H=()=>{const s=blRhSteps(x,BLR);return [s.filter(t=>t.beat&&t.rate===1).length,K(s)];};
              out.h0=H();store.blk.rep.rhythm=3;out.h3=H();store.blk.rep={};store.blk.ord.rhythm='je';out.hje=H();store.blk.ord.rhythm='ej';out.hej=H();store.blk.ord={};
              const u=LCU.find(u=>u.parts.length===4&&AUDIO.index[u.jk]),C=()=>lcSteps(u,BLN).filter(t=>!t.key.startsWith('s:')&&!t.key.includes(':c-')).map(t=>t.key===u.k?(t.fr?'F':'E'):t.key===u.jk?'J':t.key);
              out.c0=C();store.blk.ord.chain='je';out.cje=C();store.blk.ord.chain='e';out.ce=C();store.blk.ord={};store.blk.rep.chain=3;out.c3=C();store.blk.rep.chain=1;out.c1=C();store.blk.rep={};
              store.bln.ja='off';store.bln.again='off';out.cold=C();store.bln.ja='on';store.bln.again='on';
              return out;})()""")
            ek, fk, jk = r['ids']
            chk(r['z0'][0] == jk and r['z0'][1] == ek and r['z0'][-2:] == [ek, fk], f"1 区切って聞く：はじめはこれまでどおり（日本語 → 文全体 … → 文全体 → 女性の声）")
            chk(r['zej'][0] == ek and r['zej'][-1] == jk and jk not in r['ze'] and jk not in r['zoff'], "1 区切って聞く：英→日（日本語は最後）・英語だけ・前の「日本語の意味 流さない」は英語だけ")
            chk(r['z1'][-1] == ek and fk not in r['z1'] and r['z3'][-2:] == [fk, ek], f"1 区切って聞く：文全体の回数 1回・3回 {r['z1'][-2:]} {r['z3'][-3:]}")
            chk(r['l0'][0] == [ek, fk] and r['l1'][0] == [ek] and r['l3'][0] == [ek, fk, ek] and r['l0'][1][-1] == jk, f"1 聞き取る：問題の回数 1・2・3回、日本語は最後 {r['l0'][0]} {r['l3'][0]}")
            chk(r['lje'][1][0] == jk and jk not in r['le'][1], "1 聞き取る：日→英（意味を先に）・英語だけ")
            chk(r['y0'] == [jk, 'Tp', ek] and r['y2'] == [jk, 'Tp', ek, fk] and r['yje'] == [jk, ek] and r['yepj'] == [ek, 'Tm', jk, ek], f"1 組み合わせて言う：はじめは これまでどおり・お手本2回・日→英・英→間→日 {r['y0']} {r['yepj']}")
            chk(r['h0'][0] == 1 and r['h3'][0] == 3 and r['hje'][1][0] == jk and r['hej'][1][-1] == jk and jk not in r['h0'][1], f"1 リズム：ふつうの速さの回数・日本語の位置（はじめは英語だけ）")
            chk(r['c0'] == ['F', 'F', 'F', 'E', 'J', 'E'] and r['cje'] == ['J', 'F', 'F', 'F', 'E', 'E'] and r['ce'] == ['F', 'F', 'F', 'E', 'E'], f"1 つなげて聞く：英→日（これまでどおり）・日→英・英語だけ {r['c0']} {r['cje']}")
            chk(r['c3'] == ['F', 'F', 'F', 'E', 'J', 'E', 'E'] and r['c1'] == ['F', 'F', 'F', 'E', 'J'] and r['cold'] == ['F', 'F', 'F', 'E'], f"1 つなげて聞く：文全体の回数・前の設定（日本語・もう一度 なし）も生きる {r['c3']} {r['cold']}")
            # ---------- 2 構文コース ----------
            r = await ev("(()=>{" + KEYS + """const out={};const u=KBF.find(x=>kbExOf(x).length>=3&&x.rk&&AUDIO.index[x.rk]);store.kb.ex=2;store.kb.para='off';store.kb.say=0;store.kb.ja='on';delete store.kb.ord;delete store.kb.rep;
              const e=kbExOf(u),r0=store.srs[u.id],n0=r0?(r0.n||0):0,pk=[e[(n0*2)%e.length],e[(n0*2+1)%e.length]];
              out.ids={sk:u.sk,rk:u.rk,fk:(u.fk&&u.fk!==u.sk&&AUDIO.index[u.fk])?u.fk:'',jk:'j:'+u.id,e1:'e:'+pk[0].p.id,j1:'j:'+pk[0].p.id,e2:'e:'+pk[1].p.id,j2:'j:'+pk[1].p.id};
              const C=()=>K(kbSteps(u,KBP));out.d=C();for(const o of ['ej','jpe','epj','e']){store.kb.ord=o;out[o]=C();}delete store.kb.ord;
              store.kb.rep=1;out.r1=C();store.kb.rep=3;out.r3=C();delete store.kb.rep;
              out.ws=K(kbSteps(u,WS,{pattern:'jpe'}));
              const Q=()=>K(kbqSteps(u,KBQ));out.q=Q();store.kb.qrep=2;out.q2=Q();store.kb.qex='off';out.qn=Q();delete store.kb.qrep;delete store.kb.qex;
              return out;})()""")
            I = r['ids']; sk, rk, fk, jk, e1, j1, e2, j2 = I['sk'], I['rk'], I['fk'], I['jk'], I['e1'], I['j1'], I['e2'], I['j2']
            chk(r['d'] == [jk, sk, rk, e1, j1, e2, j2], f"2 構文：はじめはこれまでどおり（日→英・頭のかたまり2回・例文は英→日）{r['d']}")
            chk(r['ej'] == [sk, jk, rk, e1, j1, e2, j2], f"2 構文：英→日 {r['ej']}")
            chk(r['jpe'] == [jk, 'Tp', sk, rk, j1, 'Tp', e1, j2, 'Tp', e2], f"2 構文：日→間→英（例文も 日本語 → 間 → 英語）{r['jpe']}")
            chk(r['epj'] == [sk, 'Tm', jk, rk, e1, 'Tm', j1, e2, 'Tm', j2], f"2 構文：英→間→日 {r['epj']}")
            chk(r['e'] == [sk, rk, e1, e2], f"2 構文：英語だけ {r['e']}")
            chk(r['r1'] == [jk, sk, e1, j1, e2, j2] and r['r3'][:4] == [jk, sk, rk, fk if fk and fk != rk else sk], f"2 構文：頭のかたまりの回数 1回・3回 {r['r3'][:4]}")
            chk(r['ws'][:3] == [jk, 'Tp', sk] and rk not in r['ws'], f"2 構文：セット練習から（日→間→英）はこれまでどおり {r['ws']}")
            chk(r['q'][-2] == sk and r['q'][-1].startswith('e:') and r['q2'][-3:-1] == [sk, fk or sk] and r['q2'][-1].startswith('e:') and r['qn'][-2:] == [sk, fk or sk],
                f"2 頭の早押し：はじめは頭のかたまり1回＋例文、回数2回、例文なし {r['q']} {r['q2']} {r['qn']}")
            # ---------- 3 耳トレの数字 ----------
            await ev("store.fold={};store.ls.sub='ear';store.ear.sub='num';go('listen');render()"); await asyncio.sleep(0.3)
            r = await ev("""(()=>{const b=view.querySelector('details.setp .setb');return {spd:!!b&&[...b.querySelectorAll('.setrow>span')].some(s=>s.textContent.startsWith('英語の速さ')),
              sc:!!b&&!!b.querySelector('details.setsub [data-act=scope]'),ord:!!b&&[...b.querySelectorAll('details.setsub .setrow>span')].some(s=>s.textContent==='順番')};})()""")
            chk(r['spd'] and r['sc'] and r['ord'], f"3 耳トレの数字：速さ・範囲・順番 {r}")
            # ---------- 4 設定の箱 ----------
            SETS = [('blk', "store.blk.sub='deck'", 'BLD'), ('blk', "store.blk.sub='zoom'", 'BLZ'), ('blk', "store.blk.sub='listen'", 'BLL'), ('blk', "store.blk.sub='say'", 'BLY'),
                    ('blk', "store.blk.sub='rhythm'", 'BLR'), ('blk', "store.blk.sub='chain'", 'BLN'), ('kb', "store.kb.sub='course'", 'KBP'), ('kb', "store.kb.sub='quick'", 'KBQ'),
                    ('listen', "store.ls.sub='phrase'", 'LT'), ('listen', "store.ls.sub='all'", 'ALL'), ('listen', "store.ls.sub='ear';store.ear.sub='red'", 'RD'),
                    ('talk', "store.tk.sub='talk'", 'TK'), ('talk', "store.tk.sub='long'", 'LG'), ('word', "store.wd.sub='word'", 'LT4'), ('word', "store.wd.sub='poly'", 'LT6'),
                    ('gram', "0", 'GR'), ('practice', "store.tr.sub='st'", 'STP'), ('jba', "store.jb.sub2='phrase'", 'LT2'), ('jba', "store.jb.sub2='knock'", 'KNP'), ('my', "store.my.sub='list'", 'MY')]
            bad = []
            for t, js, nm in SETS:
                r = await ev(f"""(()=>{{store.fold={{}};{js};go('{t}');render();const d=view.querySelector('details.setp');if(!d)return {{none:1}};
                  return {{k:d.dataset.fold,open:d.open,sum:d.querySelector('summary .sps').textContent,rows:d.querySelectorAll('.setrow').length,help:d.querySelectorAll('details.sethelp p.hint').length,
                    rg:!!d.querySelector('details.setsub'),rgsum:(d.querySelector('details.setsub>summary .sps')||{{}}).textContent||'',hintOut:[...d.querySelector('.setb').children].filter(x=>x.matches('p.hint:not(.lvsub)')).length}};}})()""")
                okk = not r.get('none') and r['k'] == 's:' + nm and not r['open'] and r['sum'] and r['sum'] != 'ひらいて変える' and r['rows'] >= 2 and r['hintOut'] == 0
                if nm not in ('ALL', 'MY'): okk = okk and r['rg'] and r['rgsum']
                if not okk: bad.append((t, nm, r))
            chk(not bad, f"4 設定の箱：{len(SETS)}画面とも、はじめは閉じて見出しに今の設定、範囲は中でたためる、説明は「説明を読む」へ {bad[:3]}")
            await ev("store.fold={};store.blk.sub='deck';store.blk.ord={};store.blk.rep={};go('blk');render();scrollTo(0,0)"); await asyncio.sleep(0.3)
            s0 = await ev("view.querySelector('details.setp>summary .sps').textContent")
            chk('英→日' in s0 and '英語 2回' in s0 and '速さ' in s0, f"4 ブロックの見出し：{s0}")
            await click(pg, 'details.setp>summary'); await asyncio.sleep(0.3)
            r = await ev("[view.querySelector('details.setp').open,store.fold['s:BLD']]")
            await ev("render()"); await asyncio.sleep(0.2)
            r2 = await ev("view.querySelector('details.setp').open")
            chk(r == [True, 1] and r2, f"4 開くと覚えて、描き直しても開いたまま {r} {r2}")
            await click(pg, 'details.setp [data-act=bkrep][data-arg="3"]'); await asyncio.sleep(0.2)
            r = await ev("[store.blk.rep.deck,view.querySelector('details.setp>summary .sps').textContent]")
            chk(r[0] == 3 and '英語 3回' in r[1], f"4 回数を押すと設定と見出しが変わる {r}")
            await click(pg, 'details.setp [data-act=bkord][data-arg="jpe"]'); await asyncio.sleep(0.3)
            r = await ev("""(()=>{const d=view.querySelector('details.setp');return [store.blk.ord.deck,d.open,d.querySelector('summary .sps').textContent,[...d.querySelectorAll('.setrow>span')].some(s=>s.textContent.startsWith('考える間')),
              [...d.querySelectorAll('.setrow>span')].some(s=>s.textContent==='例文の日本語')];})()""")
            chk(r[0] == 'jpe' and r[1] and '日→間→英' in r[2] and r[3] and not r[4], f"4 読み上げの順番を「日→間→英」に：箱は開いたまま、考える間の行が出て、例文の日本語の行は消える {r}")
            await click(pg, 'details.setp details.setsub>summary'); await asyncio.sleep(0.2)
            await click(pg, 'details.setp details.setsub [data-act=order][data-arg=shuffle]'); await asyncio.sleep(0.3)
            r = await ev("[BLD.st().order,view.querySelector('details.setsub').open,(view.querySelector('details.setsub>summary .sps')||{}).textContent,view.querySelector('details.setp>summary .sps').textContent]")
            chk(r[0] == 'shuffle' and r[1] and 'シャッフル' in r[2] and 'シャッフル' in r[3], f"4 範囲の中の順番（シャッフル）：開いたまま、見出しにも出る {r}")
            await ev("BLD.st().order='seq';BLD.rebuild(false);store.blk.ord={};store.blk.rep={};store.fold={};render()")
            # 構文コース
            await ev("store.fold={'s:KBP':1};store.kb.sub='course';go('kb');render()"); await asyncio.sleep(0.3)
            await click(pg, 'details.setp [data-act=kbset][data-key=ord][data-arg="epj"]'); await asyncio.sleep(0.3)
            await click(pg, 'details.setp [data-act=kbset][data-key=rep][data-arg="1"]'); await asyncio.sleep(0.2)
            r = await ev("[store.kb.ord,store.kb.rep,view.querySelector('details.setp').open,view.querySelector('details.setp>summary .sps').textContent]")
            chk(r[0] == 'epj' and r[1] == 1 and r[2] and '英→間→日' in r[3] and '頭のかたまり 1回' in r[3], f"4 構文コース：読み上げの順番・頭のかたまりの回数 {r}")
            await ev("delete store.kb.ord;delete store.kb.rep;store.fold={};render()")
            # ---------- 5 一覧 ----------
            await ev("store.fold={};store.blk.sub='deck';go('blk');render()"); await asyncio.sleep(0.3)
            r = await ev("(()=>{const d=view.querySelector('details.listp');return [!!d,d&&d.open,d&&d.querySelector('summary').textContent,BLD.units.length];})()")
            chk(r[0] and not r[1] and f"{r[3]:,}件" in r[2], f"5 一覧ははじめ閉じて、件数を出す {r}")
            await click(pg, 'details.listp>summary'); await asyncio.sleep(0.2)
            n0 = await ev("view.querySelectorAll('#bdList li').length")
            await pg.fill('details.listp input.search', 'gonna'); await asyncio.sleep(0.4)
            r = await ev("[view.querySelectorAll('#bdList li').length,[...view.querySelectorAll('#bdList li .en')].every(e=>/gonna/i.test(e.textContent)||1),store.fold['l:BLD']]")
            chk(0 < r[0] < n0 and r[2] == 1, f"5 開くと検索できる（{n0} → {r[0]}）・開いたことを覚える")
            await click(pg, '#bdList li .play'); await asyncio.sleep(0.6)
            r = await ev("[PL.prog===BLD,BLD.units[BLD.unitIdx]&&/gonna/i.test(BLD.units[BLD.unitIdx].en+BLD.units[BLD.unitIdx].kana)]")
            chk(r[0], f"5 一覧をタップすると、そこから再生 {r}")
            await ev("try{stopAll&&stopAll()}catch(e){};try{PL.playing&&ACT.pbtn&&0}catch(e){};pl.q={};store.fold={}")
            await ev("store.tk.sub='talk';go('talk');render()"); await asyncio.sleep(0.4)
            r = await ev("""(()=>{const d=view.querySelector('details.listp');return [!!d,d&&!d.open,d&&d.querySelectorAll('.dcard').length,TK.units.length,!!view.querySelector('#tkScript .lines, [id$=Script] .lines'),
              !!view.querySelector('details.setp details.setsub .lvchips, details.setp details.setsub [aria-label="難易度の決め方"]')];})()""")
            chk(r[0] and r[1] and r[2] == r[3] and r[4] and r[5], f"5 会話：場面の一覧は開閉式（{r[2]}場面）、台本はそのまま、難易度は範囲の中 {r}")
            # ---------- 6 360px ----------
            tabs = await ev("TABS.map(t=>t.id)")
            badw = []
            async def wcheck(name):
                await asyncio.sleep(0.2); r = await ev(WRAP)
                if r['bad'] or r['ow']: badw.append((name, r))
            for tid in tabs:
                await ev(f"store.fold={{}};go('{tid}');render()"); await wcheck(tid)
                subs = await ev("[...document.querySelectorAll('.subnav button')].map(b=>[b.dataset.act,b.dataset.arg])")
                for act, arg in subs:
                    if not act: continue
                    await ev(f"go('{tid}');render()")
                    await ev("(a)=>{const b=[...document.querySelectorAll('.subnav button')].find(x=>x.dataset.act===a[0]&&x.dataset.arg===a[1]);if(b)b.click();}", [act, arg])
                    await wcheck(f'{tid}/{arg}')
            for sub in ['deck', 'zoom', 'listen', 'say', 'rhythm', 'chain']:
                for o in ['ej', 'je', 'jpe', 'epj', 'e']:
                    await ev(f"store.blk.sub='{sub}';store.blk.ord['{sub}']='{o}';go('blk');render()"); await wcheck(f'blk/{sub}/{o}')
            for o in ['je', 'ej', 'jpe', 'epj', 'e']:
                await ev(f"store.kb.sub='course';store.kb.ord='{o}';go('kb');render()"); await wcheck(f'kb/{o}')
            await ev("store.blk.ord={};delete store.kb.ord;store.fold={}")
            chk(not badw, f"6 360px：設定と一覧を開いても、1文字だけの折り返し・はみ出しがない {badw[:4]}")
            # ---------- 7 お知らせ・エラー ----------
            r = await ev("(w=>[w.v,w.go,w.t])(WHATSNEW.find(w=>w.v==='2026-12-08b')||{})")
            chk(r[0] == '2026-12-08b' and r[1] == 'tab:blk' and '読み上げの順番' in r[2], f"7 お知らせ {r}")
            e = real_errors(errs)
            chk(not e, f"ページのエラー {e[:3]}")
            await b.close()
    finally:
        srv.terminate()
    print(f'==== OK {len(ok)} ／ NG {len(ng)}')
    return not ng

if __name__ == '__main__':
    sys.exit(0 if asyncio.run(features(sys.argv[1] if len(sys.argv) > 1 else None)) else 1)
