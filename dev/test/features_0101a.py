"""2027-01-01a（シャドーイングの苦手を自分専用のリスニングに・学習記録の PDF）を確かめる
  python3 dev/test/features_0101a.py [index.html] [PDF を書き出す場所]
1 ボタンで足す（自動は切る）：判定のあとの「苦手を自分専用のリスニングに足す（文1・語N）」で、合格ライン未満の文と黄・赤の語が入る。入ったあとの表示
2 自動で足す：合格ライン未満の文と赤い語だけが入る（黄色の語は入らない）
3 合格が2回続くと外れる（1回目は残って「あと1回」）
4 シャドーイングの設定に「苦手を自分専用のリスニングに」
5 自分専用のリスニング：「えらんで聞く」に「シャドーイングの苦手」のタイル（件数）。その範囲で流す文は、もとの教材のお手本の音声・自分専用の流し方・「自分専用｜シャドーイングの苦手」
6 これまでの苦手をまとめて足す（平均が合格ライン未満の文・平均60点未満の語）
7 くわしい記録：聞いた画面ごとの時間と、聞いた教材（trackListen から）
8 学習記録の PDF：記録の画面の上の箱から作れる。月ごと・日ごと・聞いた教材・シャドーイングの中身。ページ数と大きさ
9 360x740・390x844：記録の画面・シャドーイングのカード・自分専用のえらんで聞くが、はみ出さない・ボタンの1文字の折り返しなし
10 お知らせ・版・ページのエラー"""
import asyncio, sys, os, base64
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
from pwh import site_for, serve, open_page, real_errors
from features_1229a import LONE
from features_1230a import SEGS
from features_1231c import boot
from playwright.async_api import async_playwright
ng = []; ok = []
def chk(c, m):
    (ok if c else ng).append(m); print(('OK ' if c else 'NG ') + m)
JUDGE = """(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));""" + SEGS + """if(SH.running||SH.on)shStop();SH.res=null;store.mesub='sh';go('me');render();await W(150);
  document.querySelector('#shCard [data-sh="go"]').click();for(let j=0;j<200;j++){await W(100);if(SH.waiting&&SH.res)break;}await W(500);return !!SH.res;})()"""
async def features(index, pdf_out=None):
    index = index or os.path.join(REPO, 'index.html')
    site = site_for(index); srv = serve(site, 9433)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
            ctx, pg, errs = await open_page(b, 9433, vp=(390, 844), ready=False)
            ev = pg.evaluate
            await boot(pg)
            await ev("""(()=>{Object.assign(store.sh,{unit:'s',src:{base:1},lev:0,ord:'seq',sp:1,listen:0,mode:'rp',reps:1,judge:'last',line:90,retry:0,auto:'off',en:'show',ja:'on',ipa:'on',grp:'',cue:'off',wka:'off'});
              store.pn.ask='never';Object.assign(store.pn,{hist:{},weak:{},phs:{},days:{},log:[],tot:0,file:{},rv:{},phd:{},pc:{},wk:{}});store.sh.lst=null;SH.list=null;SH.pool=null;SH.base=null;
              const P=shPool(),i0=Math.max(0,P.findIndex(x=>shNW(x)>=5&&x.ps.length===1));shSetIdx(i0);window.__toasts=[];const T=window.toast;window.toast=m=>{__toasts.push(String(m));try{T(m);}catch(e){}};})()""")
            # 1 ボタンで足す
            await ev(JUDGE)
            r1 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));const it=SH.item,r=SH.res,b0=document.querySelector('#shCard .shwk button');
              const yr=r.words.filter(w=>w.e!=='Omission'&&Math.round(w.s)<80).map(w=>w.w),ks=yr.map(w=>shwWordKey(w)).filter(Boolean);
              const o={pr:Math.round(r.pron),wk0:Object.keys(store.pn.wk).length,lab:b0?b0.textContent:'',dis:b0?b0.disabled:null,yr,ks};b0.click();await W(200);
              o.wk=Object.keys(store.pn.wk);o.has=o.wk.includes(it.k)&&ks.every(k=>o.wk.includes(k));o.by=Object.values(store.pn.wk).every(x=>x.by==='btn');o.toast=__toasts.slice(-1)[0]||'';
              const b1=document.querySelector('#shCard .shwk');o.after=b1?b1.textContent:'';o.k=it.k;return o;})()""")
            chk(r1['pr'] < 90 and r1['wk0'] == 0 and r1['lab'].startswith('苦手を自分専用のリスニングに足す（文1') and not r1['dis'] and len(r1['ks']) >= 1 and r1['has'] and r1['by']
                and len(r1['wk']) == 1 + len(r1['ks']) and 'シャドーイングの苦手」に' in r1['toast'] and 'あと2回の合格で外れます' in r1['after'] and '入りました（文1・語' in r1['after'],
                f"1 ボタンで足す 総合{r1['pr']}・「{r1['lab']}」→ {len(r1['wk'])}こ（黄・赤 {r1['yr']}、辞書にある語 {len(r1['ks'])}）・{r1['toast']}・あと「{r1['after'][:40]}」")
            # 2 自動で足す
            await ev("(()=>{store.pn.wk={};store.sh.wka='on';})()")
            await ev(JUDGE)
            r2 = await ev("""(()=>{const it=SH.item,r=SH.res,W=store.pn.wk,red=r.words.filter(w=>w.e!=='Omission'&&Math.round(w.s)<60).map(w=>shwWordKey(w.w)).filter(Boolean),yel=r.words.filter(w=>w.e!=='Omission'&&Math.round(w.s)>=60&&Math.round(w.s)<80).map(w=>shwWordKey(w.w)).filter(Boolean);
              return {s:!!W[it.k]&&W[it.k].by==='auto',red:red.every(k=>W[k]),nred:red.length,yel:yel.some(k=>W[k]),nyel:yel.length,n:Object.keys(W).length,lab:(document.querySelector('#shCard .shwk')||{}).textContent||''};})()""")
            chk(r2['s'] and r2['red'] and r2['nred'] >= 1 and not r2['yel'] and r2['n'] == 1 + r2['nred'], f"2 自動で足す 文 {r2['s']}・赤 {r2['nred']}こ入る・黄 {r2['nyel']}こは入らない・{r2['n']}こ・「{r2['lab'][:50]}」")
            # 3 合格2回で外れる
            r3 = await ev("""(()=>{const it=SH.item,W=store.pn.wk;shwAuto(it,{pron:95,words:[]});const a=W[it.k]?W[it.k].ok:-1;shwAuto(it,{pron:95,words:[]});const b=!!W[it.k];
              shwAuto(it,{pron:40,words:[]});const c=!!W[it.k];shwAuto(it,{pron:95,words:[]});shwAuto(it,{pron:50,words:[]});const d2=W[it.k]?W[it.k].ok:-1;return {a,b,c,d2};})()""")
            chk(r3['a'] == 1 and not r3['b'] and r3['c'] and r3['d2'] == 0, f"3 合格で外れる 1回目 ok={r3['a']}・2回目で外れた {not r3['b']}・また低いと入る {r3['c']}・合格のあと低いと数え直し ok={r3['d2']}")
            # 4 設定
            r4 = await ev("(()=>{store.mesub='sh';go('me');render();const h=document.getElementById('view').innerHTML;return {row:h.includes('苦手を自分専用のリスニングに')&&h.includes('data-key=\"wka\"'),hint:h.includes('合格が2回続くと外れます')};})()")
            chk(r4['row'] and r4['hint'], f"4 設定 {r4}")
            # 5 自分専用のリスニング
            r5 = await ev("""(()=>{if(SH.running||SH.on)shStop();ME.priv=ME.priv||{};ME.state='ready';ME.units=[{id:'me-t1',cat:'c1',en:'This is a test sentence.',ja:'テストの文です',src:'2026-12-01'}];ME.cats=[{id:'c1',name:'テスト'}];ME.tps=[];ME.hbs=[];
              store.me.scope='all';MEP.units=[];store.mesub='me';go('me');render();
              const t=document.querySelector('.metile[data-arg="shw"]'),n=Object.keys(store.pn.wk).length;
              store.me.scope='shw';MEP.rebuild(false);const U=MEP.units,u=U[0],S=u?meSteps(u,MEP):[],e=S.find(x=>x.lang==='en');
              render();const lst=document.getElementById(MEP.pfx+'List');
              return {tile:t?t.textContent:'',dis:t?t.disabled:null,n,units:U.length,cat:U.every(x=>x.cat==='shw'),key:e?e.key:'',au:!!(e&&AUDIO.index[e.key]),who:u?MEP.unitText(u).who:'',album:S[0]&&S[0].meta?S[0].meta.album:'',
                list:lst?lst.textContent.includes(u.en):false,sum:(document.querySelector('.memenu .sps')||{}).textContent||'',bar:(document.querySelector('.shwbar')||{}).textContent||''};})()""")
            chk(r5['tile'].startswith('シャドーイングの苦手') and '件' in r5['tile'] and not r5['dis'] and r5['units'] >= 1 and r5['cat'] and r5['au'] and r5['who'] == '自分専用｜シャドーイングの苦手'
                and r5['album'] == '自分専用' and r5['list'] and 'シャドーイングの苦手' in r5['sum'] and 'まとめて足す' in r5['bar'],
                f"5 自分専用のリスニング タイル「{r5['tile']}」・文 {r5['units']}・音声 {r5['key']} {r5['au']}・{r5['who']}・えらんで聞く「{r5['sum']}」")
            # 6 まとめて足す
            r6 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));store.pn.wk={};const P=shPool(),a=P.filter(x=>x.ps.length===1).slice(3,6);
              a.forEach((x,i)=>{store.pn.hist[x.k]={b:60,l:50+i,n:2,s:100+i*2,t:1,u:x.u,ty:'s'};});const ok=P.filter(x=>x.ps.length===1)[8];store.pn.hist[ok.k]={b:95,l:95,n:2,s:190,t:1,u:ok.u,ty:'s'};
              store.pn.weak['nice']={n:3,s:120,t:1,l:40,b:45};render();const b=document.querySelector('[data-act="shwall"]');b.click();await W(200);
              const Wk=store.pn.wk;return {low:a.every(x=>Wk[x.k]),ok:!!Wk[ok.k],word:!!Wk[shwWordKey('nice')],n:Object.keys(Wk).length,toast:__toasts.slice(-1)[0]||'',again:(()=>{const n0=shwBulk();return n0;})()};})()""")
            chk(r6['low'] and not r6['ok'] and r6['word'] and 'まとめて' not in r6['toast'] and '足しました' in r6['toast'] and r6['again'] == 0, f"6 まとめて足す 低い文 {r6['low']}・合格の文は入らない {not r6['ok']}・語 {r6['word']}・{r6['n']}こ・{r6['toast']}・もう一度押すと0")
            # 7 くわしい記録
            r7 = await ev("""(()=>{const k=dayKey(),id=DS.base.phrases[0].id;store.hx={};hxTime({label:'会話'},90,k);hxTime({label:'会話'},30,k);hxPlay(id,k);hxPlay(id,k);hxPlay('c:cue',k);
              return {s:store.hx[k].s['会話'],p:store.hx[k].p[id],c:!('c:cue' in store.hx[k].p),src:trackListen.toString().includes('hxTime(pr,')&&trackListen.toString().includes('hxPlay(id,dk)')};})()""")
            chk(r7['s'] == 120 and r7['p'] == 2 and r7['c'] and r7['src'], f"7 くわしい記録 {r7}")
            # 8 PDF
            r8 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));const t=dayKey(),ids=DS.base.phrases.slice(0,3).map(p=>p.id);
              for(const [i,dd] of [[0,0],[1,-1],[2,-2],[3,-10],[4,-40]]){const k=shiftDay(t,dd);store.log[k]=600+i*120;store.vol[k]={p:10+i,v:0,n:2,t:{talk:300,base:200+i*10}};store.habit.playLog[k]=10+i;store.srsLog[k]={new:1,rev:2,ok:1,again:0,rc:3,okb:1};(store.shtm=store.shtm||{})[k]=120;}
              store.hx[t]={s:{'会話':400,'自分専用':200},p:{[ids[0]]:3,[ids[1]]:2,[ids[2]]:1}};
              store.fold['f:mx']=1;store.rec.sub='sum';go('rec');render();await W(100);const box=document.querySelector('.mxbox');
              const D=mxData();document.querySelector('[data-act="mxpdf"]').click();for(let j=0;j<600;j++){await W(100);if(!MXS.busy&&(MXS.last||MXS.err))break;}
              const r=MXS.last,out=document.getElementById('mxOut');let b64='';if(r){const a=new Uint8Array(await r.blob.arrayBuffer());let s='';for(let i=0;i<a.length;i+=0x8000)s+=String.fromCharCode.apply(null,a.subarray(i,i+0x8000));b64=btoa(s);}
              return {box:!!box&&box.open,row:!!box&&box.textContent.includes('聞いた教材のくわしい記録'),err:MXS.err,pages:r?r.pages:0,size:r?r.size:0,name:r?r.name:'',out:out?out.textContent:'',
                rows:D.rows.length,months:D.months.length,det:D.det.length?D.det[0].it.map(x=>x.en):[],x:!!D.X,rec:D.rec.length,b64};})()""")
            if pdf_out and r8['b64']:
                open(pdf_out, 'wb').write(base64.b64decode(r8['b64']))
            chk(r8['box'] and r8['row'] and not r8['err'] and r8['pages'] >= 3 and r8['size'] > 20000 and r8['name'].startswith('学習記録_') and 'ダウンロード' in r8['out']
                and r8['rows'] >= 5 and r8['months'] >= 2 and len(r8['det']) == 3 and r8['x'] and r8['rec'] >= 2,
                f"8 PDF {r8['pages']}ページ・{r8['size']}バイト・{r8['name']}・日 {r8['rows']}・月 {r8['months']}・聞いた教材 {r8['det']}・最近の判定 {r8['rec']}・{r8['err']}")
            # 9 はみ出し・1文字
            lay = []
            for vp in [(360, 740), (390, 844)]:
                await pg.set_viewport_size({'width': vp[0], 'height': vp[1]}); await pg.wait_for_timeout(200)
                for scr in ['rec', 'sh', 'me']:
                    if scr == 'sh':
                        await ev(JUDGE)
                    lay.append(await ev("""((scr)=>{if(scr==='rec'){store.fold['f:mx']=1;go('rec');render();}else if(scr==='me'){if(SH.running||SH.on)shStop();store.mesub='me';store.fold['m:me']=1;go('me');render();}""" + LONE + """
                      const v=document.getElementById('view'),sel=scr==='rec'?'.mxbox':scr==='sh'?'#shCard':'.memenu';const box=document.querySelector(sel);
                      return {vp:innerWidth+'x'+innerHeight,scr,has:!!box,sw:document.documentElement.scrollWidth<=innerWidth+1,lone:box?[...box.querySelectorAll('button')].filter(x=>x.offsetParent&&lone(x)).map(x=>x.textContent.trim()):['?'],
                        out:box?[...box.querySelectorAll('button')].filter(x=>x.offsetParent&&x.getBoundingClientRect().right>innerWidth+1).map(x=>x.textContent.trim()):[]};})""", scr))
            await pg.set_viewport_size({'width': 390, 'height': 844})
            chk(all(x['has'] and x['sw'] and not x['lone'] and not x['out'] for x in lay), f"9 はみ出し・1文字 {lay}")
            r10 = await ev("(()=>{const w=WHATSNEW.find(x=>x.v==='2027-01-01a');return {wn:!!w&&/学習記録/.test(w.t)&&w.go==='tab:rec',appv:APPV};})()")
            e = [x for x in real_errors(errs) if 'speech' not in x.lower() and 'websocket' not in x.lower()]
            chk(r10['wn'] and r10['appv'] >= '2027-01-01a' and not e, f"10 お知らせ {r10['wn']}・版 {r10['appv']}・ページのエラー {e[:3]}")
            await b.close()
    finally:
        srv.terminate()
    print(f'==== OK {len(ok)} ／ NG {len(ng)}')
    return not ng
if __name__ == '__main__':
    sys.exit(0 if asyncio.run(features(sys.argv[1] if len(sys.argv) > 1 else None, sys.argv[2] if len(sys.argv) > 2 else None)) else 1)
