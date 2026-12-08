"""2026-12-07b（ブロック｜つなげて聞く）を、ヘッドレスのブラウザで確かめる
  python3 dev/test/features_1207b.py [index.html]   （index はひとつのファイルの形でも、公開する形でもよい）
1 教材：長い文の数・種類・難易度、ブロックが3つ以上、止めるフレームが増えていく・音声の長さの中
2 手順：1つ目 → 1〜2つ目 → … → 文全体 → 日本語 → もう一度（設定で日本語・もう一度を外す・間の長さ）、はじめの案内の声
3 画面：ブロックのタブの6つのボタン（折り返さない・360px ではみ出さない）、範囲（種類・ブロックの数）、いまのブロックに色・これから足すブロックは薄く／伏せる
4 実際に流す：つないだ音声が区切りのところで止まる（長さ＝フレーム数×0.024秒）、カラオケ表示の色がつないだ分の語までで止まる、ドライブモード
5 お知らせから開く・homeTabOf・driveProg"""
import asyncio, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pwh import site_for, serve, open_page, real_errors
from playwright.async_api import async_playwright
ng = []; ok = []
def chk(c, m):
    (ok if c else ng).append(m); print(('OK ' if c else 'NG ') + m)

async def features(index):
    site = site_for(index); srv = serve(site, 9364)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
            ctx, pg, errs = await open_page(b, 9364, vp=(390, 844))
            ev = pg.evaluate
            # ---------- 1 教材 ----------
            r = await ev("""(()=>{const cat={},lv={};let bad=[];
              LCU.forEach(u=>{cat[u.cat]=(cat[u.cat]||0)+1;lv[u.lv]=(lv[u.lv]||0)+1;const ix=AUDIO.index[u.k],nf=ix?Math.floor((ix[2]-SX.INFO)/SX.FB):0;
                if(u.parts.length<3||u.fr.length!==u.parts.length-1||u.fr.some((f,i)=>f<=(i?u.fr[i-1]:0)||f>=nf)||!AUDIO.index[u.jk]||u.parts.map(p=>p.t).join(' ')!==u.en.split(/\\s+/).filter(Boolean).join(' '))bad.push(u.id);});
              return {n:LCU.length,cat,lv,bad:bad.slice(0,5),nbad:bad.length,uniq:new Set(LCU.map(u=>u.id)).size};})()""")
            print('   ', r)
            chk(r['n'] >= 1500 and r['uniq'] == r['n'] and all(r['cat'].get(c, 0) > 50 for c in ('d', 'lg', 'nt', 'ph', 'ex')) and all(r['lv'].get(str(l), 0) > 50 for l in range(1, 6)), f"1 長い文 {r['n']}（会話・長めのリスニング・自然な会話・フレーズ・例文、Lv1〜5） {r['cat']} {r['lv']}")
            chk(r['nbad'] == 0, f"1 ブロック3つ以上・止めるフレームが増えていく・音声の長さの中・日本語の音声がある {r['bad']}")
            # ---------- 2 手順 ----------
            r = await ev("""(()=>{const P=BLN;const us=lvFree(()=>P.pool('all'));P.units=us;const u=us.find(x=>x.parts.length===4);P.unitIdx=us.indexOf(u);
              const f=()=>lcSteps(u,P).filter(s=>!s.key.startsWith('s:')).map(s=>[s.key===u.k?'E':s.key===u.jk?'J':s.key,s.fr||0,s.wn||0,s.phase]);
              const a=f();store.bln.ja='off';store.bln.again='off';const b2=f();store.bln.ja='on';store.bln.again='on';
              store.bln.gap='long';const g1=lcSteps(u,P).find(s=>s.key.startsWith('s:')&&s!==lcSteps(u,P)[0]).key;store.bln.gap='mid';
              const first=lcSteps(us[0],P)[0].key;
              const wn=u.parts.slice(0,3).map(p=>p.t).join(' ').split(/\\s+/).filter(w=>/[A-Za-z0-9]/.test(w)).length;
              return {a,b2,g1,first,fr:u.fr,wn};})()""")
            print('   ', r['a'])
            a = r['a']
            chk([x[0] for x in a] == ['E', 'E', 'E', 'E', 'J', 'E'] and [x[1] for x in a[:3]] == r['fr'] and a[3][1] == 0 and a[2][2] == r['wn'] and a[0][2] < a[1][2] < a[2][2],
                f"2 つなげて 1/4 → 2/4 → 3/4（区切りのフレーム・語の数）→ 文全体 → 日本語 → もう一度 {[x[3] for x in a]}")
            chk([x[0] for x in r['b2']] == ['E', 'E', 'E', 'E'] and r['g1'] == 's:1600' and r['first'] == 'j:c-lcintro', f"2 日本語・もう一度を外せる・間の長さ（長め {r['g1']}）・はじめの案内の声 {r['first']}")
            # ---------- 3 画面 ----------
            await pg.set_viewport_size({'width': 360, 'height': 740})
            r = await ev("""(async()=>{store.blk.sub='chain';go('blk');render();await new Promise(r=>setTimeout(r,200));
              const bs=[...document.querySelectorAll('.subnav .seg[aria-label="ブロック"] button')],h=bs.map(b=>b.getBoundingClientRect().height|0);
              const chips=[...document.querySelectorAll('.chips[aria-label="範囲"] .chip')].map(c=>c.textContent);
              const P=BLN,us=P.units,u=us.find(x=>x.parts.length===4)||us[0];P.unitIdx=us.indexOf(u);P.onUnit(P);PL.prog=P;PL.playing=true;
              const st=lcSteps(u,P).find(s=>s.fr&&s.phase.startsWith('つなげて 2'));P.onStep(st,P);
              const box=document.getElementById('bnEn'),cur=box.querySelectorAll('.bkp.cur').length,fut=box.querySelectorAll('.bkp.bkf').length,mask0=box.querySelectorAll('.bkmask').length;
              store.bln.next='hide';P.onStep(st,P);const mask=box.querySelectorAll('.bkp.bkf .bkmask').length;store.bln.next='dim';P.onStep(st,P);
              PL.playing=false;PL.prog=null;
              const W=document.documentElement.clientWidth,SW=document.documentElement.scrollWidth;
              return {n:bs.length,txt:bs.map(b=>b.textContent),h,over:bs.filter(b=>b.scrollWidth>b.clientWidth+1).map(b=>b.textContent),chips,cur,fut,mask0,mask,parts:u.parts.length,W,SW,lead:document.querySelector('.lead').textContent.slice(0,40)};})()""")
            print('   ', r['txt'], r['h'], r['chips'])
            chk(r['n'] == 6 and 'つなげて聞く' in r['txt'] and len(set(r['h'])) == 1 and not r['over'] and r['SW'] <= r['W'], f"3 ブロックのタブに「つなげて聞く」（6つのボタンが同じ高さ・はみ出さない） {r['over']} {r['SW']}/{r['W']}")
            chk(any('会話' in c for c in r['chips']) and any('長めのリスニング' in c for c in r['chips']) and any('3つのブロック' in c for c in r['chips']) and any('5つ以上' in c for c in r['chips']), '3 範囲：種類とブロックの数')
            chk(r['cur'] == 2 and r['fut'] == r['parts'] - 2 and r['mask0'] == 0 and r['mask'] == r['parts'] - 2, f"3 いまつないでいる2つに色・これから足す{r['parts'] - 2}つは薄く／伏せる {r}")
            await pg.set_viewport_size({'width': 390, 'height': 844})
            # ---------- 4 実際に流す ----------
            r = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));store.settings.kara='on';store.blk.sub='chain';go('blk');render();
              const P=BLN,us=P.units,u=us.find(x=>x.parts.length>=4&&x.cat==='lg')||us.find(x=>x.parts.length>=4);P.unitIdx=us.indexOf(u);startProg(P);
              let mx={},S_=null;for(let i=0;i<160;i++){await W(200);const st=PL.cst||{},c=document.querySelector('#bnEn .kgc');S_=PL.S;
                if(c&&st.phase){const k=st.phase,v=+c.dataset.i;mx[k]=Math.max(mx[k]==null?-1:mx[k],v);}
                if(/文全体/.test(st.phase||'')&&mx[st.phase]>=u.en.split(/\\s+/).length-2)break;}
              const r0=S_.recs[PL.ri]||S_.recs.find(r=>r.unit===u),segs=r0.segs.filter(g=>g.clip).map(g=>[g.st.phase,+(g.end-g.start).toFixed(3),g.st.fr||0,g.st.wn||0]);
              openDrive();await W(1500);const dv=document.getElementById('dvEn').textContent;closeDrive();pausePL();
              return {segs,mx,full:AUDIO.index[u.k][3]/1000,dv,pre:u.parts.slice(0,1).map(p=>p.t).join(' ')};})()""")
            print('   ', r['segs'], r['mx'])
            pre = [g for g in r['segs'] if g[2]]
            chk(len(pre) >= 3 and all(abs(g[1] - g[2] * 0.024) < 0.03 for g in pre) and all(pre[i][1] < pre[i + 1][1] for i in range(len(pre) - 1)) and any(abs(g[1] - r['full']) < 0.08 for g in r['segs'] if not g[2]),
                f"4 つないだ音声が区切りのところで止まる（{[g[1] for g in pre]} 秒・文全体 {r['full']} 秒）")
            lim = {g[0]: g[3] for g in pre}
            okk = all(r['mx'].get(ph, -1) <= lim[ph] - 1 for ph in lim) and any(r['mx'].get(ph, -1) >= 1 for ph in lim) and any(v >= 3 for k, v in r['mx'].items() if '文全体' in k)
            chk(okk, f"4 カラオケ表示の色は、つないだ分の語までで止まる（文全体では最後まで） {r['mx']} 上限 {lim}")
            chk(len(r['dv']) > 3, f"4 ドライブモードにも英文 {r['dv'][:50]}")
            # ---------- 5 お知らせから開く・番組の場所 ----------
            r = await ev("""(()=>{store.blk.sub='deck';go('home');render();wnGo('act:bnopen');const a=tab==='blk'&&store.blk.sub==='chain';
              return {a,home:homeTabOf(BLN),drive:driveProg()===BLN,wn:(WHATSNEW.find(w=>w.v==='2026-12-07b')||{}).go,kind:PROGS.BLN===BLN};})()""")
            chk(r['a'] and r['home'] == 'blk' and r['drive'] and r['wn'] == 'act:bnopen' and r['kind'], f"5 お知らせから開く・ブロックのタブ・ドライブモードの番組 {r}")
            e = real_errors(errs)
            chk(not e, f'エラーなし {e[:3]}')
            await b.close()
    finally:
        srv.terminate()
    print(f'\n==== OK {len(ok)} ／ NG {len(ng)}')
    for m in ng: print('NG:', m)

if __name__ == '__main__':
    idx = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(HERE), '..', 'index.html')
    asyncio.run(features(idx))
