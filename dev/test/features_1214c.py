"""2026-12-14c（単語の意味を1枚で全部・「あとで聞く」）を、ヘッドレスのブラウザで確かめる
  python3 dev/test/features_1214c.py [index.html]
1 辞書：意味を全部（meeting は5つ）・似た語と反対の語（WordNet）・空白のある見出し（meeting house）
2 意味の箱：意味 → 熟語 → 似た語 → 例文 → 教材 の順・上の札で飛ぶ・かたまり（staff meeting／staff meetings）・「←」で戻る・似た語を押して引く
3 ふだんの画面：開いているあいだ再生を止め、閉じたら続きから。ドライブモードでは止めない
4 教材：ふだんは押すとその種類の文から流す（CX）・例文の ▶。ドライブモードでは押すと「あとで聞く」へ（10文まで）
5 あとで聞く：ドライブモードの「☆ あとで聞く」でいまの文を入れる／もう一度で外す（音）・ドライブモードで語を押すと入る（設定で止まる）
6 イヤホンの「前へ」：いまの文を入れて、「もう一度」もそのまま（設定で止まる）
7 「覚えた」で卒業・取り消すと戻る。あとで聞くだけを流す（LATER）・「次へ」（覚えた）でアプリの項目でない文も卒業
8 同じ語を3回調べたら入る・一覧（流す・コピー・✕）・ホームの「今日やること」
9 起動：辞書を保存してあれば裏で読みこむ。まだなら（回線がわからないとき）ホームで1日1回たずねる
10 お知らせ・360px（意味の箱・一覧・ドライブモード）・横向き・ページのエラー"""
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
# イヤホンのボタン（mediaSession）を、テストから押せるようにする
MSH = """(()=>{try{const ms=navigator.mediaSession;if(!ms)return;const o=ms.setActionHandler.bind(ms);window.__msh={};ms.setActionHandler=(a,f)=>{window.__msh[a]=f;try{o(a,f);}catch(e){}};}catch(e){}})()"""
POS = """((sel,word)=>{const box=document.querySelector(sel);if(!box)return null;
  const sp=[...box.querySelectorAll('span[data-i]')].find(s=>s.textContent.replace(/[^A-Za-z']/g,'').toLowerCase()===word);
  if(!sp)return null;const r=sp.getBoundingClientRect();return r.width?{x:r.left+r.width/2,y:r.top+r.height/2}:null;})"""
async def features(index):
    index = index or os.path.join(REPO, 'index.html')
    site = site_for(index); srv = serve(site, 9384)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
            ctx, pg, errs = await open_page(b, 9384, vp=(360, 760), ready=False)
            await ctx.add_init_script(MSH)
            try: await ctx.grant_permissions(['clipboard-read', 'clipboard-write'], origin='http://127.0.0.1:9384')
            except Exception: pass
            ev = pg.evaluate
            await pg.reload(); await wait(pg, "typeof A!=='undefined'&&A.ready", 480, 0.5)
            await ev("A.saveStop=true;document.querySelectorAll('dialog[open]').forEach(d=>d.close())")
            await ev("window.__beep=[];const ob=ltBeep;window.ltBeep=k=>{window.__beep.push(k);}")
            await ev("wdLoad(true)"); await wait(pg, "!!WD.map", 240)
            # ---------- 1 ----------
            r = await ev("""(()=>{const e=wdEntry('meeting'),g=wdEntry('good'),m=wdEntry('meeting house');
              return {n:e.g.reduce((a,x)=>a+x.s.length,0),syn:e.syn,ant:g.ant,mh:!!m,mhs:m?m.g[0].s[0]:''};})()""")
            chk(r['n'] >= 5 and 'get together' in r['syn'] and 'bad' in r['ant'] and r['mh'], f"1 辞書：meeting の意味 {r['n']}・似た語 {r['syn'][:3]}・good の反対 {r['ant']}・meeting house {r['mhs'][:20]}")
            # ---------- 2 ----------
            await ev("wdShow('meeting',{text:'We have a staff meeting every Monday.',pos:17})"); await asyncio.sleep(0.4)
            r = await ev("""(()=>{const d=$('#wdDlg');return {open:d.open,secs:[...d.querySelectorAll('.wdsec')].map(x=>x.id),nav:[...d.querySelectorAll('.wdnav button')].map(x=>x.textContent),
              ch:(d.querySelector('.wdchunk b')||{}).textContent||'',idi:d.querySelectorAll('#wdsI li').length,ex:d.querySelectorAll('#wdsE .wdx').length,mk:[...d.querySelectorAll('.wdmk button')].map(x=>x.textContent)};})()""")
            ch2 = await ev("wdChunk({text:'Two staff meetings were held.',pos:6},'staff')")
            chk(r['open'] and r['secs'] == ['wdsM', 'wdsI', 'wdsS', 'wdsE', 'wdsK'] and r['nav'] == ['意味', '熟語', '似た語', '例文', '教材'] and r['ch'] == 'staff meeting'
                and ch2 == 'staff meeting' and r['idi'] >= 3 and 1 <= r['ex'] <= 3 and r['mk'],
                f"2 順番 {r['secs']}・札 {r['nav']}・かたまり「{r['ch']}」／複数形 {ch2}・熟語 {r['idi']}・例文 {r['ex']}・教材 {r['mk'][:3]}")
            await ev("$('#wdDlg [data-wact=\"jump\"][data-to=\"wdsK\"]').click()"); await asyncio.sleep(0.8)
            jp = await ev("(()=>{const d=$('#wdDlg'),k=$('#wdsK').getBoundingClientRect(),t=d.getBoundingClientRect();return d.scrollTop+d.clientHeight>=d.scrollHeight-2&&d.scrollTop>0?0:Math.round(k.top-t.top);})()")
            await ev("$('#wdDlg .wdchunk').click()"); await asyncio.sleep(0.3)
            r = await ev("({w:$('#wdDlg .wdw').textContent,back:($('#wdDlg .wdback')||{}).textContent||'',t:$('#wdsM').textContent})")
            await ev("$('#wdDlg .wdback').click()"); await asyncio.sleep(0.3)
            r2 = await ev("({w:$('#wdDlg .wdw').textContent,back:!!$('#wdDlg .wdback')})")
            await ev("$('#wdDlg .wdchip').click()"); await asyncio.sleep(0.3)
            r3 = await ev("({w:$('#wdDlg .wdw').textContent,back:($('#wdDlg .wdback')||{}).textContent||''})")
            chk(0 <= jp <= 80 and r['w'] == 'staff meeting' and 'meeting' in r['back'] and '会議' in r['t'] and r2['w'] == 'meeting' and not r2['back']
                and r3['w'] != 'meeting' and 'meeting' in r3['back'],
                f"2 札で飛ぶ（上から {jp}px）・かたまりを押す → {r['w']}（{r['back']}）・戻る → {r2['w']}・似た語 → {r3['w']}")
            await ev("$('#wdDlg').close()")
            # ---------- 3 ----------
            await ev("(()=>{go('word');render();const P=LT4,i=P.units.findIndex(u=>u.en==='staff meeting');P.unitIdx=Math.max(0,i);startProg(P);})()")
            await wait(pg, "PL.playing", 80); await asyncio.sleep(1.0)
            sel = await ev("(()=>{const b=[...document.querySelectorAll('.board-en')].find(x=>x.offsetParent&&/staff meeting/i.test(x.textContent));return b?'#'+b.id:null;})()")
            pos = await ev(POS + f"('{sel}','meeting')") if sel else None
            if pos: await pg.mouse.click(pos['x'], pos['y']); await asyncio.sleep(0.6)
            a3 = await ev("({open:$('#wdDlg').open,pl:PL.playing,res:WD.resume,ch:($('#wdDlg .wdchunk b')||{}).textContent||'',lt:($('#wdDlg .wdlt small')||{}).textContent||''})")
            await ev("$('#wdDlg').close()"); await asyncio.sleep(0.6)
            b3 = await ev("({pl:PL.playing,p:PL.prog&&PL.prog.name})")
            chk(bool(pos) and a3['open'] and not a3['pl'] and a3['ch'] == 'staff meeting' and a3['lt'] == 'staff meeting' and b3['pl'] and b3['p'] == 'LT4',
                f"3 ふだん：開くと止まる {a3}・閉じると続きから {b3}")
            await ev("openDrive()"); await asyncio.sleep(1.0)
            await ev("store.later.auto=false;store.dict.cnt={}")
            pos = await ev(POS + "('#dvEn','meeting')")
            if pos: await pg.mouse.click(pos['x'], pos['y']); await asyncio.sleep(0.6)
            a4 = await ev("({open:$('#wdDlg').open,pl:PL.playing,n:store.later.items.length})")
            chk(bool(pos) and a4['open'] and a4['pl'] and a4['n'] == 0, f"3 ドライブモード：止めない {a4}・設定オフなら入らない")
            # ---------- 4 ----------
            await ev("window.__beep.length=0;$('#wdDlg .wdmk button').click()"); await asyncio.sleep(0.4)
            a5 = await ev("({n:store.later.items.length,beep:window.__beep.slice(),note:($('#wdsK .hint')||{}).textContent||'',open:$('#wdDlg').open})")
            await ev("$('#wdDlg').close();closeDrive()"); await asyncio.sleep(0.4)
            await ev("store.later.items=[];save();wdShow('meeting')"); await asyncio.sleep(0.4)
            g4 = await ev("$('#wdDlg .wdmk button span').textContent")
            await ev("$('#wdDlg .wdmk button').click()"); await asyncio.sleep(0.8)
            b5 = await ev("({open:$('#wdDlg').open,p:PL.prog&&PL.prog.name,u:CX.units.length,src:(CX.units[0]||{}).src||''})")
            chk(1 <= a5['n'] <= 10 and a5['beep'] == ['add'] and 'あとで聞く' in a5['note'] and a5['open'] and not b5['open'] and b5['p'] == 'CX' and b5['u'] >= 1 and b5['src'].startswith(g4),
                f"4 ドライブモードで教材 → あとで聞く {a5['n']}文（{a5['note']}）・ふだん → その種類から流す {b5}")
            await ev("pausePL();wdShow('meeting')"); await asyncio.sleep(0.3)
            await ev("$('#wdDlg [data-wact=\"ex\"]').click()"); await asyncio.sleep(0.5)
            e4 = await ev("({p:PL.prog&&PL.prog.name,res:WD.resume})"); await ev("pausePL();$('#wdDlg').close()")
            chk(e4['p'] == 'one' and not e4['res'], f"4 例文の ▶ {e4}")
            # ---------- 5 ----------
            await ev("store.later.items=[];store.later.auto=true;store.dict.cnt={};save();(()=>{const P=LT4,i=P.units.findIndex(u=>u.en==='staff meeting');P.unitIdx=Math.max(0,i);startProg(P);})()")
            await wait(pg, "PL.playing", 80); await asyncio.sleep(0.8); await ev("openDrive()"); await asyncio.sleep(0.6)
            await ev("window.__beep.length=0;$('#dvLater').click()"); await asyncio.sleep(0.3)
            d1 = await ev("({n:store.later.items.length,it:store.later.items[0]||null,on:$('#dvLater').classList.contains('on'),tx:$('#dvLater').textContent})")
            await ev("$('#dvLater').click()"); await asyncio.sleep(0.3)
            d2 = await ev("({n:store.later.items.length,on:$('#dvLater').classList.contains('on'),beep:window.__beep.slice()})")
            pos = await ev(POS + "('#dvEn','meeting')")
            if pos: await pg.mouse.click(pos['x'], pos['y']); await asyncio.sleep(0.6)
            d3 = await ev("({n:store.later.items.length,w:(store.later.items[0]||{}).w||'',star:($('#wdDlg .wdlt')||{}).className||''})")
            await ev("$('#wdDlg').close()")
            it = d1['it'] or {}
            chk(d1['n'] == 1 and it.get('en') == 'staff meeting' and it.get('ek', '').endswith(it.get('id', '')) and it.get('jk') and d1['on'] and 'あとで聞くに入っています' in d1['tx']
                and d2['n'] == 0 and not d2['on'] and d2['beep'] == ['add', 'del'] and d3['n'] == 1 and d3['w'] == 'meeting' and 'on' in d3['star'],
                f"5 ドライブモードのボタン：入れる {d1['n']}（{it.get('en')}・{it.get('ek')}/{it.get('jk')}）→ 外す {d2}・語を押すと入る {d3}")
            # ---------- 6 ----------
            await ev("store.later.items=[];save();window.__beep.length=0")
            await asyncio.sleep(0.4)
            e6 = await ev("""(()=>{const u=PL.S&&PL.S.recs[PL.ri]&&PL.S.recs[PL.ri].unit,id=u&&u.id,a0=(store.srs[id]||{}).a||0;window.__msh.previoustrack();
              return {has:typeof window.__msh.previoustrack==='function',n:store.later.items.length,id,a:(store.srs[id]||{}).a||0,a0,beep:window.__beep.slice()};})()""")
            await asyncio.sleep(0.4)
            await ev("store.later.ear=false;store.later.items=[]")
            f6 = await ev("(()=>{window.__msh.previoustrack();return store.later.items.length;})()")
            await ev("store.later.ear=true")
            chk(e6['has'] and e6['n'] == 1 and e6['beep'] == ['add'] and e6['a'] >= e6['a0'] + 1 and f6 == 0,
                f"6 イヤホンの「前へ」：入る {e6['n']}・「もう一度」もそのまま（苦手 {e6['a0']} → {e6['a']}）・設定オフ {f6}")
            await ev("closeDrive();pausePL()"); await asyncio.sleep(0.3)
            # ---------- 7 ----------
            r7 = await ev("""(()=>{const p=DS.base.phrases.find(x=>AUDIO.index['e:'+x.id]&&AUDIO.index['j:'+x.id]);store.later.items=[];
              ltAdd({id:p.id,en:p.en,ja:p.ja,ek:'e:'+p.id,jk:'j:'+p.id});const n1=store.later.items.length;
              const prev=store.srs[p.id]?Object.assign({},store.srs[p.id]):null;srsUpdate(p.id,'ok');noteOk(p.id,prev,!prev);const n2=store.later.items.length;
              undoOk(store.okLog[0].t);const n3=store.later.items.length;return {n1,n2,n3};})()""")
            r7b = await ev("""(()=>{const d=DS.base.dialogs[0],k=d.id+'-0';ltAdd({id:k,en:d.lines[0].en,ja:d.lines[0].ja,ek:cxKey(k),jk:'j:'+k});
              store.settings.btnLearn=true;ltPlay(k);const u=LATER.units[LATER.unitIdx];return {p:PL.prog&&PL.prog.name,n:LATER.units.length,lid:u&&u.lid,id:u&&u.id};})()""")
            await wait(pg, "PL.playing", 80); await asyncio.sleep(0.6)
            await ev("BTN.t=0;btnLearn(1)"); await asyncio.sleep(0.3)
            r7c = await ev("store.later.items.map(x=>x.id)")
            await ev("pausePL()")
            chk(r7['n1'] == 1 and r7['n2'] == 0 and r7['n3'] == 1 and r7b['p'] == 'LATER' and r7b['n'] == 2 and r7b['id'] is None and r7b['lid'] not in r7c and len(r7c) == 1,
                f"7 覚えたで卒業 {r7}・あとで聞くだけ流す {r7b}・「次へ」で卒業 → 残り {r7c}")
            # ---------- 8 ----------
            await ev("store.later.items=[];store.dict.cnt={};save()")
            for _ in range(3):
                await ev("wdShow('vacation')"); await asyncio.sleep(0.2); await ev("$('#wdDlg').close()"); await asyncio.sleep(0.1)
            r8 = await ev("store.later.items.map(x=>[x.en,x.src])")
            await ev("go('home');render();scrollTo(0,0)"); await asyncio.sleep(0.5)
            h8 = await ev("({n:($('#ltHomeN')||{}).textContent||'',b:[...document.querySelectorAll('#todoCard [data-act=\"ltplay\"],#todoCard [data-act=\"ltopen\"]')].map(x=>x.dataset.act)})")
            await ev("$('#todoCard [data-act=\"ltopen\"]').click()"); await asyncio.sleep(0.4)
            l8 = await ev("({open:$('#ltDlg').open,rows:document.querySelectorAll('#ltDlg .ltlist li').length})")
            await ev("$('#ltDlg [data-lact=\"copy\"]').click()"); await asyncio.sleep(0.4)
            try: cp = await ev("navigator.clipboard.readText()")
            except Exception: cp = ''
            await ev("$('#ltDlg [data-lact=\"del\"]').click()"); await asyncio.sleep(0.3)
            d8 = await ev("({n:store.later.items.length,rows:document.querySelectorAll('#ltDlg .ltlist li').length})")
            chk(r8 == [['vacation', '3回']] and h8['n'] == '1' and h8['b'] == ['ltplay', 'ltopen'] and l8['open'] and l8['rows'] == 1 and 'vacation' in cp and d8['n'] == 0 and d8['rows'] == 0,
                f"8 3回調べたら {r8}・ホーム {h8}・一覧 {l8}・コピー {bool(cp)}・✕ {d8}")
            await ev("$('#ltDlg').close()")
            # ---------- 10（360px） ----------
            await ev("ltAdd({id:'w-6387',en:'staff meeting',ja:'職場の会議、スタッフ会議',ek:'e:w-6387',jk:'j:w-6387'},{w:'meeting'});ltOpen()"); await asyncio.sleep(0.4)
            wl = await ev(WRAP.replace('view.querySelectorAll', "document.querySelector('#ltDlg').querySelectorAll") if 'view.querySelectorAll' in WRAP else WRAP)
            dl = await ev("(()=>{const s=$('#ltDlg .sheet');return {SW:document.documentElement.scrollWidth,ow:s.scrollWidth>s.clientWidth+1};})()")
            await ev("$('#ltDlg').close();wdShow('meeting',{text:'We have a staff meeting every Monday.',pos:17})"); await asyncio.sleep(0.4)
            ww = await ev(WRAP.replace('view.querySelectorAll', "document.querySelector('#wdDlg').querySelectorAll") if 'view.querySelectorAll' in WRAP else WRAP)
            dw = await ev("(()=>{const s=$('#wdDlg .sheet');return {SW:document.documentElement.scrollWidth,ow:s.scrollWidth>s.clientWidth+1};})()")
            await ev("$('#wdDlg').close();openDrive()"); await asyncio.sleep(0.6)
            dv = await ev("(()=>{const b=$('#dvLater').getBoundingClientRect(),c=[...document.querySelectorAll('.dv-ctrl button')].map(x=>x.getBoundingClientRect());return {w:Math.round(b.width),right:Math.round(b.right),W:innerWidth,below:c.slice(1).every(r=>r.top>=b.bottom-1)};})()")
            await pg.set_viewport_size({'width': 760, 'height': 360}); await asyncio.sleep(0.6)
            lv = await ev("(()=>{const r=[...document.querySelectorAll('.dv-ctrl button')].map(x=>x.getBoundingClientRect());return {col:r.every(x=>Math.abs((x.left+x.width/2)-(r[0].left+r[0].width/2))<4),bottom:Math.round(Math.max(...r.map(x=>x.bottom))),H:innerHeight};})()")
            await ev("closeDrive()"); await pg.set_viewport_size({'width': 360, 'height': 760}); await asyncio.sleep(0.3)
            chk(not wl['bad'] and not dl['ow'] and dl['SW'] <= 360 and not ww['bad'] and not dw['ow'] and dw['SW'] <= 360 and dv['right'] <= dv['W'] and dv['below'] and lv['col'] and lv['bottom'] <= lv['H'],
                f"10 360px：一覧 {dl}・{wl['bad'][:2]}／意味の箱 {dw}・{ww['bad'][:2]}／ドライブモード {dv}／横向き {lv}")
            # ---------- 9 ----------
            await pg.reload(); await wait(pg, "typeof A!=='undefined'&&A.ready", 480, 0.5); await ev("A.saveStop=true")
            pre = await wait(pg, "!!WD.map", 120, 0.25)
            chk(pre, f"9 保存してあれば、押す前に裏で読みこむ {pre}")
            await ev("""(async()=>{const c=await wdCache();for(const k of await c.keys())if(/dict-ej-/.test(k.url))await c.delete(k);WD.map=null;store.dict.saved='';save();})()"""); await asyncio.sleep(0.5)
            await pg.reload(); await wait(pg, "typeof A!=='undefined'&&A.ready", 480, 0.5); await ev("A.saveStop=true")
            auto = await wait(pg, "!!WD.map&&store.dict.saved===DICTF.file", 160, 0.25)
            chk(auto, f"9 まだなら：「たずねずに読み込む」のときは、だまって保存 {auto}")
            # 回線がわからない端末（iPhone など）：ホームで1日1回たずねる（テストの「たずねずに」の印なしで開く）
            ctx2, pg2, errs2 = await open_page(b, 9384, vp=(360, 760), ready=False, net=None)
            await wait(pg2, "typeof A!=='undefined'&&A.ready", 480, 0.5)
            await pg2.evaluate("A.saveStop=true;store.net.ask='ask';document.querySelectorAll('dialog[open]').forEach(d=>d.close('later'));go('home');render()")
            bar = await wait(pg2, "(document.querySelectorAll('dialog[open]').forEach(d=>d.close('later')),tab!=='home'&&(go('home'),render()),!!document.getElementById('dictBar'))", 160, 0.25)
            t9 = await pg2.evaluate("(document.getElementById('dictBar')||{}).textContent||''"); ask = await pg2.evaluate("store.dict.ask===dayKey()")
            if bar: await pg2.evaluate("document.querySelector('#dictBar [data-d=\"0\"]').click()")
            await pg2.reload(); await wait(pg2, "typeof A!=='undefined'&&A.ready", 480, 0.5)
            await pg2.evaluate("A.saveStop=true;document.querySelectorAll('dialog[open]').forEach(d=>d.close('later'));go('home');render()")
            bar2 = await wait(pg2, "(document.querySelectorAll('dialog[open]').forEach(d=>d.close('later')),tab!=='home'&&(go('home'),render()),!!document.getElementById('dictBar'))", 100, 0.25)
            await ctx2.close()
            chk(bar and '英和辞書' in t9 and ask and not bar2, f"9 回線がわからないときは、ホームで1日1回たずねる：{bar}・「{t9[:30]}…」・2回目 {bar2}")
            # ---------- 10 ----------
            w10 = await ev("WHATSNEW.slice(0,2).map(e=>[e.v,e.t,e.go])")
            await ev("wnGo('act:ltopen')"); await asyncio.sleep(0.3); lo = await ev("$('#ltDlg').open"); await ev("$('#ltDlg').close()")
            chk(w10[0][0] == w10[1][0] and w10[0][2] == 'act:ltopen' and lo, f"10 お知らせ {w10}・開く {lo}")
            e = real_errors(errs); chk(not e, f"10 ページのエラー {e[:3]}")
            await b.close()
    finally:
        srv.terminate()
    print(f'==== OK {len(ok)} ／ NG {len(ng)}')
    return not ng

if __name__ == '__main__':
    sys.exit(0 if asyncio.run(features(sys.argv[1] if len(sys.argv) > 1 else None)) else 1)
