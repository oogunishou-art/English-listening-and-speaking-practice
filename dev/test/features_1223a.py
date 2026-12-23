"""2026-12-23a（バッジ・目標・10分ごとの知らせを、声ではなく画面の上の小さな表示に）を、ヘッドレスのブラウザで確かめる
  python3 dev/test/features_1223a.py [index.html]
1 聞いている途中に新しいバッジ：声（queueCue）を出さず、小さな表示（#pop .pp-badge・段階の色 bt0〜4・名前）。押すと 記録 ＞ バッジ
2 今日の目標の達成・今週の目標・自己ベスト・英語の筋力：声を出さず、小さな表示
3 今日の学習が10分きざみ：声を出さず「今日の学習 10分」（60分は「1時間」・70分は「1時間10分」）。「進み具合を表示」をしないにすると出ない
4 音声につなげる合図：ふつうの番組は空、セット練習は「セットの終わりを声で」のときだけ（pset など）
5 ドライブモードの上にも見える（いちばん上の要素）・押しても画面は変えない（閉じるだけ）
6 3つまで・4.5秒で消える・360px ではみ出さない
7 設定の行・説明・お知らせ・ページのエラー"""
import asyncio, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
from pwh import site_for, serve, open_page, real_errors
from playwright.async_api import async_playwright
ng = []; ok = []
def chk(c, m):
    (ok if c else ng).append(m); print(('OK ' if c else 'NG ') + m)
SPY = "(()=>{window.__q=[];const f=window.queueCue;window.queueCue=function(k){window.__q.push(k);return f.apply(this,arguments);};})()"
POPS = "[...document.querySelectorAll('#pop .pp')].map(e=>({c:e.className,t:e.querySelector('b').textContent,s:(e.querySelector('small')||{}).textContent||'',i:e.querySelector('.pi').className}))"
async def features(index):
    index = index or os.path.join(REPO, 'index.html')
    site = site_for(index); srv = serve(site, 9401)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch()
            ctx, pg, errs = await open_page(b, 9401, vp=(360, 760), ready=False)
            ev = pg.evaluate
            for _ in range(480):
                if await ev("typeof A!=='undefined'&&A.ready&&typeof DS!=='undefined'&&!!DS.base"): break
                await asyncio.sleep(0.5)
            await ev("A.saveStop=true")
            await ev(SPY)
            clear = "document.querySelectorAll('#pop .pp').forEach(e=>e.remove());window.__q=[]"
            # ---------- 1 ----------
            await ev(clear)
            r1 = await ev("""(()=>{const P0=PL.prog,p0=PL.playing;PL.prog=WS;PL.playing=true;store.habit.voice=true;
              const H=store.habit;H.bInit=true;H.bVer=2;H.badges={};store.plays=store.plays||{};for(const p of DS.base.phrases.slice(0,120))store.plays[p.id]=1;
              const got=checkBadges();PL.prog=P0;PL.playing=p0;return {got:got.length,q:window.__q.slice()};})()""")
            P = await ev(POPS)
            bp = [x for x in P if 'pp-badge' in x['c']]
            chk(r1['got'] > 0 and not r1['q'] and len(bp) == 1 and bp[0]['t'].startswith('新しいバッジ') and bp[0]['s'] and ' bt' in bp[0]['i'],
                f"1 新しいバッジ：声なし（{r1['q']}）・小さな表示 {bp}")
            await pg.click('#pop .pp-badge'); await asyncio.sleep(0.5)
            r1b = await ev("({tab,sub:store.rec.sub,n:document.querySelectorAll('#pop .pp').length})")
            chk(r1b['tab'] == 'rec' and r1b['sub'] == 'badge', f"1 押すと 記録 ＞ バッジ：{r1b}")
            # ---------- 2 ----------
            await ev(clear)
            r2 = await ev("""(()=>{const P0=PL.prog,p0=PL.playing;PL.prog=WS;PL.playing=true;const H=store.habit,k=dayKey();
              H.goalType='min';H.goal=5;delete H.goalDays[k];store.log[k]=Math.max(store.log[k]||0,400);goalCheck(k);
              H.wkDone='';const T=wkTarget();store.log[k]=Math.max(store.log[k],T.t*60+60);weekCheck();
              H.rank=0;H.rankV=3;rankCheck();
              PL.prog=P0;PL.playing=p0;return {q:window.__q.slice()};})()""")
            await asyncio.sleep(0.1)
            P = await ev(POPS); ks = [__import__('re').search(r'pp-(\w+)', x['c']).group(1) for x in P]
            chk(not r2['q'] and 'goal' in ks and 'week' in ks and any('今日の目標を達成' in x['t'] for x in P), f"2 目標・今週の目標・英語の筋力：声なし（{r2['q']}）・表示 {[(x['t'], x['s']) for x in P]}")
            # ---------- 3 ----------
            await ev(clear)
            r3 = await ev("""(()=>{const pr=WS,k=dayKey();store.habit.ptip=true;const out=[];
              progCheck(pr,590,610,k);progCheck(pr,3590,3610,k);progCheck(pr,4190,4210,k);progCheck(pr,100,200,k);
              const a=[...document.querySelectorAll('#pop .pp-time b')].map(e=>e.textContent);
              document.querySelectorAll('#pop .pp').forEach(e=>e.remove());store.habit.ptip=false;progCheck(pr,1190,1210,k);
              const b=document.querySelectorAll('#pop .pp-time').length;store.habit.ptip=true;return {a,b,q:window.__q.slice()};})()""")
            chk(r3['a'] == ['今日の学習 10分', '今日の学習 1時間', '今日の学習 1時間10分'] and r3['b'] == 0 and not r3['q'],
                f"3 10分きざみ：{r3['a']}・表示しないとき {r3['b']}・声 {r3['q']}")
            # ---------- 4 ----------
            r4 = await ev("""(()=>{const a=progCueNames(PROGS.MIX||PROGS.AUTO||{name:'MIX'});store.habit.pvoice=true;const b=progCueNames(WS);store.habit.pvoice=false;const c=progCueNames(WS);store.habit.pvoice=true;
              return {a,b:b.filter(x=>/^pset|^wsgoal/.test(x)).length,bp:b.some(x=>/^pm|^pk/.test(x)),c:c.length};})()""")
            chk(r4['a'] == [] and r4['b'] >= 2 and not r4['bp'] and r4['c'] == 0, f"4 合図：ふつうの番組 {r4['a']}・セット練習 {r4['b']}・10分の声なし・声を切ると {r4['c']}")
            # ---------- 5 ----------
            await ev(clear)
            await ev("store.driveOK=true;save();go('home');render();openDrive()"); await asyncio.sleep(0.6)
            dv = await ev("document.body.classList.contains('driving')")
            await ev("pop({k:'badge',t:'新しいバッジ',s:'テスト',tier:2,go:()=>ACT.gobadge()})"); await asyncio.sleep(0.4)
            r5 = await ev("""(()=>{const e=document.querySelector('#pop .pp');const r=e.getBoundingClientRect();const top=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);
              return {top:!!top&&(top===e||e.contains(top)),z:getComputedStyle(document.getElementById('pop')).zIndex,dvz:getComputedStyle(document.querySelector('.drive')).zIndex,y:Math.round(r.top)};})()""")
            await pg.click('#pop .pp'); await asyncio.sleep(0.5)
            r5b = await ev("({driving:document.body.classList.contains('driving'),n:document.querySelectorAll('#pop .pp').length,tab})")
            chk(dv and r5['top'] and int(r5['z']) > int(r5['dvz']) and r5b['driving'] and r5b['n'] == 0,
                f"5 ドライブモードの上に見える {r5}・押すと閉じるだけ {r5b}")
            await ev("closeDrive()"); await asyncio.sleep(0.3)
            # ---------- 6 ----------
            await ev(clear)
            await ev("for(let i=0;i<5;i++)pop({k:'pr',t:'自己ベスト更新 とても長い名前の記録です '+i,s:'1日の再生回数 1,234回（これまで 1,000回）ほかの説明が続きます'})"); await asyncio.sleep(0.4)
            r6 = await ev("({n:document.querySelectorAll('#pop .pp').length,last:[...document.querySelectorAll('#pop .pp b')].map(e=>e.textContent.slice(-1)),SW:document.documentElement.scrollWidth,W:document.documentElement.clientWidth,pw:Math.round(document.querySelector('#pop .pp').getBoundingClientRect().right)})")
            await asyncio.sleep(5.0)
            r6b = await ev("document.querySelectorAll('#pop .pp').length")
            chk(r6['n'] == 3 and r6['last'] == ['2', '3', '4'] and r6['SW'] <= r6['W'] and r6['pw'] <= r6['W'] and r6b == 0, f"6 3つまで {r6}・4.5秒で消える（残り {r6b}）")
            os.makedirs('/tmp/shots', exist_ok=True)
            await ev("pop({k:'badge',t:'新しいバッジ 2個',s:'再生 1,000回・連続 7日',tier:2});pop({k:'time',t:'今日の学習 30分',s:'今日覚えたもの 8個'})"); await asyncio.sleep(0.4)
            await pg.screenshot(path='/tmp/shots/1223a_pop.png', clip={'x': 0, 'y': 0, 'width': 360, 'height': 140})
            # ---------- 7 ----------
            await ev("store.rec.sub='sum';go('rec');render()"); await asyncio.sleep(0.4)
            r7 = await ev("""({rows:[...view.querySelectorAll('.setrow,.row,label,p.label')].map(e=>e.textContent).filter(t=>/進み具合を表示|セットの終わりを声で|達成したら声で|進み具合を声で/.test(t)).map(t=>t.slice(0,12)),
              hint:/進み具合を表示」：/.test(view.textContent)&&!/と声で知らせます/.test(view.textContent),w:WHATSNEW.some(x=>x.v==='2026-12-23a'&&/声ではなく小さな表示/.test(x.t))})""")
            e = real_errors(errs)
            chk(any('進み具合を表示' in x for x in r7['rows']) and any('セットの終わりを声で' in x for x in r7['rows']) and not any('達成したら声で' in x or '進み具合を声で' in x for x in r7['rows'])
                and r7['hint'] and r7['w'] and not e, f"7 設定の行 {r7['rows']}・説明 {r7['hint']}・お知らせ {r7['w']}・ページのエラー {e[:3]}")
            await b.close()
    finally:
        srv.terminate()
    print(f'==== OK {len(ok)} ／ NG {len(ng)}')
    return not ng
if __name__ == '__main__':
    sys.exit(0 if asyncio.run(features(sys.argv[1] if len(sys.argv) > 1 else None)) else 1)
