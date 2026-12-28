"""2026-12-28d（発音チェック：マイクロソフトの発音評価）を、ヘッドレスのブラウザで確かめる
  python3 dev/test/features_1228d.py [index.html]
本物のマイクロソフトには送らない。SpeechSDK は、にせものに入れかえて確かめる（10 だけ本物の部品を読みこみ、送れないときの動きを見る）
1 練習のタブ「発音チェック」：段階3つ・難易度・前へ／次へ・鍵がないときの案内・360px ではみ出さない・ボタンの字が1文字で折り返さない
2 鍵：この端末だけ（localStorage）。store には入らない・末尾4文字だけ見せる
3 録った声：16kHz にして前後の無音を切る・WAV を作る・送る前の確認が出る
4 判定：にせの SDK に正しい設定（鍵・場所・en-US・お手本の文・音ごと・IPA）で渡す → 点数の棒・語の色・聞き取られた英語・記録・今月の秒数・苦手な語
5 語を押すと、音ごとの点数と「→ /s/ に近い」
6 失敗のとき：鍵ちがい（401）・聞き取れない・枠の使い切り（429）の言葉
7 「今後は聞かずに送る」・段階（かたまり・文）・前へ／次へ・おまかせ
8 一覧の中身の文のマイク → 発音チェックの画面（その文）・閉じる
9 マイク（にせの音）で録って、自動で止まる
10 本物の部品（speech-sdk-1.53.0.min.js）を読みこめる・設定を作れる・送れないときはエラーになり、止まらない
11 お知らせ・ページのエラー"""
import asyncio, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
from pwh import site_for, serve, open_page, real_errors
from playwright.async_api import async_playwright
ng = []; ok = []
def chk(c, m):
    (ok if c else ng).append(m); print(('OK ' if c else 'NG ') + m)
FAKE = r"""(()=>{
  const log=window.__pnlog=[];let mode='ok';window.__pnmode=m=>mode=m;
  const R={RecognizedSpeech:3,NoMatch:0,Canceled:1};
  const J={RecognitionStatus:'Success',DisplayText:'I think that is right.',NBest:[{Display:'I think that is right.',
    PronunciationAssessment:{AccuracyScore:71.5,FluencyScore:88,CompletenessScore:100,PronScore:76.2},
    Words:[{Word:'I',PronunciationAssessment:{AccuracyScore:98,ErrorType:'None'},Phonemes:[{Phoneme:'aɪ',PronunciationAssessment:{AccuracyScore:98}}]},
      {Word:'think',PronunciationAssessment:{AccuracyScore:42,ErrorType:'Mispronunciation'},Phonemes:[
        {Phoneme:'θ',PronunciationAssessment:{AccuracyScore:18,NBestPhonemes:[{Phoneme:'s',Score:90},{Phoneme:'θ',Score:20}]}},
        {Phoneme:'ɪ',PronunciationAssessment:{AccuracyScore:85}},{Phoneme:'ŋ',PronunciationAssessment:{AccuracyScore:70}},{Phoneme:'k',PronunciationAssessment:{AccuracyScore:90}}]},
      {Word:'that',PronunciationAssessment:{AccuracyScore:66,ErrorType:'None'},Phonemes:[]},
      {Word:'is',PronunciationAssessment:{AccuracyScore:0,ErrorType:'Omission'},Phonemes:[]},
      {Word:'right',PronunciationAssessment:{AccuracyScore:83,ErrorType:'None'},Phonemes:[]}]}]};
  window.SpeechSDK={
    ResultReason:R,PropertyId:{SpeechServiceResponse_JsonResult:23},OutputFormat:{Detailed:1},
    PronunciationAssessmentGradingSystem:{HundredMark:2},PronunciationAssessmentGranularity:{Phoneme:1},
    SpeechConfig:{fromSubscription:(k,r)=>{const c={k,r};log.push(['cfg',k,r]);return c;}},
    AudioStreamFormat:{getWaveFormatPCM:(a,b,c)=>({a,b,c})},
    AudioInputStream:{createPushStream:f=>({f,n:0,write(b){this.n+=b.byteLength;log.push(['write',b.byteLength,f.a]);},close(){log.push(['close']);}})},
    AudioConfig:{fromStreamInput:s=>({s})},
    SpeechRecognizer:function(cfg,ac){this.cfg=cfg;log.push(['lang',cfg.speechRecognitionLanguage]);
      this.recognizeOnceAsync=(ok,ng)=>setTimeout(()=>{
        if(mode==='ok')ok({reason:R.RecognizedSpeech,properties:{getProperty:()=>JSON.stringify(J)}});
        else if(mode==='nomatch')ok({reason:R.NoMatch,properties:{getProperty:()=>''}});
        else ok({reason:R.Canceled,properties:{getProperty:()=>''},__err:mode});},50);
      this.close=()=>log.push(['rzclose']);},
    PronunciationAssessmentConfig:function(ref,g,gr,mis){this.ref=ref;log.push(['pa',ref,g,gr,mis]);this.applyTo=()=>log.push(['apply',this.phonemeAlphabet,this.nbestPhonemeCount]);},
    CancellationDetails:{fromResult:r=>({ErrorCode:1,errorDetails:r.__err==='401'?'WebSocket upgrade failed: Authentication error (401). Please check subscription information':r.__err==='429'?'Quota exceeded (429)':'x'})},
  };
})()"""
TONE = "(()=>{const sr=48000,f=new Float32Array(sr*1.8);for(let i=Math.floor(sr*0.3);i<Math.floor(sr*1.3);i++)f[i]=0.3*Math.sin(2*Math.PI*300*i/sr);return f;})()"
async def features(index):
    index = index or os.path.join(REPO, 'index.html')
    site = site_for(index); srv = serve(site, 9406)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
            ctx, pg, errs = await open_page(b, 9406, vp=(360, 760), ready=False)
            ev = pg.evaluate
            for _ in range(480):
                if await ev("typeof A!=='undefined'&&A.ready&&typeof DS!=='undefined'&&!!DS.base"): break
                await asyncio.sleep(0.5)
            await ev("A.saveStop=true;try{localStorage.removeItem('ge-azkey')}catch(e){}")
            # ---------- 1 ----------
            r1 = await ev("""(()=>{go('practice');store.tr.sub='st';render();const sb=[...document.querySelectorAll('.subnav button')].map(b=>b.textContent.trim());
              ACT.trsub('pn');const v=document.getElementById('view'),t=v.textContent;
              // ボタンの中で、最後の行が1文字だけ（日本語の語の途中で折り返す）のものを探す
              const lone=el=>{const R=document.createRange(),tw=document.createTreeWalker(el,NodeFilter.SHOW_TEXT),tops=[];while(tw.nextNode()){const n=tw.currentNode;for(let i=0;i<n.length;i++){if(!n.data[i].trim())continue;R.setStart(n,i);R.setEnd(n,i+1);const rc=R.getClientRects()[0];if(rc)tops.push(Math.round(rc.top));}}
                if(!tops.length)return false;const rows=[...new Set(tops)].sort((a,b)=>a-b),last=rows[rows.length-1];return rows.length>1&&tops.filter(t=>Math.abs(t-last)<3).length===1;};
              const bad=[...v.querySelectorAll('button')].filter(x=>x.offsetParent&&lone(x)).map(x=>x.textContent.trim());
              const S=document.documentElement;
              return {sb,steps:[...v.querySelectorAll('.setrow .seg[aria-label="段階"] button')].map(b=>b.textContent),nokey:!!v.querySelector('.pnnokey'),card:!!v.querySelector('.pncard'),
                en:(v.querySelector('.pnen')||{}).textContent,ipa:!!v.querySelector('.pnipa .ipa'),model:!!v.querySelector('[data-pn="model"]'),nav:(v.querySelector('.pnnav span')||{}).textContent,
                bad,sw:[S.scrollWidth,S.clientWidth],set:/鍵と通信の設定/.test(t)};})()""")
            chk(any('発音' in x for x in r1['sb']) and r1['steps'] == ['単語', 'かたまり', '文'] and r1['nokey'] and r1['card'] and r1['en'] and r1['ipa'] and r1['model'] and '/ 7275' in r1['nav'] and not r1['bad'] and r1['sw'][0] <= r1['sw'][1] and r1['set'],
                f"1 画面 {r1['sb'][-1:]}・段階 {r1['steps']}・鍵なしの案内 {r1['nokey']}・{r1['en']}・{r1['nav']}・折り返し {r1['bad']}・はみ出し {r1['sw']}")
            os.makedirs('/tmp/shots', exist_ok=True); await pg.screenshot(path='/tmp/shots/1228d_page.png', full_page=False)
            # ---------- 2 ----------
            r2 = await ev("""(()=>{document.querySelector('details.setp[data-fold="s:PN"]').open=true;
              document.getElementById('pnKeyIn').value='abcdEF0123456789testkey9876';document.getElementById('pnRgIn').value=' Japan East ';ACT.pnkey();
              const v=document.getElementById('view');return {ls:localStorage.getItem('ge-azkey'),inStore:JSON.stringify(store).includes('testkey'),rg:pnRegion(),
                hint:/末尾 9876/.test(v.textContent),full:v.innerHTML.includes('abcdEF0123456789testkey9876'),nokey:!!v.querySelector('.pnnokey')};})()""")
            chk(r2['ls'] == 'abcdEF0123456789testkey9876' and not r2['inStore'] and r2['rg'] == 'japaneast' and r2['hint'] and not r2['full'] and not r2['nokey'],
                f"2 鍵 この端末だけ {bool(r2['ls'])}・store に入らない {not r2['inStore']}・場所 {r2['rg']}・末尾だけ {r2['hint']}・全部は出さない {not r2['full']}")
            # ---------- 3 ----------
            await ev(FAKE)
            r3 = await ev("""(()=>{const card=document.querySelector('#pnCardW .pncard');pnFinish(%s,48000,card);
              const box=card.querySelector('.pnmsgbox');return {n:PN.pcm&&PN.pcm.length,dur:PN.dur,wav:PN.wav&&PN.wav.size,url:!!PN.url,ask:box.className.includes('pn-ask'),txt:box.textContent,
                mine:!card.querySelector('[data-pn="mine"]').disabled,go:!!box.querySelector('[data-pn="go"]')};})()""" % TONE)
            chk(r3['n'] and 1.0 <= r3['dur'] <= 1.8 and r3['wav'] == 44 + r3['n'] * 2 and r3['url'] and r3['ask'] and 'KB' in r3['txt'] and r3['mine'] and r3['go'],
                f"3 録った声 {r3['n']}サンプル・{round(r3['dur'], 2)}秒・WAV {r3['wav']}・確認 {r3['ask']}（{r3['txt'][:40]}…）")
            # ---------- 4 ----------
            r4 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));store.pn.weak={};const it=PN.item;
              document.querySelector('#pnCardW [data-pn="go"]').click();for(let i=0;i<40&&PN.busy;i++)await W(100);await W(100);
              const card=document.querySelector('#pnCardW .pncard'),L=window.__pnlog;
              return {cfg:L.find(x=>x[0]==='cfg'),lang:(L.find(x=>x[0]==='lang')||[])[1],pa:L.find(x=>x[0]==='pa'),apply:L.find(x=>x[0]==='apply'),write:L.find(x=>x[0]==='write'),close:L.some(x=>x[0]==='close'),rz:L.some(x=>x[0]==='rzclose'),
                ref:it.en,bars:[...card.querySelectorAll('.pnb')].map(b=>b.querySelector('span').textContent+':'+b.querySelector('em').textContent),
                words:[...card.querySelectorAll('.pnwords .pnw')].map(b=>b.className.split(' ').find(c=>c.startsWith('pn-'))),heard:(card.querySelector('.pnheard')||{}).textContent,
                hist:store.pn.hist[it.k],sec:store.pn.sec,n:store.pn.n,use:(document.getElementById('pnUse')||{}).textContent,weak:Object.keys(store.pn.weak),msg:(card.querySelector('.pnmsg')||{}).textContent};})()""")
            chk(r4['cfg'] == ['cfg', 'abcdEF0123456789testkey9876', 'japaneast'] and r4['lang'] == 'en-US' and r4['pa'][1] == r4['ref'].replace('’', "'") and r4['pa'][2:] == [2, 1, True]
                and r4['apply'][1:] == ['IPA', 3] and r4['write'][2] == 16000 and r4['close'] and r4['rz'],
                f"4 SDK に渡す 鍵・場所 {r4['cfg'][2]}・{r4['lang']}・文「{r4['pa'][1]}」・{r4['pa'][2:]}・{r4['apply'][1:]}・{r4['write'][1]}バイト")
            chk(r4['bars'] == ['総合:76', '正確さ:72', '流暢さ:88', '言えた割合:100'] and r4['words'] == ['pn-g', 'pn-r', 'pn-y', 'pn-o', 'pn-g'] and 'I think' in (r4['heard'] or '')
                and r4['hist'] and r4['hist']['b'] == 76 and r4['n'] == 1 and r4['sec'] > 0.9 and '1回' in r4['use'] and set(r4['weak']) == {'i', 'think', 'that', 'is', 'right'} and 'think' in r4['msg'],
                f"4 結果 {r4['bars']}・語の色 {r4['words']}・記録 {r4['hist']}・今月 {r4['n']}回 {r4['sec']}秒・苦手 {r4['weak']}")
            await pg.screenshot(path='/tmp/shots/1228d_result.png', full_page=False)
            # ---------- 5 ----------
            r5 = await ev("""(()=>{const card=document.querySelector('#pnCardW .pncard');card.querySelectorAll('.pnwords .pnw')[1].click();const ph=card.querySelector('.pnph');
              return {open:!ph.hidden,ps:[...ph.querySelectorAll('.pnp')].map(x=>x.className.split(' ').find(c=>c.startsWith('pn-'))+':'+x.querySelector('b').textContent),near:/→ \\/s\\/ に近い/.test(ph.textContent),
                model:!!ph.querySelector('[data-pn="wmodel"]'),wtry:!!ph.querySelector('[data-pn="wtry"]'),ipa:!!ph.querySelector('.ipa')};})()""")
            chk(r5['open'] and r5['ps'] == ['pn-r:/θ/', 'pn-g:/ɪ/', 'pn-y:/ŋ/', 'pn-g:/k/'] and r5['near'] and r5['model'] and r5['wtry'] and r5['ipa'],
                f"5 音ごと {r5['ps']}・→ /s/ に近い {r5['near']}・この語のお手本 {r5['model']}・この語だけ練習 {r5['wtry']}")
            # ---------- 6 ----------
            r6 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms)),out={};
              for(const m of ['401','nomatch','429']){window.__pnmode(m);const card=document.querySelector('#pnCardW .pncard');pnFinish(%s,48000,card);
                const g=card.querySelector('[data-pn="go"]');if(g)g.click();else pnAssess(card);for(let i=0;i<40&&PN.busy;i++)await W(100);await W(50);
                out[m]=card.querySelector('.pnmsgbox').textContent;}
              window.__pnmode('ok');return out;})()""" % TONE)
            chk('鍵か場所' in r6['401'] and '聞き取れません' in r6['nomatch'] and '無料の枠' in r6['429'], f"6 失敗の言葉 401：{r6['401'][:20]}…・聞き取れない：{r6['nomatch'][:20]}…・429：{r6['429'][:20]}…")
            # ---------- 7 ----------
            r7 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms)),out={};PN.ok=false;store.pn.ask='once';
              let card=document.querySelector('#pnCardW .pncard');pnFinish(%s,48000,card);card.querySelector('[data-pn="never"]').click();for(let i=0;i<40&&PN.busy;i++)await W(100);
              out.ask=store.pn.ask;PN.ok=false;card=document.querySelector('#pnCardW .pncard');pnFinish(%s,48000,card);out.noask=!card.querySelector('[data-pn="go"]');for(let i=0;i<40&&PN.busy;i++)await W(100);
              out.res=!!card.querySelector('.pnscore');store.pn.ask='once';
              const i0=store.pn.i.w;document.querySelector('[data-pn="next"]').click();out.next=store.pn.i.w-i0;document.querySelector('[data-pn="prev"]').click();out.prev=store.pn.i.w===i0;
              document.querySelector('[data-pn="prev"]').click();out.wrap=store.pn.i.w===pnPool().length-1||i0>0;
              document.querySelector('[data-pn="rand"]').click();out.rand=store.pn.i.w>=0;
              return out;})()""" % (TONE, TONE))
            r7b = await ev("""(()=>{const d=document.createElement('div'),b=document.createElement('button');b.dataset.key='step';d.appendChild(b);ACT.pnset('b',b);const v=document.getElementById('view');
              const o={b:[(v.querySelector('.pnen')||{}).textContent,(v.querySelector('.pnnote')||{}).textContent,(v.querySelector('.pnnav span')||{}).textContent]};
              ACT.pnset('s',b);o.s=[(v.querySelector('.pnen')||{}).textContent,(v.querySelector('.pnnav span')||{}).textContent];
              const l=document.createElement('button');l.dataset.key='lv';d.appendChild(l);ACT.pnset('1',l);o.lv1=(v.querySelector('.pnnav span')||{}).textContent;ACT.pnset('0',l);ACT.pnset('w',b);return o;})()""")
            chk(r7['ask'] == 'never' and r7['noask'] and r7['res'] and r7['next'] == 1 and r7['prev'] and r7['rand'] and '聞こえ方' in (r7b['b'][1] or '') and '/ 157' in r7b['b'][2] and '/ 3137' in r7b['s'][1] and '/ 3137' not in r7b['lv1'],
                f"7 聞かずに送る {r7['ask']} {r7['noask']}・次へ {r7['next']}・かたまり {r7b['b']}・文 {r7b['s']}・Lv1 {r7b['lv1']}")
            # ---------- 8 ----------
            r8 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));go('mot');render();document.querySelector('#moList li.row .txt[data-act="unopen"]').click();await W(300);
              const d=document.getElementById('unDlg'),mics=d.querySelectorAll('.unlist .unmic').length,lis=d.querySelectorAll('.unlist li').length;
              const en=d.querySelectorAll('.unlist li')[0].querySelector('p[lang=en]').textContent;d.querySelectorAll('.unlist .unmic')[0].click();await W(300);
              const p=document.getElementById('pnDlg'),o={mics,lis,open:p.open,en:(p.querySelector('.pnen')||{}).textContent===en,model:!!p.querySelector('[data-pn="model"]'),un:d.open,playing:PL.prog&&PL.prog.name==='one'};
              p.querySelector('[data-pn="close"]').click();await W(100);o.closed=!p.open;d.close();return o;})()""")
            chk(r8['mics'] == r8['lis'] and r8['mics'] > 0 and r8['open'] and r8['en'] and r8['model'] and r8['closed'], f"8 一覧の中身のマイク {r8['mics']}/{r8['lis']}・開く {r8['open']}・その文 {r8['en']}・閉じる {r8['closed']}")
            # ---------- 9 ----------
            r9 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));PN.ok=false;store.pn.ask='once';
              navigator.mediaDevices.getUserMedia=async()=>{const ac=new AudioContext(),o=ac.createOscillator(),g=ac.createGain(),d=ac.createMediaStreamDestination();o.frequency.value=320;g.gain.value=0;o.connect(g);g.connect(d);o.start();
                setTimeout(()=>g.gain.value=0.5,300);setTimeout(()=>g.gain.value=0,1500);return d.stream;};
              go('practice');ACT.trsub('pn');const card=document.querySelector('#pnCardW .pncard');card.querySelector('[data-pn="rec"]').click();await W(500);
              const on=card.querySelector('[data-pn="rec"]').getAttribute('aria-pressed'),lbl=card.querySelector('[data-pn="rec"] span').textContent;
              for(let i=0;i<60&&PN.rec;i++)await W(100);
              return {on,lbl,stopped:!PN.rec,n:PN.pcm&&PN.pcm.length,ask:!!document.querySelector('#pnCardW .pncard [data-pn="go"]')};})()""")
            chk(r9['on'] == 'true' and r9['lbl'] == '止める' and r9['stopped'] and (r9['n'] or 0) > 8000 and r9['ask'], f"9 マイクで録る 録音中 {r9['on']}（{r9['lbl']}）・自動で止まる {r9['stopped']}・{r9['n']}サンプル・確認 {r9['ask']}")
            # ---------- 10 ----------
            r10 = await ev("""(async()=>{const o={};delete window.SpeechSDK;PN.sdkP=null;
              try{const S=await pnSdk();o.load=!!S&&typeof S.PronunciationAssessmentConfig==='function';
                const c=S.SpeechConfig.fromSubscription('x','japaneast');c.speechRecognitionLanguage='en-US';
                const pa=new S.PronunciationAssessmentConfig('Hello there.',S.PronunciationAssessmentGradingSystem.HundredMark,S.PronunciationAssessmentGranularity.Phoneme,true);
                pa.phonemeAlphabet='IPA';pa.nbestPhonemeCount=3;o.json=pa.properties.getProperty(S.PropertyId.PronunciationAssessment_Json)||'';
                const t0=Date.now();try{await pnCall('Hello there.',new Int16Array(16000));o.res='ok';}catch(e){o.res=e&&e.pn;o.txt=pnErrText(e);}o.ms=Date.now()-t0;
              }catch(e){o.err=String(e&&e.message||e);}return o;})()""")
            chk(r10.get('load') and ('Phoneme' in r10.get('json', '') or r10.get('json') == '') and r10.get('res') in ('cancel', 'timeout') and r10.get('ms', 99999) < 35000 and r10.get('txt'),
                f"10 本物の部品 読みこみ {r10.get('load')}・設定 {r10.get('json', '')[:60]}・送れないとき {r10.get('res')}（{round(r10.get('ms', 0) / 1000, 1)}秒）{(r10.get('txt') or '')[:30]}・{r10.get('err', '')}")
            # ---------- 11 ----------
            r11 = await ev("""(()=>{const w=WHATSNEW.find(x=>x.v==='2026-12-28d');return {wn:!!w&&/発音チェック/.test(w.t)&&w.go==='act:pngo',appv:APPV};})()""")
            e = [x for x in real_errors(errs) if 'speech' not in x.lower() and 'websocket' not in x.lower()]
            chk(r11['wn'] and r11['appv'] >= '2026-12-28d' and not e, f"11 お知らせ {r11['wn']}・版 {r11['appv']}・ページのエラー {e[:3]}")
            await b.close()
    finally:
        srv.terminate()
    print(f'==== OK {len(ok)} ／ NG {len(ng)}')
    return not ng
if __name__ == '__main__':
    sys.exit(0 if asyncio.run(features(sys.argv[1] if len(sys.argv) > 1 else None)) else 1)
