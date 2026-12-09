"""2026-12-08a（自分専用：パスワードを入れた端末だけで使える教材）を、ヘッドレスのブラウザで確かめる
  python3 dev/test/features_1208a.py [index.html]   （公開する形。テスト用の鍵と教材のファイルを、その場で作って入れる）
1 タブ：「自分専用」がある（もっと・TABDESC・お知らせ）、はじめはパスワードを決める画面、360px ではみ出さない
2 鍵を作る：短い・2つがちがうと作らない／作ると鍵の情報（GEMYKEY1:…）が出る、秘密の鍵は取り出せない形で IndexedDB に入る
3 教材：その鍵の公開の鍵で dev/tools/mypack.py が暗号化した教材を入れて開き直す → 解いて教材・音声・語ごとの時刻が入る
  （音声はメモリだけ、localStorage に教材の文が書かれない）、流す（日→間→英、カラオケ表示、ドライブモード）
4 ロック：教材・音声・時刻が消える、IndexedDB の鍵も消える／ちがうパスワードでは開かない／正しいパスワードで開く（保存してあるファイルから）
5 ほかの端末：パスワードを聞く画面（鍵を作る画面ではない）、通信をたずねるときは「教材を読み込む」のボタン、こわれたファイルは開かない
6 鍵を作り直す：新しい鍵の情報が出る、前の鍵で作った教材は開けない（知らせが出る）"""
import asyncio, sys, os, json, re, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(REPO, 'dev', 'tools')); sys.path.insert(0, os.path.join(REPO, 'dev', 'lib'))
from pwh import site_for, serve, open_page, real_errors
from playwright.async_api import async_playwright
import mypack, packlib
from codefile import read_full
ng = []; ok = []
def chk(c, m):
    (ok if c else ng).append(m); print(('OK ' if c else 'NG ') + m)
PASS = 'test pass phrase 2026'
NOTE = 'テスト用の自分専用メモ'

def make_bundle(site, keytext, work):
    """公開の教材の音声を借りて、テスト用の自分専用の教材（3つ）を作り、site の index.html に鍵と教材のファイルを入れる"""
    s = read_full(os.path.join(site, 'index.html')); A = packlib.span(s, 'AUDIO')[0]; D = packlib.span(s, 'DATA')[0]
    ps = [p for p in D['phrases'] if all(k in A['index'] for k in ('e:' + p['id'], 'f:' + p['id'], 'j:' + p['id'])) and ('e:' + p['id']) in D['wt'] and len(p['en'].split()) >= 4][:3]
    os.makedirs(work, exist_ok=True); units = []; clips = {}; wt = {}
    for n, p in enumerate(ps, 1):
        uid = f'me-{n:04d}'
        units.append({'id': uid, 'cat': 'say', 'lv': 2, 'en': p['en'], 'ja': p['ja'], 'note': NOTE})
        for px in ('e:', 'f:', 'j:'):
            f = os.path.join(work, px[0] + p['id'] + '.mp3'); open(f, 'wb').write(packlib.clip(REPO, A, px + p['id']))
            clips[px + uid] = {'path': f, 'ms': A['index'][px + p['id']][3]}
            if px != 'j:' and (px + p['id']) in D['wt']: wt[px + uid] = D['wt'][px + p['id']]
    M = {'cats': [{'id': 'say', 'name': '言いたかったこと'}], 'units': units, 'clips': clips, 'wt': wt}
    files = mypack.build(M, site, '20261208t', keytext)
    mypack.set_code(os.path.join(site, 'index.html'), keytext, files)
    return units, files

async def go_me(pg):
    await pg.evaluate("go('me');render();window.scrollTo(0,0)")
    await asyncio.sleep(0.3)

async def wait(pg, js, n=120, dt=0.25):
    for _ in range(n):
        if await pg.evaluate(js): return True
        await asyncio.sleep(dt)
    return False

async def ready(pg):
    # 音声の全部の保存は待たない（自分専用の教材は、公開の音声のファイルを使わない）。保存は止めておく
    await wait(pg, "typeof A!=='undefined'&&A.ready", 480, 0.5)
    await pg.evaluate("A.saveStop=true")
    await wait(pg, "ME.state==='ready'", 200)

async def features(index):
    site = site_for(index); work = '/tmp/ge-me-test'
    # 12/09a から本物の鍵の情報（MEKEY）と教材（MEFILES）が入っているので、テストのページでは「まだ鍵がない」状態に戻してから試す
    ip = os.path.join(site, 'index.html'); t = open(ip, encoding='utf-8').read()
    t = re.sub(r'const MEKEY=(null|\{[^;]*\});', 'const MEKEY=null;', t, count=1); t = re.sub(r'const MEFILES=\[[^;]*\];', 'const MEFILES=[];', t, count=1)
    open(ip, 'w', encoding='utf-8').write(t); srv = serve(site, 9365)
    shutil.rmtree(work, ignore_errors=True)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
            ctx, pg, errs = await open_page(b, 9365, vp=(360, 760), ready=False)
            ev = pg.evaluate
            await ready(pg)
            # ---------- 1 タブ ----------
            await go_me(pg)
            r = await ev("""(()=>{const t=TABS.find(x=>x.id==='me');const W=document.documentElement.clientWidth,SW=document.documentElement.scrollWidth;
              return {t:t&&t.label,desc:TABDESC.me||'',wn:(w=>[w.v,w.go])(WHATSNEW.find(w=>w.v==='2026-12-08a')||{}),p1:!!$('#meP1'),p2:!!$('#meP2'),btn:!!document.querySelector('[data-act="mecreate"]'),
                W,SW,lead:(document.querySelector('.lead')||{}).textContent||'',home:homeTabOf(MEP),drive:(tab='me',driveProg()===MEP)};})()""")
            chk(r['t'] == '自分専用' and r['desc'] and r['wn'] == ['2026-12-08a', 'tab:me'] and r['home'] == 'me' and r['drive'], f"1 タブ「自分専用」・説明・お知らせ・番組の場所 {r['t']} {r['wn']}")
            chk(r['p1'] and r['p2'] and r['btn'] and r['SW'] <= r['W'], f"1 はじめはパスワードを決める画面（2つの入力・鍵を作る）、360px ではみ出さない {r['SW']}/{r['W']}")
            await ev("go('more');render()"); await asyncio.sleep(0.2)
            chk('自分専用' in await ev("view.textContent"), "1 「もっと」の画面にも出る")
            await go_me(pg)
            # ---------- 2 鍵を作る ----------
            await pg.fill('#meP1', 'short'); await pg.fill('#meP2', 'short'); await pg.click('[data-act="mecreate"]'); await asyncio.sleep(0.3)
            m1 = await ev("$('#meMsg').textContent")
            await pg.fill('#meP1', PASS); await pg.fill('#meP2', PASS + 'x'); await pg.click('[data-act="mecreate"]'); await asyncio.sleep(0.3)
            m2 = await ev("$('#meMsg').textContent")
            chk('10文字' in m1 and 'ちがいます' in m2 and not await ev("!!ME.priv"), f"2 短い・2つがちがうパスワードでは作らない（{m1}／{m2}）")
            await pg.fill('#meP2', PASS); await pg.click('[data-act="mecreate"]')
            await wait(pg, "!!ME.priv&&!!$('#meKey')", 200)
            r = await ev("""(async()=>{const k=$('#meKey')?$('#meKey').value:'';let ex='';try{await crypto.subtle.exportKey('pkcs8',ME.priv);ex='取り出せた';}catch(e){ex='取り出せない';}
              const idb=await meIdb('get');return {k,ls:!!localStorage.getItem('geMe.key'),idb:!!(idb&&idb.priv&&idb.pub===meKeyInfo().pub),ex,p8:localStorage.getItem('geMe.p8'),
                none:view.textContent.includes('まだ教材はありません'),W:document.documentElement.clientWidth,SW:document.documentElement.scrollWidth};})()""")
            chk(r['k'].startswith('GEMYKEY1:') and r['ls'] and r['idb'] and r['ex'] == '取り出せない' and r['p8'] is None, f"2 鍵の情報が出る（{r['k'][:24]}…）・秘密の鍵は取り出せない形で IndexedDB に入る（{r['ex']}）")
            chk(r['none'] and r['SW'] <= r['W'], f"2 鍵の情報を送るカードと「まだ教材はありません」、360px ではみ出さない {r['SW']}/{r['W']}")
            k = mypack.parse_key(r['k'])
            # ---------- 3 教材を入れて開き直す ----------
            units, files = make_bundle(site, r['k'], work)
            await pg.reload(); await ready(pg)
            await wait(pg, "ME.state==='ready'&&ME.units.length===3&&!ME.loading", 200)
            await go_me(pg)
            r = await ev("""(()=>{const ix=AUDIO.index['e:me-0001'];return {n:ME.units.length,ix,wt:!!DATA.wt['e:me-0001'],cats:ME.cats,keybox:!!$('#meKey'),rows:document.querySelectorAll('#meList li.row').length,
              en:($('#meEn')||{}).textContent||'',ls:Object.keys(localStorage).map(k=>localStorage.getItem(k)||'').join('\\n'),mekey:!!MEKEY,files:MEFILES.length,
              W:document.documentElement.clientWidth,SW:document.documentElement.scrollWidth};})()""")
            chk(r['n'] == 3 and r['ix'] and r['ix'][0] == 'me0' and r['wt'] and r['rows'] == 3 and not r['keybox'] and r['mekey'] and r['files'] == len(files), f"3 鍵の入った版で、教材を解いて入れる（教材 {r['n']}・音声 {r['ix']}・時刻・一覧 {r['rows']}）、鍵の情報のカードは出ない")
            chk(NOTE not in r['ls'] and units[0]['en'] not in r['ls'] and r['SW'] <= r['W'], f"3 教材の文は localStorage に書かない・360px ではみ出さない {r['SW']}/{r['W']}")
            r = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));store.settings.kara='on';store.me.pat='jpe';store.me.rep='2';save();
              MEP.rebuild(false);MEP.unitIdx=0;startProg(MEP);const ph=[];let kg=0,dv='';
              for(let i=0;i<120;i++){await W(200);const st=PL.cst||{};if(st.phase&&ph[ph.length-1]!==st.phase)ph.push(st.phase);if(document.querySelector('#meEn .kgc'))kg++;if(ph.includes('もう一度')&&kg>2)break;}
              openDrive();await W(1200);dv=document.getElementById('dvEn').textContent;closeDrive();pausePL();
              const r0=PL.S&&PL.S.recs.find(r=>r.unit&&r.unit.id==='me-0001'),segs=r0?r0.segs.filter(g=>g.clip).map(g=>[g.st.key,+(g.end-g.start).toFixed(2)]):[];
              return {ph,kg,dv,segs,ms:[AUDIO.index['j:me-0001'][3],AUDIO.index['e:me-0001'][3]]};})()""")
            print('   ', r['ph'], r['segs'])
            chk(r['ph'][:3] == ['日本語', '英語で言ってみよう', '英語'] and 'もう一度' in r['ph'] and len(r['segs']) >= 3 and r['segs'][0][0] == 'j:me-0001', f"3 流す：日本語 → 英語で言ってみよう → 英語 → もう一度 {r['ph'][:6]}")
            chk(r['kg'] > 0 and units[0]['en'][:10] in r['dv'], f"3 カラオケ表示の色（{r['kg']}回）・ドライブモードにも英文 {r['dv'][:40]}")
            # ---------- 4 ロック・パスワード ----------
            await ev("void ACT.melock()"); await asyncio.sleep(0.3); await pg.click('#netDlg [data-net="ok"]'); await asyncio.sleep(0.5)
            r = await ev("""(async()=>{const idb=await meIdb('get').catch(()=>null);return {priv:!!ME.priv,ix:!!AUDIO.index['e:me-0001'],wt:!!DATA.wt['e:me-0001'],n:ME.units.length,idb:!!idb,form:!!$('#meP1')&&!$('#meP2'),
              bufs:Object.keys(ME.bufs).length,mep:MEP.units.length};})()""")
            chk(not r['priv'] and not r['ix'] and not r['wt'] and r['n'] == 0 and not r['idb'] and r['form'] and r['bufs'] == 0 and r['mep'] == 0, f"4 ロックすると、教材・音声・時刻・端末の鍵が消え、パスワードを聞く画面に {r}")
            await pg.fill('#meP1', PASS + 'zz'); await pg.click('[data-act="meunlock"]'); await asyncio.sleep(1.5)
            m3 = await ev("$('#meMsg').textContent")
            await pg.fill('#meP1', PASS); await pg.click('[data-act="meunlock"]')
            got = await wait(pg, "!!ME.priv&&ME.units.length===3&&!ME.loading", 200)
            chk('ちがいます' in m3 and got, f"4 ちがうパスワードでは開かない（{m3}）・正しいパスワードで開く（保存してあるファイルから）")
            await ctx.close()
            # ---------- 5 ほかの端末 ----------
            ctx2, pg2, errs2 = await open_page(b, 9365, vp=(390, 844), ready=False)
            await ready(pg2); await go_me(pg2)
            r = await pg2.evaluate("({p1:!!$('#meP1'),p2:!!$('#meP2'),un:!!document.querySelector('[data-act=\"meunlock\"]'),cr:!!document.querySelector('[data-act=\"mecreate\"]')})")
            chk(r['p1'] and not r['p2'] and r['un'] and not r['cr'], f"5 ほかの端末では、パスワードを聞く画面（鍵を作る画面ではない） {r}")
            await pg2.evaluate("netQuiet=()=>false")
            await pg2.fill('#meP1', PASS); await pg2.click('[data-act="meunlock"]')
            await wait(pg2, "!!ME.priv&&!ME.loading&&ME.need>0", 200); await asyncio.sleep(0.3)
            r = await pg2.evaluate("({need:ME.need,btn:!!document.querySelector('[data-act=\"meload\"]'),txt:(document.querySelector('[data-act=\"meload\"]')||{}).textContent||'',n:ME.units.length})")
            await pg2.click('[data-act="meload"]'); got = await wait(pg2, "ME.units.length===3&&!ME.loading&&ME.need===0", 200)
            chk(r['btn'] and r['need'] > 0 and r['n'] == 0 and got, f"5 通信をたずねる設定では「{r['txt']}」のボタン → 押すと読み込んで開く")
            r = await pg2.evaluate("""(async()=>{const f=MEFILES[0];const b=new Uint8Array(await (await fetch(f.file)).arrayBuffer());b[b.length-5]^=1;
              let m='';try{await meOpen({file:'x.bin'},b.buffer);m='開いた';}catch(e){m=e.message;}return m;})()""")
            chk('開けません' in r, f"5 こわれたファイルは開かない（{r}）")
            # ---------- 6 鍵を作り直す ----------
            await pg2.evaluate("void ACT.meredo()"); await asyncio.sleep(0.3); await pg2.click('#netDlg [data-net="ok"]'); await asyncio.sleep(0.4)
            t = await pg2.evaluate("view.textContent")
            await pg2.fill('#meP1', PASS + ' new'); await pg2.fill('#meP2', PASS + ' new'); await pg2.click('[data-act="mecreate"]')
            await wait(pg2, "!!ME.priv&&!ME.loading&&!!$('#meKey')", 200); await asyncio.sleep(0.5)
            r = await pg2.evaluate("({k:$('#meKey').value,err:ME.err,n:ME.units.length})")
            chk('鍵を作り直す' in t and r['k'].startswith('GEMYKEY1:') and mypack.parse_key(r['k'])['pub'] != k['pub'] and '開けません' in r['err'] and r['n'] == 0,
                f"6 作り直すと新しい鍵の情報が出て、前の鍵の教材は開けない（{r['err']}）")
            e = real_errors(errs) + real_errors(errs2)
            chk(not e, f"ページのエラー {e[:3]}")
            await ctx2.close(); await b.close()
    finally:
        srv.terminate()
    print(f'==== OK {len(ok)} ／ NG {len(ng)}')
    return not ng

if __name__ == '__main__':
    sys.exit(0 if asyncio.run(features(sys.argv[1] if len(sys.argv) > 1 else None)) else 1)
