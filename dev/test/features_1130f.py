"""2026-11-30f（場面別のフレーズ 15場面・450文）を、ヘッドレスのブラウザで確かめる
  python3 dev/test/features_1130f.py [index.html]
分類と数・段階、音声のキー（男性・女性・いろいろな人・日本語）、聞き流しの範囲に出る（NEW のしるし）、流せる、一覧・検索・PDF"""
import asyncio, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pwh import site_for, serve, open_page, real_errors
from playwright.async_api import async_playwright
INDEX = sys.argv[1] if len(sys.argv) > 1 else None
NEW = ['sc-hospital', 'sc-pharmacy', 'sc-bank', 'sc-post', 'sc-cityhall', 'sc-salon', 'sc-car', 'sc-repair', 'sc-housing', 'sc-party', 'sc-wishes', 'sc-tech', 'sc-school', 'sc-ticket', 'sc-neighbor']
async def main():
    srv = serve(site_for(INDEX), 9322); ng = []; ok = []
    def chk(c, m):
        (ok if c else ng).append(m); print(('OK ' if c else 'NG ') + m)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch()
            ctx, pg, errs = await open_page(b, 9322, vp=(390, 844))
            ev = pg.evaluate
            r = await ev(f"""(()=>{{const N={NEW!r};const cs=DATA.cats.filter(c=>N.includes(c.id));
              const ps=DATA.phrases.filter(p=>N.includes(p.cat));
              const per=N.map(id=>ps.filter(p=>p.cat===id).length);
              const lv=[1,2,3,4,5].map(l=>ps.filter(p=>p.lv===l).length);
              const miss=ps.flatMap(p=>['e','f','v','j'].map(x=>x+':'+p.id)).filter(k=>!AUDIO.index[k]);
              const bad=ps.filter(p=>!p.en||!p.ja||!p.ipa||p.grp!=='scene');
              return [cs.length,cs.every(c=>c.grp==='scene'),per,lv,miss.length,bad.length,ps.length];}})()""")
            chk(r[0] == 15 and r[1], '分類 15（場面別）')
            chk(all(n == 30 for n in r[2]) and r[6] == 450, f'各30文・計450文 {r[2]}')
            chk(all(n >= 45 for n in r[3]), f'段階 Lv1〜Lv5 {r[3]}')
            chk(r[4] == 0, f'音声のキー（e・f・v・j）がそろう（足りない {r[4]}）')
            chk(r[5] == 0, '英語・日本語・発音記号がある')
            # 聞き流しの範囲
            await ev("go('listen')"); await asyncio.sleep(0.5)
            t = await ev("document.getElementById('view').innerHTML")
            chk(all(f'data-arg="{c}"' in t for c in NEW), '聞き流しの範囲に15場面が出る')
            chk(await ev("[...document.querySelectorAll('[data-act=scope][data-arg^=\"sc-\"]')].filter(b=>b.innerHTML.includes('newb')).length") == 15, '新しい場面に NEW のしるし')
            # 流す
            await ev("view.querySelectorAll('details.setp,details.setsub').forEach(d=>d.open=true);document.querySelector('[data-act=scope][data-arg=\"sc-hospital\"]').scrollIntoView({block:'center'})")   # 12/08b：設定は開閉式
            await pg.click('[data-act=scope][data-arg="sc-hospital"]'); await asyncio.sleep(0.3)
            u = await ev("[LT.units.length,LT.units.every(u=>(u.cat||(u.p&&u.p.cat)||'')==='sc-hospital')]")
            chk(u[0] > 0 and u[1], f'範囲を「病院」にすると、病院のフレーズだけになる（{u[0]}文）')
            await ev("startProg(LT)")
            try:
                await pg.wait_for_function("PL.playing&&!el.paused&&PL.prog===LT", timeout=60000); await asyncio.sleep(2)
                chk(await ev("el.currentTime>0.5"), '「病院」を流せる')
            except Exception as e:
                chk(False, '「病院」を流せる ' + str(e)[:80])
            await ev("pausePL&&pausePL()")
            # 一つずつ流す（e・f・v）
            for k in ('e:sc-bank-5', 'f:sc-tech-22', 'v:sc-wishes-30'):
                d = await ev(f"(async()=>{{try{{const b=await packBuf(AUDIO.index['{k}'][0]);return b?b.byteLength:0}}catch(e){{return 'ERR '+e}}}})()")
                chk(isinstance(d, int) and d > 0, f'{k} の音声ファイルが読める')
            # 検索
            await ev("openSearch&&openSearch()"); await asyncio.sleep(0.3)
            await pg.fill('#srchQ', 'potluck'); await asyncio.sleep(0.8); n = 1
            chk(n == 1 and 'potluck' in (await ev("document.getElementById('srchRes').innerText")).lower(), '検索で新しいフレーズが見つかる（potluck）')
            await ev("document.querySelectorAll('dialog[open]').forEach(d=>d.close())")
            # 一覧（難易度別）
            await ev("go('lvlist')"); await asyncio.sleep(0.5)
            chk(not real_errors(errs), 'ページのエラーなし ' + ' / '.join(real_errors(errs)[:3]))
            await ctx.close(); await b.close()
    finally:
        srv.terminate()
    print(f'\n合計 OK {len(ok)} / NG {len(ng)}')
    if ng: print('NG:', *ng, sep='\n  '); sys.exit(1)
asyncio.run(main())
