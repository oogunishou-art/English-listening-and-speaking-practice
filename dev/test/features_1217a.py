"""2026-12-17a（セット練習：同じものをくり返さない・新しいものを入れ続ける）を、ヘッドレスのブラウザで確かめる
  python3 dev/test/features_1217a.py [index.html]   （記録はテスト用にその場で作る）
1 その日にセットで聞いた苦手・前倒しは、次のセットのおさらいに入らない（次の日はまた入る）。時期の来たおさらいは入る
2 wsNoteHeard・wsNoteOk は、セット練習を流しているときだけ store.wset.hd に残す。日が変わると hd は空から
3 1日の目安をこえても、おさらいが残っているあいだは1セットに WSKEEP（3）つまで新しいものが入る。見通しの理由
4 おさらいが残っていないときは、余った時間に新しいものを足す（10分のセットで WSKEEP より多い）
5 おさらいが40以上たまっているとき：新しいものは2つまで（0ではない）、余った時間は前倒しではなく時期の来たおさらいに
6 「次のセット」を12回続けても、前のセットの新しいもの（次のセットのおさらい）のほかは、同じものがくり返されない
7 まだ聞いていないものがないとき：新しいものなし・理由・セットは組める
8 設定の説明・お知らせ・ページのエラー"""
import asyncio, sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
from pwh import site_for, serve, open_page, real_errors
from playwright.async_api import async_playwright
ng = []; ok = []
def chk(c, m):
    (ok if c else ng).append(m); print(('OK ' if c else 'NG ') + m)
SEED = r"""(({nSrs,nWeak,newDone,amt,mins,dueAll})=>{
  const today=dayKey(),rnd=(()=>{let s=7;return ()=>(s=(s*16807)%2147483647)/2147483647;})();
  const pool=[...DS.base.phrases,...DS.word.phrases,...DS.idiom.phrases].filter(p=>lvOK(p));
  store.srs={};store.plays={};store.weak={};store.okLog=[];
  for(let i=0;i<nSrs;i++){const p=pool[(i*37)%pool.length];const b=1+Math.floor(rnd()*3.3);const dd=dueAll?-1:Math.floor(rnd()*9)-2;
    store.srs[p.id]={b:Math.min(b,4),d:shiftDay(today,dd),n:3,a:0,f:shiftDay(today,-10),t:shiftDay(today,-1)};store.plays[p.id]=3;}
  const ks=Object.keys(store.srs);for(let i=0;i<nWeak;i++)store.weak[ks[(i*11)%ks.length]]=2;
  for(let i=0;i<newDone;i++){const p=pool[(nSrs+i)*37%pool.length];if(!store.srs[p.id])store.srs[p.id]={b:1,d:shiftDay(today,1),n:1,a:0,f:today,t:today};}
  Object.assign(store.wset,{n:0,log:{},prev:[],fi:0,amt,mins,items:[],idx:0,done:true,hd:null});
  return {n:Object.keys(store.srs).length,due:Object.keys(store.srs).filter(id=>srsDue(id)).length,weak:Object.keys(store.weak).length};
})"""
# 1セット組んで、聞いたことにする（セット練習を流しているときと同じ記録：srsUpdate heard・wsNoteHeard）
RUN = r"""((n)=>{const out=[];const P0=PL.prog;PL.prog=WS;
  try{for(let s=0;s<n;s++){const c=wsCtx(),early0=new Set(c.early),weak0=new Set(c.weak),due0=new Set(c.due),prev0=new Set(c.prev);
    wsBuild(1,true);const it=store.wset.items,r={rv:[],nw:[],fin:[],rvWeak:0,rvEarly:0,rvDue:0,rvPrev:0,reason:''};
    for(const x of it){if(!x.id||x.sec==='ck')continue;if(x.sec==='rv'){r.rv.push(x.id);if(prev0.has(x.id))r.rvPrev++;else if(due0.has(x.id))r.rvDue++;else if(weak0.has(x.id))r.rvWeak++;else if(early0.has(x.id))r.rvEarly++;}
      else if(x.sec==='nw')r.nw.push(x.id);else r.fin.push(x.id);}
    for(const x of it){if(!x.id||x.sec==='ck')continue;store.plays[x.id]=(store.plays[x.id]||0)+1;srsUpdate(x.id,'heard');wsNoteHeard(Object.assign({},mixUnit(x.id)||{id:x.id},{sec:x.sec,kind:'x'}));}
    const oi=it.findIndex(x=>x.k==='a'&&x.sec==='ok');store.wset.t0=0;store.wset.p0={};wsClear(oi);
    r.sec=Math.round(it.reduce((a,x)=>a+wsEst(x),0));out.push(r);}}
  finally{PL.prog=P0;}return out;})"""
async def features(index):
    index = index or os.path.join(REPO, 'index.html')
    site = site_for(index); srv = serve(site, 9399)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch()
            ctx, pg, errs = await open_page(b, 9399, vp=(390, 844), ready=False)
            ev = pg.evaluate
            for _ in range(480):
                if await ev("typeof A!=='undefined'&&A.ready&&typeof DS!=='undefined'&&!!DS.base"): break
                await asyncio.sleep(0.5)
            await ev("A.saveStop=true")
            # ---------- 2 ----------
            r2 = await ev("""(()=>{store.wset.hd=null;const id=DS.base.phrases[0].id,u={id,kind:'x',sec:'rv'};const P0=PL.prog;
              PL.prog=null;wsNoteHeard(u);wsNoteOk(id);const a=Object.keys(wsHd()).length;
              PL.prog=WS;wsNoteHeard(u);const b=!!wsHd()[id];wsNoteHeard({id:'c:ws-ok',kind:'a'});const c=Object.keys(wsHd()).length;
              store.wset.hd.d=shiftDay(dayKey(),-1);const d=Object.keys(wsHd()).length,e=store.wset.hd.d===dayKey();PL.prog=P0;return {a,b,c,d,e};})()""")
            chk(r2 == {'a': 0, 'b': True, 'c': 1, 'd': 0, 'e': True}, f"2 hd はセット練習のときだけ・日が変わると空から：{r2}")
            # ---------- 1 ----------
            await ev(SEED, {'nSrs': 40, 'nWeak': 6, 'newDone': 0, 'amt': 'mid', 'mins': 3, 'dueAll': False})
            r1 = await ev("""(()=>{const w0=wsCtx(),wk=w0.weak.slice(0,3),ea=w0.early.slice(0,3),du=w0.due.slice(0,2);
              for(const id of [...wk,...ea,...du])wsHd()[id]=1;
              const c=wsCtx(),a=wk.filter(id=>c.weak.includes(id)).length,b=ea.filter(id=>c.early.includes(id)).length,d=du.filter(id=>c.due.includes(id)).length;
              store.wset.hd.d=shiftDay(dayKey(),-1);const c2=wsCtx();
              return {wk:wk.length,ea:ea.length,du:du.length,a,b,d,a2:wk.filter(id=>c2.weak.includes(id)).length,b2:ea.filter(id=>c2.early.includes(id)).length};})()""")
            chk(r1['wk'] == 3 and r1['ea'] == 3 and r1['du'] == 2 and r1['a'] == 0 and r1['b'] == 0 and r1['d'] == 2 and r1['a2'] == 3 and r1['b2'] == 3,
                f"1 その日にセットで聞いた苦手・前倒しは入らない（時期の来たものは入る・次の日はまた入る）：{r1}")
            # ---------- 3 ----------
            await ev(SEED, {'nSrs': 60, 'nWeak': 4, 'newDone': 25, 'amt': 'mid', 'mins': 5, 'dueAll': False})
            r3 = await ev("(()=>{const c=wsCtx(),v=wsCompose(c,true),nw=v.items.filter(x=>x.sec==='nw').length,rv=v.items.filter(x=>x.sec==='rv').length;return {nw,rv,due:c.due.length,reason:v.info.reason,keep:WSKEEP,pv:wsPlanText(wsPreview())};})()")
            chk(r3['keep'] == 3 and 1 <= r3['nw'] <= 3 and r3['rv'] > 0 and '目安（20）をこえました' in r3['reason'] and '新しく' in r3['pv'],
                f"3 目安をこえても、おさらいがあるあいだは1セットに3つまで：{r3}")
            # ---------- 4 ----------
            await ev(SEED, {'nSrs': 0, 'nWeak': 0, 'newDone': 25, 'amt': 'mid', 'mins': 10, 'dueAll': False})
            r4 = await ev("(()=>{const c=wsCtx(),v=wsCompose(c,true);return {nw:v.items.filter(x=>x.sec==='nw').length,rv:v.items.filter(x=>x.sec==='rv').length,sec:v.info.sec};})()")
            chk(r4['nw'] > 3 and r4['sec'] <= 10 * 60 * 1.15, f"4 おさらいがないときは、余った時間に新しいものを足す（10分のセット）：{r4}")
            # ---------- 5 ----------
            await ev(SEED, {'nSrs': 160, 'nWeak': 6, 'newDone': 0, 'amt': 'mid', 'mins': 3, 'dueAll': True})
            r5 = await ev(RUN, 3)
            chk(all(1 <= len(x['nw']) <= 2 and x['rvEarly'] == 0 and x['rvDue'] >= 3 for x in r5),
                f"5 おさらいが40以上：新しいものは1〜2（0ではない）・前倒しなし・時期の来たおさらい {[(len(x['nw']), x['rvPrev'], x['rvDue'], x['rvEarly'], len(x['fin']), x['sec']) for x in r5]}")
            # ---------- 6 ----------
            await ev(SEED, {'nSrs': 60, 'nWeak': 5, 'newDone': 20, 'amt': 'mid', 'mins': 3, 'dueAll': False})
            r6 = await ev(RUN, 12)
            seen = {}; rep = []; prevnw = []
            for i, x in enumerate(r6):
                for id in x['rv'] + x['nw'] + x['fin']:
                    if id in seen and not (id in prevnw and id in x['rv']): rep.append((i + 1, id))
                    seen[id] = 1
                prevnw = x['nw']
            chk(not rep and all(len(x['nw']) >= 1 for x in r6), f"6 「次のセット」12回：前のセットの新しいもののほかにくり返しなし {rep[:5]}・新しいもの {[len(x['nw']) for x in r6]}")
            # ---------- 7 ----------
            r7 = await ev("""(()=>{const sv=store.srs;store.srs=Object.assign({},sv);const t=dayKey();for(const p of [...DS.base.phrases,...DS.word.phrases,...DS.idiom.phrases,...BLI,...DTPH()])if(!store.srs[p.id])store.plays[p.id]=1;
              const c=wsCtx(),v=wsCompose(c,true),r={nw:v.items.filter(x=>x.sec==='nw').length,n:v.items.filter(x=>x.id).length,reason:v.info.reason};store.srs=sv;return r;})()""")
            chk(r7['nw'] == 0 and r7['n'] > 0, f"7 まだ聞いていないものがないとき：{r7}")
            # ---------- 8 ----------
            await ev("go('ws');render()"); await asyncio.sleep(0.4)
            r8 = await ev("({h:[...view.querySelectorAll('.hint')].some(x=>/目安をこえても、セットごとに3つずつ/.test(x.textContent)&&/その日のうちはくり返しません/.test(x.textContent)),w:WHATSNEW.some(x=>x.v==='2026-12-17a'&&/くり返し出ない/.test(x.t)&&x.go==='tab:ws')})")
            e = real_errors(errs)
            chk(r8['h'] and r8['w'] and not e, f"8 設定の説明 {r8['h']}・お知らせ {r8['w']}・ページのエラー {e[:3]}")
            await b.close()
    finally:
        srv.terminate()
    print(f'==== OK {len(ok)} ／ NG {len(ng)}')
    return not ng
if __name__ == '__main__':
    sys.exit(0 if asyncio.run(features(sys.argv[1] if len(sys.argv) > 1 else None)) else 1)
