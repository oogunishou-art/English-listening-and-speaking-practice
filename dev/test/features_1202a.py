"""2026-12-02a を、ヘッドレスのブラウザで確かめる
  python3 dev/test/features_1202a.py [index.html]            … 1〜6（index はひとつのファイルの形でも、公開する形でもよい）
  python3 dev/test/features_1202a.py --update 公開する形のフォルダ  … 7（前の版 12/01c からの更新・コードだけの更新・教材データが変わる更新）
1 公開する形：ページ（コード）と教材データ（ge-data）・音声の目次（ge-audio）が別のファイルで、ふつうに開ける
2 セットのふり返りの声：12/27a からなし（英語・日本語とも）。「覚えた」（段階4）になった数は記録に
3 セットの記録・画面に「覚えた◯」。週ごとの集計（思い出せた率・覚えた数）とグラフ。前の版の記録（2週間）から集計を作る
4 ちょうどいい：会話の前に、知らないかもしれない語を2〜5つ（セット練習の仕上げ・会話の画面のちょうどいい）
5 通勤コース・今日のおまかせ・3分だけ＝時間に合わせたセット練習。前の版の「続きから」（通勤コース・おまかせ）はセット練習へ。
  聞き流しのタブは自由に聞く場所（通勤コースの表示はない）
6 足した教材：よく使う組み合わせ（約1,000語ぶん）・日常の句動詞（約200）・雑談と相づち（約200・新しい分類8つ）が、音声つきで流せる
7 更新：前の版（12/01c・sw.js も前のもの）から更新すると、通信量（ページ＋教材データ＋新しい音声）を出してたずね、
  新しい音声を保存して切りかわり、電波なしで開ける。コードだけの更新は約0.8MBで、教材データを読み直さない。
  教材データが変わる更新は、そのファイルだけ読み、前の版の教材データを端末から消す"""
import asyncio, sys, os, json, shutil, tempfile, subprocess, re
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(REPO, 'dev', 'tools'))
from pwh import site_for, serve, open_page, real_errors
from codefile import read_full, pub, files_of
from playwright.async_api import async_playwright
ng = []; ok = []
def chk(c, m):
    (ok if c else ng).append(m); print(('OK ' if c else 'NG ') + m)

FLOW = """((lang,kn)=>{store.settings.cueLang=lang;const w=store.wset;w.mins=3;w.n=0;w.goal=1;w.log={};w.hist=[];w.amt='mid';w.theme='0';
  const ids=DS.base.phrases.slice(30,34).map(p=>p.id);ids.forEach(id=>store.srs[id]={b:1,d:dayKey(),n:1,f:shiftDay(dayKey(),-2)});
  wsBuild(1);WS.rebuild();const U=WS.units,o=U.findIndex(u=>u.kind==='a'&&u.sec==='ok');
  PL.prog=WS;PL.playing=true;PL.cues=[];WS.unitIdx=0;WS.onUnit(WS);
  const rv=U.filter(u=>u.kind!=='a'&&u.sec==='rv').map(u=>u.id),nw=U.filter(u=>u.kind!=='a'&&u.sec==='nw').map(u=>u.id);
  U.slice(1,o).forEach(u=>{if(u.id){store.plays[u.id]=(store.plays[u.id]||0)+1;wsNoteHeard(u);}});wsNoteOk(rv[0]);wsNoteOk(nw[0]);
  if(kn)store.srs[rv[0]]=Object.assign(store.srs[rv[0]]||{},{b:4,k:dayKey()});
  const names=progCueNames(WS);WS.unitIdx=o;WS.onUnit(WS);const h=w.hist[0],cues=PL.cues.slice();PL.prog=null;PL.playing=false;PL.cues=[];
  return {cues,names:names.filter(n=>/^wskn/.test(n)).length,kn:h.kn.length,rvN:rv.length,nwN:nw.length,sum:wsSumText(h),wk:w.wk[weekKeyOf(dayKey())]};})"""

async def features(index):
    site = site_for(index); srv = serve(site, 9341)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch()
            ctx, pg, errs = await open_page(b, 9341, vp=(390, 844))
            ev = pg.evaluate
            # 1 公開する形
            n = await ev("document.querySelectorAll('script[src^=\"ge-\"]').length")
            print('  形：', '公開する形（ge-data・ge-audio）' if n == 2 else 'ひとつのファイル')
            chk(await ev("DATA.phrases.length>2500&&AUDIO.packs.length>100&&typeof render==='function'"), f'1 ページが開き、教材データと音声の目次が読める（ge のファイル {n}）')
            # 2・3 ふり返りの声（英語・日本語）・覚えた・週ごと
            r = await ev(f"({FLOW})('en',1)")
            # 12/27a から、セットのふり返りの声はなし（そのまま次のセットへ）
            chk(not r['cues'], f"2 ふり返りの声はなし（12/27a）{r['cues']}")
            chk(r['names'] == 0, f"2「覚えた」の声も、つないだ音声に入れない（{r['names']}）")
            chk('覚えた 1' in r['sum'], f"3 セットのふり返りに「覚えた」：{r['sum']}")
            wk = r['wk'] or {}
            chk(wk.get('s') == 1 and wk.get('kn') == 1 and wk.get('ok') == 2 and wk.get('q', 0) >= r['rvN'], f'3 週ごとの集計 {wk}')
            r2 = await ev(f"({FLOW})('ja',0)")
            chk(not r2['cues'], f"2 日本語にしても、ふり返りの声はなし（12/27a） {r2['cues']}")
            await ev("store.settings.cueLang='en';save()")
            chk(await ev("['j:c-wsffit2','j:c-ftpre','e:c-wskn60','j:c-wskn60','e:c-wsrr80','e:c-wsrk80','e:c-wsrn60','e:c-wsgoal'].filter(k=>!AUDIO.index[k]).length===0")
                and await ev("!!DATA.annEn['c-wskn3']&&!!DATA.ann['c-wskn3']"), '2 声と表示の文がそろっている')
            await ev("go('ws')"); await asyncio.sleep(0.6)
            chk(await ev("!!document.querySelector('#wsChart svg[data-ch=wsRate]')&&!!document.querySelector('#wsChart svg[data-ch=wsKn]')"), '3 セット練習の画面に、週ごとの思い出せた率・覚えた数のグラフ')
            chk('覚えた' in await ev("(()=>{const h=document.getElementById('wsHist'),d=h.closest('details');if(d)d.open=true;return h.innerText;})()"), '3 セットの記録に「覚えた」')   # 12/28e：記録は開閉式に
            # 5 時間に合わせたセット練習
            r = await ev("""(()=>{const w=store.wset;w.mins=3;const a=wsTimePlan(20);w.mins=18;const b2=wsTimePlan(10),c=wsTimePlan(45),d=wsTimePlan(15);w.mins=10;const e=wsTimePlan(30);w.mins=3;return [a,b2,c,d,e].map(x=>x.len+'x'+x.n);})()""")
            chk(r == ['3x6', '10x1', '18x2', '10x1', '10x3'], f'5 時間に入るセットの長さと数 {r}')
            # 12/27a：流しはじめると、頼んだセットのあとに自動で次のセットが足される。頼んだ分（w.cnt）の長さでくらべる
            r = await ev("""(()=>{const w=store.wset;w.mins=10;store.course.mins=20;ACT.hgo('course');const n=w.items.filter(x=>x.k==='a'&&(x.sec==='go'||x.sec==='nx')).length;
              let t=0,s=0;for(const x of w.items){if(x.k==='a'&&(x.sec==='go'||x.sec==='nx')&&++s>w.cnt)break;t+=wsEst(x);}const r=[tab,PL.prog&&PL.prog.name,n,w.cnt,Math.round(t)];pausePL();return r;})()""")
            chk(r[0] == 'ws' and r[1] == 'WS' and r[2] >= 2 and r[3] == 2 and 900 <= r[4] <= 1400, f'5 通勤コース（20分・1セット10分）＝セット練習を2つ続けて（そのあとも自動で） {r}')
            r = await ev("""(()=>{const w=store.wset;w.mins=3;ACT.auto(10);const n=w.cnt,n0=w.items.filter(x=>x.k==='a'&&(x.sec==='go'||x.sec==='nx')).length;pausePL();
              w.mins=18;ACT.mini3();const m=w.items[0].m,n2=w.items.filter(x=>x.k==='a'&&(x.sec==='go'||x.sec==='nx')).length,u0=WS.units[0].m;pausePL();
              const o=WS.units.findIndex(u=>u.kind==='a'&&u.sec==='ok'),h=wsRecord(o);w.hist.shift();w.mins=3;return [n,m,n2,u0,h.mins];})()""")
            chk(r == [3, 3, 1, 3, 3], f'5 今日のおまかせ（10分・3分のセット×3）・3分だけ（18分の設定でも3分のセット1つ、記録は3分）{r}')
            r = await ev("""(()=>{store.last={prog:'COURSE',tab:'listen',ls:'course'};go('home');render();const t=(document.querySelector('[data-act=hres]')||{}).textContent||'';
              ACT.hres();const p=PL.prog&&PL.prog.name;pausePL();store.last={prog:'AUTO',tab:'my'};AUTO.units=[];go('home');render();const t2=(document.querySelector('[data-act=hres]')||{}).textContent||'';
              return [t,p,t2,tab];})()""")
            chk('セット練習' in r[0] and r[1] == 'WS' and 'セット練習' in r[2], f'5 前の版の「続きから」（通勤コース・おまかせ）はセット練習 {r[1]}')
            r = await ev("""(()=>{store.ls.sub='course';go('listen');render();return [!!document.getElementById('csEn'),!!document.querySelector('.freehd'),document.querySelector('.subnav').innerText];})()""")
            chk(not r[0] and r[1] and '通勤コース' not in r[2], f'5 聞き流しは自由に聞く場所（通勤コースの表示なし） {r[2]!r}')
            r = await ev("""(()=>{go('home');render();const b2=[...document.querySelectorAll('[data-act=hgo][data-arg=course]')].map(x=>x.innerText).join();go('my');render();const a=[...document.querySelectorAll('.autob small')].map(x=>x.innerText);
              ensureCourse(true);return [b2,a,COURSE.units.length>0];})()""")
            chk('セット練習' in r[0] and len(r[1]) == 3 and r[2], f'5 ホームの通勤コース・マイリストのおまかせの表示 {r[0]!r} {r[1]}（前の通勤コースのしくみも動く）')
            await ctx.close()
            # 3 前の版の記録（週ごとの集計がない）から作る・4 ちょうどいい（覚えた語の多い記録で）
            st = json.load(open('/tmp/store_rich.json'))
            import datetime; td = datetime.date.today().isoformat()
            st.setdefault('wset', {}); st['wset'].pop('wk', None)
            st['wset']['hist'] = [{'t': 1, 'd': td, 'no': 1, 'mins': 3, 'rv': ['a', 'b'], 'nw': ['c'], 'ck': ['c'], 'fin': [], 'fk': '', 'th': None, 'ok': ['a'], 'ng': ['b'], 'kn': ['a']}]
            ctx, pg, errs2 = await open_page(b, 9341, vp=(390, 844), store=st, net=None)
            ev = pg.evaluate
            wk = await ev("store.wset.wk[weekKeyOf(dayKey())]")
            chk(wk == {'s': 1, 'q': 3, 'ok': 1, 'kn': 1, 'nw': 1}, f'3 前の版の記録から週ごとの集計を作る {wk}')
            r = await ev("""(()=>{const w=store.wset;w.fin={talk:false,rsp:false,ear:false,fit:true};w.theme='0';w.mins=10;w.n=0;wsBuild(1);
              const it=w.items,i=it.findIndex(x=>x.k==='a'&&(x.sec==='ffitp'||x.sec==='ffit'));if(i<0)return null;
              const pre=[];let j=i+1;while(it[j]&&it[j].sec==='fpre'){pre.push(it[j]);j++;}const m=it[j];
              return {sec:it[i].sec,n:pre.length,words:pre.every(x=>DS.word.phrases.some(p=>p.id===x.id)),pat:pre.every(x=>x.o&&x.o.pattern==='ej'&&x.o.noex),kind:m&&mixUnit(m.id).kind,
                ann:WS.units.find(u=>u.kind==='a'&&u.sec==='ffitp').key};})()""")
            print('  セット練習の仕上げ：', r)
            chk(r and r['sec'] == 'ffitp' and 2 <= r['n'] <= 5 and r['words'] and r['pat'] and r['kind'] in ('d', 'nt', 'lg') and r['ann'] in ('j:c-wsffit2', 'j:c-wsffit3'),   # 12/27a から短い「仕上げは、ちょうどいい会話です。」

                '4 セット練習の仕上げ「ちょうどいい」：先に知らないかもしれない語（2〜5・英語→日本語）、そのあと会話')
            r = await ev("""(()=>{const pk=fitPick(fitItems()),U=fitUnits(pk),f0=U.filter(u=>u.fi===0),s=FIT.build(f0[0]);
              ACT.fitone(1);const c=FIT.units[FIT.unitIdx];const r={n:pk.length,pre:f0.filter(u=>u.pre).length,last:!f0[f0.length-1].pre,first:s[0].key,one:[c.fi,c.pre||0]};pausePL();return r;})()""")
            chk(r['n'] >= 2 and 2 <= r['pre'] <= 5 and r['last'] and r['first'] == 'j:c-ftpre' and r['one'] == [1, 1], f'4 会話の画面のちょうどいい：それぞれの前に知らないかもしれない語・案内の声 {r}')
            await ev("go('talk');store.tk.sub='fit';render()"); await asyncio.sleep(0.5)
            await ev("ACT.fitall()")
            txt = ''
            for _ in range(40):
                txt = await ev("(document.getElementById('ftCat')||{}).innerText||''")
                if '先に聞いておく語' in txt: break
                await asyncio.sleep(0.5)
            await ev("pausePL()")
            chk('先に聞いておく語' in txt, f'4 流しているあいだ、ボードに「先に聞いておく語」 {txt!r}')
            chk(not real_errors(errs) and not real_errors(errs2), 'ページのエラーなし ' + ' / '.join((real_errors(errs) + real_errors(errs2))[:3]))
            await ctx.close()
            # 6 足した教材
            ctx, pg, errs = await open_page(b, 9341, vp=(390, 844))
            ev = pg.evaluate
            r = await ev("""(()=>{const w=DS.word.phrases.filter(p=>p.col&&p.col.length===5),idm=DS.idiom.phrases.filter(p=>/^i-q(1[2-9]\\d|2\\d\\d|3[0-2]\\d)$/.test(p.id)),
              tk=DS.base.phrases.filter(p=>p.grp==='talk'),cats=DATA.cats.filter(c=>c.grp==='talk').map(c=>c.id);
              const miss=[];for(const p of w)for(let i=0;i<5;i++){if(!AUDIO.index['e:'+p.id+'c'+i]||!AUDIO.index['j:'+p.id+'c'+i]||!p.col[i][2])miss.push(p.id+'c'+i);}   // 女性の声（f:）は、ないときは男性の声で流れる
              for(const p of idm)for(const k of ['e:'+p.id,'j:'+p.id,'e:'+p.id+'x','j:'+p.id+'x'])if(!AUDIO.index[k])miss.push(k);   // 女性の声は、ないときは男性の声
              for(const p of tk)for(const k of ['e:'+p.id,'j:'+p.id])if(!AUDIO.index[k])miss.push(k);
              return {w:w.length,idm:idm.length,ipa:idm.every(p=>p.ipa&&p.xi),tk:tk.length,tkipa:tk.every(p=>p.ipa),cats:cats.length,miss:miss.slice(0,8),nmiss:miss.length};})()""")
            chk(r['w'] >= 1990 and r['nmiss'] == 0, f"6 よく使う組み合わせ：{r['w']}語（音声・発音記号のないもの {r['nmiss']} {r['miss']}）")
            chk(r['idm'] >= 190 and r['ipa'], f"6 日常の句動詞（追加）{r['idm']}（発音記号・例文の発音記号）")
            chk(r['tk'] >= 290 and r['tkipa'] and r['cats'] >= 20, f"6 雑談・相づち {r['tk']}文・{r['cats']}分類")
            # 実際に流す：組み合わせ・句動詞・雑談
            for q in ["DS.word.phrases.find(p=>p.id==='w-1282')", "DS.idiom.phrases.find(p=>p.id==='i-q124')", "DS.base.phrases.find(p=>p.cat==='tp-work')"]:
                await ev(f"(()=>{{const p={q};MY.units=[mixUnit(p.id)];MY.unitIdx=0;store.lt.col='5';startProg(MY);}})()")
                okp = False
                for _ in range(30):
                    if await ev("PL.playing&&!!PL.S"): okp = True; break
                    await asyncio.sleep(0.5)
                await ev("pausePL()")
                chk(okp, f'6 流せる：{q}')
            chk(not real_errors(errs), 'ページのエラーなし ' + ' / '.join(real_errors(errs)[:3]))
            await b.close()
    finally:
        srv.terminate()

async def quiet(pg, sec=8):
    """起動のあとに出る「保存していない音声を保存しますか」を「あとで」にする（更新の確認と重ならないように）"""
    for _ in range(int(sec * 2)):
        if await pg.evaluate("!!(document.getElementById('netDlg')||{}).open"):
            await pg.click('#netDlg [data-net="later"]'); return True
        await asyncio.sleep(0.5)
    return False

async def update(pubdir):
    """7：前の版（リポジトリの index.html・sw.js＝12/01c）→ 公開する形の新しい版 → コードだけの版 → 教材データが変わる版"""
    site = tempfile.mkdtemp(prefix='ge-upd-')
    for f in os.listdir(REPO):
        p = os.path.join(REPO, f)
        if os.path.isfile(p) and f not in ('index.html', 'sw.js', 'version.txt', 'update.json') and not f.startswith('ge-'): os.symlink(p, os.path.join(site, f))
    old = subprocess.run(['git', '-C', REPO, 'show', 'HEAD:index.html'], capture_output=True, text=True).stdout
    assert '\nconst DATA=' in old, '前の版（ひとつのファイルの形）の index.html'
    put = lambda f, t: open(os.path.join(site, f), 'w', encoding='utf-8').write(t)
    for f in ('sw.js', 'version.txt', 'update.json'): put(f, subprocess.run(['git', '-C', REPO, 'show', 'HEAD:' + f], capture_output=True, text=True).stdout)
    put('index.html', old)
    oldv = re.search(r"const APPV='([^']+)'", old).group(1)
    srv = serve(site, 9343)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch()
            ctx = await b.new_context(service_workers='allow', viewport={'width': 390, 'height': 844})
            pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); ev = pg.evaluate
            binr = []; pg.on('request', lambda r: binr.append(r.url.split('/')[-1].split('?')[0]) if '.bin' in r.url else None)
            await pg.goto('http://127.0.0.1:9343/index.html'); await pg.wait_for_function('typeof A!=="undefined"&&A.ready', timeout=60000)
            await pg.wait_for_selector('#netDlg[open]', timeout=15000); await pg.click('#netDlg [data-net="first"]')
            await pg.wait_for_function('!A.saving&&A.have.size>0', timeout=60000)
            await pg.wait_for_function('navigator.serviceWorker&&navigator.serviceWorker.controller', timeout=20000)
            for _ in range(40):
                if await ev("caches.open('geshell-v1').then(c=>c.match(new URL('./index.html',location.href).href)).then(r=>!!r)"): break
                await asyncio.sleep(0.5)
            chk(await ev("APPV") == oldv, f'7 前の版 {oldv} が開いて、ページが端末に保存されている')
            # 新しい版を置く
            for f in os.listdir(pubdir):
                q = os.path.join(pubdir, f); d = os.path.join(site, f)
                if os.path.exists(d) or os.path.islink(d): os.remove(d)
                if f.endswith('.bin') or f.startswith('ge-'): os.symlink(q, d)
                else: shutil.copy(q, d)
            shutil.copy(os.path.join(REPO, 'sw.js'), os.path.join(site, 'sw.js'))
            U = json.load(open(os.path.join(pubdir, 'update.json'))); newv = U['appv']
            newp = [x['file'] for x in U['packs'] if x['file'] not in await ev("AUDIO.packs.map(p=>p.file)")]
            addB = sum(x['size'] for x in U['packs'] if x['file'] in newp)
            await ev("checkUpdate(true)"); await pg.wait_for_selector('#netDlg[open]', timeout=15000)
            t = await ev("document.getElementById('netBody').innerText")
            mb = re.search(r'ページ 約([\d.]+)MB', t); mb = float(mb.group(1)) if mb else 0
            chk(abs(mb - U['page'] / 1e6) < 0.6 and '新しい音声' in t, f"7 前の版の更新の確認：ページ（教材データこみ）約{mb}MB・新しい音声 約{addB / 1e6:.0f}MB（{t[:90]!r}）")
            binr.clear()
            await pg.click('#netDlg [data-net="yes"]')
            await pg.wait_for_function(f"typeof APPV!=='undefined'&&APPV==='{newv}'&&typeof A!=='undefined'&&A.ready", timeout=300000)
            chk(sorted(set(binr)) == sorted(newp), f'7 前の版のアプリが、新しい音声（{len(newp)}ファイル）を保存してから切りかえる（{sorted(set(binr))[:3]}）')
            chk(await ev("document.querySelectorAll('script[src^=\"ge-\"]').length===2&&DATA.phrases.length>2500"), '7 新しい版（公開する形）が開く')
            await quiet(pg); await ev("store.net.asked=String(AUDIO.packs.length);save()")   # このあとの版は音声が同じ
            fs = files_of(open(os.path.join(pubdir, 'index.html'), encoding='utf-8').read())
            js = "(async()=>{const c=await caches.open('geshell-v1');const r=[];for(const f of %s)r.push(!!(await c.match(new URL(f,location.href).href)));return r;})()"
            for _ in range(60):
                if all(await ev(js % json.dumps(fs))): break
                await asyncio.sleep(0.5)
            chk(all(await ev(js % json.dumps(fs))), '7 新しい sw.js が教材データのファイルを端末に保存する')
            await ctx.set_offline(True)
            await pg.reload(); await pg.wait_for_function('typeof A!=="undefined"&&A.ready', timeout=60000)
            chk(await ev("APPV") == newv and await ev("DATA.phrases.length>2500"), '7 電波なしでも新しい版が開く（教材データも端末から）')
            await ev("updOffStat&&updOffStat()")
            await ctx.set_offline(False)
            # コードだけの更新（教材データのファイルはサーバーから消しておく＝読みに行くと失敗する）
            src = open(os.path.join(pubdir, 'index.html'), encoding='utf-8').read(); v2 = '2099-01-01a'
            src2 = src.replace(f"const APPV='{newv}';", f"const APPV='{v2}';"); put('index.html', src2); put('version.txt', v2 + '\n')
            U2 = dict(U, appv=v2, code=len(src2.encode()), page=len(src2.encode()) + sum(x['size'] for x in U['files'])); put('update.json', json.dumps(U2))
            for f in fs: os.remove(os.path.join(site, f))
            await ev("checkUpdate(true)"); await pg.wait_for_selector('#netDlg[open]', timeout=15000)
            t = await ev("document.getElementById('netBody').innerText"); d = await ev("A.upd.data")
            mb = re.search(r'合計 約([\d.]+)MB', t); mb = float(mb.group(1)) if mb else 99
            chk(d == 0 and '教材データ' not in t and mb < 1.2, f'7 コードだけの更新：約{mb}MB（教材データは読み直さない）')
            await pg.click('#netDlg [data-net="yes"]')
            await pg.wait_for_function(f"typeof APPV!=='undefined'&&APPV==='{v2}'&&typeof A!=='undefined'&&A.ready", timeout=120000)
            chk(await ev("DATA.phrases.length>2500"), '7 コードだけの更新のあと、端末の教材データで開く（サーバーに教材データがなくても）')
            for f in fs: os.symlink(os.path.join(pubdir, f), os.path.join(site, f))
            # 教材データが変わる更新
            full = read_full(os.path.join(pubdir, 'index.html')); v3 = '2099-01-01b'
            full = full.replace(f"const APPV='{newv}';", f"const APPV='{v3}';").replace('const DATA={', 'const DATA={"zz":1,', 1)
            tmp = tempfile.mkdtemp(prefix='ge-pub-'); open(tmp + '/full.html', 'w', encoding='utf-8').write(full); pub(tmp + '/full.html', tmp + '/out')
            for f in os.listdir(tmp + '/out'):
                d0 = os.path.join(site, f)
                if os.path.exists(d0) or os.path.islink(d0): os.remove(d0)
                shutil.copy(os.path.join(tmp, 'out', f), d0)
            fs3 = files_of(open(tmp + '/out/index.html', encoding='utf-8').read()); U3 = json.load(open(tmp + '/out/update.json'))
            nd = [x for x in U3['files'] if x['file'] not in fs]
            await ev("checkUpdate(true)"); await pg.wait_for_selector('#netDlg[open]', timeout=15000)
            t = await ev("document.getElementById('netBody').innerText"); d = await ev("A.upd.data")
            chk(len(nd) == 1 and d == nd[0]['size'] and '教材データ' in t, f"7 教材データが変わる更新：変わったファイルだけ（約{d / 1e6:.1f}MB）")
            if not (len(nd) == 1 and d == nd[0]['size']): print('   ', nd, d, t[:200].replace('\n', ' '), await ev("JSON.stringify(A.upd)"))
            await pg.click('#netDlg [data-net="yes"]')
            try: await pg.wait_for_function(f"typeof APPV!=='undefined'&&APPV==='{v3}'&&typeof A!=='undefined'&&A.ready", timeout=120000)
            except Exception as e:
                print('   切りかわらない：', await ev("(document.getElementById('toast')||{}).innerText"), await ev("(document.getElementById('updTxt')||{}).innerText"), errs[-3:]); raise
            ks = await ev("caches.open('geshell-v1').then(c=>c.keys()).then(k=>k.map(r=>new URL(r.url).pathname.split('/').pop()).filter(n=>n.startsWith('ge-')))")
            chk(sorted(ks) == sorted(fs3), f'7 前の版の教材データは端末から消える（残っているもの {sorted(ks)}）')
            await ctx.set_offline(True)
            await pg.reload(); await pg.wait_for_function('typeof A!=="undefined"&&A.ready', timeout=60000)
            chk(await ev("APPV") == v3 and await ev("DATA.zz===1"), '7 電波なしでも、変わった教材データで開く')
            chk(not [e for e in errs if 'Failed to fetch' not in e], 'ページのエラーなし ' + ' / '.join(errs[:3]))
            await b.close()
    finally:
        srv.terminate()

if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == '--update': asyncio.run(update(a[1]))
    else: asyncio.run(features(a[0] if a else None))
    print('合計 OK %d / NG %d' % (len(ok), len(ng)))
    sys.exit(1 if ng else 0)
