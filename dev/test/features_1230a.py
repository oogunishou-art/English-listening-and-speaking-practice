"""2026-12-30a（シャドーイング：聞きくらべ・苦手な音のミニ練習・抑揚のグラフ・今日のシャドーイング・忘れたころの復習・判定の合図・音ごとの伸び）を確かめる
  python3 dev/test/features_1230a.py [index.html]
にせの SpeechSDK・にせのマイクは features_1229a と同じもの。
1 聞きくらべ：判定の結果に自分の声とお手本（記録には入れない）。語を押すと「お手本の語・自分の語・交互に2回」。交互は お手本 → 自分 → お手本 → 自分
2 ミニ練習：think/sink など音が1つだけちがう語の組。苦手な音のタブと語の音ごとの点数から始まり、組を交互に練習する
3 抑揚のグラフ：声の高さを測れる（お手本の声は 80〜400Hz）。同じ声どうしの似ぐあいは高い。判定の下に2本の線（あなたは点線）と見出し
4 今日のシャドーイング：復習・もう一度・苦手な語・新しい を決めた分数ぶん。押すと練習が始まり、最後まで行くと「今日はやりました」
5 忘れたころの復習：届かない → 1日後、復習で合格 → 3日後 → 7日後 → おしまい。届かないと1日後に戻る。赤の語も1日後。順番「復習から」・「復習だけ」
6 判定の合図：合格は2つの音、届かないときは1つ、鳴らさない設定では鳴らない。練習の流れの中でも鳴る
7 音ごとの伸び：日ごとの音の点。週ごとの平均の線（苦手な音を押すと大きく）・小さな線・前の週との差
8 設定の行・記録のまとめ（6つ）・360px ではみ出さない・ボタンの字が1文字で折り返さない
9 お知らせ・版・ページのエラー"""
import asyncio, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
from pwh import site_for, serve, open_page, real_errors
from features_1229a import FAKE, MIC, LONE, OPEN
from playwright.async_api import async_playwright
ng = []; ok = []
def chk(c, m):
    (ok if c else ng).append(m); print(('OK ' if c else 'NG ') + m)
SEGS = "window.__segs=[__mkseg(pnRef(shCur().en).split(' ').filter(t=>shNorm(t)).map((t,i)=>__W(t.replace(/^[^A-Za-z0-9']+|[^A-Za-z0-9']+$/g,''),[92,70,45,88][i%4],i%4===2?[{Phoneme:'θ',PronunciationAssessment:{AccuracyScore:30,NBestPhonemes:[{Phoneme:'s',Score:90}]}}]:[{Phoneme:'ɹ',PronunciationAssessment:{AccuracyScore:85,NBestPhonemes:[]}}],(3+i*5)*1e6,4e6)),80)];"
async def features(index):
    index = index or os.path.join(REPO, 'index.html')
    site = site_for(index); srv = serve(site, 9419)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
            ctx, pg, errs = await open_page(b, 9419, vp=(360, 760), ready=False)
            ev = pg.evaluate
            for _ in range(1200):
                if await ev("typeof A!=='undefined'&&A.ready&&typeof DS!=='undefined'&&!!DS.base"): break
                await asyncio.sleep(0.5)
            for _ in range(60):
                if await ev("typeof ME!=='undefined'&&!!ME.state"): break
                await asyncio.sleep(0.5)
            await ev("A.saveStop=true;localStorage.setItem('ge-azkey','abcd-test-key-1234')")
            await ev(OPEN); await ev(FAKE); await ev(MIC)
            await ev("""(()=>{Object.assign(store.sh,{unit:'s',src:{base:1},lev:0,ord:'seq',sp:1,listen:0,mode:'rp',reps:1,judge:'last',line:80,retry:0,auto:'off',gap:1,qs:1,grace:3,en:'show',grp:'',cue:'on',dm:10});
              store.pn.ask='never';Object.assign(store.pn,{hist:{},weak:{},phs:{},days:{},log:[],tot:0,file:{},rv:{},phd:{}});store.sh.i={};store.sh.at={};SH.pool=null;
              const P=shPool();shSetIdx(Math.max(0,P.findIndex(x=>pnRef(x.en).split(' ').filter(t=>shNorm(t)).length>=4&&x.ps.length===1)));render();
              window.__osc=0;const OC=AudioContext.prototype.createOscillator;AudioContext.prototype.createOscillator=function(){window.__osc++;return OC.call(this);};
              window.__src=0;const BS=AudioBufferSourceNode.prototype.start;AudioBufferSourceNode.prototype.start=function(...a){window.__src++;return BS.apply(this,a);};})()""")
            # ---------- 1・3・6 ----------
            r1 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));""" + SEGS + """const o0=__osc;
              document.querySelector('#shCard [data-sh="go"]').click();for(let j=0;j<200;j++){await W(100);if(SH.waiting&&SH.res)break;}
              const r=SH.res,o={rec:!!r.rec&&r.rec.length>8000,mdl:!!r.mdl&&r.mdl.pcm.length>1000,cue:__osc-o0,logRec:'rec' in store.pn.log[store.pn.log.length-1]||'mdl' in store.pn.log[store.pn.log.length-1]};
              for(let j=0;j<40&&!(r.pit!==undefined);j++)await W(100);const pit=document.getElementById('shPit');
              o.pitch=!!pit&&pit.querySelectorAll('path.shpm,path.shpu').length===2||/うまく測れません/.test(pit?pit.textContent:'');o.leg=!!document.querySelector('#shCard .shleg .shlm')&&!!document.querySelector('#shCard .shleg .shlu');
              o.dash=getComputedStyle(document.querySelector('#shCard path.shpu')||document.body).strokeDasharray;
              const i=r.words.findIndex(w=>shWordItem(w.w).ps[0].key&&w.e!=='Omission');const wb=document.querySelector('#shCard .shwd[data-i="'+i+'"]');wb.click();await W(100);
              const ph=document.getElementById('shPh');o.btns=[...ph.querySelectorAll('[data-sh^="ab"]')].map(b=>b.dataset.sh);
              const seg=shMySeg(r,i),w=r.words[i];o.seg=seg?Math.abs(seg.length-Math.round((w.dur/1e7+0.12)*16000))<40:false;
              const marks=[];const mo=new MutationObserver(()=>{const t=(document.getElementById('shAbNow')||{}).textContent;if(t&&marks[marks.length-1]!==t)marks.push(t);});mo.observe(ph,{subtree:true,childList:true,characterData:true});
              const s0=__src;ph.querySelector('[data-sh="abx"]').click();for(let j=0;j<120;j++){await W(100);if(marks.length>=4&&!(document.getElementById('shAbNow')||{}).textContent)break;}mo.disconnect();
              o.marks=marks;o.plays=__src-s0;return o;})()""")
            chk(r1['rec'] and r1['mdl'] and not r1['logRec'] and r1['btns'] == ['abm', 'abu', 'abx'] and r1['seg'] and r1['marks'][:4] == ['いま：お手本', 'いま：自分の声', 'いま：お手本', 'いま：自分の声'] and r1['plays'] >= 4,
                f"1 聞きくらべ 声とお手本 {r1['rec']}/{r1['mdl']}（記録には入れない {not r1['logRec']}）・ボタン {r1['btns']}・切り出し {r1['seg']}・交互 {r1['marks']}（{r1['plays']}回流す）")
            r3 = await ev("""(async()=>{const it=shCur(),m=await shModel(it,1),f0=shF0(m.pcm,m.sr).filter(Boolean).sort((a,b)=>a-b),med=f0[Math.floor(f0.length/2)];
              const r16=new Int16Array(Math.floor(m.pcm.length/1.5));for(let i=0;i<r16.length;i++)r16[i]=Math.round(m.pcm[Math.floor(i*1.5)]*32767);
              const P=shPitch({mdl:m,rec:r16,first:m.lead,last:m.dur-m.tail,words:[1,2]});const html=shPitchHTML(P);
              return {med:Math.round(med),n:f0.length,sim:P&&P.sim,svg:/<path d="M/.test(html)&&/似ぐあい/.test(html)&&!/似ぐあい -/.test(html)};})()""")
            chk(80 <= r3['med'] <= 400 and r3['n'] > 10 and r3['sim'] is not None and r3['sim'] > 0.85 and r3['svg'] and r1['pitch'] and r1['leg'] and r1['dash'] not in ('none', ''),
                f"3 抑揚のグラフ お手本の高さ {r3['med']}Hz（{r3['n']}点）・同じ声の似ぐあい {round(r3['sim'] or 0, 2)}・判定の下のグラフ {r1['pitch']}・見出し {r1['leg']}・点線 {r1['dash']}")
            r6 = await ev("""(()=>{const o={};let a=__osc;shCue(true);o.pass=__osc-a;a=__osc;shCue(false);o.fail=__osc-a;store.sh.cue='off';a=__osc;shCue(true);o.off=__osc-a;store.sh.cue='on';shStop();return o;})()""")
            chk(r1['cue'] >= 1 and r6 == {'pass': 2, 'fail': 1, 'off': 0}, f"6 判定の合図 流れの中 {r1['cue']}・合格 {r6['pass']}・届かない {r6['fail']}・鳴らさない {r6['off']}")
            # ---------- 2 ----------
            r2 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));const pr=shPairs('θ').map(x=>x.a+'/'+x.b),rr=shPairs('ɹ').map(x=>x.a+'/'+x.b);
              const o={pr,rr,inDet:/data-sh="mdrill" data-p="θ"/.test(pnPhHTML({w:'think',s:40,e:'None',ph:[{p:'θ',s:30,nb:[{p:'s',s:90}]},{p:'ɪ',s:88,nb:[]}]}))&&!/mdrill/.test(pnPhHTML({w:'think',s:90,e:'None',ph:[{p:'θ',s:85,nb:[]}]}))};
              store.shr.pm=1;ACT.mesub('rec');ACT.shrsub('p');const b=document.querySelector('#view [data-sh="mdrill"][data-p="θ"]');o.inTab=!!b&&/θ/.test(b.textContent)&&/s/.test(b.textContent);
              b.click();await W(100);const L=SH.list;o.list=!!L&&L.items.length>=8&&store.mesub==='sh';o.alt=L?L.items.slice(0,4).map(x=>x.en):[];o.note=L?L.items[0].note:'';
              o.bar=(document.querySelector('#shCard .shubar')||{}).textContent||'';document.querySelector('[data-sh="lend"]').click();return o;})()""")
            chk(len(r2['pr']) >= 4 and 'think/sink' in r2['pr'] and 'right/light' in r2['rr'] and r2['inDet'] and r2['inTab'] and r2['list'] and len(r2['alt']) == 4 and r2['alt'][0] != r2['alt'][1] and '言い分け' in r2['note'] and 'ミニ練習' in r2['bar'] and '/θ/ の語' in r2['bar'],
                f"2 ミニ練習 θ {r2['pr'][:5]}・ɹ {r2['rr'][:4]}・語から {r2['inDet']}・音のタブから {r2['inTab']}・順に {r2['alt']}・帯 {r2['bar'][:40]}")
            # ---------- 5 ----------
            r5 = await ev("""(()=>{const o={},P=shPool(),it=P[3],RV=store.pn.rv,today=dayKey(),mk=s=>({pron:s,acc:s,flu:s,comp:100,mode:'rp',words:[{w:'think',s:40,e:'None',ph:[]},{w:'yes',s:90,e:'None',ph:[]}]});
              delete RV[it.k];shRvAfter(it,mk(60));o.fail=RV[it.k]&&RV[it.k].d===shAddDay(1)&&RV[it.k].st===0;o.word=!!RV[shWordItem('think').k];o.okWord=!RV[shWordItem('yes').k];
              shRvAfter(it,mk(90));o.notYet=RV[it.k].st===0;
              RV[it.k].d=today;o.due=shDue().some(x=>x.k===it.k&&x.why==='復習');shRvAfter(it,mk(90));o.s1=RV[it.k].st===1&&RV[it.k].d===shAddDay(3);
              RV[it.k].d=today;shRvAfter(it,mk(90));o.s2=RV[it.k].st===2&&RV[it.k].d===shAddDay(7);RV[it.k].d=today;shRvAfter(it,mk(95));o.done=!RV[it.k];
              shRvAfter(it,mk(50));RV[it.k].d=today;RV[it.k].st=2;shRvAfter(it,mk(50));o.reset=RV[it.k].st===0&&RV[it.k].d===shAddDay(1);
              RV[it.k].d=today;store.sh.ord='due';SH.pool=null;o.first=shPool()[0].k===it.k;store.sh.ord='seq';SH.pool=null;
              ACT.mesub('sh');const b=document.querySelector('#view [data-sh="due"]');o.btn=!!b&&/復習だけ/.test(b.textContent);return o;})()""")
            chk(all(r5.values()), f"5 忘れたころの復習 {r5}")
            # ---------- 4 ----------
            r4 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));const P=shPool(),H=store.pn.hist;store.sh.tmode='calm';
              for(let j=10;j<14;j++)H[P[j].k]={b:50,l:50,n:1,s:50,t:Date.now()-j,u:P[j].u,ty:'s'};store.pn.weak['think']={n:3,s:120,t:Date.now(),r:3};
              const p=shTodayPlan(),budget=store.sh.dm*60,o={n:p.n,len:p.items.length,within:p.sec<=budget+60,whys:[...new Set(p.items.map(x=>x.why))]};
              store.sh.dm=5;const p5=shTodayPlan();o.less=p5.items.length<p.items.length;store.sh.dm=10;render();
              const card=document.querySelector('#view .shtoday');o.card=!!card&&/今日のシャドーイング/.test(card.textContent)&&/復習/.test(card.textContent);
              card.querySelector('[data-sh="today"]').click();await W(300);o.started=!!SH.list&&SH.list.today&&SH.running;const n=SH.list?SH.list.items.length:0;
              shStop();SH.list.i=n-1;const e=shMove(1);o.end=e==='end'&&store.sh.td===dayKey();render();o.mark=/今日はやりました/.test(document.querySelector('#view .shtoday').textContent);delete store.sh.tmode;return o;})()""")
            chk(r4['n']['due'] >= 1 and r4['n']['ng'] >= 1 and r4['n']['w'] >= 1 and r4['n']['nw'] >= 1 and r4['within'] and r4['less'] and r4['card'] and r4['started'] and r4['end'] and r4['mark'],
                f"4 今日のシャドーイング {r4['n']}（{r4['len']}こ・{r4['whys']}）・5分は少ない {r4['less']}・押して始まる {r4['started']}・最後まで → 今日はやりました {r4['mark']}")
            # ---------- 7 ----------
            r7 = await ev("""(()=>{const D=store.pn.phd,add=(n,p,s,k)=>{const d=shAddDay(-n);D[d]=D[d]||{};D[d][p]=[k,s*k];};add(15,'θ',40,5);add(8,'θ',52,4);add(1,'θ',61,6);add(0,'θ',65,2);
              store.pn.phs['θ']=store.pn.phs['θ']||{n:17,s:900,r:6,alt:{s:4}};const W8=shPhWeeks('θ',8),has=W8.filter(x=>x.a!=null);
              ACT.mesub('rec');ACT.shrsub('p');const row=document.querySelector('#view [data-sh="phopen"][data-p="θ"]');const o={weeks:has.length,last:Math.round(has[has.length-1].a),spark:!!row&&!!row.querySelector('svg.shspark path'),dl:row?(row.querySelector('.shdl')||{}).textContent:''};
              row.click();const det=row.parentElement.querySelector('.shrd');o.big=!det.hidden&&det.querySelectorAll('svg.shchart circle.shdot').length>=2;
              const r2=shRecord(shCur(),{pron:70,acc:70,flu:70,comp:90,mode:'rp',words:[{w:'think',s:70,e:'None',ph:[{p:'ɹ',s:66,nb:[]}]}]},1);o.today=(store.pn.phd[dayKey()]||{})['ɹ'];return o;})()""")
            chk(r7['weeks'] >= 2 and r7['spark'] and '前の週より' in (r7['dl'] or '') and r7['big'] and r7['today'] and r7['today'][0] >= 1, f"7 音ごとの伸び {r7}")
            # ---------- 8 ----------
            r8 = await ev("""(()=>{ACT.mesub('sh');document.querySelector('details.setp[data-fold="s:SH"]').open=true;const rows=[...document.querySelectorAll('#view details.setp[data-fold="s:SH"] .setrow>span')].map(x=>x.textContent);
              const ord=[...[...document.querySelectorAll('#view details.setp[data-fold="s:SH"] .setrow, #shWhat .setrow')].find(r=>r.querySelector('span').textContent==='順番').querySelectorAll('button')].map(b=>b.textContent.trim());
              ACT.mesub('rec');const tiles=document.querySelectorAll('#view .shtile').length;return {rows,ord,tiles};})()""")
            bad = []; sw = []
            for js in ["ACT.mesub('sh');document.querySelectorAll('#view details.setp').forEach(d=>d.open=true)", "ACT.mesub('rec');ACT.shrsub('p');document.querySelectorAll('#view [data-sh=phopen]').forEach(b=>b.click())",
                       "ACT.mesub('sh')"]:
                r = await ev("(()=>{" + js + ";" + LONE + """const S=document.documentElement;
                  return {sw:[S.scrollWidth,S.clientWidth],bad:[...document.querySelectorAll('#view button')].filter(x=>x.offsetParent&&lone(x)).map(x=>x.textContent.trim()).slice(0,4)};})()""")
                bad += r['bad']; sw.append(r['sw'][0] <= r['sw'][1])
            chk('今日のシャドーイング' in r8['rows'] and '判定の合図（音）' in r8['rows'] and '復習から' in r8['ord'] and r8['tiles'] == 6 and all(sw) and not bad,
                f"8 設定の行 {[x for x in ['今日のシャドーイング','判定の合図（音）'] if x in r8['rows']]}・順番 {r8['ord']}・まとめ {r8['tiles']}・はみ出し {all(sw)}・1文字 {bad[:5]}")
            # ---------- 9 ----------
            r9 = await ev("(()=>{const w=WHATSNEW.find(x=>x.v==='2026-12-30a');return {wn:!!w&&/聞きくらべ/.test(w.t)&&w.go==='act:shgo',appv:APPV};})()")
            e = [x for x in real_errors(errs) if 'speech' not in x.lower() and 'websocket' not in x.lower()]
            chk(r9['wn'] and r9['appv'] >= '2026-12-30a' and not e, f"9 お知らせ {r9['wn']}・版 {r9['appv']}・ページのエラー {e[:3]}")
            await b.close()
    finally:
        srv.terminate()
    print(f'==== OK {len(ok)} ／ NG {len(ng)}')
    return not ng
if __name__ == '__main__':
    sys.exit(0 if asyncio.run(features(sys.argv[1] if len(sys.argv) > 1 else None)) else 1)
