"""2027-01-01c（止める・再開・新しいセットを手もとに・今日のセットは毎回ちがう教材）を確かめる
  python3 dev/test/features_0101c.py [index.html]
1 設定に「止める・再開ボタン」（はじめは左下）
2 練習中（左下）：帯の左に「■ 止める」、右に「⟳ 新しいセット」。右下にすると逆
3 止めると、同じ場所に「▶ 再開」（緑）と案内。押すと続きから始まる。✕ で帯を閉じる
4 判定のあと：左下は「止める・もう一度・次へ」、右下は「次へ・もう一度・止める」
5 新しいセット：前のセットと重ならない（3組続けて）。今日のカードは「新しいセットを始める」が先、「前のセットの続き」も
6 横画面（左下）：ボタンが左、案内が右
7 360x740・390x844：練習中・止めたあと・判定のあと・今日のカードで、はみ出し・1文字の折り返し・ボタンの中の字のはみ出しなし。今日のボタンは1行まるごと
8 お知らせ・版・ページのエラー"""
import asyncio, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
from pwh import site_for, serve, open_page, real_errors
from features_1229a import LONE
from features_0101a import JUDGE
from features_1230a import SEGS
from features_1231c import boot
from playwright.async_api import async_playwright
ng = []; ok = []
def chk(c, m):
    (ok if c else ng).append(m); print(('OK ' if c else 'NG ') + m)
BAR = """(()=>{const b=document.getElementById('shBar');const bs=b&&!b.hidden?[...b.querySelectorAll('.shbarb button')]:[];
  return {vis:!!b&&!b.hidden,st:b?((b.querySelector('.shbarb')||{}).className||''):'',btn:bs.map(x=>x.textContent.trim()),xs:bs.map(x=>Math.round(x.getBoundingClientRect().left)),rs:bs.map(x=>Math.round(x.getBoundingClientRect().right)),
    ph:b?(b.querySelector('.shbph')||{}).textContent||'':'',w:innerWidth,run:!!SH.running,pz:!!SH.paused,res:(()=>{const r=b&&b.querySelector('.shres');return r?getComputedStyle(r).backgroundColor:'';})()};})()"""
START = """(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));""" + SEGS + """if(SH.running||SH.on)shStop();SH.paused=false;SH.res=null;store.mesub='sh';go('me');render();await W(100);document.querySelector('#shCard [data-sh="go"]').click();await W(400);return !!SH.running;})()"""
async def features(index):
    index = index or os.path.join(REPO, 'index.html')
    site = site_for(index); srv = serve(site, 9438)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
            ctx, pg, errs = await open_page(b, 9438, vp=(390, 844), ready=False)
            ev = pg.evaluate
            await boot(pg)
            await ev("""(()=>{Object.assign(store.sh,{unit:'s',src:{base:1},lev:0,ord:'seq',sp:1,listen:0,mode:'rp',reps:1,judge:'last',line:80,retry:0,auto:'off',en:'show',ja:'on',ipa:'on',grp:'',cue:'off',tmode:'go'});delete store.sh.hand;
              store.pn.ask='never';store.sh.lst=null;store.sh.tseen=null;SH.list=null;SH.pool=null;SH.base=null;const P=shPool(),i0=Math.max(0,P.findIndex(x=>shNW(x)>=5&&x.ps.length===1));shSetIdx(i0);
              window.__toasts=[];const T=window.toast;window.toast=m=>{__toasts.push(String(m));try{T(m);}catch(e){}};store.mesub='sh';go('me');render();})()""")
            r1 = await ev("(()=>{const r=document.querySelector('#view [data-act=\"shset\"][data-key=\"hand\"][aria-pressed=\"true\"]')||document.querySelector('#view [data-key=\"hand\"].on,#view [data-key=\"hand\"][aria-checked=\"true\"]');const all=[...document.querySelectorAll('#view [data-key=\"hand\"]')].map(x=>x.textContent);return {all,cur:r?r.dataset.arg:'',hand:store.sh.hand||''};})()")
            chk(len(r1['all']) == 2 and '左下' in r1['all'][0] and '右下' in r1['all'][1] and r1['cur'] in ('left', ''), f"1 設定 {r1}")
            # 2 練習中
            await ev(START); r2l = await ev(BAR)
            await ev("(()=>{store.sh.hand='right';shBtns();})()"); r2r = await ev(BAR)
            await ev("(()=>{delete store.sh.hand;shBtns();})()")
            chk(r2l['run'] and r2l['vis'] and 'r' in r2l['st'].split() and r2l['btn'][0].startswith('■ 止める') and r2l['btn'][1].startswith('⟳ 新しいセット') and r2l['xs'][0] < 30 and r2l['xs'][0] < r2l['xs'][1]
                and r2r['btn'][-1].startswith('■ 止める') and r2r['rs'][-1] > r2r['w'] - 30, f"2 練習中 左 {r2l['btn']} {r2l['xs']}・右 {r2r['btn']} {r2r['rs']}")
            # 3 止める → 再開
            r3 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));const k0=shCur().k;document.querySelector('#shBar .shstop').click();await W(200);const a=""" + BAR + """;
              document.querySelector('#shBar .shres').click();await W(400);const bb={run:!!SH.running,pz:!!SH.paused,same:shCur().k===k0};
              document.querySelector('#shBar .shstop').click();await W(200);document.querySelector('#shBar .shcls').click();await W(100);const c=""" + BAR + """;return {a,bb,c,bp:document.body.classList.contains('shbarp')};})()""")
            a3 = r3['a']
            chk(a3['vis'] and not a3['run'] and a3['pz'] and a3['btn'][0].startswith('▶ 再開') and a3['xs'][0] < 30 and a3['res'] == 'rgb(46, 158, 91)' and '左下の「▶ 再開」' in a3['ph'] and '⟳ 新しいセット' in a3['btn'][1]
                and r3['bb']['run'] and not r3['bb']['pz'] and r3['bb']['same'] and not r3['c']['vis'] and not r3['bp'], f"3 止める→再開 {a3['btn']}・{a3['ph'][:30]}・再開で続き {r3['bb']}・✕で閉じる {not r3['c']['vis']}")
            # 4 判定のあと
            await ev(JUDGE); r4l = await ev(BAR)
            await ev("(()=>{store.sh.hand='right';shBtns();})()"); r4r = await ev(BAR)
            await ev("(()=>{delete store.sh.hand;shStop();render();})()")
            chk([x[:4] for x in r4l['btn']] == ['■ 止め', 'もう一度', '次へ ›'] and [x[:4] for x in r4r['btn']] == ['次へ ›', 'もう一度', '■ 止め'], f"4 判定のあと 左 {r4l['btn']}・右 {r4r['btn']}")
            # 5 新しいセット
            r5 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));store.sh.tseen=null;SH.list=null;render();document.querySelector('#view .shtoday [data-sh="today"]').click();await W(400);
              const A=SH.list.items.map(shTxt);shStop();await W(100);const card=[...document.querySelectorAll('#view .shtoday .shtdb button')].map(x=>x.textContent.trim());
              __toasts=[];shSwitchSet();await W(400);const B=SH.list.items.map(shTxt),b2=SH.list.batch,t=__toasts.slice(-1)[0]||'';shStop();await W(100);render();
              document.querySelector('#view .shtoday [data-sh="todayre"]').click();await W(400);const C=SH.list.items.map(shTxt),b3=SH.list.batch;shStop();
              const sA=new Set(A),sB=new Set(B);return {a:A.length,b:B.length,c:C.length,ab:B.filter(x=>sA.has(x)).length,ac:C.filter(x=>sA.has(x)||sB.has(x)).length,b2,b3,t,card,seen:(store.sh.tseen||{t:[]}).t.length};})()""")
            chk(r5['a'] >= 5 and r5['b'] >= 5 and r5['c'] >= 5 and r5['ab'] == 0 and r5['ac'] == 0 and r5['b2'] == 2 and r5['b3'] == 3 and '新しいセット' in r5['t']
                and r5['card'][0].startswith('▶ 新しいセットを始める') and any(x.startswith('前のセットの続き') for x in r5['card']) and r5['seen'] >= r5['a'] + r5['b'] + r5['c'],
                f"5 新しいセット {r5['a']}→{r5['b']}→{r5['c']}こ・重なり {r5['ab']}/{r5['ac']}・{r5['b2']}組目→{r5['b3']}組目・{r5['t']}・今日のカード {r5['card']}")
            # 6 横画面
            await pg.set_viewport_size({'width': 844, 'height': 390}); await pg.wait_for_timeout(200)
            await ev(START)
            r6 = await ev("(()=>{const b=document.getElementById('shBar'),bb=b.querySelector('.shbarb').getBoundingClientRect(),tp=b.querySelector('.shbtop').getBoundingClientRect();return {bl:Math.round(bb.left),tl:Math.round(tp.left)};})()")
            await ev("(()=>{shStop();render();})()")
            chk(r6['bl'] < r6['tl'] and r6['bl'] < 40, f"6 横画面 ボタン {r6['bl']}・案内 {r6['tl']}")
            # 7 はみ出し
            lay = []
            for vp in [(360, 740), (390, 844)]:
                await pg.set_viewport_size({'width': vp[0], 'height': vp[1]}); await pg.wait_for_timeout(200)
                for stt in ['run', 'pause', 'wait']:
                    if stt == 'run': await ev(START)
                    elif stt == 'pause': await ev("(()=>{document.querySelector('#shBar .shstop').click();})()")
                    else: await ev(JUDGE)
                    await pg.wait_for_timeout(200)
                    lay.append(await ev("(()=>{" + LONE + "const b=document.getElementById('shBar'),bs=[...b.querySelectorAll('button')].filter(x=>x.offsetParent);return {vp:innerWidth+'x'+innerHeight,st:(b.querySelector('.shbarb')||{}).className,sw:document.documentElement.scrollWidth<=innerWidth+1,lone:bs.filter(lone).map(x=>x.textContent.trim()),clip:bs.filter(x=>x.scrollWidth>x.clientWidth+1).map(x=>x.textContent.trim()),out:bs.filter(x=>x.getBoundingClientRect().right>innerWidth+1||x.getBoundingClientRect().left<-1).map(x=>x.textContent.trim())};})()"))
                await ev("(()=>{shStop();SH.paused=false;render();})()")
                for st2 in ['none', 'list']:
                    lay.append(await ev("((st2)=>{if(st2==='none'){SH.list=null;}else{const p=shTodayPlan();SH.list={name:'今日のシャドーイング',items:p.items,i:2,today:true,day:dayKey(),go:true,batch:1};}store.pn.rv=store.pn.rv||{};render();" + LONE + "const c=document.querySelector('#view .shtoday .shtdb'),bs=[...c.querySelectorAll('button')].filter(x=>x.offsetParent),g=c.querySelector('.shtgo');return {vp:innerWidth+'x'+innerHeight,st:'today-'+st2,sw:document.documentElement.scrollWidth<=innerWidth+1,lone:bs.filter(lone).map(x=>x.textContent.trim()),clip:bs.filter(x=>x.scrollWidth>x.clientWidth+1).map(x=>x.textContent.trim()),out:bs.filter(x=>x.getBoundingClientRect().right>innerWidth+1).map(x=>x.textContent.trim()),full:g?Math.round(g.getBoundingClientRect().width)>=Math.round(c.getBoundingClientRect().width)-2:false,g:g?g.textContent:''};})", st2))
                await ev("(()=>{SH.list=null;render();})()")
            await pg.set_viewport_size({'width': 390, 'height': 844})
            chk(all(x['sw'] and not x['lone'] and not x['out'] and not x['clip'] and x.get('full', True) for x in lay), f"7 はみ出し・1文字 {lay}")
            r8 = await ev("(()=>{const w=WHATSNEW.find(x=>x.v==='2027-01-01c');return {wn:!!w&&/再開/.test(w.t),appv:APPV};})()")
            e = [x for x in real_errors(errs) if 'speech' not in x.lower() and 'websocket' not in x.lower()]
            chk(r8['wn'] and r8['appv'] >= '2027-01-01c' and not e, f"8 お知らせ {r8['wn']}・版 {r8['appv']}・ページのエラー {e[:3]}")
            await b.close()
    finally:
        srv.terminate()
    print(f'==== OK {len(ok)} ／ NG {len(ng)}')
    return not ng
if __name__ == '__main__':
    sys.exit(0 if asyncio.run(features(sys.argv[1] if len(sys.argv) > 1 else None)) else 1)
