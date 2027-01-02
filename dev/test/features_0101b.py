"""2027-01-01b（同じ語をくり返さない・練習中の画面を広く・判定をひと目で）を確かめる
  python3 dev/test/features_0101b.py [index.html]
1 おまかせ（順番）：単元の中で、ひととおり終わるまで同じ英文が出ない。終わるともう一周（知らせる）
2 苦手から：練習したものの点が低いままでも、次は済んでいないもの（同じ語を続けない）
3 メニューの中の「おまかせ」ボタン：同じものを出さずに、最後まで行くと終わる
4 メニューを組むとき同じ英文は1つ（shUniq）。苦手な語のメニュー
5 判定をひと目で：総合点の大きな札・合格／もう少しの色の帯・正確さ・流暢さ・言えた割合の色つきの数字・判定した声
6 練習中は、上の見出し（題とボタン）を隠して細く、下のタブと帯も細く。止めると元にもどる。390x844 で練習の画面が 560px 以上
7 360x740・390x844：判定のあと、はみ出し・1文字の折り返しなし。総合点の帯が上の見出しの下に見える
8 今日のシャドーイング「どんどん新しく」：今日やったものは出ない・新しいもの中心（復習3こ・もう一度2こ・苦手な語2こまで）・聞く1回まで・言う1回・止まる設定でも3秒で次へ
9 終わると次の組を自動で（前の組と重ならない・「2組目」と知らせる）。「じっくり」では終わる
10 自分で選んで練習の箱：種類・レベル・単元（押して選ぶ）・順番。設定の箱には種類の行がない。今日のカードに「進め方」
11 止めるボタンは赤（帯の「止める」とカードの「止める」）
12 お知らせ・版・ページのエラー"""
import asyncio, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
from pwh import site_for, serve, open_page, real_errors
from features_1229a import LONE
from features_0101a import JUDGE
from features_1231c import boot
from playwright.async_api import async_playwright
ng = []; ok = []
def chk(c, m):
    (ok if c else ng).append(m); print(('OK ' if c else 'NG ') + m)
async def features(index):
    index = index or os.path.join(REPO, 'index.html')
    site = site_for(index); srv = serve(site, 9435)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
            ctx, pg, errs = await open_page(b, 9435, vp=(390, 844), ready=False)
            ev = pg.evaluate
            await boot(pg)
            await ev("""(()=>{Object.assign(store.sh,{unit:'w',src:{base:1},lev:0,ord:'rand',sp:1,listen:0,mode:'rp',reps:1,judge:'last',line:80,retry:0,auto:'off',en:'show',ja:'on',ipa:'on',grp:'',cue:'off',wka:'off'});
              store.pn.ask='never';Object.assign(store.pn,{hist:{},weak:{},wk:{}});store.sh.lst=null;store.sh.dn=null;SH.list=null;SH.pool=null;SH.base=null;
              window.__toasts=[];const T=window.toast;window.toast=m=>{__toasts.push(String(m));try{T(m);}catch(e){}};})()""")
            # 1 おまかせ（順番）
            r1 = await ev("""(()=>{const U=shUnits().filter(u=>u.items.length>=6&&u.items.length<=40);const u=U[0];store.sh.grp=u.u;SH.pool=null;const P=shPool(),n=P.length;shSetIdx(0);store.sh.dn=null;__toasts=[];
              const seen=[shTxt(P[shIdx()])];for(let k=0;k<n-1;k++){shMove('rand');seen.push(shTxt(shPool()[shIdx()]));}
              const uniq=new Set(seen).size;const t0=__toasts.length;shMove('rand');return {n,uniq,lapToast:__toasts.slice(t0).some(x=>x.includes('ひととおり')),t0};})()""")
            chk(r1['n'] >= 6 and r1['uniq'] == r1['n'] and r1['t0'] == 0 and r1['lapToast'], f"1 おまかせ（順番） {r1['n']}こ中 {r1['uniq']}こちがう・一周したら知らせる {r1['lapToast']}")
            # 2 苦手から
            r2 = await ev("""(()=>{store.sh.ord='weak';store.sh.grp='';store.sh.unit='w';SH.pool=null;store.sh.dn=null;let P=shPool();shSetIdx(0);const seen=[];
              for(let k=0;k<8;k++){P=shPool();const cur=P[shIdx()];seen.push(shTxt(cur));store.pn.hist[cur.k]={b:30,l:30,n:(store.pn.hist[cur.k]||{n:0}).n+1,s:30,t:Date.now(),u:cur.u,ty:cur.ty};SH.pool=null;shMove(1);}
              return {seen,uniq:new Set(seen).size};})()""")
            chk(r2['uniq'] == 8, f"2 苦手から 8回で {r2['uniq']}こちがう {r2['seen'][:4]}")
            # 3 メニューの中のおまかせ
            r3 = await ev("""(()=>{store.sh.ord='seq';store.sh.unit='s';store.sh.grp='';SH.pool=null;const P=shPool().filter(x=>x.ps.length===1).slice(0,7);SH.list={name:'テストのメニュー',items:P.map(x=>Object.assign({},x)),i:0,day:dayKey()};store.sh.dn=null;
              const seen=[shTxt(SH.list.items[0])];let end='';for(let k=0;k<10;k++){const r=shMove('rand');if(r==='end'){end='end';break;}seen.push(shTxt(SH.list.items[SH.list.i]));}
              return {n:7,uniq:new Set(seen).size,len:seen.length,end,list:!!SH.list};})()""")
            chk(r3['uniq'] == 7 and r3['len'] == 7 and r3['end'] == 'end' and not r3['list'], f"3 メニューのおまかせ {r3['len']}回・{r3['uniq']}こちがう・最後で終わる {r3['end']}")
            # 4 同じ英文は1つ
            r4 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));const a=shWordItem('good'),b=Object.assign({},shWordItem('good'),{k:'e:zz-good'}),c=shWordItem('nice');
              const u=shUniq([a,b,c,a]);store.pn.weak={good:{n:3,s:120,t:1,l:40,b:40},'good.':{n:2,s:80,t:1,l:40,b:40},nice:{n:2,s:90,t:1,l:45,b:45}};store.mesub='sh';go('me');render();await W(100);
              const bt=document.querySelector('[data-sh="wlist"]');if(bt)bt.click();await W(150);const L=SH.list?SH.list.items.map(shTxt):[];
              return {u:u.length,btn:!!bt,L,uq:new Set(L).size};})()""")
            chk(r4['u'] == 2 and (not r4['btn'] or (len(r4['L']) >= 1 and r4['uq'] == len(r4['L']))), f"4 同じ英文は1つ shUniq {r4['u']}・苦手な語のメニュー {r4['L']}")
            # 5 判定をひと目で
            await ev("(()=>{SH.list=null;Object.assign(store.sh,{unit:'s',ord:'seq',grp:'',line:80});SH.pool=null;const P=shPool(),i0=Math.max(0,P.findIndex(x=>shNW(x)>=5&&x.ps.length===1));shSetIdx(i0);})()")
            await ev(JUDGE)
            r5 = await ev("""(()=>{const s=document.querySelector('#shCard .shscore'),r=SH.res,line=80,pv=Math.round(r.pron),ms=[...s.querySelectorAll('.shm')];const sc=s.querySelector('.shsc');
              return {cls:s.className,pv,verd:(s.querySelector('.shverd')||{}).textContent||'',ms:ms.map(x=>x.textContent.replace(/\\s+/g,'')),g:ms.map(x=>x.className.split(' ')[1]),fs:parseFloat(getComputedStyle(sc).fontSize),
                mode:(s.querySelector('.shmode')||{}).textContent||'',bd:getComputedStyle(s).borderTopColor,want:pv>=line?'pass':'fail'};})()""")
            gv = lambda v: 'g-g' if v >= 80 else 'g-y' if v >= 60 else 'g-r'
            chk(r5['want'] in r5['cls'].split() and r5['verd'].startswith('合格' if r5['want'] == 'pass' else 'もう少し') and f"総合 {r5['pv']}点" in r5['verd'] and len(r5['ms']) == 3
                and r5['ms'][0].startswith('正確さ') and r5['ms'][1].startswith('流暢さ') and r5['ms'][2].startswith('言えた割合') and all(x in ('g-g', 'g-y', 'g-r') for x in r5['g'])
                and r5['fs'] >= 28 and '声で判定' in r5['mode'], f"5 判定 {r5['cls']}・「{r5['verd']}」・{r5['ms']}・{r5['g']}・札 {r5['fs']}px・{r5['mode']}・枠 {r5['bd']}")
            # 6 練習中は細く
            r6 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));const tp=document.querySelector('.top'),nv=document.querySelector('.nav'),bar=document.getElementById('shBar');
              const on={run:!!SH.running,h1:getComputedStyle(tp.querySelector('h1')).display,top:Math.round(tp.getBoundingClientRect().height),nav:Math.round(nv.getBoundingClientRect().height),bar:Math.round(bar.getBoundingClientRect().height),
                area:Math.round(bar.getBoundingClientRect().top-tp.getBoundingClientRect().bottom)};
              shStop();render();await W(200);const off={h1:getComputedStyle(tp.querySelector('h1')).display,top:Math.round(tp.getBoundingClientRect().height),nav:Math.round(nv.getBoundingClientRect().height)};return {on,off};})()""")
            o, f = r6['on'], r6['off']
            chk(o['run'] and o['h1'] == 'none' and o['top'] <= 60 and o['nav'] <= 50 and o['bar'] <= 100 and o['area'] >= 560 and f['h1'] != 'none' and f['top'] > 100 and f['nav'] > o['nav'],
                f"6 練習中 見出し {o['top']}px・タブ {o['nav']}px・帯 {o['bar']}px・練習の画面 {o['area']}px／止めると 見出し {f['top']}px・タブ {f['nav']}px")
            # 7 はみ出し
            lay = []
            for vp in [(360, 740), (390, 844)]:
                await pg.set_viewport_size({'width': vp[0], 'height': vp[1]}); await pg.wait_for_timeout(200)
                await ev(JUDGE); await pg.wait_for_timeout(1500)
                lay.append(await ev("""(()=>{""" + LONE + """const s=document.querySelector('#shCard .shscore'),tp=document.querySelector('.top'),bar=document.getElementById('shBar'),sr=s.getBoundingClientRect();
                  const bx=[...document.querySelectorAll('#shCard button,#shBar button')].filter(x=>x.offsetParent);
                  return {vp:innerWidth+'x'+innerHeight,sw:document.documentElement.scrollWidth<=innerWidth+1,lone:bx.filter(lone).map(x=>x.textContent.trim()),out:bx.filter(x=>x.getBoundingClientRect().right>innerWidth+1).map(x=>x.textContent.trim()),
                    st:Math.round(sr.top),sb:Math.round(sr.bottom),hb:Math.round(tp.getBoundingClientRect().bottom),bt:Math.round(bar.getBoundingClientRect().top),ms:s.querySelector('.shms').getBoundingClientRect().right<=sr.right+1};})()"""))
                await ev("(()=>{shStop();render();})()")
            await pg.set_viewport_size({'width': 390, 'height': 844})
            chk(all(x['sw'] and not x['lone'] and not x['out'] and x['st'] >= x['hb'] - 1 and x['sb'] <= x['bt'] and x['ms'] for x in lay), f"7 はみ出し・見える {lay}")
            # 8 どんどん新しく
            r8 = await ev("""(()=>{SH.list=null;store.sh.dn=null;Object.assign(store.sh,{tmode:'go',tdl:'mid',dm:10,auto:'off',reps:2,listen:2,td:''});SH.tdn=null;
              const N=shTodayNew(),done=N.slice(0,5);done.forEach(x=>{store.pn.hist[x.k]={b:50,l:50,n:1,s:50,t:Date.now(),u:x.u,ty:x.ty};});SH.tdn=null;
              const p=shTodayPlan(),T=new Set(p.items.map(shTxt)),hit=done.filter(x=>T.has(shTxt(x))).length;
              SH.list={name:'今日のシャドーイング',items:p.items,i:0,today:true,day:dayKey(),go:true,batch:1};const e=shEffS(),au=shAutoSec();
              SH.list.go=false;const e2=shEffS(),au2=shAutoSec();SH.list=null;
              return {go:p.go,n:p.n,len:p.items.length,hit,reps:e.reps,listen:e.listen,au,reps2:e2.reps,au2,btn:(()=>{store.mesub='sh';go('me');render();return (document.querySelector('#shCard')&&document.querySelector('[data-sh="today"]')||{}).textContent||'';})(),
                row:!!document.querySelector('.shtoday [data-key="tmode"]')};})()""")
            n8 = r8['n']
            chk(r8['go'] and r8['len'] >= 5 and r8['hit'] == 0 and n8['due'] <= 3 and n8['ng'] <= 2 and n8['w'] <= 2 and n8['nw'] >= r8['len'] - 7 and r8['reps'] == 1 and r8['listen'] == 1 and r8['au'] == 3
                and r8['reps2'] == 2 and r8['au2'] == 0 and 'どんどん始める' in r8['btn'] and r8['row'], f"8 どんどん新しく {r8['len']}こ {n8}・今日やった5こは入らない（{r8['hit']}）・言う {r8['reps']}回・聞く {r8['listen']}回・次へ {r8['au']}秒（じっくり：{r8['reps2']}回・{r8['au2']}）・「{r8['btn']}」")
            # 9 次の組
            r9 = await ev("""(()=>{__toasts=[];store.sh.dn=null;const p=shTodayPlan(),a=p.items.slice(0,3);SH.list={name:'今日のシャドーイング',items:a.map(x=>Object.assign({},x)),i:0,today:true,day:dayKey(),go:true,batch:1};
              let r;for(let k=0;k<3;k++)r=shMove(1);const L=SH.list,T0=new Set(a.map(shTxt)),ov=L?L.items.slice(3).filter(x=>T0.has(shTxt(x))).length:-1;const o={r:r||'',batch:L&&L.batch,len:L?L.items.length-3:0,at:L?L.i:-1,ov,toast:__toasts.slice(-1)[0]||''};
              SH.list={name:'今日のシャドーイング',items:a.slice(0,1).map(x=>Object.assign({},x)),i:0,today:true,day:dayKey(),go:false,batch:1};o.calm=shMove(1);o.left=!!SH.list;return o;})()""")
            chk(r9['r'] != 'end' and r9['batch'] == 2 and r9['len'] >= 3 and r9['at'] == 3 and r9['ov'] == 0 and '2組目' in r9['toast'] and r9['calm'] == 'end' and not r9['left'], f"9 次の組 {r9}")
            # 10 自分で選んで練習
            r10 = await ev("""(()=>{SH.list=null;store.sh.grp='';store.sh.unit='s';SH.pool=null;store.mesub='sh';go('me');render();const w=document.getElementById('shWhat'),sb=document.querySelector('#view details.setp');
              const o={w:!!w,rows:w?['unit','lev','ord','slen'].filter(k=>w.querySelector(`[data-key="${k}"]`)).length:0,ub:w?(w.querySelector('.shwub')||{}).textContent||'':'',n:w?(w.querySelector('.shwh small')||{}).textContent:'',
                setUnit:[...document.querySelectorAll('#view [data-act="shset"][data-key="unit"]')].length};
              const u=shUnits()[2];store.sh.grp=u.u;SH.pool=null;render();const w2=document.getElementById('shWhat');o.ub2=(w2.querySelector('.shwub')||{}).textContent||'';o.back=!!w2.querySelector('[data-sh="uall"]');
              w2.querySelector('[data-sh="uall"]').click();o.grp=store.sh.grp;return o;})()""")
            chk(r10['w'] and r10['rows'] == 4 and r10['ub'].startswith('すべての単元') and '押して選ぶ' in r10['ub'] and r10['setUnit'] == 5 and 'こ' in r10['n'] and r10['back'] and r10['grp'] == '' and r10['ub2'] and not r10['ub2'].startswith('すべての単元'),
                f"10 自分で選んで練習 {r10}")
            # 11 止めるは赤
            await ev(JUDGE)
            r11 = await ev("""(()=>{const a=document.querySelector('#shBar .shstop'),c=document.querySelector('#shCard>[data-sh="go"]');const o={bar:a?getComputedStyle(a).backgroundColor:'',barTxt:a?a.textContent:''};
              SH.waiting=false;shBtns();o.card=c&&!c.hidden?getComputedStyle(c).backgroundColor:'hidden';o.cardTxt=c?c.textContent:'';shStop();render();return o;})()""")
            chk(r11['bar'] == 'rgb(214, 69, 65)' and '止める' in r11['barTxt'] and (r11['card'] in ('rgb(214, 69, 65)', 'hidden')), f"11 止めるは赤 {r11}")
            r8 = await ev("(()=>{const w=WHATSNEW.find(x=>x.v==='2027-01-01b');return {wn:!!w&&/くり返さない/.test(w.t),appv:APPV};})()")
            e = [x for x in real_errors(errs) if 'speech' not in x.lower() and 'websocket' not in x.lower()]
            chk(r8['wn'] and r8['appv'] >= '2027-01-01b' and not e, f"12 お知らせ {r8['wn']}・版 {r8['appv']}・ページのエラー {e[:3]}")
            await b.close()
    finally:
        srv.terminate()
    print(f'==== OK {len(ok)} ／ NG {len(ng)}')
    return not ng
if __name__ == '__main__':
    sys.exit(0 if asyncio.run(features(sys.argv[1] if len(sys.argv) > 1 else None)) else 1)
