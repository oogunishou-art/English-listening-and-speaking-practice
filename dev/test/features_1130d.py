"""2026-11-30d（おやすみタイマー）を、ヘッドレスのブラウザで確かめる
  python3 dev/test/features_1130d.py [index.html]
上のボタン・シート、時間になったら項目の終わりで止まる（次の項目の頭）、音を小さくする、この項目まで、
長い項目は1分半で止める、一時停止中に時間が来たとき、音の出ない一時停止のとき、＋15分・取り消す、ドライブモードの表示、戻るボタン、360px"""
import asyncio, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pwh import site_for, serve, open_page, real_errors
from playwright.async_api import async_playwright
INDEX = sys.argv[1] if len(sys.argv) > 1 else None
async def main():
    srv = serve(site_for(INDEX), 9320); ng = []; ok = []
    def chk(c, m):
        (ok if c else ng).append(m); print(('OK ' if c else 'NG ') + m)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch()
            ctx, pg, errs = await open_page(b, 9320, vp=(390, 844))
            ev = pg.evaluate
            async def play():
                await ev("go('home');ACT.hgo('lt')")
                await pg.wait_for_function("PL.playing&&PL.S&&PL.ri>=0&&!el.paused", timeout=60000); await asyncio.sleep(1.0)
            async def stopped(sec=150):
                await pg.wait_for_function("!PL.playing&&!PL.soft&&!SLP.at", timeout=sec * 1000)
            # 1 ボタンとシート
            chk(await ev("!!document.getElementById('openSleep')"), '1 上におやすみタイマーのボタン')
            await pg.click('#openSleep'); await asyncio.sleep(0.3)
            chk(await ev("document.getElementById('slpDlg').open&&document.querySelectorAll('#slpBody [data-zact=set]').length===6"), '1 シート（15・30・45・60・90分・この項目まで）')
            await ev("history.back()"); await asyncio.sleep(0.6)
            chk(not await ev("document.getElementById('slpDlg').open"), '1 戻るボタンで閉じる')
            # 2 時間になったら、項目の終わりで止まる
            await play()
            await pg.click('#openSleep'); await asyncio.sleep(0.2)
            await pg.click('#slpBody [data-zact=set][data-arg="15"]'); await asyncio.sleep(0.3)
            r = await ev("[Math.round((SLP.at-Date.now())/60000),document.getElementById('slpN').textContent,store.settings.slpMins]")
            chk(r[0] == 15 and r[1] == '15分' and r[2] == 15, f'2 15分をかける（{r}）')
            await ev("openDrive()"); await asyncio.sleep(0.4)
            chk(await ev("!document.getElementById('dvSlp').hidden&&document.getElementById('dvSlp').textContent.includes('15分')"), '2 ドライブモードにも残りの分')
            await ev("closeDrive()"); await asyncio.sleep(0.2)
            ri0 = await ev("PL.ri")
            await ev("SLP.at=Date.now()+30000"); await asyncio.sleep(1.5)
            v = await ev("el.volume")
            chk(0.3 < v < 0.9, f'2 最後の1分は音を小さく（{v:.2f}）')
            await ev("SLP.at=Date.now()-1"); await stopped()
            r = await ev("[PL.ri,Math.abs(el.currentTime-PL.S.recs[PL.ri].start),el.volume,document.getElementById('toast').textContent]")
            chk(r[0] == ri0 + 1 and r[1] < 0.15, f'2 項目の終わり（次の項目の頭）で止まる（{r[0]} {r[1]:.2f}）')
            chk(r[2] == 1 and 'おやすみタイマーで止めました' in r[3], '2 音量を戻し、止めたことを知らせる')
            chk(await ev("document.getElementById('slpN').hidden&&!document.getElementById('openSleep').classList.contains('on')"), '2 止めたらタイマーは消える')
            await ev("resumePL()"); await asyncio.sleep(1.5)
            chk(await ev("PL.playing&&!el.paused&&PL.ri") == r[0], '2 次に再生すると、止めた項目から')
            # 3 この項目が終わったら
            ri0 = await ev("PL.ri"); await ev("slpSet(0)"); await stopped()
            chk(await ev("PL.ri") == ri0 + 1, '3「この項目が終わったら」で止まる')
            # 4 長い項目は1分半で止める
            await ev("resumePL()"); await asyncio.sleep(1.0)
            await ev("slpSet(15);SLP.at=Date.now()-1;SLP.wait=Date.now()-91000"); await stopped(10)
            chk(True, '4 長い項目でも1分半たてば止める')
            # 5 一時停止中に時間が来たら、タイマーだけ消える
            await ev("slpSet(15);SLP.at=Date.now()+1500"); await asyncio.sleep(5)
            chk(await ev("!SLP.at&&!PL.playing"), '5 止まっているうちに時間が来たら、タイマーだけ消える')
            # 6 音の出ない一時停止（イヤホンの一時停止）のときも止める
            await ev("resumePL()"); await asyncio.sleep(1.0)
            await ev("pauseUser()"); await asyncio.sleep(1.0)
            soft = await ev("PL.soft")
            await ev("slpSet(15);SLP.at=Date.now()-1"); await stopped(15)
            chk(await ev("!PL.soft&&el.paused"), f'6 音の出ない一時停止も止める（soft={soft}）')
            # 7 ＋15分・取り消す
            await ev("slpSet(30)"); await pg.click('#openSleep'); await asyncio.sleep(0.2)
            await pg.click('#slpBody [data-zact=add]'); await asyncio.sleep(0.2)
            m = await ev("Math.round((SLP.at-Date.now())/60000)")
            chk(m == 45, f'7 ＋15分（{m}分）')
            await pg.click('#slpBody [data-zact=off]'); await asyncio.sleep(0.2)
            chk(await ev("!SLP.at&&!document.getElementById('slpDlg').open"), '7 取り消す')
            # 8 360px
            await pg.set_viewport_size({'width': 360, 'height': 740}); await ev("slpSet(90);go('home')"); await asyncio.sleep(0.4)
            w = await ev("document.documentElement.scrollWidth")
            chk(w <= 360, f'8 360px で上のボタンがはみ出さない（{w}px）')
            await ev("slpOff()")
            chk(not real_errors(errs), 'ページのエラーなし ' + ' / '.join(real_errors(errs)[:3]))
            await ctx.close(); await b.close()
    finally:
        srv.terminate()
    print(f'\n合計 OK {len(ok)} / NG {len(ng)}')
    if ng: print('NG:', *ng, sep='\n  '); sys.exit(1)
asyncio.run(main())
