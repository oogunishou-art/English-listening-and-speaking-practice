"""2026-12-31c（シャドーイング：続きから再開・つづきの帯・ドライブモードの発音記号）を確かめる
  python3 dev/test/features_1231c.py [index.html]
1 ドライブモード：発音記号を出す（設定が「見せる」のとき）。判定のあとも。その場で発音記号・訳を切りかえる
2 メニューの続き：今日のシャドーイングを3つめで止め、アプリを開き直しても 3 / n から。上の帯と今日のボタンが「続きから」。押すとその教材から始まる
3 メニューは設定を変えてもやめない。「メニューをやめる」・最後まで行く・きのうの今日のぶん は覚えを消す
4 いつもの練習の続き：開き直しても同じ教材。上の帯に単元と何番目か。「続きから始める」でその教材から
5 同じ英文を1つにまとめる前に覚えていたキーでも、英文でさがして同じ教材から
6 360px・横で、帯とドライブモードがはみ出さない・ボタンの字が1文字で折り返さない
7 お知らせ・版・ページのエラー"""
import asyncio, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
from pwh import site_for, serve, open_page, real_errors
from features_1229a import FAKE, MIC, LONE, OPEN
from features_1230a import SEGS
from playwright.async_api import async_playwright
ng = []; ok = []
def chk(c, m):
    (ok if c else ng).append(m); print(('OK ' if c else 'NG ') + m)
async def boot(pg):
    ev = pg.evaluate
    for _ in range(1200):
        if await ev("typeof A!=='undefined'&&A.ready&&typeof DS!=='undefined'&&!!DS.base"): break
        await asyncio.sleep(0.5)
    for _ in range(60):
        if await ev("typeof ME!=='undefined'&&!!ME.state"): break
        await asyncio.sleep(0.5)
    await ev("A.saveStop=true;A.netOK=true;localStorage.setItem('ge-azkey','abcd-test-key-1234')")
    await ev(FAKE); await ev(MIC); await ev(OPEN)
async def features(index):
    index = index or os.path.join(REPO, 'index.html')
    site = site_for(index); srv = serve(site, 9428)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
            ctx, pg, errs = await open_page(b, 9428, vp=(390, 844), ready=False)
            ev = pg.evaluate
            await boot(pg)
            await ev("""(()=>{Object.assign(store.sh,{unit:'s',src:{base:1},lev:0,ord:'seq',sp:1,listen:0,mode:'rp',reps:1,judge:'last',line:80,retry:0,auto:'off',en:'show',ja:'on',ipa:'on',grp:'',cue:'off',dm:10,slen:'all',tdl:'mid'});
              store.pn.ask='never';Object.assign(store.pn,{hist:{},weak:{},phs:{},days:{},log:[],tot:0,file:{},rv:{},phd:{},pc:{}});store.sh.lst=null;SH.list=null;SH.pool=null;SH.base=null;store.sh.i={};store.sh.at={};
              const P=shPool();shSetIdx(Math.max(0,P.findIndex(x=>shNW(x)>=5&&x.ps.length===1&&x.ps[0].ipa)));store.mesub='sh';go('me');render();save();})()""")
            # ---------- 1 ----------
            r1 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));store.driveOK=true;shDvOpen();await W(400);const d=document.getElementById('shDv'),o={};
              o.ipa=(d.querySelector('.sdv-ipa')||{}).textContent||'';o.tg=[...d.querySelectorAll('[data-sdv="ipa"],[data-sdv="ja"]')].map(b=>b.getAttribute('aria-pressed'));
              """ + SEGS + """d.querySelector('[data-sh="go"]').click();for(let j=0;j<200;j++){await W(100);if(SH.waiting&&SH.res)break;}await W(400);o.ipaRes=!!d.querySelector('.sdv-score')&&!!d.querySelector('.sdv-ipa');shStop();await W(300);
              d.querySelector('[data-sdv="ipa"]').click();await W(300);o.off=!d.querySelector('.sdv-ipa')&&store.sh.ipa==='off';d.querySelector('[data-sdv="ja"]').click();await W(300);o.jaOff=!d.querySelector('.sdv-ja')&&store.sh.ja==='off';
              d.querySelector('[data-sdv="ipa"]').click();d.querySelector('[data-sdv="ja"]').click();await W(300);o.back=!!d.querySelector('.sdv-ipa')&&!!d.querySelector('.sdv-ja');shDvClose();return o;})()""")
            chk(len(r1['ipa']) > 2 and r1['tg'] == ['true', 'true'] and r1['ipaRes'] and r1['off'] and r1['jaOff'] and r1['back'], f"1 ドライブモードの発音記号「{r1['ipa'][:30]}」・判定のあとも {r1['ipaRes']}・切りかえ {r1['off']}/{r1['jaOff']}/{r1['back']}")
            # ---------- 2 ----------
            r2a = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));render();document.querySelector('#view .shtoday [data-sh="today"]').click();await W(400);shStop();await W(200);
              shMove(1);shMove(1);shUpd();await W(100);return {name:SH.list&&SH.list.name,i:SH.list&&SH.list.i,n:SH.list&&SH.list.items.length,k:shCur().k,lst:!!store.sh.lst&&store.sh.lst.i};})()""")
            await pg.reload(); await boot(pg)
            r2 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));render();await W(200);const L=SH.list,rs=document.getElementById('shResume'),tb=document.querySelector('#view .shtoday [data-sh="resume"]');
              const o={name:L&&L.name,i:L&&L.i,n:L&&L.items.length,k:shCur()&&shCur().k,panel:rs?rs.textContent.replace(/\\s+/g,' '):'',today:tb?tb.textContent:'',re:!!document.querySelector('#view .shtoday [data-sh="todayre"]')};
              rs.querySelector('[data-sh="resume"]').click();await W(500);o.run=SH.running;o.item=SH.item&&SH.item.k;shStop();await W(200);return o;})()""")
            chk(r2a['i'] == 2 and r2['name'] == '今日のシャドーイング' and r2['i'] == 2 and r2['n'] == r2a['n'] and r2['k'] == r2a['k'] and '練習中のメニュー' in r2['panel'] and f"3 / {r2a['n']}" in r2['panel']
                and f"（3 / {r2a['n']}）" in r2['today'] and '続き' in r2['today'] and r2['re'] and r2['run'] and r2['item'] == r2a['k'],
                f"2 メニューの続き 止めたとき {r2a['i'] + 1}/{r2a['n']} → 開き直して {r2['i'] + 1 if r2['i'] is not None else None}/{r2['n']}・帯「{r2['panel'][:40]}」・今日のボタン「{r2['today']}」・押すと同じ教材 {r2['item'] == r2a['k']}")
            # ---------- 3 ----------
            r3 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));const o={};const k=shCur().k;
              document.querySelector('#view [data-act="shset"][data-key="unit"][data-arg="i"]').click();await W(200);o.keepUnit=!!SH.list&&shCur().k===k;
              document.querySelector('#view [data-act="shset"][data-key="unit"][data-arg="s"]').click();await W(200);
              document.querySelector('#shResume [data-sh="lend"]').click();await W(200);o.lend=!SH.list&&!store.sh.lst;
              store.sh.tmode='calm';render();   // 2027-01-01b：「どんどん新しく」は最後で次の組に進むので、終わりを見るのは「じっくり」で
              document.querySelector('#view .shtoday [data-sh="today"]').click();await W(300);shStop();await W(100);o.re=!!store.sh.lst;const n=SH.list.items.length;SH.list.i=n-1;shMove(1);await W(100);o.end=!SH.list&&!store.sh.lst;render();
              document.querySelector('#view .shtoday [data-sh="today"]').click();await W(300);shStop();await W(100);store.sh.lst.day='2026-12-30';delete store.sh.tmode;save();return o;})()""")
            await pg.reload(); await boot(pg)
            r3b = await ev("(()=>{render();return {list:!!SH.list,lst:store.sh.lst,panel:(document.querySelector('#shResume small')||{}).textContent||''};})()")
            chk(r3['keepUnit'] and r3['lend'] and r3['re'] and r3['end'] and not r3b['list'] and r3b['lst'] is None and r3b['panel'] == 'いつもの練習',
                f"3 設定を変えてもやめない {r3['keepUnit']}・やめる {r3['lend']}・最後まで {r3['end']}・きのうの分は消す {not r3b['list']}")
            # ---------- 4 ----------
            r4a = await ev("""(()=>{SH.pool=null;const P=shPool();shSetIdx(7);return {k:shCur().k,n:P.length};})()""")
            await pg.reload(); await boot(pg)
            r4 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));render();await W(200);const rs=document.getElementById('shResume'),o={k:shCur().k,panel:rs.textContent.replace(/\\s+/g,' ')};
              rs.querySelector('[data-sh="resume"]').click();await W(500);o.item=SH.item&&SH.item.k;o.run=SH.running;shStop();return o;})()""")
            chk(r4['k'] == r4a['k'] and 'いつもの練習' in r4['panel'] and f"8 / {r4a['n']}" in r4['panel'] and r4['item'] == r4a['k'] and r4['run'], f"4 いつもの練習の続き 同じ教材 {r4['k'] == r4a['k']}・帯「{r4['panel'][:50]}」・押すとその教材 {r4['item'] == r4a['k']}")
            # ---------- 5 ----------
            r5 = await ev("""(()=>{store.sh.unit='i';SH.pool=null;SH.base=null;const P=shPool(),I=shItemsFor('i',[],3).filter(x=>shTxt(x)==='come out'),keep=P.find(x=>shTxt(x)==='come out'),drop=I.find(x=>x.k!==keep.k);
              const sg=shSig();store.sh.at[sg]=drop.k;store.sh.i[sg]=0;const got=shCur();const o={same:got&&shTxt(got)==='come out',fixed:store.sh.at[sg]===keep.k};store.sh.unit='s';SH.pool=null;SH.base=null;render();return o;})()""")
            chk(r5['same'] and r5['fixed'], f"5 まとめる前のキーでも同じ教材 {r5}")
            # ---------- 6 ----------
            lay = []
            for vp in [(360, 740), (844, 390)]:
                await pg.set_viewport_size({'width': vp[0], 'height': vp[1]}); await pg.wait_for_timeout(300)
                lay.append(await ev("""(()=>{document.querySelector('#view .shtoday [data-sh="today"]')&&document.querySelector('#view .shtoday [data-sh="today"]').click();shStop();render();""" + LONE + """
                  const S=document.documentElement,o={vp:innerWidth+'x'+innerHeight,sw:S.scrollWidth<=S.clientWidth,lone:[...document.querySelectorAll('#shResume button,#view .shtoday button')].filter(x=>x.offsetParent&&lone(x)).map(x=>x.textContent.trim())};
                  store.driveOK=true;shDvOpen();SDV.sig='';shDvUpd();const d=document.getElementById('shDv');o.dvOut=[...d.querySelectorAll('button')].filter(b=>{const q=b.getBoundingClientRect();return b.offsetParent&&(q.right>innerWidth+1||q.bottom>innerHeight+1);}).map(b=>b.textContent.trim());
                  o.dvLone=[...d.querySelectorAll('button')].filter(x=>x.offsetParent&&lone(x)).map(x=>x.textContent.trim());shDvClose();document.querySelector('[data-sh="lend"]')&&document.querySelector('[data-sh="lend"]').click();return o;})()"""))
            await pg.set_viewport_size({'width': 390, 'height': 844})
            chk(all(x['sw'] and not x['lone'] and not x['dvOut'] and not x['dvLone'] for x in lay), f"6 はみ出し・1文字 {lay}")
            # ---------- 7 ----------
            r7 = await ev("(()=>{const w=WHATSNEW.find(x=>x.v==='2026-12-31c');return {wn:!!w&&/続きから/.test(w.t)&&w.go==='act:shgo',appv:APPV};})()")
            e = [x for x in real_errors(errs) if 'speech' not in x.lower() and 'websocket' not in x.lower()]
            chk(r7['wn'] and r7['appv'] >= '2026-12-31c' and not e, f"7 お知らせ {r7['wn']}・版 {r7['appv']}・ページのエラー {e[:3]}")
            await b.close()
    finally:
        srv.terminate()
    print(f'==== OK {len(ok)} ／ NG {len(ng)}')
    return not ng
if __name__ == '__main__':
    sys.exit(0 if asyncio.run(features(sys.argv[1] if len(sys.argv) > 1 else None)) else 1)
