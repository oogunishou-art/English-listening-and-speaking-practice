"""2026-11-30c（ホームの「今日やること」・月のふり返り）を、ヘッドレスのブラウザで確かめる
  python3 dev/test/features_1130c.py [index.html]
ホームが1枚にまとまっているか（抜き打ち確認・控えは必要なときだけ）、覚えた日・月ごとの再生・筋力の記録、
記録の画面の「月のふり返り」（数字・覚えたものの一覧・月の切りかえ・目安）、月のはじめのお知らせ、狭い画面"""
import asyncio, sys, os, json, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pwh import site_for, serve, open_page, NETINIT, real_errors
from playwright.async_api import async_playwright
INDEX = sys.argv[1] if len(sys.argv) > 1 else None
RICH = '/tmp/store_rich.json'
async def main():
    if not os.path.exists(RICH):
        os.system(f'python3 {os.path.dirname(os.path.abspath(__file__))}/make_store.py {RICH} >/dev/null')
    st = json.load(open(RICH))
    srv = serve(site_for(INDEX), 9318); ng = []; ok = []
    def chk(c, m):
        (ok if c else ng).append(m); print(('OK ' if c else 'NG ') + m)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch()
            ctx, pg, errs = await open_page(b, 9318, vp=(390, 844), store=st)
            ev = pg.evaluate
            # 1 ホーム
            await ev("go('home');render()"); await asyncio.sleep(0.3)
            chk(await ev("!!document.querySelector('#wsHero [data-act=wsgo]')&&!document.querySelector('#todoCard [data-act=wsgo]')"), '1 セット練習のボタンはホームのいちばん上のカード（12/01c から。今日やることには出さない）')
            chk(await ev("document.querySelectorAll('#view .tdy').length===1&&!document.querySelector('#wsHome')&&!document.querySelector('#view .gmini')&&!document.querySelector('#view .kn')"), '1 カードが1枚にまとまっている（セット練習・積み上げ・覚えたもののカードがない）')
            chk(await ev("document.querySelectorAll('#view .hstrip button').length===3"), '1 積み上げは1行（3つ）')
            chk(await ev("!!document.querySelector('#todoCard [data-act=qcopen]')===!!qcDue()&&!!document.querySelector('#todoCard [data-act=bkhome]')===!!bkDue()"), '1 抜き打ち確認・控えは必要なときだけ')
            await ev("store.bk.snooze='2099-01-01';store.qc.last=dayKey();render()"); await asyncio.sleep(0.2)
            chk(await ev("!document.querySelector('[data-act=bkhome]')&&!document.querySelector('[data-act=qcopen]')"), '1 時期でないときは出ない')
            chk(await ev("!!document.querySelector('#todoCard [data-act=focusgo]')"), '1 今日の部位は今日やることの行')
            h = await ev("document.getElementById('view').scrollHeight")
            chk(h < 3200, f'1 ホームが短くなった（{h}px）')
            # 2 セットの長さ（たたんだ中）を変えても、開いたまま
            await ev("document.querySelector('#wsHero details.tdopt').open=true"); await asyncio.sleep(0.2)
            await pg.click('#wsHero [data-act=wsmins][data-arg="5"]'); await asyncio.sleep(0.3)
            chk(await ev("store.wset.mins===5&&document.querySelector('#wsHero details.tdopt').open"), '2 長さを変えても開いたまま')
            chk('約5分' in await ev("document.querySelector('#wsHero').innerText"), '2 ボタンの分数も変わる')
            # 3 お知らせは1行
            await ev("store.wn.seen='';WN.open=false;WN.all=false;render()"); await asyncio.sleep(0.2)
            chk(await ev("!!document.querySelector('[data-act=wnopen]')&&!document.querySelector('#view section.wn')"), '3 新しいお知らせは1行')
            await pg.click('[data-act=wnopen]'); await asyncio.sleep(0.2)
            chk(await ev("!!document.querySelector('#view section.wn [data-act=wnseen]')"), '3 押すと一覧が開く')
            await pg.click('[data-act=wnseen]'); await asyncio.sleep(0.2)
            chk(await ev("!document.querySelector('[data-act=wnopen]')&&!document.querySelector('#view section.wn')"), '3 確認したら閉じる')
            # 4 覚えた日・はじめて聞いた日・月ごとの再生・筋力
            r = await ev("""(()=>{const id=DS.word.phrases.find(p=>!store.srs[p.id]).id;srsUpdate(id,'ok');const f1=store.srs[id].f===dayKey();store.srs[id].f=shiftDay(dayKey(),-1);srsUpdate(id,'ok');monPc(id);monPc(id);rankCheck();
              const ym=dayKey().slice(0,7);return [store.srs[id].k===dayKey(),f1,store.mon.pc[ym][id]===2,!!store.mon.kg[dayKey()],id];})()""")
            chk(r[0] and r[1], '4 覚えた日・はじめて聞いた日を記録')
            chk(r[2], '4 月ごとの再生回数'); chk(r[3], '4 毎日の筋力')
            mig = await ev("(()=>{const x=Object.values(store.srs).find(v=>v.b===4&&v.d&&v.k&&v.k!==dayKey());return x?x.k===shiftDay(x.d,-21):null})()")
            chk(mig is not False, '4 前からの覚えたものは、次の日から覚えた日を見積もる')
            # 5 月のふり返り
            await ev("store.rec.sub='month';go('rec')"); await asyncio.sleep(0.4)
            t = await ev("document.getElementById('view').innerText")
            chk('月のふり返り' in t and '今月はここまでに' in t, '5 記録の画面に月のふり返り')
            chk(await ev("document.querySelectorAll('#view .mtile').length===6&&!!document.querySelector('#view .mon .cal')&&!!document.querySelector('#view .mkg')"), '5 数字・カレンダー・筋力')
            chk(await ev(f"!!document.querySelector('#view .mon [data-act=sayk]')&&document.getElementById('view').innerText.includes(unitInfo(mixUnit('{r[4]}')).en)"), '5 今月覚えたものの中身（いま覚えた語も入る）')
            chk(await ev("[...document.querySelectorAll('#view .mon .plist')].length>=1"), '5 一覧')
            await ev("ACT.mgoal()"); await asyncio.sleep(0.2)
            chk(await ev("!!store.mon.goal[dayKey().slice(0,7)]&&document.querySelectorAll('#view .mgoal .goalbar').length===3"), '5 今月の目安を決める')
            await ev("go('home')"); await asyncio.sleep(0.2)
            chk('今月' in await ev("document.querySelector('#todoCard').innerText"), '5 目安はホームの今日やることに出る')
            await ev("store.rec.sub='month';go('rec');ACT.mgoaloff()"); await asyncio.sleep(0.2)
            chk(await ev("!store.mon.goal[dayKey().slice(0,7)]"), '5 目安を外す')
            await pg.click('#view [data-act=monm][data-arg="-1"]'); await asyncio.sleep(0.3)
            t2 = await ev("document.querySelector('#view .calhead b').innerText")
            pm = await ev("(()=>{const d=new Date();d.setDate(1);d.setMonth(d.getMonth()-1);return (d.getMonth()+1)+'月';})()")
            chk(pm in t2 and 'ここまでに' not in await ev("document.getElementById('view').innerText"), '5 前の月に切りかえ（' + t2.split('\n')[0] + '）')
            chk(await ev("document.querySelector('#view [data-act=monm][data-arg=\"1\"]').disabled===false"), '5 次の月へ戻れる')
            # 6 狭い画面
            await pg.set_viewport_size({'width': 360, 'height': 740}); await asyncio.sleep(0.3)
            for name, js in (('月のふり返り', "store.rec.sub='month';go('rec')"), ('ホーム', "go('home')")):
                await ev(js); await asyncio.sleep(0.3)
                w = await ev("document.documentElement.scrollWidth")
                chk(w <= 360, f'6 360px で横にはみ出さない（{name}：{w}px）')
            chk(not real_errors(errs), 'ページのエラーなし ' + ' / '.join(real_errors(errs)[:3]))
            await ctx.close()
            # 7 月のはじめのお知らせ（12月2日として開く）
            ctx2 = await b.new_context(service_workers='block', viewport={'width': 390, 'height': 844})
            await ctx2.add_init_script(NETINIT)
            st2 = dict(st); st2['mon'] = {'v': 1, 'kg': {}, 'pc': {}, 'goal': {}}
            await ctx2.add_init_script("""(s=>{try{if(!sessionStorage.getItem('__seeded')){localStorage.setItem('genEnglish.v1',s);sessionStorage.setItem('__seeded','1');}}catch(e){}})(%s)""" % json.dumps(json.dumps(st2)))
            pg2 = await ctx2.new_page(); e2 = []
            pg2.on('pageerror', lambda e: e2.append(str(e)))
            await pg2.clock.set_fixed_time(datetime.datetime(2026, 12, 2, 9, 0))
            await pg2.goto('http://127.0.0.1:9318/index.html')
            await pg2.wait_for_function('typeof render==="function"&&typeof TABS!=="undefined"', timeout=60000); await asyncio.sleep(1.0)
            t = await pg2.evaluate("document.getElementById('weekRev').hidden?'':document.getElementById('weekRev').innerText")
            chk('11月のふり返り' in t and '覚えた' in t, '7 月のはじめに先月のふり返りを知らせる')
            await pg2.click('#weekRev [data-w=mon]'); await asyncio.sleep(0.4)
            chk(await pg2.evaluate("tab==='rec'&&store.rec.sub==='month'&&document.querySelector('#view .calhead b').innerText.includes('11月')"), '7「くわしく見る」で11月の月のふり返り')
            await pg2.reload(); await asyncio.sleep(1.0)
            chk(await pg2.evaluate("document.getElementById('weekRev').hidden||!document.getElementById('weekRev').innerText.includes('11月のふり返り')"), '7 2回目は出さない')
            chk(not e2, '7 ページのエラーなし ' + ' / '.join(e2[:3]))
            await ctx2.close(); await b.close()
    finally:
        srv.terminate()
    print(f'\n{len(ok)} OK / {len(ng)} NG')
    if ng: print('NG:', *ng, sep='\n  '); sys.exit(1)
asyncio.run(main())
