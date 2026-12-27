"""2026-12-05a を、ヘッドレスのブラウザで確かめる
  python3 dev/test/features_1205a.py [index.html]   （index はひとつのファイルの形でも、公開する形でもよい）
1 文の強弱：画面の英文で、内容語は太く（.sw）、弱く読む語は小さく（.wk）。疑問文の最後に ↗・↘。設定でなしにできる。ドライブモードも
2 まねして言う：セット練習の「新しく覚える」で、英語のあとに文の長さに合わせた間。6語以上のフレーズは後ろから少しずつ（e:<id>~1・~2）。
  「英語の後の間」の「文に合わせる」
3 いろいろな声で聞き分け：1つ目・2つ目 → 別の人の声 → 考える間にイヤホンの前へ（1つ目）・次へ（2つ目）・画面のボタンで答える。
  音のちがいごとの正答率。順番「苦手を多めに」
4 カタカナ語との聞きくらべ：カタカナ → 英語 → 英語 → ちがいの説明 → まねして言う
5 聞き分けの新しい組（語末の音・よけいな母音など）と、日本語の読みの作り直し（新しいファイルの音声にさしかわっている）
  python3 dev/test/features_1205a.py --update 公開する形のフォルダ
6 更新：前の版（git の HEAD＝12/02a。公開する形）から、教材データと音声が変わる版へ。通信量（ページ＋教材データ＋新しい音声）を出してたずね、
  新しい音声・教材データを保存して切りかわり、電波なしで開く"""
import asyncio, sys, os, json, re, shutil, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pwh import site_for, serve, open_page, real_errors
REPO = os.path.abspath(os.path.join(HERE, '..', '..')); sys.path.insert(0, os.path.join(REPO, 'dev', 'tools'))
from codefile import files_of
from playwright.async_api import async_playwright
ng = []; ok = []
def chk(c, m):
    (ok if c else ng).append(m); print(('OK ' if c else 'NG ') + m)
# 読みを直した日本語の音声（12/05a のファイルにさしかわっているはずのもの）
JFIX = ['j:j-pt43-1', 'j:sc-repair-22', 'j:g-48-x5', 'j:w-3975']

async def features(index):
    site = site_for(index); srv = serve(site, 9351)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch()
            ctx, pg, errs = await open_page(b, 9351, vp=(390, 844))
            ev = pg.evaluate
            # 1 文の強弱
            await ev("(()=>{store.settings.rcmark='off';store.settings.kara='off';})()")   # 12/06a：音の変化の印・カラオケ表示の span を外して、強弱だけを見る
            r = await ev("""(()=>{const f=t=>{const d=document.createElement('div');d.innerHTML=enHTML(t);return [...d.children].map(e=>e.className==='wk'?e.textContent.toLowerCase():e.className==='sw'?e.textContent.toUpperCase():e.className).join(' ');};
              return ['Could you take me to the airport?','Where are you from?','I have a car.','Would you like tea or coffee?','There is a cat on the bed.','What time does the last train leave?','Thank you.','I can’t find it.'].map(f);})()""")
            for x in r: print('   ', x)
            chk(r[0] == 'could you TAKE me to the AIRPORT? int up', '1 Yes/No の疑問文：内容語が太く、機能語が小さく、最後に ↗')
            chk(r[1] == 'WHERE are you FROM? int dn', '1 What などの疑問文は ↘、文の最後の前置詞は強い')
            chk(r[2] == 'i HAVE a CAR.' and r[4].startswith('there is a CAT'), '1 have が「持っている」のときは強い・there is の there は弱い')
            chk(r[3].endswith('int dn') and r[5].startswith('WHAT TIME does the') and r[6] == 'THANK you.' and r[7] == "i CAN’T FIND it.", '1 選択疑問は ↘・疑問文の does は弱い・最後の you・it は弱い・can’t は強い')
            r = await ev("""(()=>{store.settings.stress='on';go('listen');store.ls.sub='phrase';render();const P=LT;P.unitIdx=0;
              setHTML('ltEn',esc('Nice to meet you.'));const a=document.getElementById('ltEn').innerHTML;
              ACT.strset('off');setHTML('ltEn',esc('Nice to meet you.'));const b=document.getElementById('ltEn').innerHTML;ACT.strset('on');
              const rows=[...document.querySelectorAll('[data-act=strset]')].length;return [a,b,rows];})()""")
            chk('class="sw"' in r[0] and 'class="wk"' in r[0] and '<span' not in r[1], f'1 ボードの英文に強弱（設定でなし → ふつうの文字） {r[0][:80]}')
            r = await ev("""(()=>{go('ws');render();return [...document.querySelectorAll('[data-act=strset]')].length+[...document.querySelectorAll('[data-act=wsset][data-key=mim]')].length;})()""")
            chk(r >= 4, f'1・2 設定の「文の強弱」「まねして言う」（セット練習の画面） {r}')
            r = await ev("""(()=>{DV.sig='';openDrive();const P=LT;dvUpdate();const e=document.getElementById('dvEn');const r=[e.innerHTML.includes('class="sw"'),e.textContent];closeDrive();return r;})()""")
            chk(r[0] and '<' not in r[1], f'1 ドライブモードの英文も強弱つき（文字だけを取り出すと、もとの文）{r[1][:40]!r}')
            # 2 まねして言う
            r = await ev("""(()=>{const id=Object.keys(BKS).find(k=>AUDIO.index['e:'+k+'~1']&&AUDIO.index['e:'+k+'~2']);const p=BYID[id];store.lt.pattern='je';store.lt.rep=1;store.lt.gap=2;
              const s=phraseSteps(p,'x',{mim:1}),k=s.map(x=>x.key);const g=s.filter(x=>x.mim).map(x=>Number(x.key.slice(2)));
              const ms=k=>AUDIO.index[k][3],e1=ms('e:'+id),f1=ms('e:'+id+'~1');
              const s0=phraseSteps(p,'x',{});return {id,en:p.en,bk:BKS[id],k:k.filter(x=>!x.startsWith('s:')),g,e1,f1,plain:s0.filter(x=>x.mim).length};})()""")
            print('   ', r['en'], r['bk'], r['k'], r['g'])
            chk(r['k'][:2] == ['j:' + r['id'], 'e:' + r['id']] and ('j:c-wsbk2' in r['k'] or 'j:c-wsbk' in r['k']) and r['k'].index('e:' + r['id'] + '~1') < r['k'].index('e:' + r['id'] + '~2') < len(r['k']) - 1,
                '2 6語以上のフレーズ：英語 → 「後ろから少しずつ」→ 後ろの部分（短い → 長い）→ 文全体')
            chk(len(r['g']) == 4 and r['g'][0] >= r['e1'] * 1.25 and r['g'][1] < r['g'][0] and r['plain'] == 0, f"2 まねする間は英語の長さに合わせる（{r['g']}・英語 {r['e1']}ms）。ふだんの聞き流しは今までどおり")
            r = await ev("""(()=>{const w=store.wset;w.mins=3;w.n=0;w.amt='mid';w.theme='0';w.mim='on';wsBuild(1);WS.rebuild();const U=WS.units;
              const a=U.find(u=>u.kind==='a'&&u.sec==='nw'),n=U.find(u=>u.kind!=='a'&&u.sec==='nw');if(!a||!n)return null;
              const g0=store.lt.gap;store.lt.gap=0;const sa=WS.build(a).map(x=>x.key),sn=WS.build(n),e1=wsEst({k:'x',id:n.id,sec:'nw'});w.mim='off';const sn2=WS.build(n),e2=wsEst({k:'x',id:n.id,sec:'nw'});w.mim='on';store.lt.gap=g0;
              return [sa,sn.filter(x=>x.mim).length,sn2.filter(x=>x.mim).length,e1,e2];})()""")
            # 12/27a から、「声に出して、まねして言ってみましょう」の案内はなし（説明を短く）。まねする間はそのまま
            chk(r and 'j:c-wsrep' not in r[0] and r[1] >= 1 and r[2] == 0 and r[3] > r[4], f'2 セット練習：まねする間（なしにもできる・時間の見積もりに入る・案内の声なし） {r and r[1:]}・案内 {r and r[0]}')
            r = await ev("""(()=>{go('listen');store.ls.sub='phrase';render();const b=document.querySelector('[data-act=ltset][data-key=gap][data-arg=auto]');if(!b)return null;b.click();
              const g0=store.lt.gap,p=DS.base.phrases[5];store.lt.pattern='je';store.lt.rep=2;const s=phraseSteps(p,'x',{});const g=s.filter(x=>x.mim).length;
              document.querySelector('[data-act=ltset][data-key=gap][data-arg="2"]').click();return [g0,g,store.lt.gap];})()""")
            chk(r == ['auto', 2, 2], f'2 「英語の後の間」の「文に合わせる」（2回 → まねする間2つ） {r}')
            # 3 いろいろな声
            r = await ev("""(()=>{go('listen');store.ls.sub='ear';store.ear.sub='hv';render();const s=hvSteps(HVU[0],HVP),th=s.filter(x=>x.think==='hv'),vx=s.filter(x=>x.hvx).map(x=>x.key);
              return {n:HVU.length,cats:HVCATS.length,btn:document.querySelectorAll('.hvb').length,th:th.length,ans:th.map(x=>x.hv.ans),vx,miss:vx.filter(k=>!AUDIO.index[k]).length,
                voices:HVU.map(u=>hvVoices(u.a.w).length+hvVoices(u.b.w).length),stat:!!document.getElementById('hvStat'),earProg:earProg()===HVP};})()""")
            vs = r['voices']; print('   ', r['n'], '組', r['cats'], '種類', '声の数（2語合計）最小', min(vs), '平均', round(sum(vs) / len(vs), 1), r['vx'])
            chk(r['n'] >= 110 and r['cats'] >= 13 and r['btn'] == 2 and r['stat'] and r['earProg'], f"3 耳トレ「いろいろな声」{r['n']}組・ボタン・正答率の表")
            chk(r['th'] == 4 and r['miss'] == 0 and min(vs) >= 4, f"3 1組4問・どっち？の声はいろいろな人（1語あたり2人以上） {r['vx']}")
            await ev("""(()=>{store.hv.sc={};store.hv.n=3;store.hv.say='off';HVP.units=[HVU[0]];HVP.unitIdx=0;startProg(HVP);})()""")
            try:
                await pg.wait_for_function("PL.playing&&!el.paused&&PL.prog===HVP&&PL.segs&&PL.segs.length", timeout=60000)
                await pg.wait_for_function("PL.cst&&PL.cst.think==='hv'", timeout=60000)
                await asyncio.sleep(0.3)
                a1 = await ev("PL.cst.hv.ans")
                await ev("BTN.t=0;btnLearn(-1)"); await asyncio.sleep(0.3)
                r = await ev("""(()=>{const c=store.hv.sc[HVU[0].cat]||{};const segs=PL.S.recs[PL.ri].segs,a=segs.find(g=>g.st.hva);return [c.n,c.ok,!!PL.det||el.currentTime>=a.start-0.1,document.getElementById('toast').textContent];})()""")
                chk(r[0] == 1 and r[1] == (1 if a1 == 1 else 0) and r[2], f'3 考える間にイヤホンの「前へ」＝1つ目と答える → 正答率に記録・すぐ答えへ {r}')
                await pg.wait_for_function("PL.cst&&PL.cst.think==='hv'&&!PL.cst.hvDone", timeout=60000)
                a2 = await ev("PL.cst.hv.ans")
                await ev("ACT.hvans('2')"); await asyncio.sleep(0.3)
                r = await ev("(()=>{const c=store.hv.sc[HVU[0].cat]||{};return [c.n,c.ok];})()")
                chk(r[0] == 2 and r[1] == (1 if a1 == 1 else 0) + (1 if a2 == 2 else 0), f'3 画面の「2つ目」ボタンでも答えられる {r}')
                await ev("BTN.t=0;btnLearn(1)"); await asyncio.sleep(0.2)
                chk(await ev("(store.hv.sc[HVU[0].cat]||{}).n") == 2, '3 答えのあとの「次へ」は答えにならない（二重に数えない）')
            except Exception as e:
                chk(False, f'3 再生して答える：{e}')
            await ev("pausePL()")
            r = await ev("""(()=>{store.hv.sc={};const c=HVCATS[0].id;store.hv.sc[c]={n:10,ok:1};HVCATS.slice(1).forEach(x=>store.hv.sc[x.id]={n:10,ok:10});store.hv.order='weak';store.hv.scope='all';
              HVP.rebuild(false);const top=HVP.units.slice(0,12).filter(u=>u.cat===c).length,all=HVP.units.filter(u=>u.cat===c).length;store.hv.sc={};return [top,all,HVP.units.length];})()""")
            chk(r[0] >= min(r[1], 3), f'3 順番「苦手を多めに」：正答率の低い音のちがいが前に多い（前12組のうち {r[0]}／{r[1]}組）')
            # 4 カタカナ語
            r = await ev("""(()=>{store.ear.sub='kt';render();const u=KTS[0],s=ktSteps(u,KTP).map(x=>x.key).filter(k=>!k.startsWith('s:'));
              return {n:KTS.length,s,miss:KTS.filter(u=>!AUDIO.index['j:'+u.k]||!AUDIO.index['j:'+u.k+'x']||!AUDIO.index['e:'+u.w]).length,typ:KTTYP.map(t=>KTP.pool(t.id).length),list:document.querySelectorAll('#ktList li, .pick').length,ep:earProg()===KTP};})()""")
            print('   ', r['s'], r['typ'])
            chk(r['n'] >= 150 and r['miss'] == 0 and r['ep'], f"4 耳トレ「カタカナ語」{r['n']}語（音声がそろっている）")
            chk(r['s'][0] == 'j:c-kt' and r['s'][1].startswith('j:kt-') and r['s'][2].startswith('e:') and r['s'][4].endswith('x') and all(x > 10 for x in r['typ']),
                f"4 カタカナ → 英語 → 英語 → ちがいの説明 → まねして言う。種類（強弱・母音・音）で選べる {r['typ']}")
            # 5 新しい組・読みの作り直し
            r = await ev("""(()=>{const f=MCATS.filter(c=>c.id==='mc-fin'||c.id==='mc-ep').map(c=>MPS.filter(u=>u.cat===c.id).length);
              const keys=[];MPS.filter(u=>{const n=+u.id.slice(3);return n>=104&&n<=145;}).forEach(u=>[u.a,u.b].forEach(x=>keys.push('e:'+x.hk,'f:'+x.hk,'j:'+x.k,'j:'+x.k+'x')));
              return [MPS.length,f,keys.filter(k=>!AUDIO.index[k]).length,mpSteps(MPID['mp-145'],MPP).filter(x=>!x.key.startsWith('s:')&&!AUDIO.index[x.key]).length];})()""")
            chk(r[0] >= 145 and r[1][0] >= 6 and r[1][1] >= 6 and r[2] == 0 and r[3] == 0, f'5 聞き分けの新しい組（全{r[0]}組・語末の音{r[1][0]}・よけいな母音{r[1][1]}）の音声がそろっている')
            r = await ev(f"""({json.dumps(JFIX)}).map(k=>{{const i=AUDIO.index[k];return i?AUDIO.packs[i[0]].file:null;}})""")
            chk(all(x and '20261205a' in x for x in r), f'5 読みを直した日本語の音声が、新しいファイルの音声にさしかわっている {r}')
            # 画面の写真（360px）
            for sub in ('hv', 'kt'):
                await pg.set_viewport_size({'width': 360, 'height': 740})
                await ev(f"go('listen');store.ls.sub='ear';store.ear.sub='{sub}';render();window.scrollTo(0,0)")
                await asyncio.sleep(0.5); await pg.screenshot(path=f'/tmp/f1205a_{sub}.png', full_page=False)
                w = await ev("document.documentElement.scrollWidth")
                chk(w <= 362, f'画面の横幅（{sub}・360px）{w}')
            e = real_errors(errs); chk(not e, f'エラーなし {e[:3]}')
            await b.close()
    finally: srv.terminate()

async def update(pubdir):
    site = tempfile.mkdtemp(prefix='ge-upd-')
    for f in os.listdir(REPO):
        p = os.path.join(REPO, f)
        if os.path.isfile(p) and f not in ('index.html', 'sw.js', 'version.txt', 'update.json'): os.symlink(p, os.path.join(site, f))
    put = lambda f, t: open(os.path.join(site, f), 'w', encoding='utf-8').write(t)
    for f in ('index.html', 'sw.js', 'version.txt', 'update.json'): put(f, subprocess.run(['git', '-C', REPO, 'show', 'HEAD:' + f], capture_output=True, text=True).stdout)
    old = open(os.path.join(site, 'index.html'), encoding='utf-8').read(); oldv = re.search(r"const APPV='([^']+)'", old).group(1)
    srv = serve(site, 9353)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch()
            ctx = await b.new_context(service_workers='allow', viewport={'width': 390, 'height': 844})
            pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); ev = pg.evaluate
            binr = []; pg.on('request', lambda r: binr.append(r.url.split('/')[-1].split('?')[0]) if '.bin' in r.url or '/ge-' in r.url else None)
            await pg.goto('http://127.0.0.1:9353/index.html'); await pg.wait_for_function('typeof A!=="undefined"&&A.ready', timeout=60000)
            await pg.wait_for_selector('#netDlg[open]', timeout=15000); await pg.click('#netDlg [data-net="first"]')
            await pg.wait_for_function('!A.saving&&A.have.size>0', timeout=60000)
            await pg.wait_for_function('navigator.serviceWorker&&navigator.serviceWorker.controller', timeout=20000)
            await asyncio.sleep(2)
            chk(await ev("APPV") == oldv, f'6 前の版 {oldv}（公開する形）が開く')
            for f in os.listdir(pubdir):
                q = os.path.join(pubdir, f); d = os.path.join(site, f)
                if os.path.exists(d) or os.path.islink(d): os.remove(d)
                if f.endswith('.bin') or f.startswith('ge-'): os.symlink(os.path.realpath(q), d)
                else: shutil.copy(q, d)
            U = json.load(open(os.path.join(pubdir, 'update.json'))); newv = U['appv']
            newp = [x['file'] for x in U['packs'] if x['file'] not in await ev("AUDIO.packs.map(p=>p.file)")]
            # 端末にある前の版の ge-data・ge-audio は数えない（12/07a：音声の目次が変わらない版もある）
            addB = sum(x['size'] for x in U['packs'] if x['file'] in newp); dataB = sum(x['size'] for x in U['files'] if x['file'] not in files_of(old))
            await ev("checkUpdate(true)"); await pg.wait_for_selector('#netDlg[open]', timeout=15000)
            t = await ev("document.getElementById('netBody').innerText")
            m = re.search(r'合計 約([\d.]+)MB', t); mb = float(m.group(1)) if m else 0
            want = (U['code'] + dataB + addB) / 1e6
            # 12/08a：教材データが変わらない版（コードだけの版）では「教材データ」の文は出ない
            chk(abs(mb - want) < 1.0 and (('教材データ' in t) == bool(dataB)) and (('＋新しい音声 約' in t) == bool(newp)), f'6 更新の確認：合計 約{mb}MB（ページ＋教材データ＋新しい音声 約{want:.1f}MB）{t[:80]!r}')
            binr.clear(); await pg.click('#netDlg [data-net="yes"]')
            await pg.wait_for_function(f"typeof APPV!=='undefined'&&APPV==='{newv}'&&typeof A!=='undefined'&&A.ready", timeout=300000)
            got = sorted(x for x in set(binr) if x.endswith('.bin'))
            chk(got == sorted(newp), f'6 新しい音声（{len(newp)}ファイル）を保存してから切りかわる {got[:2]}')
            chk(await ev("Array.isArray(DATA.kt)&&DATA.kt.length>150&&MPS.length>=145&&HVU.length>100"), '6 新しい版の教材データ（カタカナ語・聞き分け）で開く')
            fs = files_of(open(os.path.join(pubdir, 'index.html'), encoding='utf-8').read())
            js = "(async()=>{const c=await caches.open('geshell-v1');const r=[];for(const f of %s)r.push(!!(await c.match(new URL(f,location.href).href)));return r;})()"
            for _ in range(60):
                if all(await ev(js % json.dumps(fs))): break
                await asyncio.sleep(0.5)
            await ctx.set_offline(True)
            await pg.reload(); await pg.wait_for_function('typeof A!=="undefined"&&A.ready', timeout=60000)
            chk(await ev("APPV") == newv and await ev("Array.isArray(DATA.kt)"), '6 電波なしでも新しい版が開く')
            await ctx.set_offline(False)
            chk(not errs, f'6 ページのエラーなし {errs[:2]}')
            await b.close()
    finally: srv.terminate()

if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == '--update': asyncio.run(update(sys.argv[2]))
    else:
        idx = sys.argv[1] if len(sys.argv) > 1 else None
        asyncio.run(features(idx))
    print(f'\n{len(ok)} OK / {len(ng)} NG')
    for m in ng: print('NG:', m)
    sys.exit(1 if ng else 0)
