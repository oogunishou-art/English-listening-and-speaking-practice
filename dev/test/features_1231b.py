"""2026-12-31b（シャドーイング：止めたあと固まる不具合・同じ教材をくり返さない・テンポを長さごとに・今日の難しさ・文の長さ・ドライブモード・横画面・マイクをつないだまま・苦手リストの PDF）を確かめる
  python3 dev/test/features_1231b.py [index.html]
にせの SpeechSDK・にせのマイクは features_1229a と同じもの。
1 固まらない：判定のあとの秒読みの途中で止めても「始める」が出て、「次へ」で進み、また始められる。練習中に設定を変えると、止めて知らせ、また始められる
2 マイク：止めてもしばらくつないだまま（次に始めるときマイクの確認なし）。「すぐ切る」・ほかのタブ・ほかの音声で切る
3 テンポ：単語・熟語／文／文章で別々。短い語は短い秒数で録音が止まる
4 同じ教材をくり返さない：熟語・文の並びに同じ英文がない（意味はまとめる）。今日・苦手だけ・復習にも同じ英文がない
5 今日の難しさ：やさしめ・ふつう・むずかしめで中身が変わる（むずかしめは長い文と文章）。単語は決めた数まで
6 文の長さ：短い・ふつう・長い で並びが変わる。「すべて」のときは前と同じつづきの場所
7 ドライブモード：シャドーイングの画面で開くとシャドーイング用。縦・横で崩れず、始める・次へ・止める・自動で次へ・終了
8 横画面：練習中はヘッダーが流れ、下のメニューを隠し、帯は1段。回数の帯が上に見える。はみ出し・1文字の折り返しなし
9 苦手リストの PDF：A4 縦・表（列の見出しが次のページにも）・同じ英文は1つ
10 お知らせ・版・ページのエラー"""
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
async def features(index):
    index = index or os.path.join(REPO, 'index.html')
    site = site_for(index); srv = serve(site, 9426)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
            ctx, pg, errs = await open_page(b, 9426, vp=(390, 844), ready=False)
            ev = pg.evaluate
            for _ in range(1200):
                if await ev("typeof A!=='undefined'&&A.ready&&typeof DS!=='undefined'&&!!DS.base"): break
                await asyncio.sleep(0.5)
            for _ in range(60):
                if await ev("typeof ME!=='undefined'&&!!ME.state"): break
                await asyncio.sleep(0.5)
            await ev("A.saveStop=true;A.netOK=true;localStorage.setItem('ge-azkey','abcd-test-key-1234')")
            await ev(OPEN); await ev(FAKE); await ev(MIC)
            await ev("""(()=>{Object.assign(store.sh,{unit:'s',src:{base:1},lev:0,ord:'seq',sp:1,listen:0,mode:'rp',reps:1,judge:'last',line:80,retry:0,auto:3,en:'show',ja:'on',grp:'',cue:'off',dm:10,slen:'all',tdl:'mid'});
              store.pn.ask='never';Object.assign(store.pn,{hist:{},weak:{},phs:{},days:{},log:[],tot:0,file:{},rv:{},phd:{},pc:{},mk:10});SH.pool=null;SH.base=null;store.sh.i={};store.sh.at={};
              const P=shPool();shSetIdx(Math.max(0,P.findIndex(x=>shNW(x)>=5&&x.ps.length===1)));store.mesub='sh';go('me');render();
              window.__gum=0;const G=navigator.mediaDevices.getUserMedia.bind(navigator.mediaDevices);navigator.mediaDevices.getUserMedia=c=>{__gum++;return G(c);};})()""")
            # ---------- 1 ----------
            r1 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));""" + SEGS + """
              document.querySelector('#shCard [data-sh="go"]').click();for(let j=0;j<200;j++){await W(100);if(SH.cd)break;}const o={cd:!!SH.cd};await W(300);
              ACT.mesub('rec');ACT.mesub('sh');await W(200);const go=document.querySelector('#shCard>[data-sh="go"]');o.waiting=SH.waiting;o.cdLeft=!!SH.cd;o.goShown=!!go&&!go.hidden;
              const k0=shCur().k;document.querySelector('#shCard [data-sh="next"]').click();await W(200);o.next=shCur().k!==k0;
              document.querySelector('#shCard>[data-sh="go"]').click();await W(400);o.again=SH.running;
              const sp=document.querySelector('#view [data-act="shset"][data-key="sp"]:not([aria-pressed="true"])');sp.click();await W(300);o.setStop=!SH.running;o.msg=SH.phase;
              document.querySelector('#shCard>[data-sh="go"]').click();await W(400);o.again2=SH.running;shStop();await W(100);
              const k1=shCur().k;document.querySelector('#shCard [data-sh="rand"]').click();await W(200);o.rand=shCur().k!==k1&&!document.querySelector('#shCard>[data-sh="go"]').hidden;return o;})()""")
            chk(r1['cd'] and not r1['waiting'] and not r1['cdLeft'] and r1['goShown'] and r1['next'] and r1['again'] and r1['setStop'] and '設定を変えたので止めました' in r1['msg'] and r1['again2'] and r1['rand'],
                f"1 固まらない {r1}")
            # ---------- 2 ----------
            r2 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));const o={};store.sh.auto='off';
              shMicRelease();const g0=__gum;document.querySelector('#shCard>[data-sh="go"]').click();await W(400);shStop();o.kept=!!SH.keep&&SH.keep.st.getAudioTracks()[0].readyState==='live';
              document.querySelector('#shCard>[data-sh="go"]').click();await W(400);o.reuse=__gum===g0+(g0===0?1:0)||__gum===g0;o.g=[g0,__gum];shStop();
              ACT.mesub('rec');o.keptRec=!!SH.keep;ACT.mesub('sh');go('home');o.relTab=!SH.keep;store.mesub='sh';go('me');
              document.querySelector('#shCard>[data-sh="go"]').click();await W(400);shStop();o.kept2=!!SH.keep;try{startProg(LT);}catch(e){}await W(100);try{pauseUser();}catch(e){}o.relPlay=!SH.keep;
              store.pn.mk=0;store.mesub='sh';go('me');document.querySelector('#shCard>[data-sh="go"]').click();await W(400);shStop();o.mk0=!SH.keep;store.pn.mk=10;
              store.tab='me';ACT.mesub('sh');const s=document.querySelector('#view details.setp[data-fold="s:PN"]');if(s)s.open=true;o.row=!!document.querySelector('#view [data-act="pnset"][data-key="mk"]');o.hint=!!document.querySelector('#view .shmich');return o;})()""")
            chk(r2['kept'] and r2['g'][1] == r2['g'][0] + 1 and r2['keptRec'] and r2['relTab'] and r2['kept2'] and r2['relPlay'] and r2['mk0'] and r2['row'] and r2['hint'],
                f"2 マイク つないだまま {r2['kept']}・2回目にマイクを聞かない（呼んだ回数 {r2['g']}）・記録の画面でも {r2['keptRec']}・ほかのタブで切る {r2['relTab']}・ほかの音声で切る {r2['relPlay']}・すぐ切る {r2['mk0']}・設定 {r2['row']}")
            # ---------- 3 ----------
            r3 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));const o={};const w=shWordItem('think'),s=shPool().find(x=>shNW(x)>=5&&x.ps.length===1),p={ps:[{en:'a b c',key:'x'},{en:'d e',key:'y'}],en:'a b c d e',ty:'p'};
              o.ty=[shTempo(w).ty,shTempo(s).ty,shTempo(p).ty,shTempo({ps:[{en:'Thank you.'}],en:'Thank you.',ty:'s'}).ty];
              const run=async(it,v)=>{store.sh.tw=v;store.sh.ts=v;SH.tmp=it;shUpd();""" + SEGS.replace("pnRef(shCur().en)", "pnRef((SH.tmp||shCur()).en)") + """
                document.querySelector('#shCard>[data-sh="go"]').click();for(let j=0;j<300;j++){await W(100);if(SH.waiting&&SH.res)break;}const sec=SH.last?SH.last.f.length/SH.last.sr:0;shStop();return Math.round(sec*10)/10;};
              const wi=shWordItem('think');o.w05=await run(wi,0.5);o.w2=await run(wi,2);SH.tmp=null;store.sh.tw=0.8;store.sh.ts=1.5;shUpd();
              document.querySelector('#view details.setp[data-fold="s:SH"]').open=true;o.rows=[...document.querySelectorAll('#view details.setp[data-fold="s:SH"] .setrow>span')].map(x=>x.textContent).filter(t=>['単語・熟語','文','文章'].includes(t));return o;})()""")
            chk(r3['ty'] == ['w', 's', 'p', 'w'] and r3['w2'] > r3['w05'] + 1.0 and r3['rows'] == ['単語・熟語', '文', '文章'], f"3 テンポ 種類 {r3['ty']}・単語の録音 0.5秒→{r3['w05']}秒／2秒→{r3['w2']}秒・設定 {r3['rows']}")
            # ---------- 4 ----------
            r4 = await ev("""(()=>{const o={};const pool=u=>{store.sh.unit=u;SH.pool=null;SH.base=null;return shPool().map(shTxt);};const iT=pool('i');o.i=iT.length-new Set(iT).size;
              const co=shPool().find(x=>shTxt(x)==='come out');o.co=co?co.ps[0].ja.split('／').length:0;store.sh.src={base:1,dlg:1,nat:1,long:1};const sT=pool('s');o.s=sT.length-new Set(sT).size;store.sh.src={base:1};pool('s');
              const I=shItemsFor('i',[],3),dupK=I.filter(x=>shTxt(x)==='come out').map(x=>x.k);const RV=store.pn.rv,d=dayKey();dupK.forEach(k=>RV[k]={d,st:0,t:1});o.due=shDue().filter(x=>shTxt(x)==='come out').length;
              const H=store.pn.hist;dupK.forEach(k=>H[k]={b:40,l:40,n:2,s:80,t:Date.now()-2*86400000,u:'i:x',ty:'i'});const tp=shTodayPlan().items.map(shTxt),wp=shWeakPlan().items.map(shTxt);
              o.today=tp.length-new Set(tp).size;o.weak=wp.length-new Set(wp).size;o.inToday=tp.filter(t=>t==='come out').length;dupK.forEach(k=>{delete RV[k];delete H[k];});return o;})()""")
            chk(r4['i'] == 0 and r4['co'] >= 2 and r4['s'] == 0 and r4['due'] == 1 and r4['today'] == 0 and r4['weak'] == 0 and r4['inToday'] == 1, f"4 同じ教材をくり返さない {r4}")
            # ---------- 5 ----------
            r5 = await ev("""(()=>{const o={},W=store.pn.weak,RV=store.pn.rv,d=dayKey();['think','three','very','world','right','light','thank','with','rather','birthday'].forEach(w=>{W[w]={n:3,s:120,l:40,t:Date.now()};const k=shWordItem(w).k;RV[k]={d,st:0,t:1,w:1};});
              for(const lv of ['easy','mid','hard']){store.sh.tdl=lv;SH.tdn=null;const p=shTodayPlan(),ty={};p.items.forEach(x=>ty[x.ty]=(ty[x.ty]||0)+1);const sl=p.items.filter(x=>x.ty==='s'&&/^新しい/.test(x.why)).map(shNW);o[lv]={ty,smin:sl.length?Math.min(...sl):null,smax:sl.length?Math.max(...sl):null,w:ty.w||0};}
              store.sh.tdl='mid';render();const card=document.querySelector('#view .shtoday');o.row=!!card.querySelector('[data-act="shset"][data-key="tdl"]');card.querySelector('[data-key="tdl"][data-arg="hard"]').click();o.set=store.sh.tdl;
              o.txt=document.querySelector('#view .shtdd').textContent;store.sh.tdl='mid';Object.keys(RV).forEach(k=>delete RV[k]);Object.keys(W).forEach(k=>delete W[k]);render();return o;})()""")
            e5 = r5['easy']; m5 = r5['mid']; h5 = r5['hard']
            chk(e5['w'] <= 6 and m5['w'] <= 3 and h5['w'] <= 2 and (h5['ty'].get('p', 0) >= 3) and h5['smin'] is not None and h5['smin'] >= 9 and e5['smax'] is not None and e5['smax'] <= 7 and e5['ty'].get('i', 0) > m5['ty'].get('i', 0) and r5['row'] and r5['set'] == 'hard' and '長い文' in r5['txt'],
                f"5 今日の難しさ やさしめ {e5}・ふつう {m5}・むずかしめ {h5}・設定 {r5['set']}")
            # ---------- 6 ----------
            r6 = await ev("""(()=>{const o={};store.sh.unit='s';store.sh.src={base:1,dlg:1};SH.pool=null;SH.base=null;const sig0=shSig();const n0=shPool().length;
              const S=document.querySelector('#view details.setp[data-fold="s:SH"]');render();o.row=!!document.querySelector('#view [data-act="shset"][data-key="slen"]');
              store.sh.slen='long';SH.pool=null;const L=shPool().map(shNW);o.long=L.length&&Math.min(...L)>=10;o.nl=L.length;store.sh.slen='short';SH.pool=null;const Sx=shPool().map(shNW);o.short=Sx.length&&Math.max(...Sx)<=6;
              o.sigDiff=shSig()!==sig0;store.sh.slen='all';SH.pool=null;o.sigSame=shSig()===sig0&&shPool().length===n0;store.sh.src={base:1};SH.pool=null;render();return o;})()""")
            chk(all(r6.values()), f"6 文の長さ {r6}")
            # ---------- 7 ----------
            r7 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));store.sh.auto='off';store.driveOK=false;document.getElementById('openDrive').click();await W(400);const d=document.getElementById('shDv'),o={sh:!!d&&!d.hidden,dv:document.getElementById('drive').hidden};
              o.note=!!d.querySelector('[data-sdv="ok"]');d.querySelector('[data-sdv="ok"]').click();await W(300);o.noteGone=!d.querySelector('[data-sdv="ok"]');""" + SEGS + """
              d.querySelector('[data-sh="go"]').click();for(let j=0;j<200;j++){await W(100);if(SH.waiting&&SH.res)break;}await W(400);o.score=!!d.querySelector('.sdv-score b');o.words=d.querySelectorAll('.sdv-words .sw,.sdv-words .sdw').length>0;
              const k0=SH.item.k;d.querySelector('[data-sh="wnext"]').click();await W(600);o.wnext=SH.item.k!==k0&&SH.running;d.querySelector('[data-sh="go"]').click();await W(300);o.stop=!SH.running;
              const k1=shCur().k;d.querySelector('[data-sh="dvnext"]').click();await W(500);o.dvnext=shCur().k!==k1&&SH.running;shStop();await W(300);
              d.querySelector('[data-sdv="auto"][data-v="5"]').click();await W(300);o.auto=store.sh.auto===5;store.sh.auto='off';return o;})()""")
            lay = []
            for vp in [(390, 844), (360, 740), (844, 390), (740, 360)]:
                await pg.set_viewport_size({'width': vp[0], 'height': vp[1]}); await pg.wait_for_timeout(300)
                lay.append(await ev("""(()=>{SDV.sig='';shDvUpd();const d=document.getElementById('shDv'),r=d.getBoundingClientRect(),bt=[...d.querySelectorAll('button')].filter(b=>b.offsetParent),out=bt.filter(b=>{const q=b.getBoundingClientRect();return q.right>innerWidth+1||q.bottom>innerHeight+1||q.left<-1||q.top<-1;}).map(b=>b.textContent.trim());
                  const ctl=[...d.querySelectorAll('.sdv-ctrl .sdv-b')].map(b=>b.getBoundingClientRect());const ov=ctl.some((a,i)=>ctl.some((c,j)=>i<j&&a.left<c.right&&c.left<a.right&&a.top<c.bottom&&c.top<a.bottom));return {vp:innerWidth+'x'+innerHeight,out,ov,sw:d.scrollWidth<=d.clientWidth+1};})()"""))
            await pg.set_viewport_size({'width': 390, 'height': 844})
            await ev("document.querySelector('[data-sdv=\"exit\"]').click()")
            closed = await ev("document.getElementById('shDv').hidden&&!document.body.classList.contains('driving')")
            okl = all(not x['out'] and not x['ov'] and x['sw'] for x in lay)
            chk(r7['sh'] and r7['dv'] and r7['note'] and r7['noteGone'] and r7['score'] and r7['words'] and r7['wnext'] and r7['stop'] and r7['dvnext'] and r7['auto'] and okl and closed,
                f"7 ドライブモード {r7}・縦横 {[(x['vp'], x['out'], x['ov']) for x in lay]}・終了 {closed}")
            # ---------- 8 ----------
            await pg.set_viewport_size({'width': 844, 'height': 390}); await pg.wait_for_timeout(300)
            r8 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));store.sh.auto='off';render();""" + SEGS + """document.querySelector('#shCard>[data-sh="go"]').click();for(let j=0;j<200;j++){await W(100);if(SH.waiting&&SH.res)break;}await W(900);
              const S=document.documentElement,bar=document.getElementById('shBar'),st=document.getElementById('shStat').getBoundingClientRect(),res=document.getElementById('shRes').getBoundingClientRect();""" + LONE + """
              const o={top:getComputedStyle(document.querySelector('.top')).position,nav:getComputedStyle(document.querySelector('.nav')).display,bar:bar.offsetHeight,stat:Math.round(st.top),resIn:res.bottom<innerHeight-bar.offsetHeight,sw:S.scrollWidth<=S.clientWidth,
                lone:[...bar.querySelectorAll('button')].filter(x=>x.offsetParent&&lone(x)).map(x=>x.textContent.trim())};shStop();await W(200);o.navBack=getComputedStyle(document.querySelector('.nav')).display!=='none';return o;})()""")
            await pg.set_viewport_size({'width': 390, 'height': 844})
            chk(r8['top'] == 'static' and r8['nav'] == 'none' and r8['bar'] <= 80 and 0 <= r8['stat'] <= 40 and r8['resIn'] and r8['sw'] and not r8['lone'] and r8['navBack'], f"8 横画面 {r8}")
            # ---------- 9 ----------
            r9 = await ev("""(async()=>{const P=shPool(),H=store.pn.hist;for(let j=0;j<60;j++)H[P[j].k]={b:60,l:40+j%30,n:2,s:2*(40+j%35),t:Date.now(),u:P[j].u,ty:'s'};
              const I=shItemsFor('i',[],3).filter(x=>shTxt(x)==='come out');I.forEach(x=>H[x.k]={b:60,l:50,n:2,s:100,t:Date.now(),u:x.u,ty:'i'});
              const W=store.pn.weak;for(let j=0;j<70;j++){const w=['think','three','very','world','right','light','thank','with','rather','birthday'][j%10]+(j>=10?String.fromCharCode(97+j%26)+j:'');W[w]={n:2,s:2*(20+j%50),l:30,b:60,t:Date.now()};}
              const D=shExpData();const R=await shExpPdf(D);const buf=new Uint8Array(await R.blob.arrayBuffer());let s='';for(let i=0;i<buf.length;i+=32768)s+=String.fromCharCode(...buf.subarray(i,i+32768));
              return {b64:btoa(s),pages:R.pages,co:D.G.i.filter(o=>shTxt(o.x)==='come out').length};})()""")
            fn = os.path.join(tempfile.gettempdir(), 'ge1231b.pdf'); open(fn, 'wb').write(base64.b64decode(r9['b64']))
            info = subprocess.run(['pdfinfo', fn], capture_output=True, text=True).stdout
            pages = [subprocess.run(['pdftotext', '-f', str(i), '-l', str(i), fn, '-'], capture_output=True, text=True).stdout for i in range(1, r9['pages'] + 1)]
            hdr2 = sum(1 for t in pages[1:] if '語・発音記号' in t)
            a4 = '595' in info and ('841' in info or '842' in info)
            chk(a4 and r9['pages'] >= 2 and hdr2 >= 1 and '見方' in pages[0] and '苦手な語' in pages[0] and r9['co'] == 1, f"9 PDF A4 {a4}・{r9['pages']}ページ・次のページにも列の見出し {hdr2}・come out は1つ {r9['co']}")
            # ---------- 10 ----------
            r10 = await ev("(()=>{const w=WHATSNEW.find(x=>x.v==='2026-12-31b');return {wn:!!w&&/ドライブモード/.test(w.t)&&w.go==='act:shgo',appv:APPV};})()")
            e = [x for x in real_errors(errs) if 'speech' not in x.lower() and 'websocket' not in x.lower()]
            chk(r10['wn'] and r10['appv'] >= '2026-12-31b' and not e, f"10 お知らせ {r10['wn']}・版 {r10['appv']}・ページのエラー {e[:3]}")
            await b.close()
    finally:
        srv.terminate()
    print(f'==== OK {len(ok)} ／ NG {len(ng)}')
    return not ng
if __name__ == '__main__':
    sys.exit(0 if asyncio.run(features(sys.argv[1] if len(sys.argv) > 1 else None)) else 1)
