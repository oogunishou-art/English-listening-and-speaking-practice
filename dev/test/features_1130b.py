"""2026-11-30b（セット練習：終わったあとの「次へ」で次のセット）を、ヘッドレスのブラウザで確かめる
  python3 dev/test/features_1130b.py [index.html]
終わったあと、イヤホンの次へ（btnLearn）・画面の次へ（pnext）・ドライブモードの次へ（dvJump）・イヤホンの再生（resumePL）で、
次の1セット（「次のセットです」から）を組んで流すか。最後の「続けるときは次へ」の声・ボード・ロック画面の表示、
最後の項目を流しているときの次へ、座学の自動表示とぶつからないか"""
import asyncio, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pwh import site_for, serve, open_page
from playwright.async_api import async_playwright
INDEX = sys.argv[1] if len(sys.argv) > 1 else None
async def main():
    srv = serve(site_for(INDEX), 9316); ng = []; ok = []
    def chk(c, m):
        (ok if c else ng).append(m); print(('OK ' if c else 'NG ') + m)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch()
            ctx, pg, errs = await open_page(b, 9316, vp=(390, 844))
            ev = pg.evaluate
            # 12/27a から、ふだんは自動で次のセットへ進む。終わったあとの「次へ」は、設定「セットのあと：止まる」のときの動き
            await ev("store.wset.study=false;store.wset.mins=3;store.wset.auto='off';go('ws')"); await asyncio.sleep(0.3)
            await ev("ACT.wsgo(1)")
            await pg.wait_for_function("PL.prog===WS&&PL.playing&&PL.ri>=0", timeout=60000)
            it = await ev("store.wset.items.map(x=>x.k==='a'?x.sec:'x')")
            chk(it[0] == 'go' and it[-1] == 'end' and it[-2] == 'ok', 'セットの最後に「続けるときは次へ」の声（%s…%s）' % (it[:2], it[-2:]))
            chk('続けるとき' not in await ev("document.getElementById('wsList').innerText"), '一覧には「続けるとき」の見出しを出さない')
            async def finish():
                await ev("endProg()"); await asyncio.sleep(0.4)
            async def started(what):
                await pg.wait_for_function("PL.prog===WS&&PL.playing&&!store.wset.done", timeout=60000)
                first = await ev("store.wset.items[0].sec")
                chk(first == 'nx', what + '：次のセットを組んで流す（はじめは「次のセットです」）')
                await asyncio.sleep(1.4)   # イヤホンのボタンの連打よけ（1.2秒）
            await finish()
            chk(await ev("wsAfterEnd()"), '終わったあとは「次へ」で次のセットの状態')
            chk('セット完了' in await ev("document.getElementById('wsEn').textContent") and '次へ' in await ev("document.getElementById('wsJa').textContent"), 'ボードに「セット完了！ 次へで次のセット」')
            meta = await ev("navigator.mediaSession&&navigator.mediaSession.metadata?navigator.mediaSession.metadata.title+'|'+navigator.mediaSession.metadata.artist:''")
            chk('セット完了' in meta and '次へ' in meta, 'ロック画面の表示：%s' % meta)
            await ev("btnLearn(1)"); await started('イヤホンの次へ')
            await finish(); await pg.click('#view [data-act="pnext"]'); await started('画面の次へ')
            await finish(); await ev("openDrive()"); await asyncio.sleep(0.3)
            dv = await ev("DV.on?document.getElementById('dvEn').textContent+' / '+document.getElementById('dvJa').textContent:''")
            chk(not dv or 'セット完了' in dv, 'ドライブモードの表示：%s' % dv)
            await ev("dvJump(1)"); await started('ドライブモードの次へ')
            await ev("closeDrive()")
            await finish(); await ev("resumePL()"); await started('イヤホンの再生')
            # 最後の項目（続けるときは次へ）を流しているときの次へ
            await ev("WS.unitIdx=WS.units.length-1;startProg(WS)")
            await pg.wait_for_function("PL.prog===WS&&PL.playing&&PL.ri>=0", timeout=60000); await asyncio.sleep(1.4)
            n0 = await ev("store.wset.items.length")
            await ev("btnLearn(1)"); await started('最後の項目で次へ')
            # 座学の自動表示とぶつからない
            await ev("store.wset.study=true"); await finish()
            await ev("btnLearn(1)"); await asyncio.sleep(1.5)
            chk(await ev("PL.prog===WS&&PL.playing&&!(typeof STY!=='undefined'&&STY.on)"), '座学も入れる：次のセットを始めたら、座学の画面は出さない（カードから始められる）')
            chk(await ev("!!(store.wset.pend&&store.wset.pend.ids&&store.wset.pend.ids.length)"), '座学も入れる：あとで始められるように残す')
            await ev("store.wset.study=false;pausePL()")
            errs = [e for e in errs if 'Failed to load resource' not in e]   # 外のフォント（ネットにつながらない環境）
            chk(not errs, 'ページのエラーなし ' + ' / '.join(errs[:3]))
            await b.close()
    finally:
        srv.terminate()
    print('合計 OK %d / NG %d' % (len(ok), len(ng)))
    sys.exit(1 if ng else 0)
asyncio.run(main())
