"""2026-12-06a を、ヘッドレスのブラウザで確かめる
  python3 dev/test/features_1206a.py [index.html]   （index はひとつのファイルの形でも、公開する形でもよい）
1 ブロック（音のかたまり）：タブ・5つの練習（覚える・区切って聞く・聞き取る・組み合わせて言う・リズム）・ボードのかたまりの色・セット練習の新しいもの／仕上げ
2 流し方の型（だんだん速く・4回で聞く・2回→例文・場面→英語2回）と場面のひとこと
3 カラオケ表示（いま読んでいる語に色）・4 リズムの音（拍）
5 文の頭の弱い音（聞き分け）・6 音の変化の新しい種類・8 音の変化の印と説明のシート
11・12 新しい型とつなぎ・反応、13 差し替えノック、14 くだけた⇔ていねい、15 まぎらわしい表現、18 1文を広げる
23 キーワードを拾う（クイズ）、28 今日の長さ（3・15・25分＋休けい）、29 寝る前のふり返り・朝の確認"""
import asyncio, sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pwh import site_for, serve, open_page, real_errors
from playwright.async_api import async_playwright
ng = []; ok = []
def chk(c, m):
    (ok if c else ng).append(m); print(('OK ' if c else 'NG ') + m)

async def features(index):
    site = site_for(index); srv = serve(site, 9361)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
            ctx, pg, errs = await open_page(b, 9361, vp=(390, 844))
            ev = pg.evaluate
            # ---------- 1 ブロック ----------
            r = await ev("""(()=>{const miss=[];BLI.forEach(u=>{for(const k of ['e:'+u.id,'j:'+u.id])if(!AUDIO.index[k])miss.push(k);});
              BLS.forEach(s=>{for(const k of ['e:'+s.id,'j:'+s.id])if(!AUDIO.index[k])miss.push(k);s.parts.forEach(p=>{if(p.k&&!AUDIO.index[p.k])miss.push(p.k);});});
              const linked=BLI.filter(u=>(BL2S[u.id]||[]).length).length,parts=BLS.reduce((a,s)=>a+s.parts.length,0),pk=BLS.reduce((a,s)=>a+s.parts.filter(p=>p.k).length,0);
              return {i:BLI.length,s:BLS.length,c:BLC.length,miss:miss.slice(0,5),nmiss:miss.length,linked,parts,pk,tab:TABS.some(t=>t.id==='blk')};})()""")
            print('   ', r)
            chk(r['i'] >= 150 and r['s'] >= 200 and r['c'] == 7 and r['tab'], f"1 ブロック {r['i']}個・組み合わせた文 {r['s']}本・7分類・タブ")
            chk(r['nmiss'] == 0 and r['linked'] >= r['i'] * 0.95 and r['pk'] >= r['parts'] * 0.97, f"1 音声がそろっている（かたまり・文・区切ったかたまり {r['pk']}/{r['parts']}）・例文のあるかたまり {r['linked']}")
            r = await ev("""(()=>{go('blk');const out={};for(const [k,n,P] of BLSUB){store.blk.sub=k;render();out[k]=[!!document.getElementById(P.pfx+'En'),document.querySelectorAll('[data-act=bksub]').length,P.units.length];}store.blk.sub='deck';render();return out;})()""")
            # 12/07b に「つなげて聞く」を足して6つ（ボタンの数は BLSUB の数）
            chk(all(v[0] and v[1] == len(r) and v[2] > 0 for v in r.values()) and len(r) >= 5, f'1 ブロックの画面：練習それぞれにボード・一覧 {r}')
            r = await ev("""(()=>{const u=BLI.find(x=>(BL2S[x.id]||[]).length>=2);store.blk.ex=2;const s=blkSteps(u,BLD),k=s.map(x=>x.key).filter(x=>!x.startsWith('s:')&&!x.startsWith('j:c-'));
              const x=BLS.find(y=>y.parts.length>=3&&y.big.length&&AUDIO.index['e:'+y.id+'-g0']),z=bzSteps(x,BLZ),zk=z.map(q=>q.key).filter(q=>!q.startsWith('s:'));
              const l=blLsSteps(x,BLL),y=blSySteps(x,BLY),rh=blRhSteps(x,BLR);
              return {u:u.id,k,x:x.id,zk,parts:x.parts.map(p=>p.k),mim:z.filter(q=>q.mim).length,mask:l.filter(q=>q.dv&&q.dv.mask).length,ans:l.filter(q=>/^答え/.test(q.phase||'')).length,
                th:y.filter(q=>q.think==='p').length,hint:(y.find(q=>q.dv&&q.dv.note)||{dv:{}}).dv.note||'',rate:rh.filter(q=>q.rate).map(q=>q.rate),beat:rh.filter(q=>q.beat||q.beatS).length};})()""")
            print('   ', r['k'], r['zk'])
            chk(r['k'][:3] == ['e:' + r['u'], 'j:' + r['u'], 'f:' + r['u']] and sum(1 for k in r['k'] if k.startswith('e:bs-')) == 2, '1 覚える：かたまり → 意味 → 女性の声 → そのかたまりの入った例文2つ')
            chk(all(p in r['zk'] for p in r['parts'] if p) and f"e:{r['x']}-g0" in r['zk'] and r['zk'].count('e:' + r['x']) >= 2 and r['mim'] >= len(r['parts']) + 1, '1 区切って聞く：文全体 → かたまりごと（まねする間）→ 大きなかたまり → 文全体')
            chk(r['mask'] >= 3 and r['ans'] >= 2, f"1 聞き取る：問題のあいだは伏せる・答えはかたまりごと {r['mask']}・{r['ans']}")
            chk(r['th'] == 1 and r['hint'].startswith('ヒント：'), f"1 組み合わせて言う：考える間（次へ＝言えた）・ヒント {r['hint']}")
            chk(r['rate'][:2] == [0.8, 1] and r['beat'] == 3, f"1 リズム：ゆっくり（0.8）→ ふつう、拍つき2回＋拍だけ1回 {r['rate']}")
            # ボード：区切って聞くを流し、かたまりの色
            await ev("""(()=>{store.blk.sub='zoom';render();const P=BLZ;P.unitIdx=Math.max(0,P.units.findIndex(x=>x.parts.length>=3));startProg(P);})()""")
            await pg.wait_for_timeout(5500)
            r = await ev("""(()=>{const e=document.getElementById('bzEn');return {n:e.querySelectorAll('.bkp').length,cur:e.querySelectorAll('.bkp.cur').length,sep:e.querySelectorAll('.bksep').length,ph:BLZ.phase,t:e.textContent};})()""")
            chk(r['n'] >= 3 and r['sep'] == r['n'] - 1, f"1 ボード：文をかたまりに区切って表示 {r}")
            for _ in range(20):
                r = await ev("""(()=>{const e=document.getElementById('bzEn');return {cur:e.querySelectorAll('.bkp.cur').length,ph:BLZ.phase};})()""")
                if r['cur'] == 1: break
                await pg.wait_for_timeout(700)
            chk(r['cur'] == 1, f"1 いま流れているかたまりに色 {r}")
            await ev("pausePL()")
            r = await ev("""(()=>{store.wset.blk='on';store.wset.fin={talk:false,rsp:false,ear:false,fit:false,blk:true};store.wset.mins=10;store.wset.n=0;store.wset.theme='0';wsBuild(1);
              const it=store.wset.items,nw=it.filter(x=>x.sec==='nw'&&x.id).map(x=>x.id),fin=it.filter(x=>x.sec==='fin').map(x=>x.id),ann=it.filter(x=>x.k==='a').map(x=>x.sec);
              const bk=nw.find(id=>BLID[id]);const s=bk?WS.build(WS.units.find(u=>u.id===bk&&u.sec==='nw')):[];const ck=bk?WS.build(WS.units.find(u=>u.id===bk&&u.sec==='ck')):[];
              return {nw,fin,ann,bkSteps:s.filter(x=>x.mim).length,ck:ck.filter(x=>x.think==='p').length,blk0:store.wset.blk0};})()""")
            print('   ', r)
            chk(any(x.startswith('bk-') for x in r['nw']) and r['bkSteps'] >= 2 and r['ck'] == 1, f"1 セット練習：新しく覚えるにブロック（まねする間・確認は日→間→英） {[x for x in r['nw'] if x.startswith('bk-')]}")
            chk('fblk' in r['ann'] and any(x.startswith('bs-') for x in r['fin']), f"1 セット練習の仕上げ「ブロック」 {r['fin']}")
            # ---------- 2 流し方の型 ----------
            r = await ev("""(()=>{const p=DS.base.phrases[3],w=DS.word.phrases.find(x=>x.ex&&AUDIO.index['e:'+x.id+'x']),q=DS.jba.phrases.find(x=>x.sc&&AUDIO.index['j:'+x.id+'sc']);
              const L=store.lt,o0=JSON.stringify(L);L.rep=1;L.gap=0;L.scene='off';
              L.pattern='slow';const a=phraseSteps(p,'x').filter(x=>x.lang==='en').map(x=>[x.rate,stepRate(x)]);
              L.pattern='kend';const kd=phraseSteps(p,'x').filter(x=>x.lang==='en').map(x=>[x.rate,!!x.hideEn]);
              L.pattern='wjx';const wj=phraseSteps(w,'x').map(x=>x.key).filter(x=>!x.startsWith('s:'));
              L.pattern='scene';const sc=phraseSteps(q,'x').map(x=>x.key).filter(x=>!x.startsWith('s:'));
              L.pattern='je';L.scene='on';const s2=phraseSteps(q,'x').map(x=>x.key)[0];
              Object.assign(store.lt,JSON.parse(o0));return {a,kd,wj,w:w.id,sc,q:q.id,s2,pat:PATTERNS.map(x=>x[0])};})()""")
            print('   ', r)
            chk([x[0] for x in r['a']] == [0.5, 0.75, 1] and [x[1] for x in r['a']] == [0.5, 0.75, 1], f"2 だんだん速く：0.5 → 0.75 → 1.0 {r['a']}")
            chk(r['kd'] == [[1, True], [1, True], [0.75, True], [1, False]], f"2 4回で聞く：ふつう2回 → ゆっくり（ここまで英語をぼかす）→ ふつうで答え合わせ {r['kd']}")
            chk(r['wj'][:4] == ['e:' + r['w'], 'e:' + r['w'], 'j:' + r['w'] + 'x', 'e:' + r['w'] + 'x'], f"2 2回→例文：英語2回 → 例文の訳 → 例文 {r['wj']}")
            chk(r['sc'][0] == 'j:' + r['q'] + 'sc' and r['s2'] == 'j:' + r['q'] + 'sc' and all(x in r['pat'] for x in ('slow', 'kend', 'wjx', 'scene')), f"2・16 場面→英語2回・場面のひとこと {r['sc'][:3]}")
            # ---------- 3 カラオケ・4 リズム ----------
            r = await ev("""(()=>({n:Object.keys(DATA.wt||{}).length,ph:DS.base.phrases.filter(p=>DATA.wt['e:'+p.id]).length,bs:BLS.filter(s=>DATA.wt['e:'+s.id]).length,
              ok:Object.entries(DATA.wt).slice(0,400).every(([k,v])=>{const t=(textOfKey(k)||{}).en||(BSID[k.slice(2)]||{}).en||(BLID[k.slice(2)]||{}).en;const a=wtOf(k);return !t||(a&&(a.length===kgToks(t).length||kgCands({key:k}).some(x=>kgToks(x).length===a.length)));})}))()""")   # 12/07a から時刻の形が変わったので wtOf で読む
            chk(r['n'] > 5000 and r['ph'] > 2500 and r['bs'] > 200 and r['ok'], f"3 語ごとの時刻（フレーズ {r['ph']}・ブロックの文 {r['bs']}・語の数が英文と同じ）")
            await ev("""(()=>{store.settings.kara='on';store.lt.pattern='e';store.lt.rep=1;store.lt.scene='off';go('listen');store.ls.sub='phrase';render();const P=LT;P.unitIdx=P.units.findIndex(p=>DATA.wt['e:'+p.id]&&p.en.split(' ').length>=6);startProg(P);})()""")
            got = None
            for _ in range(25):
                await pg.wait_for_timeout(250)
                r = await ev("""(()=>{const e=document.getElementById('ltEn');const c=e.querySelector('.kgc');return c?[+c.dataset.i,e.querySelectorAll('.kgd').length]:null;})()""")
                if r and r[0] >= 2: got = r; break
            chk(bool(got), f'3 いま読んでいる語に色（カラオケ表示） {got}')
            await ev("pausePL()")
            r = await ev("""(()=>document.querySelectorAll('.kgc,.kgd').length)()""")
            chk(r == 0, '3 止めると色が消える')
            await ev("""(()=>{go('blk');store.blk.sub='rhythm';store.blk.beat='on';render();const P=BLR;P.unitIdx=0;startProg(P);})()""")
            n = 0
            for _ in range(30):
                await pg.wait_for_timeout(300)
                n = await ev("(KG.nodes||[]).length")
                if n: break
            chk(n >= 2, f'4 リズム：強く読む語に合わせて拍の音を鳴らす（{n}）')
            await ev("pausePL()")
            # ---------- 5・6 耳トレ ----------
            r = await ev("""(()=>{const u=MPS.filter(x=>x.cat==='mc-jab');const c=MCATS.find(x=>x.id==='mc-jab');const miss=u.flatMap(x=>[x.a,x.b].flatMap(y=>['e:'+y.hk,'f:'+y.hk,'j:'+y.k])).filter(k=>!AUDIO.index[k]);
              const rc=['rc-nt','rc-wy','rc-nm','rc-end','rc-silent','rc-cont'].map(id=>RED.filter(x=>x.cat===id).length);const s=mpSteps(u[0],MPP).map(x=>x.key);
              const rd=RED.filter(x=>x.cat==='rc-nt')[0],rs=redSteps(rd).map(x=>x.key);
              return {n:u.length,c:!!c&&c.seg.every(g=>g[0]==='p'||AUDIO.index[(g[0]==='en'?'e:':'j:')+g[1]]),miss:miss.length,rc,s:s.filter(k=>!k.startsWith('s:')).slice(0,6),rs:rs.filter(k=>!k.startsWith('s:')).length};})()""")
            print('   ', r)
            chk(r['n'] == 16 and r['c'] and r['miss'] == 0, f"5 聞き分け「文の頭の弱い音」{r['n']}組（I’ll go ／ I go など）")
            chk(all(x == 8 for x in r['rc']) and r['rs'] >= 8, f"6 音の変化の新しい種類 6つ×8 {r['rc']}")
            # ---------- 8 音の変化の印 ----------
            r = await ev("""(()=>{store.settings.rcmark='on';const d=document.createElement('div');d.innerHTML=enHTML('Pick it up. I want to go out tonight. Did you tell him? I use the internet. Let\\u2019s talk in person.');
              const J=[...d.querySelectorAll('.rj')].map(e=>e.dataset.rc),I=[...d.querySelectorAll('.rw')].map(e=>e.dataset.rc);return {J,I,t:d.textContent};})()""")
            print('   ', r)
            chk(all(k in r['J'] for k in ('link', 'flap', 'drop', 'you', 'h', 'nm', 'wy')) and 'nt' in r['I'] and r['t'].startswith('Pick it up.'), f"8 音の変化の印（つながる・ラ行・消える・you・h・n→m・w/y・nt） {r['J']} {r['I']}")
            r = await ev("""(()=>{go('listen');store.ls.sub='phrase';render();setHTML('ltEn',esc('Pick it up, please.'));document.getElementById('ltEn').click();const d=document.getElementById('rcDlg');
              const o=d.open,n=d.querySelectorAll('.rclist li').length,b=d.querySelector('[data-act=rcgo]');const arg=b&&b.dataset.arg;if(b)b.click();return {o,n,arg,closed:!d.open,tab,sub:store.ear.sub,scope:store.rd.scope};})()""")
            chk(r['o'] and r['n'] >= 1 and r['closed'] and r['sub'] == 'red' and r['scope'] == r['arg'], f'8 英文を押すと説明のシート → 耳トレの音の変化へ {r}')
            await ev("pausePL()")
            # ---------- 11・12・13 型で覚える ----------
            r = await ev("""(()=>{const ts=DATA.tsid,tsN=DS.jba.phrases.filter(p=>p.cat===ts).length,sc=DS.jba.phrases.filter(p=>p.sc).length;
              const miss=DS.jba.phrases.filter(p=>!AUDIO.index['e:'+p.id]||!AUDIO.index['j:'+p.id]).map(p=>p.id);
              go('jba');store.jb.sub2='phrase';render();const btn=!!document.querySelector('[data-act=jbtsu]');ACT.jbtsu();const st=LT2.st().scope;pausePL();
              store.jb.sub2='knock';render();const P=KNP,u=P.units[0],s=knSteps(u,P),ticks=s.filter(x=>x.key==='e:c-tick');
              return {cats:DS.jba.cats.length,ph:DS.jba.phrases.length,tsN,sc,miss:miss.length,btn,st:st===ts,ticks:ticks.length,th:ticks.filter(x=>x.think==='p').length,ans:s.filter(x=>x.ans).length,board:!!document.getElementById('knEn'),dp:driveProg()===KNP};})()""")
            print('   ', r)
            chk(r['cats'] >= 86 and r['ph'] >= 540 and r['miss'] == 0, f"11 型 {r['cats']}種類・{r['ph']}文（音声つき）")
            chk(r['tsN'] >= 30 and r['btn'] and r['st'], f"12 つなぎ・反応 {r['tsN']}（ボタンでその分類を流す）")
            chk(r['sc'] >= 500, f"16 型の文に場面 {r['sc']}")
            chk(r['ticks'] == 3 and r['th'] == 1 and r['ans'] == 1 and r['board'] and r['dp'], f"13 差し替えノック：日本語 → カウント3つ（次へ＝言えた）→ 英語 {r}")
            # ---------- 14・15・18 ----------
            r = await ev("""(()=>{const reg=PAR.filter(u=>u.cat==='pa-reg'),g=GRAM.filter(x=>x.cat==='gc-8');go('practice');store.tr.sub='pa';render();
              const chip=!!document.querySelector('[data-act=scope][data-arg=pa-reg]');const ps=paSteps(reg[0],PAP).length,gs=gramSteps(g[0]).length;
              store.tr.sub='gw';render();const gw=GROW.length,s=gwSteps(GROW[0],GWP),th=s.filter(x=>x.think).length,sum=s.filter(x=>/まとめ/.test(x.phase||'')).length;
              return {reg:reg.length,chip,ps,g:g.length,gs,gw,th,sum,board:!!document.getElementById('gwEn'),tp:trProg()===GWP};})()""")
            print('   ', r)
            chk(r['reg'] >= 25 and r['chip'] and r['ps'] > 10, f"14 くだけた⇔ていねい {r['reg']}（範囲のボタン）")
            chk(r['g'] >= 12 and r['gs'] > 10, f"15 文法「まぎらわしい表現と答え方」{r['g']}項目")
            chk(r['gw'] >= 20 and r['th'] == 5 and r['sum'] == 5 and r['board'] and r['tp'], f"18 1文を広げる {r['gw']}話題（5段・考える間・最後に通して）")
            # ---------- 23 キーワード ----------
            r = await ev("""(()=>{go('quiz');qz.run=null;qz.mode='kw';render();const lead=document.querySelector('.lead').textContent;startQuiz();const q=qz.run.items[0];
              const st=q.strong.slice();st.slice(0,Math.max(2,Math.ceil(st.length*0.6))).forEach(w=>ACT.kwtog(w));ACT.kwcheck();const sc=qz.run.score,chips=document.querySelectorAll('.kwc').length,ok=document.querySelectorAll('.kwc.ok').length;
              return {n:qz.run.items.length,st,opts:q.opts.length,sc,chips,ok,lead:lead.slice(0,20)};})()""")
            print('   ', r)
            chk(r['n'] == 10 and r['opts'] >= len(r['st']) + 3 and r['sc'] == 1 and r['chips'] == r['opts'] and r['ok'] >= 2, f"23 キーワードを拾う：強い語の6割を選ぶと合格 {r['st']}")
            await ev("(()=>{qz.run=null;})()")
            # ---------- 28 今日の長さ・29 寝る前と朝 ----------
            r = await ev("""(()=>{go('home');render();const b=document.querySelectorAll('[data-act=wsday]').length;ACT.wsday('25');pausePL();const it=store.wset.items,a=it.filter(x=>x.k==='a').map(x=>x.sec);
              const nsets=a.filter(x=>x==='go'||x==='nx').length;ACT.wsday('3');pausePL();const a3=store.wset.items.filter(x=>x.k==='a').map(x=>x.sec);
              return {b,last:a.slice(-2),nsets,n3:a3.filter(x=>x==='go'||x==='nx').length};})()""")
            print('   ', r)
            chk(r['b'] >= 3 and r['last'] == ['brk', 'end'] and r['nsets'] >= 2 and r['n3'] == 1, f"28 今日の長さ：しっかり25分（最後に休けい）・疲れた日3分 {r}")
            r = await ev("""(()=>{const k=dayKey(),y=shiftDay(k,-1),ids=DS.base.phrases.slice(40,46).map(p=>p.id);ids.slice(0,3).forEach(id=>{store.srs[id]=Object.assign(store.srs[id]||{},{b:1,f:k,n:1,d:k});});
              ids.slice(3).forEach(id=>{store.srs[id]=Object.assign(store.srs[id]||{},{b:2,f:y,n:1,d:k});});
              nmGo('night');pausePL();const a=store.wset.items,o=a[1]&&a[1].o;const r1=[a[0].sec,a.length,o&&o.pattern];nmGo('morn');pausePL();const b=store.wset.items;
              const row=(on,t)=>t;const rows=nmRows(row,(x,y2,t)=>t);return {r1,r2:[b[0].sec,b.length,b[1].o.pattern],night:store.nm.night===k,rows};})()""")
            print('   ', r)
            chk(r['r1'][0] == 'night' and r['r1'][1] >= 4 and r['r1'][2] == 'epj' and r['r2'][0] == 'morn' and r['r2'][2] == 'jpe' and r['night'], f"29 寝る前（今日のもの・英→間→日）・朝（きのうのもの・日→間→英） {r}")
            # ---------- ドライブモード・360px ----------
            r = await ev("""(()=>{go('blk');store.blk.sub='deck';render();DV.sig='';openDrive();dvUpdate();const t=document.getElementById('dvEn').textContent,l=document.getElementById('dvLabel').textContent;closeDrive();return [t,l];})()""")
            chk(bool(r[0]) and 'ブロック' in r[1], f'ドライブモード：ブロックの画面から {r}')
            await pg.set_viewport_size({'width': 360, 'height': 740})
            over = await ev("""(()=>{const out=[];const W=document.documentElement.clientWidth;for(const [t,f] of [['blk',()=>{store.blk.sub='zoom';}],['blk',()=>{store.blk.sub='rhythm';}],['jba',()=>{store.jb.sub2='knock';}],['practice',()=>{store.tr.sub='gw';}],['quiz',()=>{qz.run=null;qz.mode='kw';}],['home',()=>{}],['ws',()=>{}]]){f();go(t);render();
              if(document.documentElement.scrollWidth>W+1)out.push(t+':'+document.documentElement.scrollWidth);}return out;})()""")
            chk(not over, f'360px で横にはみ出さない {over}')
            e = real_errors(errs)
            chk(not e, f'エラーなし {e[:3]}')
            await b.close()
    finally:
        srv.terminate()
    print(f'\n==== OK {len(ok)} ／ NG {len(ng)}')
    for m in ng: print('NG:', m)

if __name__ == '__main__':
    idx = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(HERE), '..', 'index.html')
    asyncio.run(features(idx))
