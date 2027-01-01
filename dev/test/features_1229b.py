"""2026-12-29b（シャドーイング：判定が一目で・「次へ」で進む・間の時間・記録と分析・ファイルとメモ・単元を選ぶ）を確かめる
  python3 dev/test/features_1229b.py [index.html]
にせの SpeechSDK・にせのマイクは features_1229a と同じもの。
1 ふだんの学習に合算：練習の時間が今日の学習時間（store.log）と内わけ（store.shtm）に、1つ終えるごとに再生回数に
2 判定のあとは止まる：待っているあいだマイクは開いたまま、下の帯に「もう一度・次へ ›・止める」。次へで次の項目、もう一度で同じ項目
3 判定のあと 3秒：自動で次へ。「ここで止まる」で止まる
4 一目で：総合点 → 色つきの英文（語の数だけ）の順。判定が出ると、総合点が画面の上（ヘッダーの下）に来る。帯はメニューの上
5 間の時間：テンポ（12/31b から長さごと）の秒数で「ひと息」。長くすると、間をあけて話しても録音が切れない
6 記録：判定1回ずつ（log）・日ごと・語ごとの色の回数・音ごと。記録の画面のまとめ・グラフ・6つのタブ
7 苦手な語・苦手な音・文・単元・履歴：しぼり込み・並び・押して開く・そこから練習
8 ファイルとメモ：語を押して「黄のファイルに入れる」→ 色つきで入る。文も。メモを書くと保存（自動でファイルにも）。ファイルのタブから順に練習
9 単元を選ぶ：単元の一覧・名前でさがす・中身・その文から・この単元だけ・すべて・単元の最後で次の単元へ（くり返すも）
10 つづきの場所：ページを読み直しても、同じ項目から
11 記録を消す：確認してから、判定の記録を全部消す（ファイルとメモは残す）
12 360px：記録の画面・単元を選ぶ・帯ではみ出さない・ボタンの字が1文字で折り返さない
13 お知らせ・版・ページのエラー"""
import asyncio, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
from pwh import site_for, serve, open_page, real_errors
from features_1229a import FAKE, MIC, LONE, OPEN
from playwright.async_api import async_playwright
ng = []; ok = []
def chk(c, m):
    (ok if c else ng).append(m); print(('OK ' if c else 'NG ') + m)
SEGS = "window.__segs=[__mkseg(shCur().en.split(' ').map((t,i)=>__W(t.replace(/[.,!?]/g,''),[92,70,45,88][i%4],i%4===2?[{Phoneme:'θ',PronunciationAssessment:{AccuracyScore:30,NBestPhonemes:[{Phoneme:'s',Score:90}]}}]:[{Phoneme:'r',PronunciationAssessment:{AccuracyScore:85,NBestPhonemes:[]}}],(5+i*4)*1e6,3e6)),80)];"
WAITJ = "(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));for(let k=0;k<200;k++){await W(100);if(SH.waiting&&SH.res)break;}return {w:SH.waiting,res:!!SH.res};})()"
async def ready(pg):
    for _ in range(480):
        if await pg.evaluate("typeof A!=='undefined'&&A.ready&&typeof DS!=='undefined'&&!!DS.base"): break
        await asyncio.sleep(0.5)
    for _ in range(60):
        if await pg.evaluate("typeof ME!=='undefined'&&!!ME.state"): break
        await asyncio.sleep(0.5)
async def features(index):
    index = index or os.path.join(REPO, 'index.html')
    site = site_for(index); srv = serve(site, 9416)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
            ctx, pg, errs = await open_page(b, 9416, vp=(360, 760), ready=False)
            ev = pg.evaluate
            await ready(pg)
            await ev("A.saveStop=true;localStorage.setItem('ge-azkey','abcd-test-key-1234')")
            await ev(OPEN); await ev(FAKE); await ev(MIC)
            await ev("""(()=>{Object.assign(store.sh,{unit:'s',src:{base:1},lev:0,ord:'seq',sp:1,listen:0,mode:'rp',reps:1,judge:'last',line:80,retry:0,auto:'off',gap:1,qs:1,grace:3,en:'show',grp:''});
              store.pn.ask='never';Object.assign(store.pn,{hist:{},weak:{},phs:{},days:{},log:[],tot:0,file:{}});store.sh.i={};store.sh.at={};SH.pool=null;render();})()""")
            # ---------- 1・2・4 ----------
            r2 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));const k=dayKey(),l0=store.log[k]||0,s0=(store.shtm||{})[k]||0,p0=store.habit.playLog[k]||0;
              const i0=shIdx(),k0=shCur().k;""" + SEGS + """document.querySelector('#shCard [data-sh="go"]').click();
              for(let j=0;j<200;j++){await W(100);if(SH.waiting&&SH.res)break;}
              const bar=document.getElementById('shBar'),card=document.getElementById('shCard'),res=document.getElementById('shRes'),txt=card.querySelector('.shtext');
              const top=document.querySelector('.top').getBoundingClientRect().bottom,nav=document.querySelector('.nav').getBoundingClientRect().top;await W(700);
              const o={waiting:SH.waiting,running:SH.running,on:SH.on,tracks:window.__micStream.getTracks().map(t=>t.readyState),
                bar:!bar.hidden&&!!bar.querySelector('[data-sh="wnext"]')&&!!bar.querySelector('[data-sh="wagain"]')&&!!bar.querySelector('[data-sh="go"]'),
                barBottom:Math.round(bar.getBoundingClientRect().bottom),navTop:Math.round(nav),
                order:!!(res&&txt&&(res.compareDocumentPosition(txt)&Node.DOCUMENT_POSITION_FOLLOWING)),chips:txt.querySelectorAll('.shwd[data-i]').length,toks:pnRef(shCur().en).split(' ').filter(t=>shNorm(t)).length,
                score:!!res.querySelector('.shscore .shsc'),resTop:Math.round((document.getElementById('shStat')||res).getBoundingClientRect().top),hdr:Math.round(top),sct:Math.round((res.querySelector('.shscore')||res).getBoundingClientRect().top),
                log:Math.round(((store.log[k]||0)-l0)*10)/10,sh:Math.round((((store.shtm||{})[k]||0)-s0)*10)/10,play:(store.habit.playLog[k]||0)-p0,idx:shIdx(),k0};
              bar.querySelector('[data-sh="wnext"]').click();for(let j=0;j<30&&shIdx()===i0;j++)await W(100);o.moved=shIdx()===i0+1;o.k1=shCur().k;
              for(let j=0;j<200;j++){await W(100);if(SH.waiting&&SH.res&&SH.item&&SH.item.k===o.k1)break;}
              o.second=SH.waiting&&SH.item.k===o.k1;const n0=store.pn.tot;document.querySelector('#shBar [data-sh="wagain"]').click();
              for(let j=0;j<200;j++){await W(100);if(store.pn.tot>n0&&SH.waiting)break;}o.again=shCur().k===o.k1&&store.pn.tot===n0+1;
              document.querySelector('#shBar [data-sh="go"]').click();await W(200);o.stopped=!SH.running&&!SH.on&&(document.getElementById('shBar').hidden||!!document.querySelector('#shBar .shres'));return o;})()""")
            chk(r2['log'] > 0 and abs(r2['log'] - r2['sh']) < 0.05 and r2['play'] == 1, f"1 ふだんの学習に合算 学習時間 +{r2['log']}秒（内わけ +{r2['sh']}秒）・再生 +{r2['play']}")
            chk(r2['waiting'] and r2['running'] and r2['on'] and all(t == 'live' for t in r2['tracks']) and r2['bar'] and abs(r2['barBottom'] - r2['navTop']) <= 2 and r2['moved'] and r2['second'] and r2['again'] and r2['stopped'],
                f"2 判定のあとは止まる 待つ {r2['waiting']}・マイク {r2['tracks']}・帯 {r2['bar']}（下 {r2['barBottom']}／メニュー {r2['navTop']}）・次へ {r2['moved']}・もう一度 {r2['again']}・止める {r2['stopped']}")
            chk(r2['order'] and r2['chips'] == r2['toks'] and r2['chips'] > 1 and r2['score'] and (r2['hdr'] - 2 <= r2['resTop'] <= r2['hdr'] + 40 or r2['hdr'] - 2 <= r2['sct'] <= r2['hdr'] + 40),   # 12/31d：抑揚のグラフを入れるため、回数の帯はヘッダーの下へ入ってもよい（総合点は上に残る）
                f"4 一目で 総合点 → 色つきの英文 {r2['order']}・語 {r2['chips']}/{r2['toks']}・回数の帯の位置 {r2['resTop']}・総合点 {r2['sct']}（ヘッダーの下 {r2['hdr']}）")
            # ---------- 3 ----------
            r3 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));store.sh.auto=3;render();const i0=shIdx();""" + SEGS + """
              document.querySelector('#shCard [data-sh="go"]').click();for(let j=0;j<200;j++){await W(100);if(SH.cd)break;}
              const ph=SH.phase,hold=!!document.querySelector('#shBar [data-sh="hold"]');const t0=Date.now();for(let j=0;j<60&&shIdx()===i0;j++)await W(100);
              const o={ph,hold,auto:shIdx()===i0+1,ms:Date.now()-t0};
              for(let j=0;j<200;j++){await W(100);if(SH.cd)break;}document.querySelector('#shBar [data-sh="hold"]').click();const i1=shIdx();await W(4200);
              o.held=shIdx()===i1&&SH.waiting&&!!SH.waitRes;shStop();store.sh.auto='off';return o;})()""")
            chk(r3['hold'] and '秒後に次へ' in r3['ph'] and r3['auto'] and 1500 < r3['ms'] < 5000 and r3['held'], f"3 判定のあと3秒 {r3}")
            # ---------- 5 ----------
            r5 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));const o={};
              const run=async(qs)=>{Object.assign(store.sh,{mode:'rp',reps:2,judge:'last',ts:qs,tw:qs,tp:qs});render();""" + SEGS + """const ph=[];
                document.querySelector('#shCard [data-sh="go"]').click();for(let j=0;j<400;j++){await W(100);const p=SH.phase;if(p&&ph[ph.length-1]!==p)ph.push(p);if(SH.waiting&&SH.res)break;}
                const sec=SH.last?SH.last.f.length/SH.last.sr:0;shStop();return {ph,sec};};
              const a=await run(1),b=await run(3);return {breath:a.ph.some(x=>/ひと息（1秒）/.test(x)),s1:Math.round(a.sec*10)/10,s3:Math.round(b.sec*10)/10,rows:[...document.querySelectorAll('#view details.setp[data-fold="s:SH"] .setrow>span')].map(x=>x.textContent)};})()""")
            chk(r5['breath'] and r5['s3'] > r5['s1'] + 1.2 and all(n in r5['rows'] for n in ['単語・熟語', '文', '文章', '判定のあと']),
                f"5 間の時間 ひと息 {r5['breath']}・黙ったら止める 1秒→録音 {r5['s1']}秒／3秒→{r5['s3']}秒・設定の行 {[n for n in ['単語・熟語','文','文章','判定のあと'] if n in r5['rows']]}")
            # ---------- 6 ----------
            await ev("""(()=>{const P=shPool();const mk=(it,base,om)=>{const ws=pnRef(it.en).split(' ').filter(t=>shNorm(t)).map((t,i)=>{const s=Math.max(20,Math.min(99,base+((i*37)%40)-20));
                return {w:t.replace(/^[^A-Za-z0-9']+|[^A-Za-z0-9']+$/g,''),s:om&&i===1?null:s,e:om&&i===1?'Omission':'None',ph:[{p:'θ',s:s-20,nb:[{p:'s',s:80}]},{p:'æ',s:Math.min(99,s+10),nb:[]}],off:i*4e6,dur:3e6};});
                return {pron:base,acc:base,flu:base+3,comp:95,words:ws,mode:'ov'};};
              for(let j=0;j<30;j++)shRecord(P[j%12],mk(P[j%12],50+(j*7)%45,j%5===0),2);})()""")
            r6 = await ev("""(()=>{const P=store.pn,e=P.log[P.log.length-1],w=Object.values(P.weak).find(x=>x.r||x.y);ACT.mesub('rec');const v=document.getElementById('view');
              return {log:P.log.length,tot:P.tot,keys:Object.keys(e).sort().join(','),wcol:!!w&&(w.g||0)+(w.y||0)+(w.r||0)+(w.o||0)===w.n,ph:!!P.phs['θ']&&P.phs['θ'].r>0&&!!P.phs['θ'].alt.s,day:(P.days[dayKey()]||[])[0],
                tiles:v.querySelectorAll('.shtile').length,bars:v.querySelectorAll('.shchart .shbarf').length,dots:v.querySelectorAll('.shchart .shdot').length,
                tabs:[...v.querySelectorAll('.subnav.shrnav button')].map(b=>b.textContent.trim()),nav:[...v.querySelectorAll('.subnav.mesub button')].map(b=>b.textContent.trim())};})()""")
            chk(r6['log'] >= 36 and r6['tot'] == r6['log'] and r6['keys'] == 'a,c,f,k,m,s,sp,t,ty,u,w' and r6['wcol'] and r6['ph'] and r6['day'] >= 36 and r6['tiles'] == 6 and r6['bars'] >= 1 and r6['dots'] >= 1
                and r6['tabs'] == ['苦手な語', '苦手な音', 'ファイル', '文の記録', '単元の記録', '履歴'] and r6['nav'] == ['自分専用の教材', 'シャドーイング', '発音の記録'],
                f"6 記録 log {r6['log']}（{r6['keys']}）・語の色 {r6['wcol']}・音 {r6['ph']}・今日 {r6['day']}回・まとめ {r6['tiles']}・グラフ 棒{r6['bars']} 点{r6['dots']}・タブ {len(r6['tabs'])}")
            # ---------- 7 ----------
            r7 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));const o={},v=()=>document.getElementById('view');
              const rows=()=>v().querySelectorAll('.shrlist>li').length,btn=(row,arg)=>[...v().querySelectorAll('.setrow')].find(r=>r.querySelector('span').textContent===row).querySelector('button[data-arg="'+arg+'"]');
              btn('色','all').click();o.all=rows();btn('色','r').click();o.red=rows();o.redOk=shWordRows().every(x=>x.a<60);btn('回数','3').click();o.min3=shWordRows().every(x=>x.x.n>=3);btn('色','yr').click();btn('回数','1').click();
              const r0=v().querySelector('[data-sh="rw"]');r0.click();o.det=!!r0.parentElement.querySelector('.shrd:not([hidden]) .pnp');
              ACT.shrsub('p');o.ph=v().querySelectorAll('.shph').length;o.phAlt=/に聞こえた/.test(v().textContent);
              ACT.shrsub('s');o.sent=rows();btn('しぼる','ng').click();const line=store.sh.line;o.ng=shSentRows().every(x=>x.h.b<line);
              const sj=v().querySelector('[data-sh="sjump"]'),sk=sj.dataset.k;sj.click();await W(100);o.jump=store.mesub==='sh'&&shCur().k===sk;
              ACT.mesub('rec');ACT.shrsub('u');o.units=rows();const ug=v().querySelector('[data-sh="ugo"]'),uu=ug.dataset.u;ug.click();await W(100);o.ugo=store.mesub==='sh'&&store.sh.grp===uu&&shPool().every(x=>x.u===uu);
              store.sh.grp='';SH.pool=null;ACT.mesub('rec');ACT.shrsub('h');o.hist=rows();const h0=v().querySelector('[data-sh="hopen"]');h0.click();o.hdet=h0.parentElement.querySelectorAll('.shrd .pnw').length;
              ACT.shrsub('w');const wl=v().querySelector('[data-sh="wlist"]');wl.click();await W(100);o.list=store.mesub==='sh'&&!!SH.list&&SH.list.items.length>0&&/練習中|メニュー/.test(document.querySelector('#shCard .shubar').textContent);
              document.querySelector('[data-sh="lend"]').click();o.lend=!SH.list;return o;})()""")
            chk(r7['all'] > r7['red'] >= 1 and r7['redOk'] and r7['min3'] and r7['det'] and r7['ph'] >= 2 and r7['phAlt'] and r7['sent'] >= 12 and r7['ng'] and r7['jump'] and r7['units'] >= 1 and r7['ugo']
                and r7['hist'] >= 36 and r7['hdet'] > 1 and r7['list'] and r7['lend'], f"7 苦手な語・音・文・単元・履歴 {r7}")
            # ---------- 8 ----------
            r8 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));const o={};Object.assign(store.sh,{mode:'rp',reps:1,qs:1,gap:1,judge:'last'});ACT.mesub('sh');SH.list=null;SH.tmp=null;const PP=shPool();shSetIdx(Math.max(0,PP.findIndex(x=>pnRef(x.en).split(' ').filter(t=>shNorm(t)).length>=4)));render();""" + SEGS + """
              document.querySelector('#shCard [data-sh="go"]').click();for(let j=0;j<200;j++){await W(100);if(SH.waiting&&SH.res)break;}
              const y=document.querySelector('#shCard .shwd.pn-y');const wi=Number(y.dataset.i),wd=SH.res.words[wi].w.toLowerCase();y.click();await W(100);
              const fb=document.querySelector('#shPh [data-sh="ftog"]');o.label=fb.textContent;fb.click();await W(100);
              o.filed=store.pn.file['w:'+wd]&&store.pn.file['w:'+wd].c;o.chip=document.querySelector('#shCard .shwd[data-i="'+wi+'"]').classList.contains('filed');
              o.after=document.querySelector('#shPh [data-sh="ftog"]').textContent;
              const sk='s:'+shCur().k,ta=document.querySelector('#shCard textarea[data-shmemo="'+sk+'"]');ta.value='th は舌先を歯に';ta.dispatchEvent(new Event('input',{bubbles:true}));await W(700);
              o.memo=store.pn.file[sk]&&store.pn.file[sk].memo;o.sfiled=!!store.pn.file[sk];shStop();
              ACT.mesub('rec');ACT.shrsub('f');const v=document.getElementById('view');o.rows=v.querySelectorAll('.shrlist>li').length;o.memoShown=/th は舌先を歯に/.test(v.textContent);
              const btn=(row,arg)=>[...v.querySelectorAll('.setrow')].find(r=>r.querySelector('span').textContent===row).querySelector('button[data-arg="'+arg+'"]');
              btn('種類','w').click();o.w=document.getElementById('view').querySelectorAll('.shrlist>li').length;btn('種類','all').click();
              document.querySelector('#view [data-sh="flist"]').click();await W(100);o.list=!!SH.list&&SH.list.name==='ファイル'&&SH.list.items.length===2;SH.list=null;return o;})()""")
            chk(r8['label'] == '黄のファイルに入れる' and r8['filed'] == 'y' and r8['chip'] and '入っています' in r8['after'] and r8['memo'] == 'th は舌先を歯に' and r8['sfiled'] and r8['rows'] == 2 and r8['memoShown'] and r8['w'] == 1 and r8['list'],
                f"8 ファイルとメモ {r8}")
            # ---------- 9 ----------
            r9 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));const o={};Object.assign(store.sh,{unit:'s',src:{base:1,dlg:1},lev:0,grp:'',ord:'seq',uend:'next'});SH.pool=null;ACT.mesub('sh');
              document.querySelector('[data-sh="upick"]').click();await W(200);const d=document.getElementById('shDlg');o.open=d.open;const L=d.querySelectorAll('.shulist>li');o.units=L.length;o.nUnits=shUnits().length;
              const q=document.getElementById('shUq');q.value='会話';q.dispatchEvent(new Event('input'));o.filtered=[...L].filter(li=>!li.hidden).length;q.value='';q.dispatchEvent(new Event('input'));
              const u=shUnits()[3],row=[...d.querySelectorAll('[data-sh="uopen"]')].find(b=>b.dataset.u===u.u);row.click();await W(100);const sl=row.parentElement.querySelectorAll('.shsl button');o.inner=sl.length===Math.min(150,u.items.length);
              const t=sl[1];t.click();await W(100);o.jump=!d.open&&store.sh.grp===u.u&&shCur().k===u.items[1].k&&/単元/.test(document.querySelector('#shCard .shubar').textContent)&&document.querySelector('#shCard .shubar').textContent.includes(u.ut.replace(/^(.*?)｜/,'$1・'));
              const P=shPool();shSetIdx(P.length-1);shMove(1);o.next=store.sh.grp===shUnits()[4].u&&shIdx()===0;
              store.sh.uend='loop';store.sh.grp=u.u;SH.pool=null;shSetIdx(shPool().length-1);shMove(1);o.loop=store.sh.grp===u.u&&shIdx()===0;
              shPickOpen();await W(100);d.querySelector('[data-sh="uall"]').click();await W(100);o.all=!store.sh.grp&&shPool().length===shBase().length;
              shPickOpen();await W(100);[...d.querySelectorAll('[data-sh="uopen"]')].find(b=>b.dataset.u===u.u).click();await W(50);d.querySelector('[data-sh="uset"]').click();await W(100);o.uset=store.sh.grp===u.u;
              return o;})()""")
            chk(r9['open'] and r9['units'] == r9['nUnits'] > 20 and 0 < r9['filtered'] < r9['units'] and r9['inner'] and r9['jump'] and r9['next'] and r9['loop'] and r9['all'] and r9['uset'], f"9 単元を選ぶ {r9}")
            # ---------- 10 ----------
            k10 = await ev("(()=>{store.sh.grp='';SH.pool=null;shSetIdx(7);save();return shCur().k;})()")
            await pg.reload(); await ready(pg)
            r10 = await ev("(()=>{ME.priv=ME.priv||{};if(!ME.state)ME.state='ready';store.mesub='sh';go('me');return {k:shCur().k,i:shIdx(),bar:(document.querySelector('#shCard .shubar')||{}).textContent||''};})()")
            chk(r10['k'] == k10 and r10['i'] == 7 and '8 / ' in r10['bar'], f"10 つづきの場所 読み直しても {r10['i'] + 1}番目（{r10['k'] == k10}）")
            # ---------- 11 ----------
            r11 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));const n0=store.pn.log.length;const p=ACT.pnclear();await W(200);
              const dlg=[...document.querySelectorAll('dialog[open]')].pop(),txt=dlg?dlg.textContent:'';const okb=dlg&&[...dlg.querySelectorAll('button')].find(b=>b.textContent.trim()==='消す');if(okb)okb.click();await p;
              const P=store.pn;return {n0,ask:/消しますか/.test(txt),cleared:!P.log.length&&!Object.keys(P.hist).length&&!Object.keys(P.weak).length&&Object.keys(P.file).length>0&&!P.tot,key:!!localStorage.getItem('ge-azkey')};})()""")
            chk(r11['n0'] > 0 and r11['ask'] and r11['cleared'] and r11['key'], f"11 記録を消す {r11}")
            # ---------- 12 ----------
            await ev("""(()=>{const P=shPool();for(let j=0;j<8;j++){const it=P[j];shRecord(it,{pron:60+j*4,acc:60,flu:70,comp:90,mode:'rp',words:pnRef(it.en).split(' ').filter(t=>shNorm(t)).map((t,i)=>({w:t.replace(/^[^A-Za-z0-9']+|[^A-Za-z0-9']+$/g,''),s:50+i*9,e:'None',ph:[{p:'r',s:55,nb:[{p:'l',s:70}]}],off:i*4e6,dur:3e6}))},2);}})()""")
            bad = []; sw = []
            for js in ["ACT.mesub('rec');ACT.shrsub('w')", "ACT.shrsub('p')", "ACT.shrsub('f')", "ACT.shrsub('s')", "ACT.shrsub('u')", "ACT.shrsub('h')",
                       "ACT.mesub('sh');shPickOpen()", "shPickClose();SH.running=true;SH.waiting=true;SH.cd={hold:false,go:false};shBtns()"]:
                r = await ev("(()=>{" + js + ";" + LONE + """const S=document.documentElement;
                  return {sw:[S.scrollWidth,S.clientWidth],bad:[...document.querySelectorAll('#view button,#shDlg button,#shBar button')].filter(x=>x.offsetParent&&lone(x)).map(x=>x.textContent.trim()).slice(0,4)};})()""")
                bad += r['bad']; sw.append(r['sw'][0] <= r['sw'][1])
            await ev("SH.cd=null;SH.running=false;SH.waiting=false;shBtns()")
            chk(all(sw) and not bad, f"12 360px はみ出しなし {all(sw)}・1文字の折り返し {bad[:6]}")
            # ---------- 13 ----------
            r13 = await ev("(()=>{const w=WHATSNEW.find(x=>x.v==='2026-12-29b');return {wn:!!w&&/次へ/.test(w.t)&&w.go==='act:shgo',appv:APPV};})()")
            e = [x for x in real_errors(errs) if 'speech' not in x.lower() and 'websocket' not in x.lower()]
            chk(r13['wn'] and r13['appv'] >= '2026-12-29b' and not e, f"13 お知らせ {r13['wn']}・版 {r13['appv']}・ページのエラー {e[:3]}")
            await b.close()
    finally:
        srv.terminate()
    print(f'==== OK {len(ok)} ／ NG {len(ng)}')
    return not ng
if __name__ == '__main__':
    sys.exit(0 if asyncio.run(features(sys.argv[1] if len(sys.argv) > 1 else None)) else 1)
