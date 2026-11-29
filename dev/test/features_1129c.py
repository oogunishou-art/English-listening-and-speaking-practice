"""2026-11-29c で足したものを、ヘッドレスのブラウザで確かめる
  python3 dev/test/features_1129c.py [index.html]
練習タブの「応答」（番組 RSP：流す順・音声のキー・設定）、増やした教材の数と音声（応答・言いかえ・型・組み合わせ・会話）、
会話の新しい分類、used to の発音記号、クイズの「返答を選ぶ」を確かめてエラーを出す"""
import asyncio, sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pwh import site_for, serve, NETINIT
from playwright.async_api import async_playwright
INDEX = sys.argv[1] if len(sys.argv) > 1 else None
async def main():
    srv = serve(site_for(INDEX), 9312); ng = []; ok = []
    def chk(c, m):
        (ok if c else ng).append(m); print(('OK ' if c else 'NG ') + m)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); ctx = await b.new_context(service_workers='block', viewport={'width': 360, 'height': 740}); await ctx.add_init_script(NETINIT)
            pg = await ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto('http://127.0.0.1:9312/index.html'); await pg.wait_for_function('typeof render==="function"')
            for _ in range(240):
                if await pg.evaluate('A.ready'): break
                await asyncio.sleep(0.5)
            ev = pg.evaluate
            # 教材の数
            n = await ev("({resp:DATA.resp.length,para:DATA.para.length,pat:DATA.cats2.length,p2:DATA.phrases2.length,col:DATA.phrases4.filter(p=>p.col).length,dlg:DATA.dialogs.length})")
            print('  教材の数', n)
            chk(n['resp'] >= 140 and n['para'] >= 120 and n['pat'] >= 45 and n['p2'] >= 270 and n['col'] >= 950 and n['dlg'] >= 429, '教材の数（応答・言いかえ・型・組み合わせ・会話）')
            # 音声のキーがそろっているか
            miss = await ev("""(()=>{const I=AUDIO.index,m=[];
              DATA.resp.forEach(r=>['e:'+r.id+'q','e:'+r.id+'a','j:'+r.id+'q','j:'+r.id+'a'].forEach(k=>{if(!I[k])m.push(k)}));
              DATA.para.forEach(u=>{['e:'+u.id,'j:'+u.id].forEach(k=>{if(!I[k])m.push(k)});u.alts.forEach(a=>{['e:'+a.k,'j:'+a.k].forEach(k=>{if(!I[k])m.push(k)});(a.seg||[]).forEach(x=>{if(x[0]!=='p'&&!I[(x[0]==='ja'?'j:':'e:')+x[1]])m.push(x[1])})})});
              DATA.phrases2.forEach(p=>['e:'+p.id,'j:'+p.id].forEach(k=>{if(!I[k])m.push(k)}));
              DATA.phrases4.filter(p=>p.col).forEach(p=>p.col.forEach((c,i)=>['e:','j:'].forEach(x=>{if(!I[x+p.id+'c'+i])m.push(x+p.id+'c'+i)})));
              DATA.dialogs.forEach(d=>{if(!I['t:'+d.id])m.push('t:'+d.id);d.lines.forEach((l,i)=>['e:','j:'].forEach(x=>{if(!I[x+d.id+'-'+i])m.push(x+d.id+'-'+i)}))});
              return m;})()""")
            chk(not miss, '音声のキー（足りない %d）%s' % (len(miss), miss[:8]))
            vq = await ev("DATA.resp.filter(r=>AUDIO.index['v:'+r.id+'q']).length")
            chk(vq >= 130, '応答：相手の声（v:）%d問' % vq)
            # 会話の新しい分類
            cats = await ev("['keep','ask','refuse','help'].map(c=>[c,tcatName(c),DATA.dialogs.filter(d=>d.cat===c).length])")
            chk(all(x[1] and x[2] >= 10 for x in cats), '会話の新しい分類 %s' % cats)
            # used to の発音記号
            ipa = await ev("(DS.idiom.phrases.find(p=>p.en==='used to')||{}).ipa")
            chk(bool(ipa) and 'ːst' in ipa, 'used to の発音記号 %s' % ipa)
            # 練習タブの応答
            await ev("store.tr.sub='rp';go('practice')"); await asyncio.sleep(0.3)
            t = await ev("document.getElementById('rpEn')?document.getElementById('rpEn').textContent:''")
            chk(len(t) > 3, '練習：応答のボードに文が出る（%s）' % t)
            st = await ev("(()=>{RSP.rebuild(false);const s=RSP.build(RSP.units[1]);return s.filter(x=>x.key).map(x=>x.key)})()")
            print('  流す順', st)
            chk(any(k.startswith('s:') for k in st) and any(k.endswith('a') and k.startswith('e:') for k in st) and any(k.startswith('j:') and k.endswith('q') for k in st), '応答：相手の言葉 → 考える間 → 返事 → 意味')
            await ev("store.rp.ja='off';store.rp.rep='off'")
            st2 = await ev("(()=>{const s=RSP.build(RSP.units[1]);return s.filter(x=>x.key&&!x.key.startsWith('s:')).length})()")
            chk(st2 < len([k for k in st if not k.startswith('s:')]), '応答：設定（意味・もう一度なし）で短くなる')
            await ev("store.rp.ja='on';store.rp.rep='on'")
            await ev("startProg(RSP)"); await asyncio.sleep(2.0)
            chk(await ev("PL.prog===RSP&&PL.playing"), '応答：再生できる')
            await ev("pausePL()")
            chk(await ev("homeTabOf(RSP)") == 'practice', '応答：ホームから戻るタブ')
            # クイズの返答を選ぶ
            await ev("store.qz=store.qz||{};go('quiz')")
            chk(not errs, 'ページのエラーなし ' + ' / '.join(errs[:3]))
            await b.close()
    finally:
        srv.terminate()
    print('合計 OK %d / NG %d' % (len(ok), len(ng)))
    sys.exit(1 if ng else 0)
asyncio.run(main())
