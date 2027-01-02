"""2027-01-02a（練習の途中でマイクが取れなくなったときの立て直し・マイクは「ずっと」）を確かめる
  python3 dev/test/features_0102a.py [index.html]
1 「止めたあと、マイクをつないでおく」に「ずっと」。はじめは「ずっと」。10分だった人も一度だけ「ずっと」に（そのあと選んだものは残る）
2 「ずっと」：止めてもマイクをつないだまま（時間で切らない）。2回目はマイクを聞かない
3 1回目に取れなくても、少し待ってかんたんな条件でもう一度つなぎ、そのまま練習が続く
4 2回とも取れないとき：理由ごとの案内（ほかのアプリ・見つからない・許可）とエラーの名前。左下に「▶ 再開」
5 つないだままのマイクが、ほかのアプリに取られて音が来ない（muted）ときは使わずにつなぎ直す
6 お知らせ・版・ページのエラー"""
import asyncio, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
from pwh import site_for, serve, open_page, real_errors
from features_1231c import boot
from playwright.async_api import async_playwright
ng = []; ok = []
def chk(c, m):
    (ok if c else ng).append(m); print(('OK ' if c else 'NG ') + m)
SETUP = """(()=>{Object.assign(store.sh,{unit:'s',src:{base:1},lev:0,ord:'seq',sp:1,listen:0,mode:'rp',reps:1,judge:'last',line:80,retry:0,auto:'off',en:'show',ja:'on',ipa:'on',grp:'',cue:'off',tmode:'go'});
  store.pn.ask='never';SH.list=null;SH.pool=null;store.mesub='sh';go('me');render();
  window.__gum=0;window.__gc=[];window.__fail=[];const G=navigator.mediaDevices.__g||navigator.mediaDevices.getUserMedia.bind(navigator.mediaDevices);navigator.mediaDevices.__g=G;
  navigator.mediaDevices.getUserMedia=c=>{__gum++;__gc.push(JSON.stringify(c));const f=__fail.shift();if(f){const e=new Error('x');e.name=f;return Promise.reject(e);}return G(c);};})()"""
async def features(index):
    index = index or os.path.join(REPO, 'index.html')
    site = site_for(index); srv = serve(site, 9439)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required', '--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream'])
            ctx, pg, errs = await open_page(b, 9439, vp=(390, 844), ready=False)
            ev = pg.evaluate
            await boot(pg)
            r1a = await ev("(()=>{return {mk:store.pn.mk,mk2:store.pn.mk2};})()")
            await ev("(()=>{store.pn.mk=10;delete store.pn.mk2;save();})()")
            await pg.reload(); await boot(pg)
            r1b = await ev("(()=>{const o={mk:store.pn.mk,mk2:store.pn.mk2};store.pn.mk=30;save();return o;})()")
            await pg.reload(); await boot(pg)
            await ev(SETUP)
            r1c = await ev("""(()=>{const o={mk:store.pn.mk};store.pn.mk=-1;save();render();const s=document.querySelector('#view details.setp[data-fold="s:PN"]');if(s)s.open=true;
              o.row=[...document.querySelectorAll('#view [data-act="pnset"][data-key="mk"]')].map(x=>x.textContent);o.on=(document.querySelector('#view [data-act="pnset"][data-key="mk"][aria-pressed="true"]')||{}).textContent||'';o.hint=(document.querySelector('#view .shmich')||{}).textContent||'';return o;})()""")
            chk(r1a['mk'] == -1 and r1b['mk'] == -1 and r1b['mk2'] == 1 and r1c['mk'] == 30 and r1c['row'] == ['すぐ切る', '10分', '30分', 'ずっと'] and r1c['on'] == 'ずっと',
                f"1 ずっと はじめ {r1a['mk']}・10分だった人 → {r1b['mk']}・そのあと選んだ30分は残る {r1c['mk']}・{r1c['row']}・選ばれている「{r1c['on']}」")
            # 2 ずっと
            r2 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));shMicRelease();__gum=0;document.querySelector('#shCard>[data-sh="go"]').click();await W(500);shStop();const o={kept:!!SH.keep,to:SH.keep?SH.keep.to:null,g1:__gum};
              document.querySelector('#shCard>[data-sh="go"]').click();await W(500);o.g2=__gum;o.run=!!SH.running;shStop();return o;})()""")
            chk(r2['kept'] and not r2['to'] and r2['g1'] == 1 and r2['g2'] == 1 and r2['run'], f"2 ずっと つないだまま {r2['kept']}・時間で切らない {not r2['to']}・マイクを聞いた回数 {r2['g1']}→{r2['g2']}")
            # 3 1回目に取れなくても
            r3 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));shMicRelease();__gum=0;__gc=[];__fail=['NotReadableError'];SH.msg='';document.querySelector('#shCard>[data-sh="go"]').click();await W(1500);
              const o={g:__gum,c:__gc,run:!!SH.running,on:!!SH.on,msg:SH.msg,merr:store.pn.merr||''};shStop();return o;})()""")
            chk(r3['g'] == 2 and '"audio":true' in r3['c'][1] and r3['run'] and r3['on'] and 'マイクを' not in r3['msg'] and r3['merr'] == '', f"3 取り直し 呼んだ {r3['g']}回・2回目 {r3['c'][1:]}・続く {r3['run']}・案内「{r3['msg'][:20]}」")
            # 4 2回とも取れない
            out = {}
            for nm in ['NotReadableError', 'NotAllowedError', 'NotFoundError']:
                out[nm] = await ev("""(async(nm)=>{const W=ms=>new Promise(r=>setTimeout(r,ms));shMicRelease();SH.paused=false;__gum=0;__fail=[nm,nm];document.querySelector('#shCard>[data-sh="go"]').click();await W(1500);
                  const b=document.getElementById('shBar'),rs=b&&!b.hidden?b.querySelector('.shres'):null;const o={g:__gum,run:!!SH.running,pz:!!SH.paused,msg:(document.getElementById('shMsg')||{}).textContent||'',res:rs?rs.textContent:'',x:rs?Math.round(rs.getBoundingClientRect().left):-1,merr:store.pn.merr};
                  __fail=[];SH.paused=false;shBtns();return o;})""", nm)
            a, n2, f = out['NotReadableError'], out['NotAllowedError'], out['NotFoundError']
            chk(all(x['g'] == 2 and not x['run'] and x['pz'] and x['res'].startswith('▶ 再開') and 0 <= x['x'] < 30 for x in out.values())
                and 'ほかのアプリ' in a['msg'] and '（NotReadableError）' in a['msg'] and 'ほかのアプリ' in n2['msg'] and '許可' in n2['msg'] and '（NotAllowedError）' in n2['msg']
                and '見つかりませんでした' in f['msg'] and a['merr'] == 'NotReadableError',
                f"4 取れないとき ほかのアプリ「{a['msg'][:34]}…」・許可「{n2['msg'][-50:]}」・見つからない「{f['msg'][:20]}」・左下に {a['res']}（{a['x']}）")
            # 5 muted
            r5 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));shMicRelease();const st=await navigator.mediaDevices.__g({audio:true});const t=st.getAudioTracks()[0];
              Object.defineProperty(t,'muted',{get:()=>true});SH.keep={st,ns:store.sh.ns!=='off',to:0};const got=shMicTake(store.sh.ns!=='off');return {got:!!got,keep:!!SH.keep,ended:t.readyState};})()""")
            chk(not r5['got'] and not r5['keep'] and r5['ended'] == 'ended', f"5 音が来ないマイクは使わない {r5}")
            r6 = await ev("(()=>{const w=WHATSNEW.find(x=>x.v==='2027-01-02a');return {wn:!!w&&/マイク/.test(w.t),appv:APPV};})()")
            e = [x for x in real_errors(errs) if 'speech' not in x.lower() and 'websocket' not in x.lower()]
            chk(r6['wn'] and r6['appv'] >= '2027-01-02a' and not e, f"6 お知らせ {r6['wn']}・版 {r6['appv']}・ページのエラー {e[:3]}")
            await b.close()
    finally:
        srv.terminate()
    print(f'==== OK {len(ok)} ／ NG {len(ng)}')
    return not ng
if __name__ == '__main__':
    sys.exit(0 if asyncio.run(features(sys.argv[1] if len(sys.argv) > 1 else None)) else 1)
