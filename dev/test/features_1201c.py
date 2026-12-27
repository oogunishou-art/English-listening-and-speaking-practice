"""2026-12-01c（セット練習を学習の中心に・文の発音記号）を、ヘッドレスのブラウザで確かめる
  python3 dev/test/features_1201c.py [index.html]
1 セットの中身：おさらい → 新しく覚える → 確認（日→間→英）→ 仕上げ。確認は新しいものと同じ数。仕上げは種類が順に変わる
2 おさらいを先に：1日の目安に達したら新しいものを入れない・おさらいがたまっていたら入れない（理由の文）・多めにすると増える
3 テーマ：3セット目は会話を1つ決め、その会話に出てくる語を先に覚えて、仕上げでその会話
4 時間が余ったら仕上げを足す（はじめたばかりの30分のセット）
5 その日に初めて聞いたものは、その日は段階2まで。思い出す速さで次の復習日が変わる
6 セットの記録・ふり返りの声・記録から流す（もう一度・思い出せなかったものだけ）・1日の目標
7 ホームのいちばん上にセット練習のカード・下のメニューの先頭・会話の語の％・単語は会話によく出る順
8 文の発音記号：データ・ボード（会話）・設定（すべて・例文・会話なし・表示しない）・ドライブモード用
9 応答・数字をまぜて流せる（mixUnit）
10 実際にセットを流す（エラーなし・確認の間は英語を隠す）"""
import asyncio, sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pwh import site_for, serve, open_page, real_errors
from playwright.async_api import async_playwright
INDEX = sys.argv[1] if len(sys.argv) > 1 else None
SETS = """((mins,no)=>{const w=store.wset;w.mins=mins;w.n=no-1;wsBuild(1);const it=w.items,sec=[],c={};let th=null,fin=[];
  for(const x of it){if(x.k==='a'){sec.push(x.sec);if(x.sec==='th')th=x.did;if(/^(talk|frs|fear|ffit|ffitp|fth)$/.test(x.sec))fin.push(x.sec);continue;}c[x.sec]=(c[x.sec]||0)+1;}
  const ck=it.filter(x=>x.k==='x'&&x.sec==='ck'),nw=it.filter(x=>x.k==='x'&&x.sec==='nw');let tot=0;for(const x of it)tot+=wsEst(x);
  return {sec,c,th,fin,tot:Math.round(tot),ckOK:ck.length===nw.length&&ck.every((x,i)=>x.id===nw[i].id&&x.o&&x.o.pattern==='jpe'&&x.o.noex),ids:nw.map(x=>x.id)};})"""
async def main():
    srv = serve(site_for(INDEX), 9327); ng = []; ok = []
    def chk(c, m):
        (ok if c else ng).append(m); print(('OK ' if c else 'NG ') + m)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch()
            ctx, pg, errs = await open_page(b, 9327, vp=(390, 844))
            ev = pg.evaluate
            # 1 セットの中身（はじめての人・10分）
            r = await ev(f"({SETS})(10,1)")
            order = [x for x in r['sec'] if x in ('go', 'rv', 'nw', 'ck', 'talk', 'frs', 'fear', 'ffit', 'ffitp', 'fth', 'ok')]
            chk(order[0] == 'go' and order[1] == 'nw' and order[2] == 'ck' and order[-1] == 'ok' and len(r['fin']) >= 1, f'1セット＝新しく覚える→確認→仕上げ {order}')
            chk(r['ckOK'] and r['c'].get('nw', 0) >= 8, f"確認は新しいものと同じもの・同じ数・日→間→英（新しく {r['c'].get('nw')}）")
            chk(500 <= r['tot'] <= 680, f"10分のセットは約10分（{r['tot']}秒）")
            fins = await ev("""(()=>{const a=[];store.wset.fin={talk:true,rsp:true,ear:true,fit:true};store.wset.fi=0;for(let i=0;i<4;i++){store.wset.n=i*3;wsBuild(1);a.push(store.wset.items.find(x=>x.k==='a'&&/^(talk|frs|fear|ffit|ffitp)$/.test(x.sec)).sec);}return a;})()""")
            chk(len(set(fins)) >= 3, f'仕上げは種類が順に変わる {fins}')
            r1 = await ev("""(()=>{store.wset.fin={talk:false,rsp:false,ear:false,fit:false};store.wset.n=0;wsBuild(1);const a=store.wset.items.some(x=>x.sec==='fin');store.wset.fin={talk:true,rsp:true,ear:true,fit:true};return a;})()""")
            chk(not r1, '仕上げを全部外すと、仕上げなし')
            # 4 30分（はじめたばかり）：時間が余ったら仕上げを足す
            r = await ev(f"({SETS})(30,1)")
            chk(r['tot'] >= 1500 and len(r['fin']) >= 2, f"はじめたばかりの30分のセットも約30分（{r['tot']}秒・仕上げ {r['fin']}）")
            # 3 テーマ
            r = await ev(f"({SETS})(10,3)")
            th = r['th']
            chk(bool(th) and r['fin'][0] == 'fth' and len(r['ids']) >= 2, f"3セット目はテーマ（会話 {th}・先に覚える語 {len(r['ids'])}）")
            if th:
                r2 = await ev(f"""(()=>{{const d=DLG['{th}'],txt=d.lines.map(l=>l.en.toLowerCase().replace(/’/g,"'")).join(' ');const ids={json.dumps(r['ids'])};
                  const hit=ids.filter(id=>{{const p=BYID[id];const w=cxParts(p)[0];return txt.includes(w.slice(0,Math.max(3,w.length-2)));}}).length;
                  const u=wsUnit({{k:'a',sec:'th',did:'{th}'}});return [hit,ids.length,WS.build(u).some(s=>s.key==='t:{th}'),!!AUDIO.index['t:{th}']];}})()""")
                chk(r2[0] >= r2[1] - 1, f'テーマの語は、その会話に出てくる（{r2[0]}/{r2[1]}）')
                chk(r2[2] and r2[3], 'テーマの案内のあとに会話の場面名の声')
            chk(await ev("(()=>{store.wset.theme='0';store.wset.n=2;wsBuild(1);const a=store.wset.items.some(x=>x.sec==='th');store.wset.theme='3';return !a;})()"), 'テーマを「入れない」にすると入らない')
            # 2 1日の目安・多め
            r = await ev("""(()=>{const k=dayKey(),ids=DS.base.phrases.slice(0,20).map(p=>p.id);ids.forEach(id=>store.srs[id]={b:1,d:addDays(1),n:1,f:k,t:k});
              store.wset.amt='mid';store.wset.n=0;store.wset.prev=[];store.wset.mins=10;wsBuild(1);const a=store.wset.items.filter(x=>x.sec==='nw').length,v=wsPreview();
              store.wset.amt='high';wsBuild(1);const h=store.wset.items.filter(x=>x.sec==='nw').length;store.wset.amt='mid';ids.forEach(id=>delete store.srs[id]);return [a,h,v&&v.reason];})()""")
            # 12/17a から：目安に達しても新しいものは入りつづける（おさらいがあるときは WSKEEP まで・ないときは余った時間に。くわしくは features_1217a）
            chk(r[0] >= 1 and r[1] >= 5, f'今日の新しいものが目安（ふつう20）に達しても入りつづける・多め（30）でも入る（{r[0]}→{r[1]}）')
            chk(r[2] and '目安' in r[2], f'理由の文：{r[2]}')
            # 5 その日に初めて聞いたものは段階2まで・思い出す速さ
            r = await ev("""(()=>{const id=DS.word.phrases[50].id;delete store.srs[id];srsUpdate(id,'heard');srsUpdate(id,'know');const a=store.srs[id].b;srsUpdate(id,'know');const b2=store.srs[id].b;
              store.srs[id].f=shiftDay(dayKey(),-3);srsUpdate(id,'know');const c=store.srs[id].b;
              const j=DS.word.phrases[51].id;store.srs[j]={b:2,d:addDays(3),n:3,f:shiftDay(dayKey(),-5)};srsRT(j,400,4000);const f=[store.srs[j].d,store.srs[j].sp];
              store.srs[j]={b:2,d:addDays(3),n:3,f:shiftDay(dayKey(),-5)};srsRT(j,3800,4000);const s=[store.srs[j].d,store.srs[j].sp];
              store.srs[j]={b:2,d:addDays(3),n:3,f:shiftDay(dayKey(),-5)};srsRT(j,2000,4000);const m=[store.srs[j].d,store.srs[j].sp||''];delete store.srs[id];delete store.srs[j];
              return [a,b2,c,f,s,m,addDays(5),addDays(2),addDays(3)];})()""")
            chk(r[0] == 2 and r[1] == 2 and r[2] == 4, f'その日に初めて聞いたものは段階2まで、日をあけると進む（{r[0]}・{r[1]}・{r[2]}）')
            chk(r[3] == [r[6], 'f'] and r[4] == [r[7], 's'] and r[5] == [r[8], ''], f'すぐ思い出せたら次の復習を先に（3日→5日）、遅ければ早めに（→2日）、ふつうはそのまま {r[3:6]}')
            # 6 セットの記録・ふり返りの声・目標
            r = await ev("""(()=>{const w=store.wset;w.mins=3;w.n=0;w.goal=1;w.log={};w.hist=[];w.amt='mid';
              const ids=DS.base.phrases.slice(30,34).map(p=>p.id);ids.forEach(id=>store.srs[id]={b:1,d:dayKey(),n:1,f:shiftDay(dayKey(),-2)});
              wsBuild(1);WS.rebuild();const U=WS.units,g=0,o=U.findIndex(u=>u.kind==='a'&&u.sec==='ok');
              PL.prog=WS;PL.playing=true;PL.cues=[];WS.unitIdx=g;WS.onUnit(WS);
              const rv=U.filter(u=>u.kind!=='a'&&u.sec==='rv').map(u=>u.id),nw=U.filter(u=>u.kind!=='a'&&u.sec==='nw').map(u=>u.id),ckN=U.filter(u=>u.kind!=='a'&&u.sec==='ck').length;
              U.slice(1,o).forEach(u=>{if(u.id){store.plays[u.id]=(store.plays[u.id]||0)+1;wsNoteHeard(u);}});wsNoteOk(rv[0]);wsNoteOk(nw[0]);
              const names=progCueNames(WS);WS.unitIdx=o;WS.onUnit(WS);const h=w.hist[0],cues=PL.cues.slice();PL.prog=null;PL.playing=false;PL.cues=[];
              return {h:h&&{rv:h.rv.length,nw:h.nw.length,ok:h.ok.length,ng:h.ng.length},cues,rvN:rv.length,nwN:nw.length,ckN,names:names.filter(n=>/^ws(r|goal)/.test(n)).length,log:w.log[dayKey()],html:wsHistHTML()};})()""")
            h = r['h'] or {}
            chk(h.get('rv') == r['rvN'] and h.get('nw') == r['nwN'] and h.get('ok') == 2 and h.get('ng') == r['rvN'] + r['ckN'] - 2, f"セットの記録（おさらい {h.get('rv')}・新しく {h.get('nw')}・思い出せた {h.get('ok')}・思い出せなかった {h.get('ng')}）")
            want = [f"c-wsrn{r['nwN']}", f"c-wsrr{r['rvN']}", 'c-wsrk2', 'c-wsgoal']   # 12/02a から、知らせる声の言語（e: か j:）
            # 12/27a から、ふり返りの声・目標の声はなし（そのまま次のセットへ）
            chk(not r['cues'], f"ふり返りの声・目標の声はなし（12/27a） {r['cues']}")
            chk(r['names'] == 0, f"ふり返りの声を、つないだ音声に入れない（{r['names']}）")
            chk('wsrep' in r['html'] and 'wsrepng' in r['html'] and r['log'] == 1, 'セットの記録に「もう一度」「思い出せなかった」')
            # 12/27a：流しはじめると、自動で次のセットが後ろに足されるので、はじめのセット（最初の「セット完了」まで）でくらべる
            r = await ev("""(()=>{const w=store.wset;const ng=w.hist[0].ng;const one=()=>{const o=w.items.findIndex(x=>x.k==='a'&&x.sec==='ok');return w.items.slice(0,o<0?w.items.length:o);};
              wsReplay(0,true);const a=one().filter(x=>x.k==='x').map(x=>x.id);const s0=w.items[1].sec;pausePL();
              wsReplay(0,false);const b2=one().filter(x=>x.k==='x').length;pausePL();return [JSON.stringify(a)===JSON.stringify(ng),s0,b2];})()""")
            chk(r[0] and r[1] == 'ng' and r[2] >= 3, f'記録から流す：思い出せなかったものだけ・もう一度 {r}')
            await ev("pausePL()"); await asyncio.sleep(0.3)
            # 7 ホーム・下のメニュー・会話の語・単語の並び
            await ev("go('home')"); await asyncio.sleep(0.5)
            r = await ev("""(()=>{const h=document.querySelector('.home'),first=[...h.children].find(e=>e.id==='wsHero'||e.id==='todoCard');const t=document.getElementById('todoCard');
              const nav=navTabs().map(t=>t.id);const C=convIdx(),q=lvPick(convSort(DS.word.phrases.filter(p=>lvOK(p)&&!store.srs[p.id]))).slice(0,10).map(p=>C.cnt.get(p.id)||0);
              return [first&&first.id,t&&t.textContent.includes('セット練習を1セット'),nav,convPct(),q,document.getElementById('wsHero').textContent];})()""")
            chk(r[0] == 'wsHero' and not r[1], f'ホームのいちばん上にセット練習のカード（今日やることにはセットの行なし） {r[0]}')
            chk('ws' in r[2][:3], f'下のメニューにセット練習 {r[2]}')
            chk(0.4 < r[3] < 0.9 and '会話の語' in r[5] and '今日' in r[5], f'会話の語 {round(r[3]*100,1)}%・今日の目標・次のセット')
            chk(sum(1 for x in r[4] if x > 0) >= 8, f'新しい単語は会話によく出る順（出てくる回数 {r[4]}）')
            # 9 応答・数字
            r = await ev("""(()=>{const a=mixUnit('r1'),b=mixUnit('nm-001');return [a&&a.kind,b&&b.kind,a?WS.build(Object.assign(a,{sec:'fin'})).length:0,b?WS.build(Object.assign(b,{sec:'fin'})).length:0,unitInfo(a).en];})()""")
            chk(r[0] == 'rs' and r[1] == 'nm' and r[2] > 3 and r[3] > 3, f'応答・数字をまぜて流せる {r}')
            # 8 文の発音記号
            r = await ev("""(()=>{const w=DS.word.phrases.filter(p=>p.xe),xi=w.filter(p=>p.xi).length,dl=DS.base.dialogs.flatMap(d=>d.lines),di=dl.filter(l=>l.ipa).length;
              const nl=NATS.flatMap(u=>u.lines),ni=nl.filter(l=>l.ipa).length,lg=LONGS.flatMap(u=>u.ss),li=lg.filter(l=>l.ipa).length,rq=RPS.filter(u=>u.qi&&u.ai).length,jb=DS.jba.phrases.filter(p=>p.ipa).length;
              return [xi,w.length,di,dl.length,ni,nl.length,li,lg.length,rq,RPS.length,jb,DS.jba.phrases.length];})()""")
            chk(r[0] == r[1] and r[2] == r[3] and r[4] == r[5] and r[6] == r[7] and r[8] == r[9] and r[10] == r[11], f'文の発音記号：例文 {r[0]}/{r[1]}・会話 {r[2]}/{r[3]}・自然な会話 {r[4]}/{r[5]}・長め {r[6]}/{r[7]}・応答 {r[8]}/{r[9]}・型 {r[10]}/{r[11]}')
            r = await ev("""(()=>{const d=DS.base.dialogs[0],P=Object.values(PROGS).find(P=>P.ds&&P.ds.id==='base'&&P.kind==='talk');if(!P)return null;
              go('talk');store.tk&&(store.tk.sub='dl');render();const i=P.units.indexOf(d);P.unitIdx=Math.max(0,i);P.line=0;updTalkBoard(P);const el=document.getElementById(P.pfx+'Ipa');
              const a=el?el.innerHTML:'';store.settings.ipa='word';updTalkBoard(P);const b2=el?el.innerHTML:'';store.settings.ipa='off';const c=sIpaH(d.lines[0].en);store.settings.ipa='on';updTalkBoard(P);
              return [a.length>10,b2==='',c==='',!!sIpaH(DS.word.phrases.find(p=>p.xe).xe),ipaMode()];})()""")
            chk(r and r[0] and r[1] and r[2] and r[3], f'会話のボードに文の発音記号・「例文・会話なし」「表示しない」で消える {r}')
            # 10 実際に流す（3分のセット）
            await ev("(()=>{store.wset.mins=3;store.wset.n=0;store.wset.prev=[];store.wset.hist=[];ACT.wsgo(1);})()")
            try:
                await pg.wait_for_function("PL.playing&&!el.paused&&PL.prog===WS", timeout=90000); await asyncio.sleep(2)
                r = await ev("[PL.prog===WS,WS.units.length,document.getElementById('wsEn').textContent]")
                chk(r[0] and r[1] > 5, f'セットが流れる（{r[1]}項目・{r[2][:30]}）')
                ck = await ev("WS.units.findIndex(u=>u.sec==='ck'&&u.kind!=='a')")
                if ck > 0:
                    await ev(f"ACT.wspick({ck})")
                    await pg.wait_for_function(f"WS.unitIdx==={ck}&&(WS.phase==='日本語'||WS.phase==='英語で言ってみよう')", timeout=30000)
                    await asyncio.sleep(0.3)
                    r = await ev("[WS.phase,document.getElementById('wsEn').textContent,document.getElementById('wsCat').textContent]")
                    chk('英語で言ってみよう' in r[1] and '確認' in r[2], f'確認の間は英語を隠す（{r[0]}：{r[1]}）')
            except Exception as e:
                st = await ev("[WS.unitIdx,WS.phase,PL.playing,PL.prog&&PL.prog.name,WS.units.findIndex(u=>u.sec==='ck'),(WS.units[WS.unitIdx]||{}).sec,PL.cst&&PL.cst.phase]")
                chk(False, 'セットを流す ' + str(e)[:80] + ' ' + str(st))
            await ev("pausePL()")
            chk(not real_errors(errs), f'エラーなし {real_errors(errs)[:3]}')
            await b.close()
    finally:
        srv.terminate()
    print(f'{len(ok)} OK / {len(ng)} NG')
    sys.exit(1 if ng else 0)
asyncio.run(main())
