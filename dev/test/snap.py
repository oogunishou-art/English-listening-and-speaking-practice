"""コードを整理した前と後で、画面が同じかをくらべる（2026-11-29a の整理で使った）。
全タブと、各タブの1段目のボタン（種類ごとに2つまで）を押した直後の画面の HTML を保存する。時刻・乱数は固定。
  python3 dev/test/snap.py 前のindex.html /tmp/a.json [記録.json] [ポート]
  python3 dev/test/snap.py 後のindex.html /tmp/b.json [記録.json] [ポート]
  python3 dev/test/snap.py --diff /tmp/a.json /tmp/b.json [さらに前のもう1回.json]
「~」の付いた画面は押して 0.35 秒後（再生の表示などで、同じ版でも毎回少し変わる）。くらべるときは、
同じ版を2回撮って変わったものを --diff の3つ目に渡すと、その画面を数えない。2つ同時に動かさない（メモリが足りない）。"""
import asyncio,sys,json,os,re,difflib
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pwh import site_for, serve, NETINIT
from playwright.async_api import async_playwright
if sys.argv[1]=='--diff':
    N=lambda d:{k:re.sub(r'>\s+<','><',re.sub(r'\s+',' ',v)).strip() for k,v in d.items()}
    A=N(json.load(open(sys.argv[2])));B=N(json.load(open(sys.argv[3])))
    noisy=set()
    if len(sys.argv)>4:
        A2=N(json.load(open(sys.argv[4])));noisy={k for k in A if A[k]!=A2.get(k)}
    diff=[k for k in sorted(set(A)|set(B)) if A.get(k)!=B.get(k) and k not in noisy]
    print('画面',len(A),'ちがう',len(diff),'（数えない',len(noisy),'）')
    for k in diff[:20]:
        a=(A.get(k) or '').replace('><','>\n<').split('\n');b=(B.get(k) or '').replace('><','>\n<').split('\n')
        d=[l for l in difflib.unified_diff(a,b,lineterm='',n=0) if not l.startswith(('---','+++','@@'))]
        print('##',k);print('\n'.join(x[:200] for x in d[:6]))
    sys.exit()
INDEX=sys.argv[1]; OUT=sys.argv[2]; STORE=sys.argv[3] if len(sys.argv)>3 and sys.argv[3] else None; PORT=int(sys.argv[4]) if len(sys.argv)>4 else 9201
FREEZE="""(()=>{const T0=Date.UTC(2026,10,29,3,0,0);const D=Date;class FD extends D{constructor(...a){if(a.length)super(...a);else super(T0);}static now(){return T0;}}FD.UTC=D.UTC;FD.parse=D.parse;window.Date=FD;
 let s=12345;Math.random=()=>{s=(s*1103515245+12345)%2147483648;return s/2147483648;};})()"""
SKIP={'retry','hics','nimport','nexport','bkimp','install','hgcal','pdfgo','pdfdl','pdfshare'}
COLLECT="""(()=>{const out=[],seen={};document.querySelectorAll('#view [data-act]').forEach(e=>{if(e.disabled)return;const r=e.getBoundingClientRect();if(!r.width)return;const a=e.dataset.act,g=e.dataset.arg||'',k=a+'|'+g+'|'+(e.dataset.key||'');if(seen[k])return;seen[k]=1;out.push([a,g,e.dataset.key||'']);});return out})()"""
CLICK="""(([a,g,k])=>{const L=[...document.querySelectorAll('#view [data-act="'+a+'"]')].filter(e=>(e.dataset.arg||'')===g&&(e.dataset.key||'')===k&&!e.disabled);if(!L.length)return 'nf';L[0].click();return 'ok'})"""
RESET="""(snap=>{try{pausePL();endProg();PL.token=(typeof PL.token==='number'?PL.token:0)+1000;if(PL.S){PL.S=null;PL.ri=-1;}PL.prog=null;PL.playing=false;for(const P of Object.values(PROGS)){P.phase='';P.cur=null;}}catch(e){}
 try{if(STY.on)stClose();}catch(e){}try{if(DV.on)closeDrive();}catch(e){}document.querySelectorAll('dialog[open]').forEach(d=>{try{d.close()}catch(e){}});
 const s=JSON.parse(snap);for(const k of Object.keys(store))delete store[k];Object.assign(store,s);let x=12345;Math.random=()=>{x=(x*1103515245+12345)%2147483648;return x/2147483648;};})"""
GRABF="""(norm=>{const v=document.getElementById('view').cloneNode(true);v.querySelectorAll('.loadbox,.update').forEach(e=>e.remove());
 if(norm){v.querySelectorAll('.board,.phase,.pc,[id$="Phase"],[id$="Pc"]').forEach(e=>{e.removeAttribute('hidden');e.querySelectorAll('*').forEach(c=>{if(c.childElementCount===0)c.textContent='';c.removeAttribute('hidden');c.removeAttribute('class');});if(e.childElementCount===0)e.textContent='';});}
 return v.innerHTML+'\\n<!--nav-->'+document.getElementById('nav').innerHTML})"""
GRAB="("+GRABF+")(false)"
async def main():
    srv=serve(site_for(INDEX),PORT); res={}
    try:
        async with async_playwright() as p:
            b=await p.chromium.launch()
            ctx=await b.new_context(service_workers='block',viewport={'width':390,'height':844}); await ctx.add_init_script(NETINIT)
            await ctx.add_init_script(FREEZE)
            if STORE:
                st=json.load(open(STORE))
                await ctx.add_init_script("""(s=>{try{if(!sessionStorage.getItem('__seeded')){localStorage.setItem('genEnglish.v1',s);sessionStorage.setItem('__seeded','1');}}catch(e){}})(%s)"""%json.dumps(json.dumps(st)))
            pg=await ctx.new_page(); errs=[]
            pg.on('pageerror',lambda e: errs.append(str(e)))
            pg.on('dialog',lambda d: asyncio.ensure_future(d.dismiss()))
            await pg.goto(f'http://127.0.0.1:{PORT}/index.html'); await pg.wait_for_function('typeof render==="function"')
            for _ in range(240):
                if await pg.evaluate('A.ready'): break
                await asyncio.sleep(0.5)
            ev=pg.evaluate; snap=await ev('JSON.stringify(store)')
            tabs=await ev('TABS.map(t=>t.id)')
            for t in tabs:
                await ev(RESET,snap); await ev(f"go('{t}')"); res[f'{t}']=await ev(GRAB)
                acts=await ev(COLLECT); cnt={}
                for a in acts:
                    if a[0] in SKIP: continue
                    cnt[a[0]]=cnt.get(a[0],0)+1
                    if cnt[a[0]]>2: continue
                    await ev(RESET,snap); await asyncio.sleep(0.15); await ev(RESET,snap); await ev(f"go('{t}')")
                    r=await ev("(a=>{const r=("+CLICK+")(a);return r+'\\n'+("+GRABF+")(false)})",a)
                    res[f'{t}>{a[0]}({a[1]}|{a[2]})']=r
                    await asyncio.sleep(0.35)
                    res[f'{t}>{a[0]}({a[1]}|{a[2]})~']=await ev("("+GRABF+")(true)")
            await b.close()
    finally: srv.terminate()
    json.dump(res,open(OUT,'w'),ensure_ascii=False)
    print('states',len(res),'errors',len(errs),errs[:3])
asyncio.run(main())
