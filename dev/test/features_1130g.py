"""2026-11-30g（リスニングで語を覚える仕組み）を、ヘッドレスのブラウザで確かめる
  python3 dev/test/features_1130g.py [index.html]
1 英→間→日（epj）の並び・間は日本語をぼかす・間のうちの「次へ」＝わかった（段階+2・押すまでの時間・答えへ進む）
2 聞き流しだけでは段階3まで（設定で外せる）・思い出す速さ（記録 ＞ まとめ・月のふり返り）
3 復習のときは別の文・別の声（回ごとに変わる）
4 ふつうの速さの文（速さ1.0）・「前へ」でゆっくり・ふつう→ゆっくり
5 会話タブ ＞ ちょうどいい（知っている語が93〜99%・知らないかもしれない語・流せる）
ほか：セット練習のおさらいの順番・設定の行・ページのエラー"""
import asyncio, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pwh import site_for, serve, open_page, real_errors
from playwright.async_api import async_playwright
INDEX = sys.argv[1] if len(sys.argv) > 1 else None
PICK = """(()=>{const c=DS.word.phrases.filter(p=>p.ex&&p.xe&&AUDIO.index['e:'+p.id]&&AUDIO.index['f:'+p.id]&&AUDIO.index['e:'+p.id+'x']&&AUDIO.index['j:'+p.id+'x']
  &&cxFind(p).filter(x=>AUDIO.index[cxKey(x.k)]&&AUDIO.index['j:'+x.k]).length>=3);return c.length?c[0].id:null;})()"""
async def main():
    srv = serve(site_for(INDEX), 9323); ng = []; ok = []
    def chk(c, m):
        (ok if c else ng).append(m); print(('OK ' if c else 'NG ') + m)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch()
            ctx, pg, errs = await open_page(b, 9323, vp=(390, 844))
            ev = pg.evaluate
            chk(await ev("PATTERNS.some(x=>x[0]==='epj')&&store.lt.ctx==='on'&&store.lt.nat==='off'&&store.lt.act==='on'"), '読み上げの順番に「英→間→日」・覚え方の設定の初期値')
            wid = await ev(PICK); chk(bool(wid), f'例文と「この語が出てくる文」がある単語 {wid}')
            # 1 英→間→日の並び
            r = await ev(f"""(()=>{{const p=BYID['{wid}'];const s=phraseSteps(p,'',{{pattern:'epj',rep:1}});
              const i=s.findIndex(x=>x.think==='m'),a=s.findIndex(x=>x.ans&&!x.ex);
              return [s[0].lang,!!s[0].veil,i,!!(s[i]&&s[i].veil),a,s[a]&&s[a].lang,s[a+2]&&s[a+2].lang,s.some(x=>x.think==='x')];}})()""")
            chk(r[0] == 'en' and r[1] and r[2] == 1 and r[3] and r[4] == 2 and r[5] == 'ja' and r[6] == 'en', f'英語→考える間→日本語→もう一度英語（間は日本語をぼかす） {r}')
            chk(r[7], '例文も 英語→間→訳')
            # 3 復習のときは別の文・別の声
            r = await ev(f"""(()=>{{const p=BYID['{wid}'],id=p.id;const out=[];
              for(let n=1;n<=4;n++){{store.srs[id]={{b:2,n,d:'2000-01-01'}};const s=phraseSteps(p,'',{{pattern:'ej',rep:1}});
                const x=s.find(z=>z.ex&&z.lang==='en');out.push([s[0].key.slice(0,2),x?x.key:'',x&&x.xt?x.xt.en:'']);}}
              store.srs[id]={{b:0,n:0}};const s0=phraseSteps(p,'',{{pattern:'ej',rep:1}});const x0=s0.find(z=>z.ex&&z.lang==='en');
              delete store.srs[id];return [out,x0.key];}})()""")
            vs = [x[0] for x in r[0]]; ks = [x[1] for x in r[0]]
            chk(len(set(vs)) >= 2, f'復習のたびに声が変わる {vs}')
            chk(len(set(ks)) >= 3, f'復習のたびに別の文になる {[x[2][:28] for x in r[0]]}')
            chk(r[1].endswith('x'), f'はじめて聞くときは、その語の例文 {r[1]}')
            r = await ev(f"""(()=>{{const p=BYID['{wid}'],id=p.id;store.lt.ctx='off';store.srs[id]={{b:2,n:3,d:'2000-01-01'}};
              const s=phraseSteps(p,'',{{pattern:'ej',rep:1}});const x=s.find(z=>z.ex&&z.lang==='en');store.lt.ctx='on';delete store.srs[id];return [s[0].key,x.key];}})()""")
            chk(r[1].endswith('x'), f'「いつも同じ」なら例文のまま {r}')
            # 4 ふつうの速さ
            r = await ev(f"""(()=>{{const p=BYID['{wid}'];store.settings.enSpeed=0.8;
              const s=phraseSteps(p,'',{{pattern:'ej',rep:1,nat:'nat'}}),s2=phraseSteps(p,'',{{pattern:'ej',rep:1,nat:'natslow'}}),s3=phraseSteps(p,'',{{pattern:'ej',rep:1}});
              const x=s.find(z=>z.ex&&z.lang==='en'),sl=s.find(z=>z.slow&&z.ex),sl2=s2.find(z=>z.slow&&z.ex);
              const res=[stepRate(x),!!sl,sl&&sl.opt,sl2&&sl2.opt,s3.some(z=>z.slow),stepRate(sl)<1,stepRate(s3.find(z=>z.ex&&z.lang==='en'))];store.settings.enSpeed=1;return res;}})()""")
            chk(r[0] == 1 and r[1] and r[2] == 1 and r[3] == 0 and not r[4] and r[5], f'ふつうの速さの文は速さ1.0・ゆっくり（「前へ」のときだけ／いつも） {r}')
            # 2 聞き流しだけでは段階3まで
            r = await ev(f"""(()=>{{const id='{wid}';const bs=[];delete store.srs[id];
              for(let i=0;i<6;i++){{srsUpdate(id);store.srs[id].d='2000-01-01';bs.push(store.srs[id].b);}}
              store.lt.act='off';srsUpdate(id);store.srs[id].d='2000-01-01';const b4=store.srs[id].b;store.lt.act='on';
              store.srs[id]={{b:1,n:2,d:'2000-01-01'}};srsUpdate(id,'know');const bk=store.srs[id].b;delete store.srs[id];return [bs,b4,bk];}})()""")
            chk(max(r[0]) == 3 and r[0][-1] == 3, f'聞き流しだけでは段階3まで {r[0]}')
            chk(r[1] == 4, f'「聞き流しでも」にすると段階4へ {r[1]}')
            chk(r[2] == 3, f'わかった・言えた（know）は2段上がる {r[2]}')
            # 1 間のうちの「次へ」＝わかった：実際に流して押す
            await ev(f"""(()=>{{store.settings.btnLearn=true;store.lt.pattern='epj';store.lt.rep=1;delete store.srs['{wid}'];
              store.srs['{wid}']={{b:1,n:1,d:'2000-01-01'}};LT4.units=[BYID['{wid}']];LT4.unitIdx=0;startProg(LT4);}})()""")
            try:
                await pg.wait_for_function("PL.playing&&!el.paused&&PL.prog===LT4&&PL.segs&&PL.segs.length", timeout=60000)
                await pg.wait_for_function("PL.cst&&PL.cst.think==='m'", timeout=30000)
                await asyncio.sleep(0.6)
                v = await ev("document.body.classList.contains('veilja')")
                chk(v, '考える間は、画面の日本語をぼかす（veilja）')
                await ev("BTN.t=0;btnLearn(1)")
                await asyncio.sleep(0.2)
                r = await ev(f"""(()=>{{const r=store.srs['{wid}'],segs=PL.S.recs[PL.ri].segs,a=segs.find(g=>g.st.ans&&!g.st.ex);
                  return [r.b,r.rt,r.rc,(store.srsLog[dayKey()]||{{}}).rc,Math.round((el.currentTime-a.start)*100)/100,!!PL.det,(store.okLog||[])[0]&&store.okLog[0].id];}})()""")
                chk(r[0] == 3 and r[1] is not None and r[1] >= 300 and r[2] == 1 and r[3] >= 1, f'間のうちに「次へ」＝わかった：段階1→3・押すまでの時間を記録 {r[:4]}')
                chk(r[5] or r[4] >= -0.05, f'すぐ答え（日本語）へ進む（「OK」の合図のあと） {r[4:6]}')
                chk(r[6] == wid, '「覚えた」の記録（取り消せる）にも入る')
                await pg.wait_for_function("PL.cst&&PL.cst.ans&&!PL.cst.ex", timeout=15000)
                chk(not await ev("document.body.classList.contains('veilja')"), '答えのときは、ぼかさない')
                await ev("BTN.t=0;btnLearn(1)"); await asyncio.sleep(0.3)
                chk(await ev(f"store.srs['{wid}'].b") == 3, '続けて「次へ」で次へ進んでも、二重には上がらない')
            except Exception as e:
                chk(False, '英→間→日を流して「次へ」 ' + str(e)[:120])
            await ev("pausePL()"); await asyncio.sleep(0.3)
            # 4 ふつうの速さ：「前へ」でゆっくり
            await ev(f"""(()=>{{store.lt.pattern='ej';store.lt.nat='nat';store.srs['{wid}']={{b:1,n:0,d:'2000-01-01'}};LT4.units=[BYID['{wid}']];LT4.unitIdx=0;startProg(LT4);}})()""")
            try:
                await pg.wait_for_function("PL.playing&&!el.paused&&PL.prog===LT4&&PL.segs&&PL.segs.some(g=>g.st.nat)", timeout=60000)
                await ev("(()=>{const g=PL.segs.find(g=>g.st.nat);sxGo(g.start+0.05);})()")
                await pg.wait_for_function("PL.cst&&PL.cst.nat", timeout=15000)
                chk(await ev("Math.abs(el.playbackRate-1)<0.01"), 'ふつうの速さの文は、速さ1.0で流れる')
                await ev("BTN.t=0;btnLearn(-1)"); await asyncio.sleep(0.4)
                r = await ev("[!!(PL.cst&&PL.cst.slow),el.playbackRate,PL.optReq||0]")
                chk(r[0] and r[1] < 1 and r[2] == 0, f'「前へ」で、その文をゆっくりもう一度 {r}')
                # 押さないときは、ゆっくりを飛ばす
                await ev("""(()=>{const segs=PL.segs,g=segs.find(g=>g.st.nat),si=segs.findIndex(g=>g.st.slow&&g.st.ex);window.__sl=0;window.__past=0;
                  window.__iv=setInterval(()=>{if(PL.segs!==segs)return;if(PL.cst&&PL.cst.slow)window.__sl++;if(PL.segIdx>si)window.__past=1;},20);PL.optReq=0;sxGo(g.end-0.2);})()""")
                await asyncio.sleep(4.5)
                r = await ev("(()=>{clearInterval(window.__iv);return [window.__sl,window.__past];})()")
                chk(r[0] == 0 and r[1] == 1, f'押さないときは、ゆっくりを飛ばす（ゆっくりに入った回数・その先へ進んだ） {r}')
            except Exception as e:
                chk(False, 'ふつうの速さを流して「前へ」 ' + str(e)[:120])
            await ev("pausePL();store.lt.nat='off';store.lt.pattern='jeje';"); await asyncio.sleep(0.3)
            # 設定の行
            await ev("go('listen')"); await asyncio.sleep(0.5)
            t = await ev("document.getElementById('view').innerHTML")
            chk('英→間→日' in t and 'data-arg="ctx"' in t or ('別の文・別の声で' in t and 'ふつう→ゆっくり' in t and '思い出せたとき' in t), '聞き流しの設定に「英→間→日」と覚え方の3行')
            # 2 思い出す速さ（記録 ＞ まとめ）
            await ev("store.rec.sub='sum';go('rec')"); await asyncio.sleep(0.6)
            t = await ev("document.getElementById('view').innerText")
            chk('思い出す速さ' in t and '今週の平均' in t, '記録 ＞ まとめ に「思い出す速さ」')
            await ev("ACT.gomon()"); await asyncio.sleep(0.6)
            t = await ev("document.getElementById('view').innerText")
            chk('わかった・言えた' in t, '月のふり返りに「わかった・言えた」')
            # セット練習のおさらい
            r = await ev(f"""(()=>{{store.srs['{wid}']={{b:2,n:2,d:'2000-01-01'}};const a=srsBox('{wid}')<=2?'epj':'jpe';
              const it=wsStage?1:0;return [a,!!AUDIO.index['j:'+WSEC.rv[0]],WSEC.rv[0],(DATA.ann||{{}})[WSEC.rv[0]]||''];}})()""")
            # 12/27a から、短い「おさらいです。」
            chk(r[1] and r[2] == 'c-wsrv3' and r[3] == 'おさらいです。', f'セット練習のおさらいの案内（短い声） {r[2]} {r[3]}')
            # 5 ちょうどいい
            await ev("go('talk')"); await asyncio.sleep(0.3); await ev("ACT.tksub('fit')"); await asyncio.sleep(0.8)
            t = await ev("document.getElementById('view').innerText")
            r = await ev("(()=>{const a=fitItems(),p=fitPick(a);return [a.length,p.length,p.map(x=>Math.round(x.cov*1000)/10),p.map(x=>x.kind),p.map(x=>x.unk.length)];})()")
            chk('ちょうどいい' in t and r[0] > 100, f'会話タブ ＞ ちょうどいい（調べた数 {r[0]}）')
            chk(r[1] >= 3 and all(93 <= c < 99 for c in r[2]), f'知っている語が93〜99%のものをすすめる {r[2]}')
            chk(len(set(r[3])) >= 2, f'会話・自然な会話・長めのリスニングから {r[3]}')
            n = await ev("document.querySelectorAll('.fitlist li').length"); chk(n == r[1], f'一覧に出る {n}')
            u = await ev("document.querySelectorAll('.fitlist details .fitw').length"); chk(u > 0, f'知らないかもしれない語を見られる {u}')
            await pg.click('.fitlist [data-act=fitone]')
            try:
                await pg.wait_for_function("PL.playing&&!el.paused&&PL.prog===FIT", timeout=60000); await asyncio.sleep(1.5)
                chk(await ev("el.currentTime>0.3&&FIT.units.length>0"), 'ちょうどいい文を流せる')
            except Exception as e:
                chk(False, 'ちょうどいい文を流せる ' + str(e)[:80])
            await ev("pausePL()")
            chk(await ev("driveProg()===FIT"), 'ドライブモードでも「ちょうどいい」を流せる（会話タブで選んでいるとき）')
            # 狭い画面
            await pg.set_viewport_size({'width': 360, 'height': 740}); await asyncio.sleep(0.4)
            w = await ev("document.documentElement.scrollWidth"); chk(w <= 360, f'360px で横にはみ出さない {w}')
            chk(not real_errors(errs), 'ページのエラーなし ' + ' / '.join(real_errors(errs)[:3]))
            await ctx.close(); await b.close()
    finally:
        srv.terminate()
    print(f'\n{len(ok)} OK / {len(ng)} NG'); [print('NG', m) for m in ng]
    sys.exit(1 if ng else 0)
asyncio.run(main())
