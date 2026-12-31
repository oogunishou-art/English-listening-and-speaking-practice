"""2026-12-31d（シャドーイングのドライブモード：回数と点数の帯・1語ずつの判定）を確かめる
  python3 dev/test/features_1231d.py [index.html]
1 判定の前：練習・判定・前回・最高・平均の帯（ふだんの画面と同じ数字）と、前の回より・それまでの平均より
2 判定のあと：帯が「今回」と新しい回数に変わる。語ごとに色の札（緑・黄・赤・灰）と点数。色の見方。総合点と合格ライン
3 縦横（390x844・360x740・844x390・740x360）ではみ出さない・ボタンが重ならない・1文字の折り返しなし
4 判定の「話す速さ」：お手本より速いか遅いか（ゆっくり・ほぼ同じ・速い）と、どうするか（もっと速く等）、目盛りの点の位置、言い始めの遅れ
5 たて画面（390x844・360x740）：判定のあと、抑揚のグラフが上の見出しと下のバーにかくれずに全部見える（390x844 は総合点からグラフまで1画面）。グラフは小さめ
6 お知らせ・版・ページのエラー"""
import asyncio, sys, os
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
CELLS = "[...d.querySelectorAll('.shstat .shs1')].map(c=>[c.querySelector('small').textContent,c.querySelector('b').textContent])"
async def features(index):
    index = index or os.path.join(REPO, 'index.html')
    site = site_for(index); srv = serve(site, 9431)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
            ctx, pg, errs = await open_page(b, 9431, vp=(390, 844), ready=False)
            ev = pg.evaluate
            await boot(pg)
            await ev("""(()=>{Object.assign(store.sh,{unit:'s',src:{base:1},lev:0,ord:'seq',sp:1,listen:0,mode:'rp',reps:1,judge:'last',line:80,retry:0,auto:'off',en:'show',ja:'on',ipa:'on',grp:'',cue:'off'});
              store.pn.ask='never';Object.assign(store.pn,{hist:{},weak:{},phs:{},days:{},log:[],tot:0,file:{},rv:{},phd:{},pc:{}});store.sh.lst=null;SH.list=null;SH.pool=null;SH.base=null;
              const P=shPool(),i0=Math.max(0,P.findIndex(x=>shNW(x)>=5&&x.ps.length===1));shSetIdx(i0);const k=P[i0].k;store.pn.hist[k]={b:78,l:66,n:4,s:260,q:58,t:1,u:P[i0].u,ty:'s'};store.pn.pc[k]=6;
              store.mesub='sh';go('me');render();store.driveOK=true;shDvOpen();})()""")
            await pg.wait_for_timeout(400)
            r1 = await ev("(()=>{const d=document.getElementById('shDv');return {cells:" + CELLS + ",cmp:(d.querySelector('.shcmp')||{}).textContent||'',dup:document.querySelectorAll('#shStat').length};})()")
            chk(r1['cells'] == [['練習', '6回'], ['判定', '4回'], ['前回', '66▲'], ['最高', '78'], ['平均', '65']] and '前の回より ▲+8' in r1['cmp'] and 'それまでの平均より ▲+1' in r1['cmp'] and r1['dup'] == 1,
                f"1 判定の前の帯 {r1['cells']}・{r1['cmp']}・id は1つ {r1['dup']}")
            r2 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));""" + SEGS + """const d=document.getElementById('shDv');d.querySelector('[data-sh="go"]').click();for(let j=0;j<200;j++){await W(100);if(SH.waiting&&SH.res)break;}await W(600);
              const toks=pnRef(SH.item.en).split(' ').filter(t=>shNorm(t)),ch=[...d.querySelectorAll('.sdv-words .sdw')];
              const o={cells:""" + CELLS + """,n:ch.length,toks:toks.length,cls:ch.map(c=>(c.className.match(/pn-[gyro]/)||[''])[0]),sc:ch.map(c=>c.querySelector('small').textContent),
                exp:SH.res.words.map(w=>w.e==='Omission'?'pn-o':pnCls(w.s)),leg:d.querySelectorAll('.sdv-leg i').length,score:(d.querySelector('.sdv-score b')||{}).textContent,line:/合格ライン 80点/.test((d.querySelector('.sdv-score')||{}).textContent||''),
                bg:getComputedStyle(ch.find(c=>c.classList.contains('pn-r'))||ch[0]).backgroundColor};shStop();return o;})()""")
            chk(r2['cells'][0] == ['練習', '7回'] and r2['cells'][1] == ['判定', '5回'] and r2['cells'][2][0] == '今回' and r2['n'] == r2['toks'] and r2['cls'] == r2['exp'][:r2['n']] and all(s.strip() for s in r2['sc'])
                and r2['leg'] == 4 and r2['score'] and r2['line'] and 'pn-r' in r2['cls'] and r2['bg'] == 'rgb(214, 69, 65)',
                f"2 判定のあと 帯 {r2['cells']}・語の札 {r2['n']}/{r2['toks']} {r2['cls']}・点 {r2['sc']}・見方 {r2['leg']}・総合 {r2['score']}")
            lay = []
            for vp in [(390, 844), (360, 740), (844, 390), (740, 360)]:
                await pg.set_viewport_size({'width': vp[0], 'height': vp[1]}); await pg.wait_for_timeout(300)
                lay.append(await ev("""(()=>{SDV.sig='';shDvUpd();const d=document.getElementById('shDv');""" + LONE + """
                  const bt=[...d.querySelectorAll('button')].filter(b=>b.offsetParent),out=bt.filter(b=>{const q=b.getBoundingClientRect();return q.right>innerWidth+1||q.bottom>innerHeight+1||q.left<-1||q.top<-1;}).map(b=>b.textContent.trim());
                  const ctl=[...d.querySelectorAll('.sdv-ctrl .sdv-b')].map(b=>b.getBoundingClientRect());const ov=ctl.some((a,i)=>ctl.some((c,j)=>i<j&&a.left<c.right&&c.left<a.right&&a.top<c.bottom&&c.top<a.bottom));
                  return {vp:innerWidth+'x'+innerHeight,out,ov,sw:d.scrollWidth<=d.clientWidth+1,lone:[...d.querySelectorAll('button')].filter(x=>x.offsetParent&&lone(x)).map(x=>x.textContent.trim()).concat([...d.querySelectorAll('.shs1 b')].filter(x=>x.getBoundingClientRect().height>parseFloat(getComputedStyle(x).fontSize)*1.7).map(x=>x.textContent.trim()))};})()"""))   # 帯の数字は ▲ の字の大きさがちがうので、高さで1行かを見る
            await pg.set_viewport_size({'width': 390, 'height': 844})
            chk(all(not x['out'] and not x['ov'] and x['sw'] and not x['lone'] for x in lay), f"3 縦横 {lay}")
            r5 = await ev("""(()=>{const H=o=>{const d=document.createElement('div');d.innerHTML=shPaceHTML(o);return {t:d.textContent.replace(/\\s+/g,' '),pos:parseFloat((d.querySelector('.shspg .dot')||{style:{}}).style.left),ok:!!d.querySelector('.shsph b.ok'),pace:(d.querySelector('.shpace')||{}).textContent||''};};
              return {slow:H({pace:2.2,ms:1.3,us:2.9,lag:0.4}),same:H({pace:1.02,ms:2,us:2.04,lag:0.1}),fast:H({pace:0.6,ms:2,us:1.2,lag:1.2})};})()""")
            sl, sa, fa = r5['slow'], r5['same'], r5['fast']
            chk('お手本よりゆっくり' in sl['t'] and '約2.2倍' in sl['t'] and 'もっと速く' in sl['t'] and abs(sl['pos'] - 100) < 0.5 and not sl['ok'] and '0.4秒あと（少しおくれ）' in sl['t']
                and 'ほぼ同じ' in sa['t'] and 'このままで' in sa['t'] and abs(sa['pos'] - 51.4) < 1 and sa['ok']
                and 'お手本より速い' in fa['t'] and '速すぎ' in fa['t'] and 10 < fa['pos'] < 16 and 'おくれぎみ' in fa['t']
                and all('速さ' in x['pace'] and '遅れ' in x['pace'] for x in (sl, sa, fa)),
                f"4 話す速さ ゆっくり「{sl['t'][:60]}」点 {sl['pos']}%・同じ 点 {sa['pos']}%・速い 点 {fa['pos']}%")
            await ev("(()=>{shStop();shDvClose();})()")
            pit = []
            for vp in [(390, 844), (360, 740)]:
                await pg.set_viewport_size({'width': vp[0], 'height': vp[1]}); await pg.wait_for_timeout(200)
                pit.append(await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));""" + SEGS + """store.fold['l:shpit']=1;SH.res=null;window.scrollTo(0,0);store.mesub='sh';go('me');render();await W(200);
                  document.querySelector('#shCard [data-sh="go"]').click();for(let j=0;j<200;j++){await W(100);if(SH.waiting&&SH.res)break;}await W(2400);
                  const d=document.querySelector('#shCard details.shpit'),sc=document.querySelector('#shCard .shscore'),bar=document.getElementById('shBar'),tp=document.querySelector('.top'),g=document.querySelector('#shPit svg');
                  const o={vp:innerWidth+'x'+innerHeight,open:!!d&&d.open,pt:d?Math.round(d.getBoundingClientRect().top):-1,pb:d?Math.round(d.getBoundingClientRect().bottom):-1,bt:Math.round(bar.getBoundingClientRect().top),st:sc?Math.round(sc.getBoundingClientRect().top):-1,hb:Math.round(tp.getBoundingClientRect().bottom),
                    gh:g?Math.round(g.getBoundingClientRect().height):-1,gb:g?Math.round(g.getBoundingClientRect().bottom):-1,sw:document.documentElement.scrollWidth<=innerWidth+1,how:!!document.querySelector('#shPit details.shhow'),sum:(d&&d.querySelector('summary').textContent)||''};shStop();return o;})()"""))
            await pg.set_viewport_size({'width': 390, 'height': 844})
            chk(all(x['open'] and 0 < x['pb'] <= x['bt'] and x['pt'] >= x['hb'] - 1 and 0 < x['gh'] <= 100 and x['sw'] and x['how'] and '抑揚' in x['sum'] for x in pit) and pit[0]['st'] >= pit[0]['hb'] - 1, f"5 たて画面の抑揚（390x844 は総合点も） {pit}")
            r4 = await ev("(()=>{const w=WHATSNEW.find(x=>x.v==='2026-12-31d');return {wn:!!w&&/1語ずつ/.test(w.t)&&w.go==='act:shgo',appv:APPV};})()")
            e = [x for x in real_errors(errs) if 'speech' not in x.lower() and 'websocket' not in x.lower()]
            chk(r4['wn'] and r4['appv'] >= '2026-12-31d' and not e, f"6 お知らせ {r4['wn']}・版 {r4['appv']}・ページのエラー {e[:3]}")
            await b.close()
    finally:
        srv.terminate()
    print(f'==== OK {len(ok)} ／ NG {len(ng)}')
    return not ng
if __name__ == '__main__':
    sys.exit(0 if asyncio.run(features(sys.argv[1] if len(sys.argv) > 1 else None)) else 1)
