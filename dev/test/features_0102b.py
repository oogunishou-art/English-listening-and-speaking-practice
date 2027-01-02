"""2027-01-02b（判定を見ているあいだは進まない・前へ次へは出た順番どおり・語の直し方）を確かめる
  python3 dev/test/features_0102b.py [index.html]
1 秒読みのあいだ指（ポインター）をふれていると、秒数がすぎても次へ進まず「見ているあいだは止まっています」。はなすと数え直して次へ
2 タッチ（touchstart〜touchend）でも同じ
3 自分でスクロール（ホイールなど）しているあいだは進まない。止めると数え直して次へ
4 アプリが自分で動かしたスクロール（ユーザーの操作なし）では止まらない
5 止まっているあいだも「次へ ›」で進める。「ここで止まる」も効く
6 前へ・次へ（おまかせ）：出た順番どおりにもどる・進む。いちばん新しいところの「次」だけ新しい教材
7 メニュー：次の組は同じメニューのうしろに足し、前の組にももどれる。メニューの中のおまかせも順番どおりにもどる
8 語の直し方：聞こえた音ごとの直し方・こうする・ぬけ（関数で）。判定の語を押すと説明と「✕ 閉じる」「この語をもう一度言う」、開いているあいだは秒読みが止まり、閉じると数え直して次へ
9 この語をもう一度言う：メニューは消えず、「‹ もとの文にもどる」で同じ文にもどる
10 お知らせ・版・ページのエラー"""
import asyncio, sys, os, time
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
from pwh import site_for, serve, open_page, real_errors
from features_1230a import SEGS
from features_1231c import boot
from playwright.async_api import async_playwright
ng = []; ok = []
def chk(c, m):
    (ok if c else ng).append(m); print(('OK ' if c else 'NG ') + m)
# 判定まで進めて、秒読みが始まるのを待つ
TO_CD = """(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));""" + SEGS + """if(SH.running||SH.on)shStop();SH.paused=false;SH.res=null;SHTI.n=0;SHTI.pd=false;SHTI.t=0;SHTI.s=0;SHTI.ua=0;store.mesub='sh';go('me');render();await W(150);
  document.querySelector('#shCard [data-sh="go"]').click();for(let j=0;j<300;j++){await W(50);if(SH.cd&&SH.res)break;}return {cd:!!SH.cd,k:shCur().k};})()"""
async def features(index):
    index = index or os.path.join(REPO, 'index.html')
    site = site_for(index); srv = serve(site, 9440)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
            ctx, pg, errs = await open_page(b, 9440, vp=(390, 844), ready=False)
            ev = pg.evaluate
            await boot(pg)
            await ev("""(()=>{Object.assign(store.sh,{unit:'s',src:{base:1},lev:0,ord:'seq',sp:1,listen:0,mode:'rp',reps:1,judge:'last',line:80,retry:0,auto:3,en:'show',ja:'on',ipa:'on',grp:'',cue:'off',tmode:'go'});
              store.pn.ask='never';SH.list=null;SH.pool=null;const P=shPool(),i0=Math.max(0,P.findIndex(x=>shNW(x)>=5&&x.ps.length===1));shSetIdx(i0);})()""")
            # 1 ポインター
            s1 = await ev(TO_CD)
            await ev("(()=>{document.body.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true,pointerType:'mouse'}));})()")
            await pg.wait_for_timeout(4500)
            r1a = await ev("(()=>({cd:!!SH.cd,busy:!!(SH.cd&&SH.cd.busy),k:shCur().k,ph:SH.phase}))()")
            await ev("(()=>{document.body.dispatchEvent(new PointerEvent('pointerup',{bubbles:true,pointerType:'mouse'}));})()")
            t0 = time.time()
            for _ in range(60):
                await pg.wait_for_timeout(100)
                if await ev("(k=>shCur().k!==k)", s1['k']): break
            dt = time.time() - t0
            chk(s1['cd'] and r1a['cd'] and r1a['busy'] and r1a['k'] == s1['k'] and '見ているあいだは止まっています' in r1a['ph'] and 2.9 <= dt <= 5.0, f"1 ふれているあいだ 4.5秒たっても進まない {r1a['k']==s1['k']}・「{r1a['ph'][:16]}」・はなして {dt:.1f}秒で次へ")
            await ev("(()=>{shStop();render();})()")
            # 2 タッチ
            s2 = await ev(TO_CD)
            r2 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));let ok2=true;try{const t=new Touch({identifier:1,target:document.body,clientX:20,clientY:300});document.body.dispatchEvent(new TouchEvent('touchstart',{bubbles:true,touches:[t],changedTouches:[t]}));}catch(e){ok2=false;SHTI.n=1;SHTI.t=SHTI.ua=Date.now();}
              await W(4200);const o={real:ok2,cd:!!SH.cd,same:shCur().k===""" + "'" + "'" + """+shCur().k};o.k=shCur().k;
              try{document.body.dispatchEvent(new TouchEvent('touchend',{bubbles:true,touches:[],changedTouches:[]}));}catch(e){SHTI.n=0;SHTI.t=Date.now();}return o;})()""")
            t0 = time.time()
            for _ in range(60):
                await pg.wait_for_timeout(100)
                if await ev("(k=>shCur().k!==k)", s2['k']): break
            dt2 = time.time() - t0
            chk(r2['cd'] and r2['k'] == s2['k'] and 2.9 <= dt2 <= 5.0, f"2 タッチ（本物のタッチ {r2['real']}）4.2秒進まない {r2['k']==s2['k']}・はなして {dt2:.1f}秒で次へ")
            await ev("(()=>{shStop();render();})()")
            # 3 自分でスクロール
            s3 = await ev(TO_CD)
            r3 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));for(let i=0;i<20;i++){document.dispatchEvent(new WheelEvent('wheel',{bubbles:true,deltaY:40}));window.scrollBy(0,i%2?30:-30);await W(200);}
              return {cd:!!SH.cd,k:shCur().k,ph:SH.phase};})()""")
            t0 = time.time()
            for _ in range(60):
                await pg.wait_for_timeout(100)
                if await ev("(k=>shCur().k!==k)", s3['k']): break
            dt3 = time.time() - t0
            chk(r3['cd'] and r3['k'] == s3['k'] and 2.9 <= dt3 <= 5.0, f"3 スクロール 4秒進まない {r3['k']==s3['k']}・止めて {dt3:.1f}秒で次へ")
            await ev("(()=>{shStop();render();})()")
            # 4 アプリのスクロールでは止まらない
            s4 = await ev(TO_CD)
            t0 = time.time()
            r4 = await ev("""(async(k)=>{const W=ms=>new Promise(r=>setTimeout(r,ms));for(let i=0;i<40;i++){window.scrollBy(0,i%2?20:-20);await W(100);if(shCur().k!==k)return {moved:true,i};}for(let i=0;i<30;i++){await W(100);if(shCur().k!==k)return {moved:true,i:40+i};}return {moved:false};})""", s4['k'])
            dt4 = time.time() - t0
            chk(r4['moved'] and dt4 <= 4.5, f"4 アプリのスクロールでは止まらない {r4}・{dt4:.1f}秒で次へ")
            await ev("(()=>{shStop();render();})()")
            # 5 止まっているあいだも次へ・ここで止まる
            s5 = await ev(TO_CD)
            r5 = await ev("""(async(k)=>{const W=ms=>new Promise(r=>setTimeout(r,ms));document.body.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true,pointerType:'mouse'}));await W(500);const nb=document.querySelector('#shBar [data-sh="wnext"]');nb.click();
              document.body.dispatchEvent(new PointerEvent('pointerup',{bubbles:true,pointerType:'mouse'}));await W(600);return {moved:shCur().k!==k};})""", s5['k'])
            await ev("(()=>{shStop();render();})()")
            s5b = await ev(TO_CD)
            r5b = await ev("""(async(k)=>{const W=ms=>new Promise(r=>setTimeout(r,ms));const hb=document.querySelector('#shBar [data-sh="hold"]');if(hb)hb.click();await W(4000);return {hold:!!hb,stay:shCur().k===k,waiting:!!SH.waiting,cd:!!SH.cd};})""", s5b['k'])
            await ev("(()=>{shStop();render();})()")
            r5.update(r5b)
            chk(r5['moved'] and r5['hold'] and r5['stay'] and r5['waiting'] and not r5['cd'], f"5 次へ・ここで止まる {r5}")
            # 6 前へ・次へ（おまかせ）
            r6a = await ev("""(()=>{shStop();SH.list=null;store.sh.hq=null;store.sh.dn=null;Object.assign(store.sh,{ord:'rand',grp:''});SH.pool=null;shSetIdx(3);const K=[shCur().k];
              for(let i=0;i<4;i++){shMove('rand');K.push(shCur().k);}const B=[];for(let i=0;i<4;i++){shMove(-1);B.push(shCur().k);}const F=[];for(let i=0;i<4;i++){shMove(1);F.push(shCur().k);}
              shMove(1);const nw=shCur().k;shMove(-1);const bk=shCur().k;store.sh.ord='seq';return {K,B,F,nw,bk};})()""")
            K = r6a['K']
            chk(len(set(K)) == 5 and r6a['B'] == K[:-1][::-1] and r6a['F'] == K[1:] and r6a['nw'] not in K and r6a['bk'] == K[-1], f"6 前へ・次へ 出た順 {len(set(K))}こ・もどる {r6a['B'] == K[:-1][::-1]}・進む {r6a['F'] == K[1:]}・新しい {r6a['nw'] not in K}")
            # 7 メニュー
            r7 = await ev("""(()=>{store.sh.hq=null;store.sh.dn=null;store.sh.tseen=null;const p=shTodayPlan(),a=p.items.slice(0,3);SH.list={name:'今日のシャドーイング',items:a.map(x=>Object.assign({},x)),i:0,today:true,day:dayKey(),go:true,batch:1};
              shMove(1);shMove(1);shMove(1);const o={i:SH.list.i,n:SH.list.items.length,b:SH.list.batch};shMove(-1);o.back=SH.list.i;shMove(-1);o.back2=SH.list.i;
              SH.list={name:'テストのメニュー',items:shPool().filter(x=>x.ps.length===1).slice(0,8).map(x=>Object.assign({},x)),i:0,day:dayKey()};store.sh.hq=null;store.sh.dn=null;const K=[shCur().k];for(let i=0;i<3;i++){shMove('rand');K.push(shCur().k);}
              const B=[];for(let i=0;i<3;i++){shMove(-1);B.push(shCur().k);}o.rb=JSON.stringify(B)===JSON.stringify(K.slice(0,3).reverse());SH.list=null;return o;})()""")
            chk(r7['i'] == 3 and r7['n'] > 3 and r7['b'] == 2 and r7['back'] == 2 and r7['back2'] == 1 and r7['rb'], f"7 メニュー {r7}")
            # 8 語の直し方
            r8a = await ev("""(()=>{const a=shPhFixHTML({w:'think',s:50,ph:[{p:'θ',s:40,nb:[{p:'s'}]},{p:'ɪ',s:75},{p:'ŋ',s:90}]}),b=shPhFixHTML({w:'go',e:'Omission'}),c=shPhFixHTML({w:'cat',s:70,ph:[{p:'k',s:90},{p:'æ',s:85}]});
              const d=document.createElement('div');d.innerHTML=a;return {a:d.textContent,items:d.querySelectorAll('.shfixi').length,b:/聞き取られませんでした/.test(b),c:/だいたい合っています/.test(c)};})()""")
            chk('/s/ に近く聞こえました' in r8a['a'] and '舌が歯のうしろ' in r8a['a'] and 'こうする' in r8a['a'] and r8a['items'] == 2 and r8a['b'] and r8a['c'], f"8a 直し方 {r8a['items']}こ・「{r8a['a'][:60]}…」")
            s8 = await ev(TO_CD)
            r8b = await ev("""(async(k)=>{const W=ms=>new Promise(r=>setTimeout(r,ms));const ws=[...document.querySelectorAll('#shCard .shwd[data-sh="word"]')],wb=ws.find(b=>{const w=SH.res.words[Number(b.dataset.i)];return w&&shWordItem(w.w).ps[0].key;})||ws[0];wb.click();await W(200);const box=document.getElementById('shPh');
              const o={open:!box.hidden,x:!!box.querySelector('[data-sh="phclose"]'),tr:(box.querySelector('[data-sh="wtry"]')||{}).textContent||'',fix:!!box.querySelector('.shfix')||/直し方|聞き取られ|だいたい合って/.test(box.textContent)};
              await W(4200);o.same=shCur().k===k;o.busy=!!(SH.cd&&SH.cd.busy);o.ph=SH.phase;box.querySelector('[data-sh="phclose"]').click();const t0=Date.now();for(let j=0;j<60;j++){await W(100);if(shCur().k!==k)break;}o.dt=(Date.now()-t0)/1000;o.closed=box.hidden;return o;})""", s8['k'])
            await ev("(()=>{shStop();render();})()")
            chk(r8b['open'] and r8b['x'] and 'この語をもう一度言う' in r8b['tr'] and r8b['same'] and r8b['busy'] and '語の説明' in r8b['ph'] and r8b['closed'] and 2.8 <= r8b['dt'] <= 5, f"8b 語を押す 説明 {r8b['open']}・閉じる {r8b['x']}・「{r8b['tr'].strip()}」・開いているあいだ止まる {r8b['same']}・「{r8b['ph'][:14]}」・閉じて {r8b['dt']:.1f}秒で次へ")
            # 9 この語をもう一度言う
            r9 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));const P=shPool().filter(x=>x.ps.length===1&&shNW(x)>=5).slice(0,4);SH.list={name:'テストのメニュー',items:P.map(x=>Object.assign({},x)),i:1,day:dayKey()};store.mesub='sh';go('me');render();
              const k0=shCur().k,w=shWordItem('good');const b=document.createElement('button');b.dataset.sh='wtry';b.dataset.w='good';document.getElementById('shCard').appendChild(b);b.click();await W(200);
              const o={list:!!SH.list,tmp:!!SH.tmp,cur:shCur().k===w.k,back:!!document.querySelector('#shCard [data-sh="tmpback"]')};document.querySelector('#shCard [data-sh="tmpback"]').click();await W(150);o.tmp2=!!SH.tmp;o.same=shCur().k===k0;o.i=SH.list.i;SH.list=null;return o;})()""")
            chk(r9['list'] and r9['tmp'] and r9['cur'] and r9['back'] and not r9['tmp2'] and r9['same'] and r9['i'] == 1, f"9 この語をもう一度言う {r9}")
            r6 = await ev("(()=>{const w=WHATSNEW.find(x=>x.v==='2027-01-02b');return {wn:!!w&&/見ている/.test(w.t),appv:APPV};})()")
            e = [x for x in real_errors(errs) if 'speech' not in x.lower() and 'websocket' not in x.lower()]
            chk(r6['wn'] and r6['appv'] >= '2027-01-02b' and not e, f"10 お知らせ {r6['wn']}・版 {r6['appv']}・ページのエラー {e[:3]}")
            await b.close()
    finally:
        srv.terminate()
    print(f'==== OK {len(ok)} ／ NG {len(ng)}')
    return not ng
if __name__ == '__main__':
    sys.exit(0 if asyncio.run(features(sys.argv[1] if len(sys.argv) > 1 else None)) else 1)
