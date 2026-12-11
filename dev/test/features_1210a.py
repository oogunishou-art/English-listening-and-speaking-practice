"""2026-12-10a（今日を話す：一日の出来事を時系列で英語で話す）を、ヘッドレスのブラウザで確かめる
  python3 dev/test/features_1210a.py [index.html]
1 教材：今日を話す30話（答え・質問・題の音声）、言い回し138（分類8・グループ day・e/f/j の音声）、案内の声3つ（小さいファイル）、語ごとの時刻
2 練習のタブ「今日を話す」：ボタン・説明・ボード・設定（読み上げの順番・相手の言葉の日本語・まねする間・最後に通して）・一覧30、
  360px で1文字だけの折り返し・はみ出しがない
3 手順：日→間→英（考える間＝答えの数、1つ目は think:p＋ans、2つ目からは alt＋ans2、最後に通して）・英→日・英語だけ・
  相手の言葉の日本語なし・通してなし・まねする間なし、音声のない手順がない
4 流す：はじめの案内 → 題 → 相手 → 日本語 → 考える間、2つ目の考える間の「次へ」でお手本へ・カラオケ表示
5 セット練習：仕上げに「今日を話す」（前からの人にも入る）、5分のセットなら入り 3分では入らない、セットを組むと仕上げに入る、
  新しく覚えるものに言い回し（入れない・入れる・多め）、設定の行
6 mixUnit・unitInfo・sayKey・openItem（練習のタブで開く）・聞き流しの範囲に「一日を話す」
7 お知らせ（act:dtopen）・ページのエラー"""
import asyncio, sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from pwh import site_for, serve, open_page, real_errors
from playwright.async_api import async_playwright
ng = []; ok = []
def chk(c, m):
    (ok if c else ng).append(m); print(('OK ' if c else 'NG ') + m)
WRAP = open(os.path.join(HERE, 'features_1208b.py'), encoding='utf-8').read().split('WRAP = """', 1)[1].split('"""', 1)[0]
STEPS = """((id,o)=>{const u=DTID[id],old=Object.assign({},store.dt);Object.assign(store.dt,o||{});const s=dtSteps(u,DTP);Object.assign(store.dt,old);
  const k=s.filter(x=>!/^s:/.test(x.key));return {keys:k.map(x=>x.key),miss:k.filter(x=>!AUDIO.index[x.key]).map(x=>x.key),
  th:s.filter(x=>x.think).map(x=>(x.alt?'alt-':'')+x.think),ans:s.filter(x=>x.ans).length,ans2:s.filter(x=>x.ans2).length,mim:s.filter(x=>x.mim).length,
  na:u.ls.filter(l=>l.s==='a').length,nq:u.ls.filter(l=>l.s==='q').length,nl:u.ls.length};})"""
async def wait(pg, js, n=120, dt=0.25):
    for _ in range(n):
        if await pg.evaluate(js): return True
        await asyncio.sleep(dt)
    return False
async def features(index):
    site = site_for(index); srv = serve(site, 9372)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
            ctx, pg, errs = await open_page(b, 9372, vp=(360, 760), ready=False)
            ev = pg.evaluate
            await wait(pg, "typeof A!=='undefined'&&A.ready", 480, 0.5); await ev("A.saveStop=true")
            # ---------- 1 ----------
            r = await ev("""(()=>{const ph=DS.base.phrases.filter(p=>p.grp==='day'),need=[];
              for(const p of ph)for(const x of ['e:','f:','j:'])need.push(x+p.id);
              for(const u of DTS){need.push('j:'+u.id+'t');u.ls.forEach((l,i)=>{need.push((l.s==='q'?'f:':'e:')+u.id+'-'+i,'j:'+u.id+'-'+i);});}
              const cues=['j:c-dyintro','j:c-wsfday','j:c-dyall'],miss=[...need,...cues].filter(k=>!AUDIO.index[k]);
              const wtK=[...ph.flatMap(p=>['e:'+p.id,'f:'+p.id]),...DTS.flatMap(u=>u.ls.map((l,i)=>(l.s==='q'?'f:':'e:')+u.id+'-'+i))],wtN=wtK.filter(k=>DATA.wt[k]).length;
              const cp=new Set(cues.map(k=>AUDIO.index[k][0])),cpk=Object.keys(AUDIO.index).filter(k=>cp.has(AUDIO.index[k][0])).length;
              return {n:DTS.length,ph:ph.length,cats:DS.base.cats.filter(c=>c.grp==='day').length,grp:(DS.base.groups.find(g=>g.id==='day')||{}).name,
                miss:miss.slice(0,8),nmiss:miss.length,wt:wtN+'/'+wtK.length,cueFile:[...cp].map(i=>AUDIO.packs[i].size),cpk,ann:cues.every(k=>(DATA.ann||{})[k.slice(2)]),
                lv:[1,2,3].map(l=>DTS.filter(u=>u.lv===l).length)};})()""")
            wn, wd = map(int, r['wt'].split('/'))
            chk(r['n'] == 30 and r['ph'] == 138 and r['cats'] == 8 and r['grp'] and not r['nmiss'] and r['ann'], f"1 今日を話す {r['n']}話（段階 {r['lv']}）・言い回し {r['ph']}・分類 {r['cats']}・{r['grp']}・音声のないもの {r['nmiss']} {r['miss']}")
            chk(wn >= wd * 0.95 and len(r['cueFile']) == 1 and r['cueFile'][0] < 200000, f"1 語ごとの時刻 {r['wt']}・案内の声は小さいファイル（{r['cueFile']}バイト・{r['cpk']}本）")
            # ---------- 2 ----------
            await ev("store.tr.sub='st';store.fold={'l:DTP':1,'s:DTP':1};go('practice')"); await asyncio.sleep(0.3)
            bt = await ev("[...view.querySelectorAll('[data-act=trsub]')].map(b=>b.textContent.replace(/\\s+/g,''))")
            await pg.click('[data-act=trsub][data-arg=dy]'); await asyncio.sleep(0.4)
            r = await ev("""(()=>({sub:store.tr.sub,lead:(view.querySelector('.lead')||{}).textContent||'',rows:[...view.querySelectorAll('.setrow>span')].map(x=>x.textContent),
              li:view.querySelectorAll('#dtList li.row').length,en:($('#dtEn')||{}).textContent,cat:($('#dtCat')||{}).textContent}))()""")
            nu = await ev("DTP.units.length")
            chk('今日を話す30' in bt and r['sub'] == 'dy' and '一日の出来事' in r['lead'] and all(x in r['rows'] for x in ('読み上げの順番', '相手の言葉の日本語', 'まねする間', '最後に通して')) and r['li'] == nu >= 20,
                f"2 練習のタブ：ボタン {bt}・設定 {r['rows'][:4]}・一覧 {r['li']}（難易度の範囲で {nu}）・ボード「{r['cat']}」・説明「{r['lead'][:40]}」")
            w = await ev(WRAP); chk(not w['bad'] and not w['ow'], f"2 360px：1文字だけの折り返し・はみ出し {w['bad'][:3]} {w['ow']}")
            # ---------- 3 ----------
            a = await ev(STEPS + "('dt-09',{ord:'jpe',qja:'on',mim:'on',all:'on'})")
            ks = a['keys']; tail = ks[ks.index('j:c-dyall') + 1:] if 'j:c-dyall' in ks else []
            chk(a['th'] == ['p'] + ['alt-p'] * (a['na'] - 1) and a['ans'] == 1 and a['ans2'] == a['na'] - 1 and a['mim'] == a['na'] and len(tail) == a['nl'] and not a['miss']
                and ks[0] == 'j:dt-09t' and 'f:dt-09-0' in ks, f"3 日→間→英：考える間 {len(a['th'])}（答え {a['na']}）・ans {a['ans']}/ans2 {a['ans2']}・まねする {a['mim']}・通して {len(tail)}/{a['nl']}・音声のない手順 {a['miss']}")
            a2 = await ev(STEPS + "('dt-09',{ord:'ej'})"); a3 = await ev(STEPS + "('dt-09',{ord:'e',all:'off',mim:'off'})"); a4 = await ev(STEPS + "('dt-09',{qja:'off'})")
            chk(not a2['th'] and a2['keys'].index('e:dt-09-1') < a2['keys'].index('j:dt-09-1'), "3 英→日：考える間なし、英語のあとに日本語")
            chk(not a3['th'] and not a3['mim'] and 'j:c-dyall' not in a3['keys'] and not any(k.startswith('j:dt-09-') for k in a3['keys']), "3 英語だけ・通さない・まねしない：日本語・通して・まねする間なし")
            chk('j:dt-09-0' not in a4['keys'] and 'j:dt-09-1' in a4['keys'], "3 相手の言葉の日本語を流さない")
            # ---------- 4 ----------
            r4 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));store.settings.kara='on';Object.assign(store.dt,{ord:'jpe',mim:'on',all:'on',qja:'on'});save();
              DTP.rebuild(false);DTP.unitIdx=0;startProg(DTP);const ph=[];let nth=0,jumped=-2,t0=0,kg=0,who='';
              for(let i=0;i<500;i++){await W(120);const st=PL.cst||{};if(st.phase&&ph[ph.length-1]!==st.phase){ph.push(st.phase);if(st.phase==='英語で言ってみよう')nth++;}
                if(nth===2&&jumped===-2&&st.phase==='英語で言ってみよう'){await W(300);t0=performance.now();btnLearn(1);jumped=-1;}
                if(jumped===-1&&st.phase==='お手本'){jumped=Math.round(performance.now()-t0);who=($('#dtCat')||{}).textContent;}
                if(jumped>=0&&document.querySelector('#dtEn .kgc'))kg++;
                if(jumped>=0&&kg>2)break;}
              pausePL();return {ph:ph.slice(0,8),jumped,kg,who,u:DTP.units[DTP.unitIdx].id};})()""")
            chk(r4['ph'][:4] == ['今日を話す', 'ふつうの一日', '相手', '相手の言葉の意味'] and 0 <= (r4['jumped'] or -1) < 2500 and r4['kg'] > 0,
                f"4 流す：{r4['ph'][:6]}・2つ目の考える間の「次へ」→ お手本（{r4['jumped']}ms）・カラオケ {r4['kg']}・{r4['who']}")
            # ---------- 5 ----------
            r5 = await ev("""(()=>{const w=store.wset,keep=JSON.stringify(w);const out={fin:!!(w.fin&&w.fin.day),row:WSFIN.some(x=>x[0]==='day'),day:w.day};
              const c=wsCtx();out.f60=!!wsFin(c,'day',60);out.f36=!!wsFin(wsCtx(),'day',36);
              w.fin={day:true};w.theme='0';w.mins=10;w.amt='mid';
              const c2=wsCtx();c2.mins=10;const r=wsCompose(c2,true).items;out.sec=r.filter(x=>x.k==='a').map(x=>x.sec);out.dt=r.filter(x=>/^dt-/.test(x.id||'')).map(x=>x.id);
              const nw=r.filter(x=>x.sec==='nw');out.nw=nw.length;out.dy=nw.filter(x=>/^dy-/.test(x.id)).length;
              w.day='more';const c3=wsCtx();c3.mins=10;const r3=wsCompose(c3,true).items.filter(x=>x.sec==='nw');out.more=[r3.filter(x=>/^dy-/.test(x.id)).length,r3.length];
              w.day='off';const c4=wsCtx();c4.mins=10;const r4=wsCompose(c4,true).items.filter(x=>x.sec==='nw');out.off=r4.filter(x=>/^dy-/.test(x.id)).length;
              const it=r.find(x=>/^dt-/.test(x.id||''));if(it){const u=wsUnit(it),s=WS.build(u);out.wsK=s.filter(x=>!/^s:/.test(x.key)).slice(0,3).map(x=>x.key);out.wsTh=s.filter(x=>x.think).length;}
              Object.assign(store.wset,JSON.parse(keep));return out;})()""")
            chk(r5['fin'] and r5['row'] and r5['day'] == 'on' and r5['f60'] and not r5['f36'], f"5 仕上げに今日を話す（オン・5分のセットで入る {r5['f60']}・3分では入らない {not r5['f36']}）")
            chk('fday' in r5['sec'] and len(r5['dt']) == 1 and r5.get('wsK', [''])[0] == f"j:{r5['dt'][0]}t" and r5.get('wsTh', 0) >= 4, f"5 セットを組む：{r5['sec']}・{r5['dt']}・はじめの手順 {r5.get('wsK')}（案内なし・考える間 {r5.get('wsTh')}）")
            chk(r5['dy'] >= 1 and r5['more'][0] > r5['dy'] - 1 and r5['more'][0] * 2 >= r5['more'][1] - 1 and r5['off'] == 0,
                f"5 新しく覚えるものに言い回し：入れる {r5['dy']}/{r5['nw']}・多め {r5['more'][0]}/{r5['more'][1]}・入れない {r5['off']}")
            await ev("store.fold={'s:WS':1};go('ws')"); await asyncio.sleep(0.4)
            r = await ev("""(()=>{const d=[...view.querySelectorAll('details')];d.forEach(x=>x.open=true);return {chip:!!view.querySelector('[data-act=wsfin][data-arg=day]'),row:[...view.querySelectorAll('.setrow>span')].map(x=>x.textContent).includes('新しいものに一日を話す言い回し')};})()""")
            w = await ev(WRAP)
            chk(r['chip'] and r['row'] and not w['bad'] and not w['ow'], f"5 セット練習の画面：仕上げのボタン・言い回しの行・360px {w['bad'][:3]}")
            # ---------- 6 ----------
            r6 = await ev("""(()=>{const m=mixUnit('dt-05'),i=unitInfo(m),k=sayKey('dt-05');return {kind:m&&m.kind,who:i.who,k,has:!!AUDIO.index[k],nm:itemName('dt-05')};})()""")
            await ev("openItem('dt-05')"); await asyncio.sleep(0.4)
            r6b = await ev("({tab,sub:store.tr.sub,u:(DTP.units[DTP.unitIdx]||{}).id})")
            await ev("store.ls.sub='phrase';go('listen')"); await asyncio.sleep(0.4)
            lab = await ev("[...document.querySelectorAll('#view .label, #view optgroup')].map(x=>x.textContent||x.label).filter(t=>/一日を話す/.test(t)).length")
            chk(r6['kind'] == 'dt' and r6['has'] and r6b == {'tab': 'practice', 'sub': 'dy', 'u': 'dt-05'} and lab >= 1, f"6 mixUnit {r6['kind']}・{r6['who']}・{r6['nm']}・openItem {r6b}・聞き流しに「一日を話す」 {lab}")
            # ---------- 7 ----------
            r7 = await ev("(()=>{const w=WHATSNEW.find(x=>x.go==='act:dtopen')||{};return {v:w.v,go:w.go,appv:APPV};})()")   # 12/10a のお知らせ（あとの版では先頭でなくなる）
            await ev("go('home');store.tr.sub='st';wnGo('act:dtopen')"); await asyncio.sleep(0.4)
            r7b = await ev("({tab,sub:store.tr.sub})")
            chk(r7['v'] and r7['v'] >= '2026-12-10a' and r7['v'] <= r7['appv'] and r7b == {'tab': 'practice', 'sub': 'dy'}, f"7 お知らせ {r7}・開く {r7b}")
            e = real_errors(errs); chk(not e, f"7 ページのエラー {e[:3]}")
            await b.close()
    finally:
        srv.terminate()
    print(f'==== OK {len(ok)} ／ NG {len(ng)}')
    return not ng
if __name__ == '__main__':
    sys.exit(0 if asyncio.run(features(sys.argv[1] if len(sys.argv) > 1 else None)) else 1)
