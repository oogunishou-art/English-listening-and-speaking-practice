"""2026-12-29a（シャドーイング：自分専用の中。発音チェックを移して作り直し）を、ヘッドレスのブラウザで確かめる
  python3 dev/test/features_1229a.py [index.html]
本物のマイクロソフトには送らない。SpeechSDK は、にせもの（連続認識）に入れかえる。マイクも、にせもの（音の出入り）。
11 だけ本物の部品を読みこみ、送れないときの動きを見る。
1 練習のタブ：「発音チェック」がない（切りかえ5つ）・一覧の中身のマイクがない・発音チェックのダイアログがない
2 自分専用（開いた状態）：切りかえ「自分専用の教材｜シャドーイング」・シャドーイングの設定の箱がカードより上・鍵と通信の設定・苦手な語・360px ではみ出さない・1文字の折り返しなし
3 教材（アプリ全体）：単語・熟語・かたまり・文・文章の数、音声のキー、文章は2文以上・同じまとまりから、教材のチップ・自分専用のチップは開いていないと出ない
4 設定：単位を文章 → 長さの行・文章にできる教材だけ・速さ・難易度で絞る
5 重ねて言う（シャドーイング）：始める → お手本 → 録る → にせの SDK（参照の文・連続認識・音ごと・IPA・ぬけを自分で数える設定）→ 点数・語の色・速さと遅れ・記録・自動で次へ
6 あとについて言う＋最後にひとりで：合図（ピッ）→ 録る → ひとりで言った声の判定
7 並べ方（LCS）：ぬけ・よけいな語・2つの区切りを1つに・言えた割合
8 失敗のとき：鍵ちがい（401）の言葉・聞き取れない・送る前の確認（送らない）
9 鍵がないとき：練習だけ（マイクは使う）・案内
10 ほかの画面へ移る・画面が消える → 止まって、マイクを閉じる
11 本物の部品（speech-sdk-1.53.0.min.js）：読みこめる・送れないときはエラーになり、止まらない
12 お知らせ・act:shgo と act:pngo・版・ページのエラー"""
import asyncio, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
from pwh import site_for, serve, open_page, real_errors
from playwright.async_api import async_playwright
ng = []; ok = []
def chk(c, m):
    (ok if c else ng).append(m); print(('OK ' if c else 'NG ') + m)
# にせの SpeechSDK（連続認識）。__segs に区切りごとの JSON（文字列の配列）を入れておくと、その順に recognized を出す
FAKE = r"""(()=>{
  const log=window.__pnlog=[];window.__mode='ok';
  const R={RecognizedSpeech:3,NoMatch:0,Canceled:1},C={Error:0,EndOfStream:1};
  const W=(w,s,ph,off,dur)=>({Word:w,Offset:off,Duration:dur,PronunciationAssessment:{AccuracyScore:s,ErrorType:'None'},Phonemes:ph||[]});
  window.__mkseg=(words,flu,off,dur)=>({Offset:off||0,Duration:dur||10000000,DisplayText:words.map(w=>w.Word).join(' '),NBest:[{Display:words.map(w=>w.Word).join(' '),PronunciationAssessment:{AccuracyScore:80,FluencyScore:flu,CompletenessScore:100,PronScore:80},Words:words}]});
  window.__W=W;window.__segs=null;
  window.SpeechSDK={
    ResultReason:R,CancellationReason:C,PropertyId:{SpeechServiceResponse_JsonResult:23,Speech_SegmentationSilenceTimeoutMs:99},OutputFormat:{Detailed:1},
    PronunciationAssessmentGradingSystem:{HundredMark:2},PronunciationAssessmentGranularity:{Phoneme:1},
    SpeechConfig:{fromSubscription:(k,r)=>{const c={k,r,setProperty:(a,b)=>log.push(['prop',a,b])};log.push(['cfg',k,r]);return c;}},
    AudioStreamFormat:{getWaveFormatPCM:(a,b,c)=>({a,b,c})},
    AudioInputStream:{createPushStream:f=>({f,write(b){log.push(['write',b.byteLength,f.a]);},close(){log.push(['close']);}})},
    AudioConfig:{fromStreamInput:s=>({s})},
    SpeechRecognizer:function(cfg,ac){const me=this;log.push(['lang',cfg.speechRecognitionLanguage]);
      this.startContinuousRecognitionAsync=(okf,ngf)=>{log.push(['cont']);okf&&okf();setTimeout(()=>{
        const m=window.__mode;
        if(m==='401'){me.canceled(null,{reason:C.Error,errorCode:4,errorDetails:'WebSocket upgrade failed: Authentication error (401). Please check subscription information'});return;}
        if(m==='nomatch'){me.canceled(null,{reason:C.EndOfStream});me.sessionStopped&&me.sessionStopped();return;}
        const segs=window.__segs||[window.__mkseg([W('hello',90,[]),W('there',70,[])],85)];
        for(const j of segs)me.recognized(null,{result:{reason:R.RecognizedSpeech,properties:{getProperty:()=>JSON.stringify(j)}}});
        me.canceled(null,{reason:C.EndOfStream});me.sessionStopped&&me.sessionStopped();},60);};
      this.stopContinuousRecognitionAsync=(a,b)=>{log.push(['stop']);a&&a();};
      this.recognizeOnceAsync=()=>log.push(['once']);
      this.close=()=>log.push(['rzclose']);},
    PronunciationAssessmentConfig:function(ref,g,gr,mis){this.ref=ref;log.push(['pa',ref,g,gr,mis]);this.applyTo=()=>log.push(['apply',this.phonemeAlphabet,this.nbestPhonemeCount]);},
  };
})()"""
# にせのマイク：1.2秒鳴って 1.6秒休む、をくり返す（話して、止まる）
MIC = """navigator.mediaDevices.getUserMedia=async(c)=>{window.__micC=c;const ac=new AudioContext(),o=ac.createOscillator(),g=ac.createGain(),d=ac.createMediaStreamDestination();o.frequency.value=300;g.gain.value=0;o.connect(g);g.connect(d);o.start();
  let on=false;const tick=()=>{on=!on;g.gain.value=on?0.4:0;setTimeout(tick,on?1200:1600);};setTimeout(tick,200);window.__micStream=d.stream;return d.stream;};"""
LONE = """const lone=el=>{const R=document.createRange(),tw=document.createTreeWalker(el,NodeFilter.SHOW_TEXT),tops=[];while(tw.nextNode()){const n=tw.currentNode;for(let i=0;i<n.length;i++){if(!n.data[i].trim())continue;R.setStart(n,i);R.setEnd(n,i+1);const r=R.getClientRects()[0];if(r&&r.width)tops.push(Math.round(r.top));}}
  if(!tops.length)return false;const rows=[...new Set(tops)].sort((a,b)=>a-b),last=rows[rows.length-1];return rows.length>1&&tops.filter(t=>Math.abs(t-last)<3).length===1;};"""
OPEN = "(()=>{ME.priv=ME.priv||{};if(!ME.state)ME.state='ready';store.mesub='sh';go('me');return !!document.getElementById('shCard');})()"
async def features(index):
    index = index or os.path.join(REPO, 'index.html')
    site = site_for(index); srv = serve(site, 9412)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
            ctx, pg, errs = await open_page(b, 9412, vp=(360, 760), ready=False)
            ev = pg.evaluate
            for _ in range(480):
                if await ev("typeof A!=='undefined'&&A.ready&&typeof DS!=='undefined'&&!!DS.base"): break
                await asyncio.sleep(0.5)
            for _ in range(60):
                if await ev("typeof ME!=='undefined'&&!!ME.state"): break
                await asyncio.sleep(0.5)
            await ev("A.saveStop=true;try{localStorage.removeItem('ge-azkey')}catch(e){}")
            # ---------- 1 ----------
            r1 = await ev("""(async()=>{go('practice');store.tr.sub='pn';render();const v=document.getElementById('view');
              const sb=[...v.querySelectorAll('.subnav.trnav button')].map(b=>b.textContent.trim());
              go('mot');const li=document.querySelector('#view [data-act="unopen"]');if(li)li.click();await new Promise(r=>setTimeout(r,300));
              const d=document.getElementById('unDlg'),mic=d?d.querySelectorAll('.unmic,[data-xact="pn"]').length:-1,items=d?d.querySelectorAll('.unlist li').length:0;if(d&&d.open)d.close();
              return {sb,sub:store.tr.sub,pn:/発音チェック/.test(sb.join()),dlg:!!document.getElementById('pnDlg'),mic,items,fn:typeof pnPageHTML};})()""")
            chk(len(r1['sb']) == 5 and not r1['pn'] and not r1['dlg'] and r1['mic'] == 0 and r1['items'] > 3 and r1['fn'] == 'undefined',
                f"1 練習のタブに発音チェックなし {r1['sb']}・ダイアログ {r1['dlg']}・一覧の中身のマイク {r1['mic']}（文 {r1['items']}）")
            # ---------- 2 ----------
            await ev(OPEN)
            r2 = await ev("""(()=>{const v=document.getElementById('view');""" + LONE + """
              const nav=[...v.querySelectorAll('.subnav.mesub button')].map(b=>b.textContent.trim()),box=v.querySelector('details.setp[data-fold="s:SH"]'),card=document.getElementById('shCard');
              const pos=(a,c)=>!!(a&&c)&&!!(a.compareDocumentPosition(c)&Node.DOCUMENT_POSITION_FOLLOWING);
              const S=document.documentElement,txt=v.textContent;
              return {nav,box:!!box,before:pos(box,card),key:!!v.querySelector('details.setp[data-fold="s:PN"]'),weak:!!v.querySelector('details.listp[data-fold="l:shweak"]'),nokey:!!v.querySelector('.pnnokey'),
                go:(card.querySelector('[data-sh="go"]')||{}).textContent,en:(card.querySelector('.pnen')||{}).textContent,ipa:!!card.querySelector('.pnipa .ipa'),
                sw:[S.scrollWidth,S.clientWidth],bad:[...v.querySelectorAll('button')].filter(x=>x.offsetParent&&lone(x)).map(x=>x.textContent.trim()).slice(0,5),lead:/シャドーイング/.test(txt)};})()""")
            await ev("document.querySelectorAll('#view details.setp').forEach(d=>d.open=true)")
            r2b = await ev("""(()=>{const v=document.getElementById('view');""" + LONE + """const S=document.documentElement;
              return {sw:[S.scrollWidth,S.clientWidth],bad:[...v.querySelectorAll('button')].filter(x=>x.offsetParent&&lone(x)).map(x=>x.textContent.trim()).slice(0,5),
                rows:[...v.querySelectorAll('details.setp[data-fold="s:SH"] .setrow>span, #shWhat .setrow>span')].map(x=>x.textContent)};})()""")
            await ev("document.querySelectorAll('#view details.setp').forEach(d=>d.open=false);store.fold['s:SH']=0;store.fold['s:PN']=0")
            need = ['種類', 'レベル', '順番', '英語の速さ', 'お手本を聞く回数', '言い方', '言う回数', '判定', '合格ライン', '判定のあと', '英語の文字', '発音記号', '訳']
            chk(r2['nav'] == ['自分専用の教材', 'シャドーイング', '発音の記録'] and r2['box'] and r2['before'] and r2['key'] and r2['weak'] and r2['nokey'] and r2['go'] == '▶ 始める' and r2['en'] and r2['ipa']
                and r2['sw'][0] <= r2['sw'][1] and not r2['bad'] and r2b['sw'][0] <= r2b['sw'][1] and not r2b['bad'] and all(n in r2b['rows'] for n in need),
                f"2 自分専用の切りかえ {r2['nav']}・設定がカードより上 {r2['before']}・鍵 {r2['key']}・はみ出し {r2['sw']}/{r2b['sw']}・1文字 {r2['bad'] + r2b['bad']}・足りない行 {[n for n in need if n not in r2b['rows']]}")
            # ---------- 3 ----------
            r3 = await ev("""(()=>{const S=store.sh,keep=JSON.stringify(S),o={};
              const run=(u,src,len)=>{S.unit=u;if(src)S.src=src;if(len)S.len=len;S.lv=0;SH.pool=null;return shPool();};
              const all=Object.fromEntries(SHSRC.map(x=>[x[0],1]));
              for(const u of ['w','i','b'])o[u]=run(u).length;
              const s1=run('s',{base:1,dlg:1,nat:1,long:1,mot:1});o.s=s1.length;o.sAll=run('s',all).length;
              o.noKey=s1.filter(x=>!x.ps.every(p=>AUDIO.index[p.key])).length;
              const pp=run('p',{dlg:1,nat:1,long:1,mot:1,grow:1},3);o.p=pp.length;o.pMin=Math.min(...pp.map(x=>x.ps.length));o.pMax=Math.max(...pp.map(x=>x.ps.length));
              o.pText=pp[0]&&pp[0].en===pp[0].ps.map(p=>p.en).join(' ');o.pWho=pp.filter(x=>x.ps.some(p=>p.who)).length;
              o.idiomOdd=run('i').filter(x=>/[～〜~\\/()（）]/.test(x.en)).length;
              o.srcs=[...new Set(run('s',all).map(x=>x.t.split('｜')[0]))];
              Object.assign(S,JSON.parse(keep));SH.pool=null;render();
              const chips=[...document.querySelectorAll('#view [data-act="shsrc"]')].map(b=>b.textContent);o.chips=chips;
              return o;})()""")
            chk(r3['w'] > 5000 and r3['i'] > 1000 and r3['b'] > 50 and r3['s'] > 1000 and r3['sAll'] > r3['s'] and r3['noKey'] == 0 and r3['p'] > 100 and r3['pMin'] >= 2 and r3['pMax'] <= 4 and r3['pText'] and r3['pWho'] > 0
                and r3['idiomOdd'] == 0 and len(r3['srcs']) >= 9 and '自分専用' not in r3['chips'] and 'フレーズ' in r3['chips'],
                f"3 教材 単語 {r3['w']}・熟語 {r3['i']}・かたまり {r3['b']}・文 {r3['s']}（全部 {r3['sAll']}）・文章 {r3['p']}（{r3['pMin']}〜{r3['pMax']}文）・音声なし {r3['noKey']}・種類 {len(r3['srcs'])}・チップ {len(r3['chips'])}")
            # ---------- 4 ----------
            r4 = await ev("""(()=>{const q=s=>document.querySelector('#view details.setp[data-fold="s:SH"] '+s);
              const btn=(row,txt)=>[...document.querySelectorAll('#view details.setp[data-fold="s:SH"] .setrow, #shWhat .setrow')].find(r=>r.querySelector('span').textContent===row).querySelector('button[data-arg="'+txt+'"]');
              btn('種類','p').click();const len=!!btn('文章の長さ','4'),chips=[...document.querySelectorAll('#view [data-act="shsrc"]')].map(b=>b.textContent);
              btn('文章の長さ','4').click();const n4=shPool().length,m4=Math.max(...shPool().map(x=>x.ps.length));
              btn('英語の速さ','1.1').click();btn('レベル','2').click();const lv=shPool().every(x=>x.lv===2),n=shPool().length;
              document.querySelector('#view [data-act="shsrc"][data-arg="mot"]').click();const mot=!!store.sh.src.mot;
              btn('種類','s').click();btn('レベル','0').click();
              return {len,chips,n4,m4,sp:store.sh.sp,lv,n,mot,unit:store.sh.unit};})()""")
            chk(r4['len'] and r4['chips'] == ['会話', '自然な会話', '長めのリスニング', 'モチベーション', '1文を広げる'] and r4['m4'] <= 5 and r4['n4'] > 50 and r4['sp'] == 1.1 and r4['lv'] and r4['n'] > 0 and r4['unit'] == 's',
                f"4 設定 文章の長さ {r4['len']}・教材 {r4['chips']}・4文 {r4['n4']}（最大 {r4['m4']}文）・速さ {r4['sp']}・Lv2だけ {r4['lv']}（{r4['n']}）・モチベーションを切りかえ {r4['mot']}")
            # ---------- 5 ----------
            await ev(FAKE); await ev(MIC)
            await ev("""(()=>{localStorage.setItem('ge-azkey','abcd-test-key-1234');Object.assign(store.sh,{unit:'s',src:{base:1},lev:0,ord:'seq',sp:1,listen:1,mode:'ov',reps:1,judge:'last',line:80,retry:0,auto:3,en:'show',gap:1,qs:1,grace:3});
              store.pn.ask='never';store.pn.hist={};store.pn.weak={};SH.pool=null;store.sh.i={};if(typeof shMicRelease==='function')shMicRelease();render();})()""")
            r5 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));const it=shCur(),i0=shIdx();const toks=it.en.split(' ');
              window.__segs=[__mkseg(toks.map((t,i)=>__W(t.replace(/[.,!?]/g,''),i===1?45:92,i===1?[{Phoneme:'θ',PronunciationAssessment:{AccuracyScore:20,NBestPhonemes:[{Phoneme:'s',Score:90}]}}]:[],(5+i*4)*1e6,3e6)),86)];
              const ph=[];document.querySelector('[data-sh="go"]').click();
              for(let k=0;k<200;k++){await W(100);const p=SH.phase;if(p&&ph[ph.length-1]!==p)ph.push(p);if(store.pn.n>0&&SH.res)break;}
              const card=document.getElementById('shCard'),res=SH.res;const pa=__pnlog.find(x=>x[0]==='pa'),ap=__pnlog.find(x=>x[0]==='apply');
              const o={ph,ref:pa&&pa[1],mis:pa&&pa[4],ap,cont:__pnlog.some(x=>x[0]==='cont'),once:__pnlog.some(x=>x[0]==='once'),write:(__pnlog.find(x=>x[0]==='write')||[])[1],
                cfg:(__pnlog.find(x=>x[0]==='cfg')||[]).slice(1),lang:(__pnlog.find(x=>x[0]==='lang')||[])[1],en:it.en,
                pron:res&&res.pron,bars:card.querySelectorAll('.shscore .shsc').length*4,words:card.querySelectorAll('.pnw').length,red:card.querySelectorAll('.pnw.pn-r').length,
                pace:(card.querySelector('.shpace')||{}).textContent||'',hist:store.pn.hist[it.k],n:store.pn.n,day:store.sh.day.n,run:SH.running,mic:!!window.__micC,ec:window.__micC&&window.__micC.audio.echoCancellation};
              const w=card.querySelector('.pnw.pn-r');if(w){w.click();o.phx=(document.getElementById('shPh')||{}).textContent||'';const x=document.querySelector('#shPh [data-sh="phclose"]');if(x)x.click();}
              for(let k=0;k<80&&shIdx()===i0;k++)await W(100);o.moved=shIdx()===i0+1;
              shStop();o.on=SH.on;if(typeof shMicRelease==='function')shMicRelease();o.tracks=window.__micStream.getTracks().map(t=>t.readyState);return o;})()""")   # 12/31b から、止めてもしばらくつないだまま。切ったら ended
            chk(r5['ref'] == await ev("pnRef(" + repr(r5['en']) + ")") and r5['mis'] is False and r5['ap'] == ['apply', 'IPA', 3] and r5['cont'] and not r5['once'] and r5['write'] and r5['cfg'] == ['abcd-test-key-1234', 'japaneast'] and r5['lang'] == 'en-US',
                f"5 SDK に渡す 文 {str(r5['ref'])[:40]}・ぬけは自分で数える {r5['mis'] is False}・{r5['ap']}・連続認識 {r5['cont']}・{r5['write']}バイト・{r5['cfg']}")
            chk(any('お手本を聞く' in x for x in r5['ph']) and any('重ねて言う' in x for x in r5['ph']) and any(('判定' in x or '合格' in x or '次へ' in x) for x in r5['ph']) and r5['pron'] and r5['bars'] == 4 and r5['red'] == 1
                and '速さ' in r5['pace'] and '遅れ' in r5['pace'] and r5['hist'] and r5['n'] == 1 and r5['day'] >= 1 and r5['mic'] and r5['ec'] and '/s/ に近い' in r5.get('phx', '') and r5['moved'] and not r5['on'] and all(t == 'ended' for t in r5['tracks']),
                f"5 重ねて言う 流れ {r5['ph'][:5]}・点数 {r5['pron']}・語 {r5['words']}（赤 {r5['red']}）・{r5['pace'][:60]}・記録 {r5['hist']}・自動で次へ {r5['moved']}・マイクを閉じる {r5['tracks']}")
            # ---------- 6 ----------
            r6 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));Object.assign(store.sh,{mode:'rp',reps:1,judge:'solo',listen:0,auto:'off'});SH.pool=null;render();
              const it=shCur();window.__segs=[__mkseg(it.en.split(' ').map((t,i)=>__W(t.replace(/[.,!?]/g,''),88,[],(3+i*4)*1e6,3e6)),90)];
              const beeps=[];const OC=AudioContext.prototype.createOscillator;AudioContext.prototype.createOscillator=function(){beeps.push(1);return OC.call(this);};
              const ph=[];const n0=store.pn.n;document.querySelector('[data-sh="go"]').click();
              for(let k=0;k<250;k++){await W(100);const p=SH.phase;if(p&&ph[ph.length-1]!==p)ph.push(p);if(store.pn.n>n0&&SH.waiting)break;}shStop();
              AudioContext.prototype.createOscillator=OC;
              const caps=__pnlog.filter(x=>x[0]==='write').length;
              return {ph,beeps:beeps.length,mode:SH.res&&SH.res.mode,n:store.pn.n-n0,run:SH.running,on:SH.on,lag:SH.res&&SH.res.lag,
                txt:(document.querySelector('#shRes .shscore')||{}).textContent||''};})()""")
            chk(any('あとについて言う' in x for x in r6['ph']) and any('ひとりで' in x for x in r6['ph']) and r6['beeps'] >= 2 and r6['mode'] == 'solo' and r6['n'] == 1 and not r6['run'] and not r6['on'] and r6['lag'] is None and 'ひとりで' in r6['txt'],
                f"6 あとについて＋最後にひとりで 流れ {r6['ph'][:6]}・合図 {r6['beeps']}・判定 {r6['mode']}（{r6['n']}回）・止まってマイクを閉じる {not r6['on']}")
            # ---------- 7 ----------
            r7 = await ev("""(()=>{const s1=__mkseg([__W('I',90,[],0,2e6),__W('think',50,[],3e6,3e6),__W('um',80,[],7e6,1e6)],80,0,1e7),s2=__mkseg([__W('right',70,[],2e7,3e6)],60,2e7,1e7);
              s1.NBest[0].Words[2].PronunciationAssessment.ErrorType='None';
              const r=shAgg("I think that's right.",[s1,s2]);return {w:r.words.map(x=>x.w+':'+(x.e==='Omission'?'ぬけ':Math.round(x.s))),comp:Math.round(r.comp),acc:Math.round(r.acc),ins:r.ins,flu:Math.round(r.flu),pron:r.pron,first:r.first,last:r.last};})()""")
            chk(r7['w'] == ['I:90', 'think:50', "that's:ぬけ", 'right:70'] and r7['comp'] == 75 and r7['acc'] == 70 and r7['ins'] == 1 and r7['flu'] == 70 and r7['first'] == 0 and abs(r7['last'] - 2.3) < 1e-6,
                f"7 並べ方 {r7}")
            # ---------- 8 ----------
            r8 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));const o={};Object.assign(store.sh,{mode:'rp',reps:1,judge:'last',listen:0,auto:'off',retry:0});
              window.__mode='401';document.querySelector('[data-sh="go"]').click();for(let k=0;k<120&&!/鍵か場所/.test(SH.msg);k++)await W(100);o.e401=/鍵か場所/.test(SH.msg);
              shStop();await W(100);
              window.__mode='nomatch';document.querySelector('[data-sh="go"]').click();for(let k=0;k<120&&!/聞き取れません/.test(SH.msg);k++)await W(100);o.nm=/聞き取れません/.test(SH.msg);
              shStop();await W(100);
              window.__mode='ok';store.pn.ask='every';PN.ok=false;const n0=store.pn.n;document.querySelector('[data-sh="go"]').click();
              for(let k=0;k<120&&!document.querySelector('[data-sh="ano"]');k++)await W(100);o.ask=!!document.querySelector('[data-sh="ano"]');
              document.querySelector('[data-sh="ano"]').click();await W(300);o.no=store.pn.n===n0&&/送りませんでした/.test(SH.msg);shStop();store.pn.ask='never';return o;})()""")
            chk(r8['e401'] and r8['nm'] and r8['ask'] and r8['no'], f"8 失敗のとき {r8}")
            # ---------- 9 ----------
            r9 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));localStorage.removeItem('ge-azkey');render();const o={nokey:!!document.querySelector('#view .pnnokey')};
              const n0=__pnlog.filter(x=>x[0]==='cont').length,c0=store.pn.n;window.__micC=null;if(typeof shMicRelease==='function')shMicRelease();document.querySelector('[data-sh="go"]').click();
              for(let k=0;k<120&&!/鍵がないので/.test(SH.msg);k++)await W(100);o.msg=/鍵がないので/.test(SH.msg);o.mic=!!window.__micC;o.sent=__pnlog.filter(x=>x[0]==='cont').length-n0;o.rec=store.pn.n-c0;
              shStop();return o;})()""")
            chk(r9['nokey'] and r9['msg'] and r9['mic'] and r9['sent'] == 0 and r9['rec'] == 0, f"9 鍵がないとき {r9}")
            # ---------- 10 ----------
            r10 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));localStorage.setItem('ge-azkey','abcd-test-key-1234');Object.assign(store.sh,{mode:'ov',listen:2,auto:'on'});render();
              document.querySelector('[data-sh="go"]').click();for(let k=0;k<50&&!SH.on;k++)await W(100);const on=SH.on;go('home');const off=!SH.on&&!SH.running,tr=window.__micStream.getTracks().map(t=>t.readyState);
              store.mesub='sh';go('me');document.querySelector('[data-sh="go"]').click();for(let k=0;k<50&&!SH.on;k++)await W(100);const on2=SH.on;
              Object.defineProperty(document,'visibilityState',{configurable:true,get:()=>'hidden'});document.dispatchEvent(new Event('visibilitychange'));
              const off2=!SH.on&&!SH.running;delete document.visibilityState;
              ACT.mesub('me');const me=!!document.querySelector('#view .subnav.mesub')&&!document.getElementById('shCard');ACT.mesub('sh');
              return {on,off,tr,on2,off2,me,ph:SH.phase};})()""")
            chk(r10['on'] and r10['off'] and all(t == 'ended' for t in r10['tr']) and r10['on2'] and r10['off2'] and r10['me'], f"10 移る・画面が消える → 止まる {r10}")
            # ---------- 11 ----------
            r11 = await ev("""(async()=>{const o={};delete window.SpeechSDK;PN.sdkP=null;
              try{const S=await pnSdk();o.load=!!S&&typeof S.PronunciationAssessmentConfig==='function'&&typeof S.SpeechRecognizer==='function'&&S.CancellationReason&&S.CancellationReason.Error!==undefined;
                const t0=Date.now();try{await shCall('Hello there.',new Int16Array(16000));o.res='ok';}catch(e){o.res=e&&e.pn;o.txt=pnErrText(e);}o.ms=Date.now()-t0;
              }catch(e){o.err=String(e&&e.message||e);}return o;})()""")
            chk(r11.get('load') and r11.get('res') in ('cancel', 'timeout', 'nomatch') and r11.get('ms', 99999) < 40000 and r11.get('txt'),
                f"11 本物の部品 読みこみ {r11.get('load')}・送れないとき {r11.get('res')}（{round(r11.get('ms', 0) / 1000, 1)}秒）{(r11.get('txt') or '')[:30]}・{r11.get('err', '')}")
            # ---------- 12 ----------
            r12 = await ev("""(()=>{const w=WHATSNEW.find(x=>x.v==='2026-12-29a');go('home');ACT.pngo();const a=tab==='me'&&store.mesub==='sh';go('home');ACT.shgo();const b=tab==='me'&&store.mesub==='sh';
              return {wn:!!w&&/シャドーイング/.test(w.t)&&w.go==='act:shgo',a,b,appv:APPV};})()""")
            e = [x for x in real_errors(errs) if 'speech' not in x.lower() and 'websocket' not in x.lower()]
            chk(r12['wn'] and r12['a'] and r12['b'] and r12['appv'] >= '2026-12-29a' and not e, f"12 お知らせ {r12['wn']}・pngo {r12['a']}・shgo {r12['b']}・版 {r12['appv']}・ページのエラー {e[:3]}")
            await b.close()
    finally:
        srv.terminate()
    print(f'==== OK {len(ok)} ／ NG {len(ng)}')
    return not ng
if __name__ == '__main__':
    sys.exit(0 if asyncio.run(features(sys.argv[1] if len(sys.argv) > 1 else None)) else 1)
