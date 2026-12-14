"""2026-12-12d（単語を押すと、意味・品詞・発音記号）を、ヘッドレスのブラウザで確かめる
  python3 dev/test/features_1212d.py [index.html]
1 英和辞書を保存していないとき：ボードの単語をタップ → 意味の箱（アプリの単語の意味・「英和辞書を保存する」）。保存すると品詞・意味・発音記号、store.dict.saved
2 保存したあとは、開き直しても辞書の通信なしで意味が出る。update.json に dict
3 形の変化・短縮形・くだけた言い方・複合語：stopped → stop、went → go の意味も、dunno、fifty-five。辞書にない語はそう出る
4 アプリの単語：意味の箱の「アプリの単語」・熟語・例文・「全部の文を見る」（cxDlg が開く）（12/14c から箱の形が変わった）
5 一覧の行：長押しで意味が出て、再生しない。ふつうのタップは、これまでどおり再生（意味は出ない）
6 英語を隠しているとき（veilen）は出さない。設定でオフにすると出さない。設定に英和辞書の状態
7 ドライブモードの英語をタップしても出る（ドライブモードの上に出る）
8 更新：辞書が新しくなったら、保存するものに数える（dictUpdNeed）。12/14c から、まだ保存していない端末も数える（単語の意味を止めているときは数えない）
10 音の変化の印がある文：単語をタップすると意味の箱に「この文の音の変化を見る」→ 開く。ボードを（語でないところを）押したときは、これまでどおり「この文の音の変化」
9 360px ではみ出さない・ボタンの1文字の折り返しなし、ページのエラー"""
import asyncio, sys, os, json, re
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
from pwh import site_for, serve, open_page, real_errors
from playwright.async_api import async_playwright
ng = []; ok = []
def chk(c, m):
    (ok if c else ng).append(m); print(('OK ' if c else 'NG ') + m)
WRAP = open(os.path.join(HERE, 'features_1208b.py'), encoding='utf-8').read().split('WRAP = """', 1)[1].split('"""', 1)[0]
async def wait(pg, js, n=120, dt=0.25):
    for _ in range(n):
        try:
            if await pg.evaluate(js): return True
        except Exception: pass
        await asyncio.sleep(dt)
    return False
# ボードの英語の、n 番目の語のまん中（なければ文字の位置から）
WPOS = """((sel,word)=>{const box=document.querySelector(sel);if(!box)return null;
  const sp=[...box.querySelectorAll('span[data-i]')].find(s=>s.textContent.replace(/[^A-Za-z']/g,'').toLowerCase()===word);
  let r=null;if(sp)r=sp.getBoundingClientRect();else{const w=document.createTreeWalker(box,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){const i=n.textContent.toLowerCase().indexOf(word);if(i>=0){const g=document.createRange();g.setStart(n,i);g.setEnd(n,i+word.length);r=g.getBoundingClientRect();break;}}}
  return r&&r.width?{x:r.left+r.width/2,y:r.top+r.height/2}:null;})"""
POP = "(()=>{const d=$('#wdDlg');return {open:!!(d&&d.open),w:(d.querySelector('.wdw')||{}).textContent||'',t:(d.querySelector('#wdBody')||{}).textContent||'',pos:[...d.querySelectorAll('.wdg .wdp')].map(x=>x.textContent),ipa:!!d.querySelector('.wdhead .ipa'),dl:!!d.querySelector('[data-wact=\"dl\"]')};})()"
async def features(index):
    index = index or os.path.join(REPO, 'index.html')
    up = json.load(open(os.path.join(os.path.dirname(os.path.abspath(index)), 'update.json')))
    dictf = json.loads(re.search(r'const DICTF=(\{[^;]*\});', open(index, encoding='utf-8').read()).group(1))
    site = site_for(index)
    chk(os.path.exists(os.path.join(site, dictf['file'])) and up.get('dict', {}).get('file') == dictf['file'], f"2 辞書のファイルがある・update.json の dict：{dictf['file']}")
    srv = serve(site, 9378)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
            ctx, pg, errs = await open_page(b, 9378, vp=(360, 760), ready=False, net=None)
            ev = pg.evaluate; dreq = []
            pg.on('request', lambda r: dreq.append(r.url) if '/dict-ej-' in r.url else None)
            await wait(pg, "typeof A!=='undefined'&&A.ready", 480, 0.5); await ev("A.saveStop=true;store.net.ask='ask';save()")
            CLOSE = "document.querySelectorAll('dialog[open]').forEach(d=>{if(d.id!=='wdDlg')try{d.close('later')}catch(e){}})"
            await asyncio.sleep(1.0); await ev(CLOSE); await asyncio.sleep(0.3); await ev(CLOSE)
            # ---------- 1 ----------
            await ev("store.word=store.word||{};go('word');render();scrollTo(0,0)"); await asyncio.sleep(0.6)
            await ev("(()=>{const P=PROGS[Object.keys(PROGS).find(k=>PROGS[k].ds&&PROGS[k].ds.id==='word')];if(!P)return;const i=P.units.findIndex(u=>u.en==='vacation');if(i>=0){P.unitIdx=i;P.onUnit(P);}})()"); await asyncio.sleep(0.3)
            sel = await ev("(()=>{const b=[...document.querySelectorAll('.board-en')].find(x=>x.offsetParent&&/vacation/i.test(x.textContent));return b?'#'+b.id:null;})()")
            pos = await ev(WPOS + f"('{sel}','vacation')") if sel else None
            if pos: await pg.mouse.click(pos['x'], pos['y']); await asyncio.sleep(0.6)
            r1 = await ev(POP)
            chk(bool(sel) and r1['open'] and r1['w'] == 'vacation' and '休暇' in r1['t'] and r1['dl'] and not r1['pos'],
                f"1 辞書なし：ボードの単語をタップ → {r1['w']}・アプリの意味あり・保存のボタン {r1['dl']}")
            await pg.click('#wdDlg [data-wact="dl"]')
            await wait(pg, "!!WD.map", 240)
            await asyncio.sleep(0.3); r2 = await ev(POP); sv = await ev("store.dict.saved")
            chk(r2['open'] and '名詞' in r2['pos'] and r2['ipa'] and not r2['dl'] and sv == dictf['file'], f"1 保存すると：品詞 {r2['pos']}・発音記号 {r2['ipa']}・saved {sv}")
            await ev("$('#wdDlg').close()")
            # ---------- 2 ----------
            await pg.reload(); await wait(pg, "typeof A!=='undefined'&&A.ready", 480, 0.5); await ev("A.saveStop=true")
            await asyncio.sleep(1.0); await ev(CLOSE); await asyncio.sleep(0.3); await ev(CLOSE)
            n0 = len(dreq)
            await ev("wdShow('knowledge')"); await wait(pg, "!!WD.map&&$('#wdDlg').open", 120)
            r3 = await ev(POP)
            chk(r3['open'] and '名詞' in r3['pos'] and len(dreq) == n0, f"2 開き直しても辞書の通信なし（{len(dreq) - n0}）・{r3['w']} {r3['pos']}")
            # ---------- 3 ----------
            res = {}
            for w in ['stopped', 'went', 'dunno', 'fifty-five', 'Kenta', "they're", 'children']:
                await ev(f"wdShow({json.dumps(w)})"); await asyncio.sleep(0.15); res[w] = (await ev(POP))['t']
            chk('stopped → stop' in res['stopped'] and 'go の意味' in res['went'] and 'くだけた言い方' in res['dunno'] and 'fifty ＋ five' in res['fifty-five']
                and '英和辞書にありませんでした' in res['Kenta'] and 'child の意味' in res['children'],
                f"3 形の変化など：{[(k, v[:40]) for k, v in res.items()][:4]}…")
            # ---------- 4 ----------
            await ev("wdShow('go')"); await asyncio.sleep(0.2)
            r4 = await ev("({app:/アプリの単語/.test(($('#wdsM')||{}).textContent||''),idi:document.querySelectorAll('#wdsI .wdil li').length,ex:!!document.querySelector('#wdsE .wdx')})")
            await ev("wdShow('vacation')"); await asyncio.sleep(0.2)
            await pg.click('#wdDlg [data-wact="all"]'); await asyncio.sleep(0.4)
            cx = await ev("({cx:$('#cxDlg').open,wd:$('#wdDlg').open})"); await ev("$('#cxDlg').close()")
            chk(r4['app'] and r4['idi'] >= 1 and r4['ex'] and cx['cx'] and not cx['wd'], f"4 アプリの単語・熟語・例文 {r4}・「全部の文を見る」 {cx}")
            # ---------- 5 ----------
            await ev("store.fold=Object.assign(store.fold||{},{'l:LT':1});go('listen');render();scrollTo(0,0)"); await asyncio.sleep(0.6)
            lp = await ev("""(()=>{const t=[...document.querySelectorAll('.plist li.row .txt .en')].find(x=>x.offsetParent&&/^[A-Za-z]/.test(x.textContent));if(!t)return null;t.scrollIntoView({block:'center'});
              const w=t.textContent.match(/[A-Za-z]+/)[0];const n=t.firstChild;const g=document.createRange();g.setStart(n,t.textContent.indexOf(w));g.setEnd(n,t.textContent.indexOf(w)+w.length);const r=g.getBoundingClientRect();return {x:r.left+r.width/2,y:r.top+r.height/2,w};})()""")
            await ev("PL.prog&&pausePL()"); p0 = await ev("PL.prog?PL.prog.name:''")
            if lp:
                await pg.mouse.move(lp['x'], lp['y']); await pg.mouse.down(); await asyncio.sleep(0.8); await pg.mouse.up(); await asyncio.sleep(0.5)
            r5 = await ev(POP); pl5 = await ev("({p:PL.prog?PL.prog.name:'',on:PL.playing})")
            await ev("$('#wdDlg').close()"); await asyncio.sleep(0.2)
            if lp: await pg.mouse.click(lp['x'], lp['y']); await asyncio.sleep(0.6)
            r6 = await ev(POP); pl6 = await ev("({p:PL.prog?PL.prog.name:'',on:PL.playing})"); await ev("PL.prog&&pausePL()")
            chk(bool(lp) and r5['open'] and r5['w'].lower() == lp['w'].lower() and not pl5['on'] and not r6['open'] and pl6['on'],
                f"5 一覧：長押し → 「{r5['w']}」・再生しない {pl5}／タップ → 再生 {pl6}・意味は出ない {not r6['open']}")
            # ---------- 6 ----------
            await ev("go('word');render();scrollTo(0,0)"); await asyncio.sleep(0.5)
            sel = await ev("(()=>{const b=[...document.querySelectorAll('.board-en')].find(x=>x.offsetParent&&/[A-Za-z]{3}/.test(x.textContent));return b?'#'+b.id:null;})()")
            w6 = await ev(f"(document.querySelector('{sel}').textContent.match(/[A-Za-z]{{3,}}/)||[''])[0].toLowerCase()")
            pos = await ev(WPOS + f"('{sel}','{w6}')")
            await ev("document.body.classList.add('veilen')"); await pg.mouse.click(pos['x'], pos['y']); await asyncio.sleep(0.4); v1 = (await ev(POP))['open']
            await ev("document.body.classList.remove('veilen');store.settings.wdtap=false"); await pg.mouse.click(pos['x'], pos['y']); await asyncio.sleep(0.4); v2 = (await ev(POP))['open']
            await ev("store.settings.wdtap=true"); await pg.mouse.click(pos['x'], pos['y']); await asyncio.sleep(0.4); v3 = (await ev(POP))['open']; await ev("$('#wdDlg').close()")
            await ev("$('#openSettings').click()"); await asyncio.sleep(0.6)
            st = await ev("({s:($('#dictStat')||{}).textContent,b:$('#dictNow').hidden,sw:$('#setWdTap').checked})"); await ev("$('#settingsDlg')&&$('#settingsDlg').close();document.querySelectorAll('dialog[open]').forEach(d=>d.close())")
            chk(not v1 and not v2 and v3 and '保存済み' in st['s'] and st['b'] and st['sw'], f"6 隠しているとき {v1}・オフのとき {v2}・オンで {v3}・設定「{st['s']}」")
            # ---------- 7 ----------
            await ev("openDrive()"); await asyncio.sleep(0.6)
            await ev("$('#dvEn').innerHTML=kgSpans('The bridge is very old.')"); await asyncio.sleep(0.2)
            pos = await ev(WPOS + "('#dvEn','bridge')")
            if pos: await pg.mouse.click(pos['x'], pos['y']); await asyncio.sleep(0.5)
            r7 = await ev(POP); vis = await ev("(()=>{const r=$('#wdDlg').getBoundingClientRect();const e=document.elementFromPoint(r.left+r.width/2,r.top+20);return !!(e&&e.closest('#wdDlg'));})()")
            await ev("$('#wdDlg').close();try{closeDrive()}catch(e){$('#dvExit').click()}"); await asyncio.sleep(0.3)
            chk(r7['open'] and r7['w'] == 'bridge' and '橋' in r7['t'] and vis, f"7 ドライブモード：{r7['w']}・前に見える {vis}")
            # ---------- 8 ----------
            r8 = await ev("""(async()=>{const a=await dictUpdNeed({file:'dict-ej-00000000.txt',size:10,sha:'x'}),b=await dictUpdNeed(DICTF);const sv=store.dict.saved;store.dict.saved='';const c=await dictUpdNeed({file:'dict-ej-00000000.txt',size:10});store.settings.wdtap=false;const d=await dictUpdNeed({file:'dict-ej-00000000.txt',size:10});store.settings.wdtap=true;store.dict.saved=sv;return {a:!!a,b:!!b,c:!!c,d:!!d};})()""")
            chk(r8['a'] and not r8['b'] and r8['c'] and not r8['d'], f"8 新しい辞書だけ数える・保存していない端末でも数える・意味を止めていれば数えない：{r8}")
            # ---------- 10 ----------
            await ev("store.settings.rcmark='on';store.ls=store.ls||{};store.ls.sub='phrase';go('listen');render();scrollTo(0,0)"); await asyncio.sleep(0.5)
            await ev("setHTML('ltEn',esc('Pick it up, please.'))"); await asyncio.sleep(0.2)
            mk = await ev("!!document.querySelector('#ltEn .rj,#ltEn .rw')")
            pos = await ev(WPOS + "('#ltEn','please')")
            if pos: await pg.mouse.click(pos['x'], pos['y']); await asyncio.sleep(0.5)
            ra = await ev("({wd:$('#wdDlg').open,rcb:!!document.querySelector('#wdDlg [data-wact=\"rc\"]'),rc:$('#rcDlg').open})")
            if ra['rcb']: await pg.click('#wdDlg [data-wact="rc"]'); await asyncio.sleep(0.4)
            rb = await ev("({wd:$('#wdDlg').open,rc:$('#rcDlg').open})"); await ev("$('#rcDlg').close()")
            await ev("document.getElementById('ltEn').click()"); await asyncio.sleep(0.3)
            rcx = await ev("({wd:$('#wdDlg').open,rc:$('#rcDlg').open})"); await ev("$('#rcDlg').close()")
            chk(mk and ra['wd'] and ra['rcb'] and not ra['rc'] and rb['rc'] and not rb['wd'] and rcx['rc'] and not rcx['wd'],
                f"10 音の変化：単語タップ {ra} → 「この文の音の変化を見る」 {rb}・語でないところ {rcx}")
            # ---------- 9 ----------
            await ev("wdShow('run')"); await asyncio.sleep(0.3)
            w = await ev(WRAP.replace('view.querySelectorAll', "document.querySelector('#wdDlg').querySelectorAll") if 'view.querySelectorAll' in WRAP else WRAP)
            d = await ev("(()=>{const s=document.querySelector('#wdDlg .sheet');return {W:document.documentElement.clientWidth,SW:document.documentElement.scrollWidth,dw:Math.round($('#wdDlg').getBoundingClientRect().width),ow:s.scrollWidth>s.clientWidth+1};})()")
            chk(d['SW'] <= d['W'] and d['dw'] <= d['W'] and not d['ow'] and not w['bad'], f"9 360px：{d}・1文字の折り返し {w['bad'][:2]}")
            e = real_errors(errs); chk(not e, f"9 ページのエラー {e[:3]}")
            await b.close()
    finally:
        srv.terminate()
    print(f'==== OK {len(ok)} ／ NG {len(ng)}')
    return not ng
if __name__ == '__main__':
    sys.exit(0 if asyncio.run(features(sys.argv[1] if len(sys.argv) > 1 else None)) else 1)
