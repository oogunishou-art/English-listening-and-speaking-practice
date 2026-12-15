"""2026-12-15a（起動したあと音声が流れないことへの対応）を、ヘッドレスのブラウザで確かめる
  python3 dev/test/features_1215a.py [index.html]
1 起動のときは英和辞書を読まない・保存しない・下の帯を出さない（12/14c の dictBoot をやめた）
2 ホームの「今日やること」に英和辞書（まだ保存していないとき）：「あとで」でその日は出ない・「保存する」で保存
3 再生の見張り：端末に保存していない音声が届かない（電波が弱い）とき、30秒で止めて理由を出す（「読み込み中」のままにしない）
4 端末に保存できなかった音声（保存領域がいっぱいなど）は「保存済み」に数えない・記録に残す
5 設定の「いまの状態をコピー」：版・音声・保存の中身・記録が入り、学習の記録や自分専用の中身は入らない
6 お知らせ・ページのエラー"""
import asyncio, sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
from pwh import site_for, serve, open_page, real_errors
from playwright.async_api import async_playwright
ng = []; ok = []
def chk(c, m):
    (ok if c else ng).append(m); print(('OK ' if c else 'NG ') + m)
async def wait(pg, js, n=120, dt=0.25):
    for _ in range(n):
        try:
            if await pg.evaluate(js): return True
        except Exception: pass
        await asyncio.sleep(dt)
    return False
CLOSE = "(document.querySelectorAll('dialog[open]').forEach(d=>d.close('later')),true)"
async def features(index):
    index = index or os.path.join(REPO, 'index.html')
    site = site_for(index); srv = serve(site, 9395)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
            # ---------- 1・2（たずねる設定のふつうの端末） ----------
            ctx, pg, errs = await open_page(b, 9395, vp=(390, 844), ready=False, net=None)
            dreq = []; pg.on('request', lambda r: dreq.append(r.url) if 'dict-ej-' in r.url else None)
            try: await ctx.grant_permissions(['clipboard-read', 'clipboard-write'], origin='http://127.0.0.1:9395')
            except Exception: pass
            ev = pg.evaluate
            await wait(pg, "typeof A!=='undefined'&&A.ready", 480, 0.5)
            for _ in range(48):
                await ev(CLOSE + "&&tab!=='home'&&typeof go==='function'&&(go('home'),render())"); await asyncio.sleep(0.25)
            await asyncio.sleep(2)
            r = await ev("({bar:!!document.getElementById('dictBar'),map:!!WD.map,dl:!!WD.dl,boot:typeof dictBoot})")
            chk(not r['bar'] and not r['map'] and not r['dl'] and r['boot'] == 'undefined' and not dreq, f"1 起動のときは辞書を読まない・保存しない・帯なし {r}・辞書の通信 {len(dreq)}")
            r = await ev("({row:!!document.querySelector('#todoCard [data-act=\"dictsave\"]'),txt:(([...document.querySelectorAll('#todoCard *')].find(x=>/英和辞書/.test(x.textContent)&&!x.children.length)||{}).textContent)||''})")
            await ev("document.querySelector('#todoCard [data-act=\"dictlater\"]').click()"); await asyncio.sleep(0.3)
            r2 = await ev("({row:!!document.querySelector('#todoCard [data-act=\"dictsave\"]'),ask:store.dict.ask===dayKey()})")
            await ev("store.dict.ask='';render()"); await asyncio.sleep(0.3)
            await ev("document.querySelector('#todoCard [data-act=\"dictsave\"]').click()")
            saved = await wait(pg, "!!WD.map&&store.dict.saved===DICTF.file", 160, 0.25); await asyncio.sleep(0.5)
            r3 = await ev("!!document.querySelector('#todoCard [data-act=\"dictsave\"]')")
            chk(r['row'] and r2 == {'row': False, 'ask': True} and saved and not r3, f"2 今日やること：辞書 {r['row']}・あとで {r2}・保存する → {saved}・保存したら消える {not r3}")
            # ---------- 5 ----------
            await ev("store.later.items=[{id:'x',en:'SECRET LINE',ja:'ひみつ',ek:'e:x'}];DIAG.err.length=0;diagNote('テスト','記録のテスト')")
            await ev("diagCopy()"); await asyncio.sleep(0.6)
            try: cp = await ev("navigator.clipboard.readText()")
            except Exception: cp = ''
            dl = await ev("(()=>{const d=$('#netDlg');return {open:d&&d.open,t:d?d.textContent.slice(0,40):''};})()")
            keys = ['版：', '端末：', '音声：ready=true', '保存の中身：', '保存領域：', '保存できなかった：なし', '辞書：', '再生：', '記録：', '記録のテスト']
            chk(all(k in cp for k in keys) and 'SECRET' not in cp and dl['open'] and 'コピー' in dl['t'],
                f"5 いまの状態をコピー：足りない {[k for k in keys if k not in cp]}・中身が入らない {'SECRET' not in cp}・{dl}")
            await ev(CLOSE)
            e1 = real_errors(errs)
            await ctx.close()
            # ---------- 3・4（端末の音声が消えて、電波が弱い） ----------
            ctx, pg, errs = await open_page(b, 9395, vp=(390, 844), ready=False)
            ev = pg.evaluate
            await wait(pg, "typeof A!=='undefined'&&A.ready", 480, 0.5); await ev("A.saveStop=true")
            await ev("(async()=>{for(const k of await caches.keys())if(k.startsWith('geneng-'))await caches.delete(k);})()")
            async def hang(route):
                await asyncio.sleep(90)
                try: await route.abort()
                except Exception: pass
            await pg.route('**/*.bin', hang)
            await pg.reload(); await wait(pg, "typeof A!=='undefined'&&A.ready", 480, 0.5)
            await ev("A.saveStop=true;" + CLOSE + ";go('word');render()"); await asyncio.sleep(1)
            await ev("[...document.querySelectorAll('[data-act=\"pbtn\"]')].find(x=>x.offsetParent).click()")
            await asyncio.sleep(5)
            a3 = await ev("({pl:PL.playing,dlg:!!document.querySelector('#netDlg[open]')})")
            got = await wait(pg, "!!document.querySelector('#netDlg[open]')", 140, 0.25)
            b3 = await ev("({pl:PL.playing,t:($('#netDlg')||{}).textContent||'',err:DIAG.err.slice(-2)})")
            chk(a3['pl'] and not a3['dlg'] and got and not b3['pl'] and '音声を用意できませんでした' in b3['t'] and '保存されていない' in b3['t'] and any('30秒' in x for x in b3['err']),
                f"3 30秒で止めて理由を出す：はじめ {a3}・あと {b3['pl']}・「{b3['t'][:40]}」・記録 {b3['err'][-1][:60] if b3['err'] else ''}")
            await ev(CLOSE)
            await pg.unroute('**/*.bin')
            # 4：保存できない（保存領域がいっぱい）
            r4 = await ev("""(async()=>{const P=Cache.prototype.put;Cache.prototype.put=function(){return Promise.reject(Object.assign(new Error('full'),{name:'QuotaExceededError'}));};
              const i=AUDIO.packs.findIndex((_,k)=>!A.have.has(k));const h0=A.have.size;let ok=false;try{await packFetch(i);ok=true;}catch(e){}
              Cache.prototype.put=function(){return Promise.reject(Object.assign(new Error('full'),{name:'QuotaExceededError'}));};
              A.saveErr='';const j=AUDIO.packs.findIndex((_,k)=>k!==i&&!A.have.has(k));await netSave([j,AUDIO.packs.findIndex((_,k)=>k!==i&&k!==j&&!A.have.has(k))],'first');
              Cache.prototype.put=P;return {ok,h0,h1:A.have.size,put:DIAG.put,pin:!!A.pin[i],txt:(await diagText()).includes('QuotaExceededError'),se:A.saveErr,dl:($('#dlStat')||{}).textContent||''};})()""")
            chk(r4['ok'] and r4['h1'] == r4['h0'] and r4['put'] >= 1 and not r4['pin'] and r4['txt'] and '保存領域がいっぱい' in r4['se'],
                f"4 保存できなかった音声は保存済みに数えない・メモリに置き続けない・保存を止めて知らせる {r4}")
            # ---------- 6 ----------
            w = await ev("WHATSNEW.some(x=>x.v==='2026-12-15a'&&/音声が流れない/.test(x.t))")   # 12/15b から：先頭ではなく 12/15a のものを探す
            e = e1 + real_errors(errs)
            chk(w and not e, f"6 お知らせ {w}・ページのエラー {e[:3]}")
            await b.close()
    finally:
        srv.terminate()
    print(f'==== OK {len(ok)} ／ NG {len(ng)}')
    return not ng

if __name__ == '__main__':
    sys.exit(0 if asyncio.run(features(sys.argv[1] if len(sys.argv) > 1 else None)) else 1)
