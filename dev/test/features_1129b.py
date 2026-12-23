"""2026-11-29b で足した機能を、ヘッドレスのブラウザで一通り動かして確かめる
  python3 dev/test/features_1129b.py [index.html] [記録.json]
ホームのカード（控え・抜き打ち確認）、単語の「出てくる文」、抜き打ち確認、5分診断、耳トレの数字、設定（音声の読み込み・控え）、
いろいろな人の声、進み具合の声の準備、日本語から引く・組み合わせのデータ、を確かめてエラーを出す"""
import asyncio, sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pwh import site_for, serve, NETINIT
from playwright.async_api import async_playwright
INDEX = sys.argv[1] if len(sys.argv) > 1 else None
STORE = sys.argv[2] if len(sys.argv) > 2 else None
async def main():
    srv = serve(site_for(INDEX), 9311); ng = []; ok = []
    def chk(c, m):
        (ok if c else ng).append(m); print(('OK ' if c else 'NG ') + m)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); ctx = await b.new_context(service_workers='block', viewport={'width': 390, 'height': 844}); await ctx.add_init_script(NETINIT)
            if STORE:
                st = json.load(open(STORE))
                await ctx.add_init_script("""(s=>{try{if(!sessionStorage.getItem('__seeded')){localStorage.setItem('genEnglish.v1',s);sessionStorage.setItem('__seeded','1');}}catch(e){}})(%s)""" % json.dumps(json.dumps(st)))
            pg = await ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto('http://127.0.0.1:9311/index.html'); await pg.wait_for_function('typeof render==="function"')
            for _ in range(240):
                if await pg.evaluate('A.ready'): break
                await asyncio.sleep(0.5)
            ev = pg.evaluate
            chk(await ev('A.ready'), '音声の準備ができる（はじめの分だけ）')
            await ev("go('home')")
            h = await ev("document.getElementById('view').innerHTML")
            chk(('data-act="bkhome"' in h) == bool(await ev('bkDue()')), 'ホーム：控えのカードの出る・出ない')
            chk(('qccard' in h) == bool(await ev('qcDue()')), 'ホーム：抜き打ち確認のカードの出る・出ない')
            # 設定
            await ev("document.getElementById('openSettings').click()")
            t = await ev("document.getElementById('dlStat').textContent")
            chk('MB' in t, '設定：音声の読み込みの状態 ' + t[:40])
            chk(await ev("document.getElementById('setNetAsk').value") in ('ask', 'auto'), '設定：保存していない音声を流すときの選択（11/30a から）')
            chk(len(await ev("document.getElementById('bkLast').textContent")) > 0, '設定：前回の控え')
            await ev("document.getElementById('settings').close()")
            # 単語の出てくる文
            await ev("store.wd.sub='word';go('word')")
            await asyncio.sleep(0.3)
            has = await ev("!!document.querySelector('.cxbtn')"); chk(has, '単語：「出てくる文」のボタン')
            if has:
                await ev("document.querySelector('.cxbtn').click()"); await asyncio.sleep(0.3)
                n = await ev("document.querySelectorAll('#cxDlg .cxlist li').length")
                chk(await ev("document.getElementById('cxDlg').open"), '出てくる文：画面が開く（%d文）' % n)
                if n:
                    await ev("document.getElementById('cxGo').click()"); await asyncio.sleep(0.5)
                    chk(await ev("PL.prog===CX&&CX.units.length>0"), '出てくる文：まとめて流す')
                    await ev("pausePL()")
                await ev("document.getElementById('cxDlg').close()")
            # 1語の出てくる文の数（いくつかの単語で）
            r = await ev("['make','refund','decision','look forward to','give up','use'].map(w=>{const p=DS.word.phrases.concat(DS.idiom.phrases).find(x=>x.en===w);return p?[w,cxFind(p).length]:[w,'-']})")
            print('  出てくる文の数', r)
            # 抜き打ち確認
            await ev("qcOpen()"); await asyncio.sleep(0.2)
            chk(await ev("document.getElementById('qcDlg').open"), '抜き打ち確認：画面が開く（%s個）' % await ev("QC.units.length"))
            if await ev("QC.units.length"):
                await ev("document.getElementById('qcGo').click()"); await asyncio.sleep(0.6)
                chk(await ev("PL.prog===QC"), '抜き打ち確認：はじめる')
                await ev("document.querySelector('[data-qact=\"ng\"]').click()"); await asyncio.sleep(0.3)
                chk(await ev("Object.keys(QC.res).length===1"), '抜き打ち確認：わからなかった を記録')
                await ev("pausePL()")
            await ev("document.getElementById('qcDlg').close()")
            # 5分診断
            await ev("dxOpen()"); await ev("document.querySelector('[data-dact=\"start\"]').click()")
            for i in range(16):
                done = await ev("DX.done")
                if done: break
                await ev("document.querySelector('.dxopt').click()"); await ev("document.querySelector('[data-dact=\"next\"]').click()")
            chk(await ev("DX.done"), '5分診断：結果まで進む（%s問）' % await ev("DX.ok.length"))
            await ev("document.querySelector('[data-dact=\"apply\"]').click()")
            chk(await ev("Number(store.settings.lvBase)>=1"), '5分診断：はじめの段階 %s' % await ev("store.settings.lvBase"))
            # 耳トレの数字
            await ev("store.ls.sub='ear';store.ear.sub='num';go('listen')"); await asyncio.sleep(0.2)
            chk(await ev("!!document.getElementById('nmEn')"), '耳トレ：数字の画面（%s問）' % await ev("NUMS.length"))
            if await ev("NUMS.length"):
                await ev("startProg(NUMP)"); await asyncio.sleep(0.6); chk(await ev("PL.prog===NUMP"), '数字：再生'); await ev("pausePL()")
            # いろいろな人の声
            k = await ev("(()=>{store.settings.voice='many';const p=DS.base.phrases.find(x=>AUDIO.index['v:'+x.id]);if(!p)return 'no v:';return phraseSteps(p,'t',{rep:3,pattern:'e'}).filter(s=>s.lang==='en').map(s=>s.key.slice(0,2)).join(',');})()")
            chk(k != 'no v:', 'いろいろな人の声：' + str(k)); await ev("store.settings.voice='ryan'")
            # 進み具合の声（12/23a から：10分ごとの声はやめて小さな表示に。つなげる音声に入れるのはセット練習の終わりの声だけ）
            c = await ev("progCueNames(LT)"); cw = await ev("progCueNames(WS)")
            chk(len(c) == 0 and len(cw) > 0, '進み具合の声：ふつうの番組はなし・セット練習は ' + ','.join(cw[:4]))
            have = await ev("progCueNames(WS).filter(n=>AUDIO.index['j:c-'+n]||AUDIO.index['e:c-'+n]).length")
            chk(have > 0, '進み具合の声（セットの終わり）：音声がある（%s）' % have)
            # 日本語から引く・組み合わせ
            chk(await ev("DS.base.cats.some(c=>c.grp==='jp')") or not await ev("DS.base.phrases.some(p=>p.grp==='jp')"), '日本語から引く：分類')
            cc = await ev("DS.word.phrases.filter(p=>p.col).length"); print('  組み合わせのある単語', cc)
            if cc:
                await ev("store.wd.sub='word';go('word')")
                s = await ev("(()=>{const p=DS.word.phrases.find(x=>x.col);return phraseSteps(p,'t',{}).filter(s=>s.col!=null).length})()")
                chk(s > 0, '組み合わせ：流す手順に入る（%d）' % s)
            chk(not errs, 'ページのエラーなし ' + str(errs[:3]))
            await b.close()
    finally: srv.terminate()
    print('NG', len(ng), 'OK', len(ok))
asyncio.run(main())
