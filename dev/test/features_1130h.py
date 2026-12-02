"""2026-11-30h（よく使う組み合わせ・短い単語の「覚えた」）を、ヘッドレスのブラウザで確かめる
  python3 dev/test/features_1130h.py [index.html]
1 短い単語（boy）の英語を聞いたあとの「次へ」は、その単語の「覚えた」（前の項目にしない・同じ単語をくり返さない）。英語を聞く前なら、今までどおり前の項目
2 組み合わせを流しているあいだ、ボード（マイリスト・セット練習）とドライブモードに英語・日本語が出る
3 組み合わせの数（なし・1〜5）、復習のときは別の組み合わせから、セット練習のおさらいは1つ
4 組み合わせのデータ（約1,000語×5）と音声のキー、設定の行"""
import asyncio, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pwh import site_for, serve, open_page, real_errors
from playwright.async_api import async_playwright
INDEX = sys.argv[1] if len(sys.argv) > 1 else None
async def main():
    srv = serve(site_for(INDEX), 9324); ng = []; ok = []
    def chk(c, m):
        (ok if c else ng).append(m); print(('OK ' if c else 'NG ') + m)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch()
            ctx, pg, errs = await open_page(b, 9324, vp=(390, 844))
            ev = pg.evaluate
            # 4 データ
            r = await ev("""(()=>{const W=DS.word.phrases.filter(p=>p.col&&p.col.length);const n={};W.forEach(p=>n[p.col.length]=(n[p.col.length]||0)+1);
              const keys=W.flatMap(p=>p.col.flatMap((c,i)=>['e','j'].map(x=>x+':'+p.id+'c'+i))),miss=keys.filter(k=>!AUDIO.index[k]);
              const Wf=W.filter(p=>AUDIO.index['f:'+p.id+'c0']),f=Wf.flatMap(p=>p.col.map((c,i)=>'f:'+p.id+'c'+i)).filter(k=>AUDIO.index[k]).length,nf=Wf.length*5;   // 12/02a に足した約1,000語は、女性の声なし（男性の声で流れる）がほとんど
              const all=W.flatMap(p=>p.col.map(c=>c[0].toLowerCase()));const cnt={};all.forEach(t=>cnt[t]=(cnt[t]||0)+1);const dup=W.flatMap(p=>p.col.slice(2).map(c=>c[0].toLowerCase())).filter(t=>cnt[t]>1).length;
              return [W.length,n,miss.length,f,nf,dup];})()""")
            chk(r[0] >= 999 and r[1].get('5', 0) >= 990, f'組み合わせが5つずつある単語 {r[0]}語 {r[1]}')
            chk(r[2] == 0, f'英語（男性）・日本語の音声がそろう（足りない {r[2]}）')
            chk(r[3] >= r[4] * 0.97, f'女性の声 {r[3]}/{r[4]}')
            chk(r[5] == 0, f'足した組み合わせは、ほかの語と重ならない（重なり {r[5]}）')
            # 3 数・復習で別の組み合わせ・おさらいは1つ
            r = await ev("""(()=>{const p=BYID['w-1320'],id=p.id,cnt=o=>phraseSteps(p,'',o).filter(s=>s.col!=null&&s.lang==='en');
              const res={};for(const v of ['off','1','2','3','4','5',undefined,'on']){store.lt.col=v;res[String(v)]=cnt({pattern:'ej',rep:1}).length;}
              store.lt.col='2';store.srs[id]={b:2,n:1,d:'2000-01-01'};const a=cnt({pattern:'ej',rep:1}).map(s=>s.col);store.srs[id].n=2;const b2=cnt({pattern:'ej',rep:1}).map(s=>s.col);
              store.lt.col='5';const x=cnt({pattern:'jpe',rep:1,xshort:true}).length;delete store.srs[id];const f=cnt({pattern:'ej',rep:1}).map(s=>s.col);
              const st=phraseSteps(p,'',{pattern:'ej',rep:1}).find(s=>s.col!=null);store.lt.col='2';
              return [res,a,b2,x,f,!!(st&&st.dv&&st.dv.en===p.col[st.col][0]&&st.dv.ja===p.col[st.col][1])];})()""")
            chk(r[0] == {'off': 0, '1': 1, '2': 2, '3': 3, '4': 4, '5': 5, 'undefined': 2, 'on': 2}, f'組み合わせの数：なし・1〜5（前の「流す」と未設定は2つ） {r[0]}')
            chk(r[1] != r[2] and len(r[1]) == 2 and not (set(r[1]) & {0, 1}), f'復習のときは別の組み合わせから {r[1]} → {r[2]}')
            chk(r[3] == 1, f'セット練習のおさらいは1つ（{r[3]}）')
            chk(r[4] == [0, 1, 2, 3, 4], f'はじめて聞くときは順に {r[4]}')
            chk(r[5], 'ドライブモード用の表示（英語・日本語）を手順に持つ')
            # 1 短い単語の「覚えた」
            await ev("""(()=>{store.settings.btnLearn=true;store.settings.btnGrace=5;store.lt.pattern='jeje';store.lt.rep=2;store.lt.col='2';
              delete store.srs['w-1479'];delete store.srs['w-1320'];LT4.units=[BYID['w-1479'],BYID['w-1320'],BYID['w-1332']];LT4.unitIdx=0;startProg(LT4);})()""")
            try:
                await pg.wait_for_function("PL.playing&&!el.paused&&PL.prog===LT4&&PL.S&&PL.S.recs.length>=2", timeout=60000)
                await ev("(()=>{sxEnter(1);sxGo(PL.S.recs[1].start);})()")
                await pg.wait_for_function("PL.ri===1&&PL.segs&&(()=>{const fe=PL.segs.find(g=>g.clip&&g.st.lang==='en');return fe&&el.currentTime>fe.end+0.3;})()", timeout=20000)
                await ev("BTN.t=0;btnLearn(1)"); await asyncio.sleep(0.4)
                r = await ev("[!!store.srs['w-1320']&&store.srs['w-1320'].b,!!store.srs['w-1479'],PL.ri,PL.det&&typeof PL.det.ret==='number'?PL.det.ret:el.currentTime,PL.S.recs[1].start,PL.S.recs[2]?PL.S.recs[2].start:-1]")
                chk(r[0] == 2 and not r[1], f'boy の英語を聞いたあとの「次へ」は boy を「覚えた」（前の girl ではない） {r[:2]}')
                chk(r[2] == 2 or (r[5] > 0 and abs(r[3] - r[5]) < 0.5), f'次の単語へ進む（boy をくり返さない） ri={r[2]}')
                # 英語を聞く前（猶予）なら前の項目
                await ev("pausePL()"); await asyncio.sleep(0.3)
                await ev("""(()=>{delete store.srs['w-1479'];delete store.srs['w-1320'];delete store.srs['w-1332'];LT4.units=[BYID['w-1479'],BYID['w-1320'],BYID['w-1332']];LT4.unitIdx=0;startProg(LT4);})()""")
                await pg.wait_for_function("PL.playing&&!el.paused&&PL.prog===LT4&&PL.S&&PL.S.recs.length>=2", timeout=60000)
                await ev("(()=>{sxEnter(1);sxGo(PL.S.recs[1].start);})()"); await asyncio.sleep(0.5)
                await ev("BTN.t=0;btnLearn(1)"); await asyncio.sleep(0.4)
                r = await ev("[store.srs['w-1479']&&store.srs['w-1479'].b,!!store.srs['w-1320'],PL.ri]")
                chk(r[0] == 2 and not r[1] and r[2] == 1, f'英語を聞く前の「次へ」は、今までどおり前の項目（girl）を「覚えた」にして boy を頭から {r}')
            except Exception as e:
                chk(False, '短い単語の「覚えた」 ' + str(e)[:120])
            await ev("pausePL()"); await asyncio.sleep(0.3)
            # 2 ボードに組み合わせ（マイリスト）
            await ev("go('my')"); await asyncio.sleep(0.4)
            await ev("""(()=>{store.lt.pattern='ej';store.lt.rep=1;store.lt.col='3';store.srs['w-1320']={b:0,n:0};delete store.srs['w-1320'];MY.units=[mixUnit('w-1320')];MY.unitIdx=0;startProg(MY);})()""")
            try:
                await pg.wait_for_function("PL.playing&&!el.paused&&PL.prog===MY&&PL.segs&&PL.segs.some(g=>g.st.col!=null)", timeout=60000)
                await ev("(()=>{const g=PL.segs.find(g=>g.st.col!=null&&g.st.lang==='ja');sxGo(g.start+0.05);})()")
                await pg.wait_for_function("PL.pst&&PL.pst.col!=null&&PL.pst.lang==='ja'", timeout=15000); await asyncio.sleep(0.3)
                r = await ev("[document.getElementById('myEn').textContent,document.getElementById('myJa').textContent,document.getElementById('myCat').textContent,document.getElementById('myWho').textContent,BYID['w-1320'].col[PL.pst.col]]")
                chk(r[0] == r[4][0] and r[1] == r[4][1], f'マイリストのボードに組み合わせの英語・日本語 {r[0]} ／ {r[1]}')
                chk('よく使う組み合わせ' in r[2] and 'boy' in r[3], f'見出しと元の単語 {r[2]} {r[3]}')
                # 無音のあいだも出たまま
                await pg.wait_for_function("PL.cst&&PL.cst.key.startsWith('s:')&&PL.pst&&PL.pst.col!=null", timeout=15000)
                chk(await ev("document.getElementById('myEn').textContent===BYID['w-1320'].col[PL.pst.col][0]"), '組み合わせのあとの間も、組み合わせが出たまま')
                await ev("openDrive&&openDrive()"); await asyncio.sleep(0.4)
                await ev("(()=>{const g=PL.segs.find(g=>g.st.col!=null&&g.st.lang==='en');sxGo(g.start+0.05);})()")
                await pg.wait_for_function("PL.pst&&PL.pst.col!=null&&PL.pst.lang==='en'", timeout=15000); await asyncio.sleep(0.5)
                await ev("dvUpdate()")
                r = await ev("[document.getElementById('dvEn').textContent,document.getElementById('dvJa').textContent,document.getElementById('dvWho').textContent,BYID['w-1320'].col[PL.pst.col]]")
                chk(r[0] == r[3][0] and r[1] == r[3][1] and '組み合わせ' in r[2], f'ドライブモードにも組み合わせ {r[:3]}')
                await ev("closeDrive&&closeDrive()")
            except Exception as e:
                chk(False, 'ボードに組み合わせ ' + str(e)[:120])
            await ev("pausePL()"); await asyncio.sleep(0.3)
            # セット練習のボード
            await ev("go('ws')"); await asyncio.sleep(0.4)
            await ev("""(()=>{WS.units=[wsUnit({k:'x',id:'w-1332',sec:'nw'})];WS.unitIdx=0;store.wset.done=false;startProg(WS);})()""")
            try:
                await pg.wait_for_function("PL.playing&&!el.paused&&PL.prog===WS&&PL.segs&&PL.segs.some(g=>g.st.col!=null)", timeout=60000)
                await ev("(()=>{const g=PL.segs.find(g=>g.st.col!=null&&g.st.lang==='en');sxGo(g.start+0.05);})()")
                await pg.wait_for_function("PL.pst&&PL.pst.col!=null", timeout=15000); await asyncio.sleep(0.3)
                r = await ev("[document.getElementById('wsEn').textContent,document.getElementById('wsJa').textContent,document.getElementById('wsCat').textContent,BYID['w-1332'].col[PL.pst.col]]")
                chk(r[0] == r[3][0] and r[1] == r[3][1] and 'よく使う組み合わせ' in r[2], f'セット練習のボードに組み合わせ {r[:3]}')
            except Exception as e:
                chk(False, 'セット練習のボード ' + str(e)[:120])
            await ev("pausePL()"); await asyncio.sleep(0.3)
            t = await ev("document.getElementById('view').innerHTML")
            chk('data-key="col"' in t and '5つ' in t, 'セット練習の設定に「よく使う組み合わせ」（なし・1〜5）')
            await ev("go('word')"); await asyncio.sleep(0.5)
            t = await ev("document.getElementById('view').innerHTML")
            chk('data-key="col"' in t and '5つ' in t, '単語の聞き流しの設定にも')
            await pg.set_viewport_size({'width': 360, 'height': 740}); await asyncio.sleep(0.4)
            w = await ev("document.documentElement.scrollWidth"); chk(w <= 360, f'360px で横にはみ出さない {w}')
            chk(not real_errors(errs), 'ページのエラーなし ' + ' / '.join(real_errors(errs)[:3]))
            await ctx.close(); await b.close()
    finally:
        srv.terminate()
    print(f'\n{len(ok)} OK / {len(ng)} NG'); [print('NG', m) for m in ng]
    sys.exit(1 if ng else 0)
asyncio.run(main())
