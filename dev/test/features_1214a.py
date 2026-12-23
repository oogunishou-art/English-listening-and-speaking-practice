"""2026-12-14a（バッジを約10倍に：節目を細かく・ずっと先まで、新しい種類、5段階、画面の作り直し）を、ヘッドレスのブラウザで確かめる
  python3 dev/test/features_1214a.py [index.html]
1 前の版のバッジ（32個）のidがすべて残っている。全部で280個以上・同じidがない・節目が小さい順
2 更新したとき：これまでの記録で届くバッジを、まとめて1回だけ知らせる（バッジの声は出さない。ほかの声は数えない）。bVer=2。2回目からはふつうの「新しいバッジ」（12/23a から声ではなく小さな表示）
3 はじめて使う人（bInit なし）は、だまってもらう
4 新しい種類の値：聞いたもの・1日／1週間／1か月の最長・毎日聞いた週と月（休みの日も数える）・押した回数・英語の筋力・座学・セット練習
5 この版から数えるもの：ドライブモードの時間・朝／夜（5分以上の日）・単語を調べた回数
6 コンプリート：種類ごとの割合（10%〜全部）。前の版の「全部聞いた」は同じid（all-base-1）
7 バッジの画面：まとめ（○ / ○個・5段階の数）・もうすぐもらえる3つ・最近もらった・4つのまとまり・種類ごとのカード（開くと全部の節目）。
  開いたカードは描き直しても開いたまま。badgeName（前の版のidも）・月のふり返り
8 段階の色（ブロンズ〜ダイヤ）・ダークモード
9 お知らせ（12/14a。act:gobadge で記録＞バッジ。あとの版でお知らせがなくても探して確かめる）・360px ではみ出さない・1文字だけの折り返しなし・ページのエラー"""
import asyncio, sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from pwh import site_for, serve, open_page, real_errors
from playwright.async_api import async_playwright
ng = []; ok = []
def chk(c, m):
    (ok if c else ng).append(m); print(('OK ' if c else 'NG ') + m)
WRAP = open(os.path.join(HERE, 'features_1208b.py'), encoding='utf-8').read().split('WRAP = """', 1)[1].split('"""', 1)[0]
OLD = (['plays-%d' % n for n in (100, 500, 1000, 3000, 10000)] + ['hours-%d' % n for n in (1, 5, 10, 30, 50, 100)]
       + ['streak-%d' % n for n in (3, 7, 14, 30, 60, 100, 200, 365)] + ['known-%d' % n for n in (10, 50, 100, 300, 1000)]
       + ['goal-%d' % n for n in (1, 10, 30, 100)] + ['all-%s-1' % k for k in ('base', 'word', 'idiom', 'talk')])
async def wait(pg, js, n=120, dt=0.25):
    for _ in range(n):
        if await pg.evaluate(js): return True
        await asyncio.sleep(dt)
    return False
# 記録をまっさらにしてから入れる（日付は今日から数えて）
SEED = """(o=>{const H=store.habit,t=dayKey();
  store.plays={};store.srs={};store.log={};store.srsLog={};H.playLog={};H.goalDays={};H.badges={};H.rest={};H.tod={};H.dvs=0;H.wdN=0;H.rank=0;
  store.wset.log={};store.wset.n=0;if(store.study){store.study.log={};store.study.tot=0;}HB.cov=null;HB.bName=null;
  for(const [d,s] of o.log||[])store.log[shiftDay(t,d)]=s;
  for(const [d,n] of o.pl||[])H.playLog[shiftDay(t,d)]=n;
  const ph=DS.base.phrases;for(let i=0;i<(o.met||0);i++)store.plays[ph[i].id]=o.each||1;
  for(const [d,L] of o.sl||[])store.srsLog[shiftDay(t,d)]=L;
  Object.assign(H,o.h||{});return true;})"""
TOASTS = "(()=>{const r=[];const o=window.toast;window.toast=m=>{r.push(m);};window.__t=r;window.__ot=o;return true;})()"
async def features(index):
    site = site_for(index); srv = serve(site, 9380)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
            ctx, pg, errs = await open_page(b, 9380, vp=(360, 760), ready=False)
            ev = pg.evaluate
            await wait(pg, "typeof A!=='undefined'&&A.ready", 480, 0.5); await ev("A.saveStop=true")
            # ---------- 1 ----------
            r = await ev("""(()=>{const D=badgeDefs(),ids=[];let asc=true;for(const b of D){for(let i=0;i<b.th.length;i++){ids.push(bId(b,b.th[i]));if(i&&b.th[i]<=b.th[i-1])asc=false;}}
              return {ids,asc,n:ids.length,uniq:new Set(ids).size,groups:D.length,secs:[...new Set(D.map(b=>b.s))]};})()""")
            miss = [x for x in OLD if x not in r['ids']]
            chk(not miss and r['n'] >= 280 and r['uniq'] == r['n'] and r['asc'] and r['secs'] == ['listen', 'habit', 'learn', 'cover'],
                f"1 前の版のid {len(OLD)}個が残る（足りない {miss}）・全部 {r['n']}個・{r['groups']}種類・重複なし {r['uniq']==r['n']}・小さい順 {r['asc']}")
            # ---------- 2 ----------
            await ev(TOASTS)
            seed = {'log': [[-i, 3600] for i in range(1, 11)], 'pl': [[-1, 60]], 'met': 300, 'each': 2, 'h': {'bInit': True, 'bVer': 0}}
            await ev(f"({SEED})({json.dumps(seed)})")
            await ev("store.habit.badges={'plays-100':'2026-11-01','hours-1':'2026-11-01','hours-5':'2026-11-02','streak-3':'2026-11-03','streak-7':'2026-11-04'};PL.playing=true;window.__q=[];const oq=queueCue;window.queueCue=k=>{window.__q.push(k);}")
            got = await ev("checkBadges('init')")
            st = await ev("({t:window.__t.slice(),q:window.__q.filter(k=>k===cueKey('badge')),v:store.habit.bVer,b:Object.assign({},store.habit.badges)})")
            want = ['再生 250回', '再生 500回', '聞いたもの 50個', '聞いたもの 100個', '聞いたもの 300個', '1日で 30分', '1日で 1時間', '1日で 30回', '1日で 50回', '累計 10時間', '聞いた日 3日', '聞いた日 7日', '連続 10日']
            chk(all(w in got for w in want) and len(st['t']) == 1 and 'バッジが増えました' in st['t'][0] and f"{len(got)}個" in st['t'][0]
                and not st['q'] and st['v'] == 2 and st['b']['plays-100'] == '2026-11-01' and 'plays-1000' not in st['b'],
                f"2 更新したとき：まとめて {len(got)}個・知らせ {st['t']}・声 {st['q']}・bVer {st['v']}（足りない {[w for w in want if w not in got]}）")
            await ev("window.__t.length=0;const ph=DS.base.phrases;for(let i=0;i<300;i++)store.plays[ph[i].id]=4;")
            g2 = await ev("checkBadges()"); st2 = await ev("({t:window.__t.slice(),q:window.__q.filter(k=>k===cueKey('badge')),p:[...document.querySelectorAll('#pop .pp-badge')].map(e=>e.textContent)})"); await ev("PL.playing=false")
            # 12/23a から：2回目からは声ではなく、画面の上の小さな表示（#pop）。toast も声も出さない
            chk('再生 1,000回' in g2 and not st2['t'] and not st2['q'] and len(st2['p']) == 1 and '新しいバッジ' in st2['p'][0],
                f"2 2回目から（小さな表示）：{g2} {st2}")
            # ---------- 3 ----------
            await ev("window.__t.length=0;window.__q.length=0")
            await ev(f"({SEED})({json.dumps({'log': [[-1, 4000]], 'met': 120, 'h': {'bInit': False, 'bVer': 0}})})")
            g3 = await ev("checkBadges('init')"); st3 = await ev("({t:window.__t.slice(),q:window.__q.slice(),v:store.habit.bVer,i:store.habit.bInit})")
            chk(len(g3) >= 3 and not st3['t'] and not st3['q'] and st3['v'] == 2 and st3['i'], f"3 はじめての人はだまって：{len(g3)}個 {st3}")
            # ---------- 4 ----------
            r = await ev("""(()=>{const t=dayKey(),ym=t.slice(0,7);
              // 先月を1日も欠かさず（1日だけ休みにした日）・今月のはじめの週
              const [y,m]=ym.split('-').map(Number),pv=new Date(y,m-2,1),pym=dayKey(pv).slice(0,7),n=ymDays(pym);
              store.log={};store.habit.rest={};for(let d=1;d<=n;d++)store.log[pym+'-'+String(d).padStart(2,'0')]=d===5?0:1500;
              store.habit.rest={x:pym+'-05'};
              store.srsLog={a:{okb:120,rc:40,again:15},b:{okb:200,rc:20,again:40}};store.habit.rank=57.3;store.wset.log={a:20,b:15};store.wset.n=30;
              store.study.tot=4*3600;store.study.log={};HB.cov=null;
              const D=badgeDefs(),V={};for(const b of D)V[b.g]=Math.round(b.val()*100)/100;
              const f=bFull();let full=0;for(let s=weekKeyOf(pym+'-01');s<=t;s=shiftDay(s,7)){let ok=shiftDay(s,6)<=t;for(let i=0;i<7&&ok;i++){const k=shiftDay(s,i);ok=(store.log[k]||0)>=60||k===pym+'-05';}if(ok)full++;}
              return {V,f,full,n};})()""")
            V = r['V']
            chk(r['f']['m'] == 1 and r['f']['w'] == r['full'] and r['f']['w'] >= 3 and V['days'] == r['n'] - 1 and abs(V['bday'] - 25) < 0.01
                and abs(V['bmon'] - (r['n'] - 1) * 1500 / 3600) < 0.01 and V['ok'] == 320 and V['rc'] == 60 and V['again'] == 55 and V['kg'] == 57.3
                and V['sets'] == 35 and V['study'] == 4,
                f"4 値：毎日聞いた月 {r['f']['m']}・週 {r['f']['w']}（数えた {r['full']}）・聞いた日 {V['days']}・1日最長 {V['bday']}分・1か月 {V['bmon']}時間・"
                f"覚えた {V['ok']}・わかった {V['rc']}・もう一度 {V['again']}・筋力 {V['kg']}・セット {V['sets']}・座学 {V['study']}")
            # ---------- 5 ----------
            r = await ev("""(()=>{const H=store.habit,k=dayKey(),h=new Date().getHours();H.dvs=0;H.tod={};
              DV.on=true;bdTime(200,k);bdTime(150,k);DV.on=false;bdTime(100,k);
              const w=h>=4&&h<8?'am':(h>=20||h<4)?'pm':'';const D=badgeDefs(),val=g=>D.find(b=>b.g===g).val();
              return {dvs:H.dvs,w,am:(H.tod.am||{})[k]||0,pm:(H.tod.pm||{})[k]||0,vam:val('am'),vpm:val('pm'),dr:val('drive')};})()""")
            w = r['w']; tot = 450
            okt = (r['am'] == tot and r['vam'] == 1 and r['pm'] == 0) if w == 'am' else (r['pm'] == tot and r['vpm'] == 1 and r['am'] == 0) if w == 'pm' else (r['am'] == 0 and r['pm'] == 0)
            chk(r['dvs'] == 350 and abs(r['dr'] - 350 / 3600) < 1e-6 and okt, f"5 ドライブ {r['dvs']}秒・朝夜（いまは {w or 'どちらでもない'}）{r}")
            n0 = await ev("store.habit.wdN||0")
            await ev("wdShow('apple')"); await asyncio.sleep(0.8)
            n1 = await ev("store.habit.wdN"); await ev("const d=$('#wdDlg');if(d.open)d.close()")
            chk(n1 == n0 + 1, f"5 単語を調べた回数 {n0} → {n1}")
            # ---------- 6 ----------
            await ev("window.__t.length=0")
            await ev(f"({SEED})({json.dumps({'h': {'bInit': True, 'bVer': 2}})})")
            r = await ev("""(()=>{const w=DS.word.phrases,b=DS.base.phrases,need=Math.ceil(w.length*0.1);for(let i=0;i<need;i++)store.plays[w[i].id]=1;
              for(const p of b)store.plays[p.id]=1;HB.cov=null;const g=checkBadges();const H=store.habit.badges;
              return {g,w10:!!H['cov-word-10'],w25:!!H['cov-word-25'],ball:!!H['all-base-1'],b90:!!H['cov-base-90'],bc100:!!H['cov-base-100'],
                gram:badgeDefs().some(x=>x.g==='cov-gram'),ear:(covStats().ear||{}).n,cv:covStats()};})()""")
            chk(r['w10'] and not r['w25'] and r['ball'] and r['b90'] and not r['bc100'] and r['ear'] > 0 and '英会話フレーズ（全部聞いた）' in r['g'],
                f"6 コンプリート：単語10% {r['w10']}・フレーズ全部 all-base-1 {r['ball']}・{[x for x in r['g'] if '英会話' in x or '単語' in x]}・"
                f"種類 { {k: v['n'] for k, v in r['cv'].items()} }")
            # ---------- 7 ----------
            await ev(f"({SEED})({json.dumps({'log': [[-i, 2400] for i in range(0, 20)], 'pl': [[-1, 40]], 'met': 400, 'each': 3, 'h': {'bInit': True, 'bVer': 2}})})")
            await ev("checkBadges();store.habit.badges['plays-100']='2026-11-01';store.rec.sub='badge';go('rec');render()"); await asyncio.sleep(0.4)
            r = await ev("""(()=>{const v=$('#view'),sec=[...v.querySelectorAll('section.rec h3')].map(h=>h.firstChild.textContent);
              const D=badgeDefs().filter(b=>!b.vis||b.vis()),all=D.reduce((s,b)=>s+b.th.length,0),on=D.reduce((s,b)=>s+b.th.filter(t=>store.habit.badges[bId(b,t)]).length,0);
              return {sec,head:v.querySelector('section.rec h3 .n').textContent,all,on,near:v.querySelectorAll('.bnear').length,
                recent:v.querySelectorAll('section.rec:first-of-type .badges .bd.on').length,cards:v.querySelectorAll('details.bgp').length,groups:D.length,
                tiers:v.querySelectorAll('.btr').length,nx:v.querySelectorAll('.bd.nx').length,
                card:v.querySelector('details.bgp[data-g="plays"] summary').innerText.replace(/\\s+/g,' ')};})()""")
            chk(r['sec'] == ['バッジ', '聞いた量', '続ける', '覚える・練習', 'コンプリート'] and r['head'] == f"{r['on']} / {r['all']}個" and r['near'] == 3
                and 1 <= r['recent'] <= 6 and r['cards'] == r['groups'] and r['tiers'] == 5 and r['nx'] >= r['groups'] - 2 and '次：再生' in r['card'] and 'あと' in r['card'],
                f"7 画面：{r['sec']}・{r['head']}・もうすぐ {r['near']}・最近 {r['recent']}・カード {r['cards']}/{r['groups']}・次の目標 {r['nx']}・「{r['card']}」")
            await ev("const d=$('details.bgp[data-g=\"streak\"]');d.open=true"); await asyncio.sleep(0.2)
            await ev("render()"); await asyncio.sleep(0.3)
            r = await ev("""(()=>{const d=$('details.bgp[data-g="streak"]');return {open:d.open,cells:d.querySelectorAll('.bd').length,on:d.querySelectorAll('.bd.on').length,
              other:$('details.bgp[data-g="plays"]').open};})()""")
            chk(r['open'] and r['cells'] == 18 and r['on'] >= 2 and not r['other'], f"7 開いたカードは描き直しても開いたまま {r}")
            r = await ev("""(()=>({a:badgeName('plays-100'),b:badgeName('all-word-1'),c:badgeName('cov-word-50'),d:badgeName('pweek-4'),e:badgeName('kg-100'),f:badgeName('nope'),
              m:(()=>{try{HB.monYM=ymOf(dayKey());store.rec.sub='month';render();return $('#view').innerText.includes('バッジ：');}catch(e){return 'ERR '+e.message;}})()}))()""")
            chk(r['a'] == '再生 100回' and r['b'] == '単語（全部聞いた）' and r['c'] == '単語 50%' and r['d'] == '毎日聞いた週 4週' and r['e'] == '英語の筋力 100kg' and r['f'] == '' and r['m'] is True,
                f"7 badgeName・月のふり返り {r}")
            # ---------- 8 ----------
            await ev("store.rec.sub='badge';render()"); await asyncio.sleep(0.3)
            r = await ev("""(()=>{const o0=document.documentElement.dataset.theme;const bg=c=>{const e=$('#view').querySelector('.bd.on.bt'+c)||(()=>{const x=document.createElement('div');x.className='bd on bt'+c;$('#view').appendChild(x);return x;})();return getComputedStyle(e).backgroundColor;};
              const L=[0,1,2,3,4].map(bg);document.documentElement.dataset.theme='dark';const Dk=[0,1,2,3,4].map(bg);document.documentElement.dataset.theme=o0||'';if(!o0)delete document.documentElement.dataset.theme;return {L,Dk};})()""")
            chk(len(set(r['L'])) == 5 and len(set(r['Dk'])) == 5 and not set(r['L']) & set(r['Dk']), f"8 段階の色 {r}")
            await ev("render()")
            # ---------- 9 ----------
            r = await ev("""(()=>{const e=WHATSNEW.find(x=>x.go==='act:gobadge');store.rec.sub='grow';go('home');wnGo(e.go);return {v:e.v,go:e.go,t:e.t,tab:store.tab||'',sub:store.rec.sub,h:!!$('#view details.bgp')};})()""")
            appv = await ev("APPV")
            chk(r['v'] == '2026-12-14a' and appv >= '2026-12-14a' and r['go'] == 'act:gobadge' and r['sub'] == 'badge' and r['h'], f"9 お知らせ {r}")
            await asyncio.sleep(0.3)
            w = await ev(WRAP); chk(not w['bad'] and not w['ow'], f"9 360px：1文字だけの折り返し・はみ出し {w['bad'][:3]} {w['ow']}")
            r = await ev("""(()=>{const vr=$('#view').getBoundingClientRect().right,bad=[];$('#view').querySelectorAll('.bd,.bgp summary,.bnear,.btr').forEach(x=>{if(x.offsetParent&&x.getBoundingClientRect().right>vr+1)bad.push(x.textContent.slice(0,20));});
              $('#view').querySelectorAll('.bd b,.bgc').forEach(x=>{if(x.offsetParent&&x.scrollWidth>x.clientWidth+1)bad.push('はみ出し文字 '+x.textContent);});return bad;})()""")
            chk(not r, f"9 バッジのマスがはみ出さない {r[:5]}")
            await pg.set_viewport_size({'width': 1100, 'height': 900}); await asyncio.sleep(0.3)
            w = await ev(WRAP); chk(not w['bad'] and not w['ow'], f"9 広い画面 {w['bad'][:3]} {w['ow']}")
            e = real_errors(errs); chk(not e, f"9 ページのエラー {e[:3]}")
            await b.close()
    finally:
        srv.terminate()
    print(f'==== OK {len(ok)} ／ NG {len(ng)}')
    return not ng

if __name__ == '__main__':
    sys.exit(0 if asyncio.run(features(sys.argv[1] if len(sys.argv) > 1 else None)) else 1)
