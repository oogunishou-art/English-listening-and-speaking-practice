"""2026-11-30a（通信の前にたずねる・電波がなくても使う）を、ヘッドレスのブラウザで確かめる
  python3 dev/test/features_1130a.py [index.html]
1. はじめて開くと「音声を端末に保存しますか？」が出る →「はじめに使う分だけ」で、お知らせの声のファイル1つだけを読む
2. 保存していない音声を流すと「まだ保存していない音声です」が出る →「やめる」で止まり、音声ファイルを読まない →「読み込む」で流れる
3. 開き直しても同じ版では起動時にたずねない。ホームに保存のカードが出る。設定の「通信と保存」に状態が出る
4. PDF の文字も先にたずねる（やめると読まない）
5. 新しい版があると、通信量（ページ＋新しい音声）を出してたずねる →「あとで」ならその日はたずねない →「更新する」でページを保存して切りかえる
6. sw.js を動かした状態で、保存したページと音声が電波なしで使える（ページを開き直す・保存した音声を流す）"""
import asyncio, sys, json, os, shutil, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pwh import site_for, serve
from playwright.async_api import async_playwright
INDEX = sys.argv[1] if len(sys.argv) > 1 else None
async def main():
    site = site_for(INDEX)
    if site == os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')):   # リポジトリそのものは書きかえない
        s2 = tempfile.mkdtemp(prefix='ge-site-')
        for f in os.listdir(site):
            p = os.path.join(site, f)
            if os.path.isfile(p): os.symlink(p, os.path.join(s2, f))
        site = s2
    srv = serve(site, 9313); ng = []; ok = []
    def chk(c, m):
        (ok if c else ng).append(m); print(('OK ' if c else 'NG ') + m)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch()
            # ---- 1〜5：service worker なし（テストの印も入れない＝ふつうの動き）
            ctx = await b.new_context(service_workers='block', viewport={'width': 390, 'height': 844})
            pg = await ctx.new_page(); errs = []; bins = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.on('request', lambda r: bins.append(r.url.split('/')[-1].split('?')[0]) if '.bin' in r.url else None)
            ev = pg.evaluate
            async def dlg_text():
                await pg.wait_for_selector('#netDlg[open]', timeout=15000); return await ev("document.getElementById('netBody').innerText")
            async def press(i): await pg.click(f'#netDlg[open] [data-net="{i}"]'); await asyncio.sleep(0.3)
            await pg.goto('http://127.0.0.1:9313/index.html'); await pg.wait_for_function('typeof A!=="undefined"&&A.ready', timeout=60000)
            t = await dlg_text(); print('  起動時：', t.replace('\n', ' / ')[:160])
            chk('音声を端末に保存しますか' in t and 'MB' in t, '1 はじめて開くと保存をたずねる')
            chk(not bins, '1 たずねる前は音声ファイルを読まない（%s）' % bins[:3])
            await press('first')
            await pg.wait_for_function('!A.saving&&A.have.size>0', timeout=60000)
            first = await ev("dlFirst().map(i=>AUDIO.packs[i].file)"); fb = await ev("dlFirst().reduce((s,i)=>s+AUDIO.packs[i].size,0)")
            chk(sorted(set(bins)) == sorted(first) and fb < 10e6, '1「はじめに使う分だけ」はお知らせの声の小さいファイルだけ（%s、%.1fMB）' % (first, fb / 1e6))
            n0 = len(bins)
            # 2 保存していない音声
            await ev("go('listen')"); await asyncio.sleep(0.3)
            await ev("LT.units.length||LT.rebuild(false);startProg(LT)")
            t = await dlg_text(); chk('まだ保存していない音声です' in t, '2 保存していない音声を流すとたずねる')
            await press('no'); await asyncio.sleep(1.0)
            chk(not await ev("PL.playing"), '2「やめる」で止まる')
            chk(len(bins) == n0, '2「やめる」なら音声ファイルを読まない')
            await ev("LT.units.length||LT.rebuild(false);startProg(LT)")
            t = await dlg_text(); await press('one')
            for _ in range(60):
                if await ev("PL.playing&&!!PL.S"): break
                await asyncio.sleep(0.5)
            chk(await ev("PL.playing") and len(bins) > n0, '2「読み込む」で流れる（%d ファイル読んだ）' % (len(set(bins)) - 1))
            chk(await ev("A.netOK"), '2 そのあとは閉じるまでたずねない')
            await ev("pausePL()")
            # 3 開き直す
            bins.clear(); await pg.reload(); await pg.wait_for_function('typeof A!=="undefined"&&A.ready', timeout=60000); await asyncio.sleep(2.0)
            chk(not await ev("document.getElementById('netDlg').open"), '3 同じ版では、開き直しても起動時にたずねない')
            chk(not bins, '3 開き直しても音声ファイルを読まない')
            await ev("go('home')"); await asyncio.sleep(0.3)
            chk(await ev("!!document.querySelector('#netCard [data-act=netsave]')"), '3 ホームに保存のカード')
            await pg.click('#netCard [data-act=netsave]'); t = await dlg_text()
            chk('MB' in t, '3 カードの「保存する」も先にたずねる'); await press('no')
            await ev("setTimeout(netSaveAsk,0)"); await pg.wait_for_selector('#netDlg[open]', timeout=10000)
            await ev("history.back()"); await asyncio.sleep(1.0)
            chk(not await ev("document.getElementById('netDlg').open") and not await ev("A.saving"), '3 戻るボタンでポップアップを閉じると「やめる」と同じ')
            await ev("setTimeout(netSaveAsk,0)"); await pg.wait_for_selector('#netDlg[open]', timeout=10000)
            await pg.keyboard.press('Escape'); await asyncio.sleep(0.5)
            chk(not await ev("document.getElementById('netDlg').open") and not await ev("A.saving"), '3 Esc で閉じても「やめる」と同じ')
            await ev("document.getElementById('openSettings').click()"); await asyncio.sleep(1.0)
            st = await ev("document.getElementById('offStat').innerText+' / '+document.getElementById('dlStat').innerText")
            print('  設定：', st.replace('\n', ' / ')[:200])
            chk('音声：保存' in st and 'PDF' in st, '3 設定の「通信と保存」に状態が出る')
            await ev("document.getElementById('settings').close()")
            # 4 PDF の文字
            r = await ev("(async()=>{const p=pdfFontBuf().then(()=>'loaded',e=>'stop:'+e.message);await new Promise(r=>setTimeout(r,500));const b=document.querySelector('#netDlg[open] [data-net=no]');if(b)b.click();return await p;})()")
            chk(r.startswith('stop'), '4 PDF の文字も先にたずねる（%s）' % r)
            # 5 新しい版
            def put(name, text):
                f = os.path.join(site, name)
                if os.path.lexists(f): os.remove(f)      # リポジトリへのリンクは外してから書く
                open(f, 'w').write(text)
            put('version.txt', '2099-01-01a\n')
            packs = await ev("AUDIO.packs.map(p=>({file:p.file,size:p.size}))")
            put('update.json', json.dumps({'appv': '2099-01-01a', 'page': 9977428, 'packs': packs + [{'file': 'geadd-20990101a-1-00000000.bin', 'size': 4 * 1048576}]}))
            await ev("checkUpdate(true)"); t = await dlg_text(); print('  更新：', t.replace('\n', ' / ')[:200])
            chk('新しい版があります' in t and '約10MB' in t and '新しい音声 約4MB' in t, '5 新しい版の通信量（ページ＋新しい音声）を出す')
            await press('later')
            chk(await ev("store.net.skipV==='2099-01-01a'&&!!A.upd"), '5「あとで」はその日はたずねない')
            await ev("go('home');render()"); await asyncio.sleep(0.3)
            chk(await ev("!!document.querySelector('[data-act=updask]')"), '5 ホームに新しい版のカード')
            await ev("checkUpdate(false)"); await asyncio.sleep(1.5)
            chk(not await ev("document.getElementById('netDlg').open"), '5 その日は起動時の確認でたずねない')
            chk(not errs, 'ページのエラーなし ' + ' / '.join(errs[:3]))
            await ctx.close()
            # ---- 6：service worker あり。電波なしで開く・流す
            ctx = await b.new_context(service_workers='allow', viewport={'width': 390, 'height': 844})
            put('version.txt', '2000-01-01a\n')
            pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); ev = pg.evaluate
            await pg.goto('http://127.0.0.1:9313/index.html'); await pg.wait_for_function('typeof A!=="undefined"&&A.ready', timeout=60000)
            await pg.wait_for_selector('#netDlg[open]', timeout=15000); await pg.click('#netDlg [data-net="first"]')
            await pg.wait_for_function('!A.saving&&A.have.size>0', timeout=60000)
            await pg.wait_for_function('navigator.serviceWorker&&navigator.serviceWorker.controller', timeout=20000)
            for _ in range(30):
                if await ev("caches.open('geshell-v1').then(c=>c.match(new URL('./index.html',location.href).href)).then(r=>!!r)"): break
                await asyncio.sleep(0.5)
            chk(await ev("caches.open('geshell-v1').then(c=>c.match(new URL('./index.html',location.href).href)).then(r=>!!r)"), '6 ページが端末に保存される')
            # ページを読む回数：開き直しても通信しない
            reqs = []; pg.on('request', lambda r: reqs.append(r.url) if r.url.endswith('/index.html') or r.url.endswith('/') else None)
            await pg.reload(); await pg.wait_for_function('typeof A!=="undefined"&&A.ready', timeout=60000)
            sw_page = await ev("performance.getEntriesByType('navigation')[0].transferSize")
            chk(sw_page == 0, '6 開き直すとき、ページを読まない（通信 %s バイト）' % sw_page)
            await ctx.set_offline(True)
            await pg.reload(); await pg.wait_for_function('typeof A!=="undefined"&&A.ready', timeout=60000)
            chk(await ev("A.have.size>0"), '6 電波なしでもページが開き、保存した音声がわかる')
            # 保存してある音声（お知らせの声）を流す
            d = await ev("(async()=>{const k=Object.keys(AUDIO.index).find(k=>k.startsWith('j:c-'));const x=await clipPCM(k);return x?x.length:0;})()")
            chk(d > 1000, '6 電波なしで、保存した音声を流せる（%d サンプル）' % d)
            chk(not [e for e in errs if 'Failed to fetch' not in e], 'ページのエラーなし（電波なし） ' + ' / '.join(errs[:3]))
            # 7 更新する：新しいページと、新しい版で増えた音声だけを保存して切りかえる（切りかえたあとも電波なしで使える）
            await ctx.set_offline(False)
            src = open(os.path.join(site, 'index.html'), encoding='utf-8').read()
            cue = await ev("AUDIO.packs[dlFirst()[0]]")
            newf = cue['file'].replace('20261130a', '20990101b'); shutil.copy(os.path.join(site, cue['file']) if os.path.exists(os.path.join(site, cue['file'])) else os.path.join(os.path.dirname(INDEX), cue['file']), os.path.join(site, newf))
            i = src.index('const AUDIO='); j = src.index('\n', i); A2 = json.loads(src[i + 12:j].strip().rstrip(';'))
            A2['packs'].append({'file': newf, 'size': cue['size'], 'sha': cue['sha']})
            old_appv = await ev("APPV")
            src2 = src[:i] + 'const AUDIO=' + json.dumps(A2, separators=(',', ':')) + ';' + src[j:]
            src2 = src2.replace("const APPV='%s'" % old_appv, "const APPV='2099-01-01b'")
            open(os.path.join(site, 'index.html'), 'w', encoding='utf-8').write(src2)
            put('version.txt', '2099-01-01b\n')
            put('update.json', json.dumps({'appv': '2099-01-01b', 'page': len(src2.encode()), 'packs': [{'file': p['file'], 'size': p['size']} for p in A2['packs']]}))
            binr = []; pg.on('request', lambda r: binr.append(r.url.split('/')[-1].split('?')[0]) if '.bin' in r.url else None)
            await ev("checkUpdate(true)"); await pg.wait_for_selector('#netDlg[open]', timeout=15000)
            t = await ev("document.getElementById('netBody').innerText")
            chk('新しい音声 約6MB' in t, '7 更新の通信量に、増えた音声だけが入る')
            await pg.click('#netDlg [data-net="yes"]')
            await pg.wait_for_function("typeof APPV!=='undefined'&&APPV==='2099-01-01b'&&A.ready", timeout=120000)
            chk(sorted(set(binr)) == [newf], '7 更新で読む音声は、増えたファイルだけ（%s）' % sorted(set(binr))[:4])
            chk(await ev("A.have.has(AUDIO.packs.length-1)"), '7 増えた音声は端末に保存されている')
            await ctx.set_offline(True)
            await pg.reload(); await pg.wait_for_function('typeof A!=="undefined"&&A.ready', timeout=60000)
            chk(await ev("APPV") == '2099-01-01b', '7 切りかえたあとも、電波なしで新しい版が開く')
            await b.close()
    finally:
        srv.terminate()
    print('合計 OK %d / NG %d' % (len(ok), len(ng)))
    sys.exit(1 if ng else 0)
asyncio.run(main())
