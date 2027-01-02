"""2027-01-02c（指をふれたまま止まって読んでいるときも、次へ進まない・語を音ごとに分けた直し方・同じ音の教材）を確かめる
  python3 dev/test/features_0102c.py [index.html]
1 指をふれたまま長押しで touchcancel が来ても（指はまだふれている）、進まない。そのあと指をはなすと数え直して次へ
2 指をふれたまま動かさずに8秒：進まない。はなすと数え直して次へ
3 秒読みの最後の瞬間にふれても進まない
4 指を少しずつ動かしている（touchmove）あいだも進まない
5 練習中は長押しの文字の選択を出さない（user-select: none）。止めるともどる
6 お知らせ・版・ページのエラー
7 語を音ごとに分ける：water は w・ɔ・t・ɚ の順、t は母音にはさまれて「ラ」、/ɔ/ は「ア」と「オ」の中間、同じ音の語の例、その音の教材ボタン
8 同じ音の教材：/ɔ/ をふくむ単語・熟語・文だけでセットを組む（どの項目にも /ɔ/ がある）。「‹ もとのセットにもどる」で元にもどる
9 くり返しても上がらない音：同じ語で2回以上、点が上がらないと、判定の下と語の説明に、その音の教材へとぶボタン。上がったときは出ない
10 判定の下（抑揚のグラフの下）のボタンを押すと、その音の教材にとんで、そのまま練習が始まる
11 苦手な音の一覧にも、その音の教材ボタン
12 360・390 の幅：語の説明・とぶボタンが横にはみ出さず、ボタンの文字が切れず、1文字だけの折り返しもない"""
import asyncio, sys, os, time
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
from pwh import site_for, serve, open_page, real_errors
from features_0102b import TO_CD
from features_1231c import boot
from playwright.async_api import async_playwright
ng = []; ok = []
def chk(c, m):
    (ok if c else ng).append(m); print(('OK ' if c else 'NG ') + m)
T = """const T=(type,n)=>{const ts=n?[new Touch({identifier:1,target:document.body,clientX:30,clientY:400})]:[];document.body.dispatchEvent(new TouchEvent(type,{bubbles:true,touches:ts,changedTouches:[new Touch({identifier:1,target:document.body,clientX:30,clientY:400})]}));};"""
async def wait_move(pg, ev, k, limit=60):
    t0 = time.time()
    for _ in range(limit):
        await pg.wait_for_timeout(100)
        if await ev("(k=>shCur().k!==k)", k): return time.time() - t0
    return 99
async def features(index):
    index = index or os.path.join(REPO, 'index.html')
    site = site_for(index); srv = serve(site, 9441)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
            ctx, pg, errs = await open_page(b, 9441, vp=(390, 844), ready=False)
            ev = pg.evaluate
            await boot(pg)
            await ev("""(()=>{Object.assign(store.sh,{unit:'s',src:{base:1},lev:0,ord:'seq',sp:1,listen:0,mode:'rp',reps:1,judge:'last',line:80,retry:0,auto:3,en:'show',ja:'on',ipa:'on',grp:'',cue:'off',tmode:'go'});
              store.pn.ask='never';SH.list=null;SH.pool=null;const P=shPool(),i0=Math.max(0,P.findIndex(x=>shNW(x)>=5&&x.ps.length===1));shSetIdx(i0);SHTI.cx=0;})()""")
            # 1 長押しで touchcancel
            s1 = await ev(TO_CD)
            r1 = await ev("(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));" + T + "T('touchstart',1);await W(600);T('touchcancel',0);await W(4000);return {cd:!!SH.cd,busy:!!(SH.cd&&SH.cd.busy),k:shCur().k,ph:SH.phase};})()")
            await ev("(()=>{" + T + "T('touchstart',1);T('touchend',0);})()")
            d1 = await wait_move(pg, ev, s1['k'])
            chk(r1['cd'] and r1['busy'] and r1['k'] == s1['k'] and '見ているあいだ' in r1['ph'] and 2.9 <= d1 <= 5, f"1 長押しの touchcancel のあと4.6秒 進まない {r1['k']==s1['k']}・はなして {d1:.1f}秒で次へ")
            await ev("(()=>{shStop();render();})()")
            # 2 動かさずに8秒
            s2 = await ev(TO_CD)
            r2 = await ev("(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));" + T + "T('touchstart',1);await W(8000);return {cd:!!SH.cd,k:shCur().k};})()")
            await ev("(()=>{" + T + "T('touchend',0);})()")
            d2 = await wait_move(pg, ev, s2['k'])
            chk(r2['cd'] and r2['k'] == s2['k'] and 2.9 <= d2 <= 5, f"2 ふれたまま8秒 進まない {r2['k']==s2['k']}・はなして {d2:.1f}秒で次へ")
            await ev("(()=>{shStop();render();})()")
            # 3 最後の瞬間
            s3 = await ev(TO_CD)
            r3 = await ev("(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));await W(2850);document.body.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true,pointerType:'mouse'}));await W(2000);return {cd:!!SH.cd,k:shCur().k};})()")
            await ev("(()=>{document.body.dispatchEvent(new PointerEvent('pointerup',{bubbles:true,pointerType:'mouse'}));})()")
            d3 = await wait_move(pg, ev, s3['k'])
            chk(r3['cd'] and r3['k'] == s3['k'] and 2.9 <= d3 <= 5, f"3 最後の瞬間にふれる 進まない {r3['k']==s3['k']}・はなして {d3:.1f}秒で次へ")
            await ev("(()=>{shStop();render();})()")
            # 4 touchmove
            s4 = await ev(TO_CD)
            r4 = await ev("(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));" + T + "T('touchstart',1);for(let i=0;i<14;i++){T('touchmove',1);await W(300);}return {cd:!!SH.cd,k:shCur().k};})()")
            await ev("(()=>{" + T + "T('touchend',0);})()")
            d4 = await wait_move(pg, ev, s4['k'])
            chk(r4['cd'] and r4['k'] == s4['k'] and 2.9 <= d4 <= 5, f"4 指を動かしている 進まない {r4['k']==s4['k']}・はなして {d4:.1f}秒で次へ")
            # 5 選択を出さない
            r5 = await ev("(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));const v=document.getElementById('view');const on=getComputedStyle(v).userSelect||getComputedStyle(v).webkitUserSelect;shStop();render();await W(100);const off=getComputedStyle(v).userSelect||getComputedStyle(v).webkitUserSelect;return {on,off,run:!!SH.running};})()")
            chk(r5['on'] == 'none' and r5['off'] != 'none', f"5 練習中は選択を出さない {r5}")
            r6 = await ev("(()=>{const w=WHATSNEW.find(x=>x.v==='2027-01-02c');return {wn:!!w&&/ふれたまま/.test(w.t),appv:APPV};})()")
            e = [x for x in real_errors(errs) if 'speech' not in x.lower() and 'websocket' not in x.lower()]
            chk(r6['wn'] and r6['appv'] >= '2027-01-02c' and not e, f"6 お知らせ {r6['wn']}・版 {r6['appv']}・ページのエラー {e[:3]}")
            # 7 音ごとに分ける
            r7 = await ev("""(()=>{const h=shPhFixHTML({w:'water',s:58,ph:[{p:'w',s:90},{p:'ɔ',s:55,nb:[{p:'oʊ'}]},{p:'t',s:62},{p:'ɚ',s:50}]});const d=document.createElement('div');d.innerHTML=h;
              const seg=[...d.querySelectorAll('.shseg b')].map(x=>x.textContent),kana=(d.querySelector('.shfixk b')||{}).textContent||'',ex=[...d.querySelectorAll('.shexw')].map(x=>x.textContent),ps=[...d.querySelectorAll('[data-sh="phset"]')].map(x=>x.dataset.p);
              return {seg,kana,ex,ps,t:d.textContent,items:d.querySelectorAll('.shfixi').length};})()""")
            chk(r7['seg'] == ['/w/', '/ɔ/', '/t/', '/ɚ/'] and 'ラ' in r7['kana'] and '「ア」と「オ」の中間' in r7['t'] and 'ラ」と「ダ」の間' in r7['t'] and '/oʊ/ に近く聞こえました' in r7['t'] and len(r7['ex']) >= 3 and 'water' not in r7['ex'] and 'ɔ' in r7['ps'] and r7['items'] == 3,
                f"7 音に分ける {r7['seg']}・カタカナ {r7['kana']}・同じ音の語 {r7['ex'][:5]}・教材ボタン {r7['ps']}")
            # 8 同じ音の教材
            r8 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));if(SH.running||SH.on)shStop();SH.list=null;SH.tmp=null;SH.res=null;store.mesub='sh';go('me');render();await W(100);const k0=shCur().k;
              window.__noGo=true;const og=window.shResume;window.shResume=()=>{};const ok=shPhSet('ɔ');window.shResume=og;await W(200);
              const L=SH.list,ty={};let all=true;for(const x of L.items){ty[x.ty]=(ty[x.ty]||0)+1;if(!x.ps.some(q=>shIpaToks(q.ipa||'').includes('ɔ')))all=false;}
              const bk=document.querySelector('#shCard [data-sh="phback"]'),bt=bk?bk.parentElement.textContent:'';const name=L.name,ph=L.ph,n=L.items.length;
              bk&&bk.click();await W(150);return {ok,name,ph,n,ty,all,bt,back:SH.list===null&&shCur().k===k0};})()""")
            chk(r8['ok'] and r8['ph'] == 'ɔ' and r8['n'] >= 12 and r8['ty'].get('w', 0) >= 3 and r8['ty'].get('i', 0) >= 2 and (r8['ty'].get('s', 0) + r8['ty'].get('b', 0)) >= 4 and r8['all'] and 'もとのセットにもどる' in r8['bt'] and r8['back'],
                f"8 /ɔ/ の教材 {r8['n']}こ {r8['ty']}・どれにも /ɔ/ {r8['all']}・もどる {r8['back']}")
            # 9 くり返しても上がらない音
            r9 = await ev("""(()=>{const it=shWordItem('water'),R=s=>({pron:s,acc:s,flu:90,comp:100,words:[{w:'water',s,ph:[{p:'w',s:90},{p:'ɔ',s},{p:'t',s:70},{p:'ɚ',s:80}]}]});delete store.pn.weak.water;
              shRecord(it,R(60),1);const a1=shStuck('water').length,j1=shPhJumpHTML(R(60));shRecord(it,R(58),1);const S=shStuck('water').map(o=>o.c+':'+o.L.join('>')),j2=shPhJumpHTML(R(58)),c2=shWordChronicHTML(R(58).words[0]);
              shRecord(it,R(85),1);const a3=shStuck('water').filter(o=>o.c==='ɔ').length;delete store.pn.weak.water;
              return {a1,j1:!!j1&&/やっても上がって/.test(j1),S,j2:/2回やっても上がっていません（60→58）/.test(j2)&&/data-p="ɔ"/.test(j2),c2:/data-sh="phset" data-p="ɔ"/.test(c2),a3};})()""")
            chk(r9['a1'] == 0 and not r9['j1'] and 'ɔ:60>58' in r9['S'] and r9['j2'] and r9['c2'] and r9['a3'] == 0, f"9 上がらない音 {r9}")
            # 10 判定のすぐ下のボタン → その音の教材で練習が始まる
            await ev("(()=>{if(SH.running||SH.on)shStop();SH.list=null;SH.tmp=null;SH.back=null;SH.pool=null;const P=shPool(),i0=Math.max(0,P.findIndex(x=>shNW(x)>=5&&x.ps.length===1));shSetIdx(i0);render();})()")
            await ev("""(()=>{const ws=pnRef(shCur().en).split(' ').filter(t=>shNorm(t)).map(t=>t.replace(/^[^A-Za-z0-9']+|[^A-Za-z0-9']+$/g,'').toLowerCase());const w=ws[2];store.pn.weak[w]=Object.assign(store.pn.weak[w]||{n:2,s:60},{pl:{'θ':[30,30]}});window.__w10=w;})()""")
            s10 = await ev(TO_CD)
            r10 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));const j=document.querySelector('#shCard .shphj'),sc=document.querySelector('#shCard #shRes');const pos=j&&sc?j.getBoundingClientRect().top-sc.getBoundingClientRect().bottom:999;
              const t=j?j.textContent:'';const b=j&&j.querySelector('[data-sh="phset"]');const k0=shCur().k;b&&b.click();for(let i=0;i<40;i++){await W(100);if(SH.running&&SH.list&&SH.list.ph)break;}
              const o={t,pos,ph:SH.list&&SH.list.ph,run:!!SH.running,k0};shStop();render();await W(100);const bk=document.querySelector('#shCard [data-sh="phback"]');bk&&bk.click();await W(150);o.back=shCur().k===k0&&!SH.list;return o;})()""")
            chk('θ' in r10['t'] and 'やっても上がっていません' in r10['t'] and r10['pos'] >= 0 and r10['ph'] == 'θ' and r10['run'] and r10['back'], f"10 判定の下「{r10['t'][:40]}…」(すき間 {r10['pos']:.0f}px)・教材 {r10['ph']}・始まる {r10['run']}・もどる {r10['back']}")
            await ev("(()=>{delete store.pn.weak[window.__w10];})()")
            # 11 苦手な音の一覧
            r11 = await ev("""(()=>{const Z=store.pn.phs||(store.pn.phs={});const keep=JSON.stringify(Z);Z['ɔ']={n:6,s:300,r:4};store.pn.weak.talk={n:3,s:150,l:50,b:55,ph:{'ɔ':[3,150]}};let h='';try{h=shPhTabHTML();}catch(e){h='ERR '+e.message;}
              store.pn.phs=JSON.parse(keep);delete store.pn.weak.talk;return {b:/data-sh="phset" data-p="ɔ"/.test(h),e:h.slice(0,4)==='ERR '?h:''};})()""")
            chk(r11['b'] and not r11['e'], f"11 苦手な音の一覧に教材ボタン {r11}")
            # 12 360・390 の幅
            lay = []
            for vw in (360, 390):
                await pg.set_viewport_size({'width': vw, 'height': 800})
                r12 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));if(SH.running||SH.on)shStop();store.mesub='sh';render();await W(120);
                  store.pn.weak.water={n:2,s:118,l:58,b:60,pl:{'ɔ':[60,58]}};SH.res={pron:58,acc:58,flu:90,comp:100,words:[{w:'water',s:58,ph:[{p:'w',s:90},{p:'ɔ',s:58,nb:[{p:'oʊ'}]},{p:'t',s:62},{p:'ɚ',s:50}]}]};SH.item=shCur();shUpd();await W(80);
                  const box=document.getElementById('shPh');box.hidden=false;box.innerHTML=pnPhHTML(SH.res.words[0],0);await W(80);
                  const de=document.documentElement,bad=[],one=[];for(const e of document.querySelectorAll('#shCard button:not(.shwd), #shCard .shseg')){if(!e.offsetParent)continue;if(e.scrollWidth>e.clientWidth+1)bad.push(e.textContent.trim().slice(0,20));
                    const r=document.createRange();r.selectNodeContents(e);const rs=[...r.getClientRects()].filter(x=>x.width>0);if(e.tagName==='BUTTON'&&rs.length>1){const last=rs[rs.length-1];if(last.width<20)one.push(e.textContent.trim().slice(0,20));}}
                  const o={ov:de.scrollWidth>de.clientWidth,bad,one,j:!!document.querySelector('#shCard .shphj'),chr:!!box.querySelector('.shchr'),segs:box.querySelectorAll('.shseg').length};
                  box.hidden=true;box.innerHTML='';delete store.pn.weak.water;SH.res=null;shUpd();return o;})()""")
                lay.append((vw, r12))
                await pg.screenshot(path=f'/tmp/f0102c_{vw}.png', full_page=False)
            await pg.set_viewport_size({'width': 390, 'height': 844})
            chk(all(not r['ov'] and not r['bad'] and not r['one'] and r['j'] and r['chr'] and r['segs'] == 4 for _, r in lay), f"12 幅 {lay}")
            await b.close()
    finally:
        srv.terminate()
    print(f'==== OK {len(ok)} ／ NG {len(ng)}')
    return not ng
if __name__ == '__main__':
    sys.exit(0 if asyncio.run(features(sys.argv[1] if len(sys.argv) > 1 else None)) else 1)
