"""2026-12-28e（設定を画面の上のほうへ）を、ヘッドレスのブラウザで確かめる
  python3 dev/test/features_1228e.py [index.html]
1 セット練習：設定は開閉式の箱（data-fold="s:WS"）で、カード・ボード・一覧より上。360px で y が 400 より上
2 セット練習の設定の中身：1セットの長さ・セットのあと・1日の目標・新しいものの量・通勤コース・仕上げ・発音記号・まねして言う がそろう。説明は「説明を読む」にまとまる
3 設定を押すと変わる（5分）・開いた箱は開いたまま・開閉を覚える
4 いまのセット・セットの記録は開閉式。id（wsList・wsHist・wsChart）は残り、wsRefresh・wsMark が動く
5 閉じたときのページの高さが短い・360px ではみ出さない・ボタンの字が1文字で折り返さない
6 モチベーション・自然な会話・長めのリスニング：設定がスクリプト（全文）より上（モチベーションは BGM の箱よりも上）
7 一覧から1つ押すと、そこから流れる（セット練習）
8 お知らせ・版・ページのエラー"""
import asyncio, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
from pwh import site_for, serve, open_page, real_errors
from playwright.async_api import async_playwright
ng = []; ok = []
def chk(c, m):
    (ok if c else ng).append(m); print(('OK ' if c else 'NG ') + m)
LONE = """const lone=el=>{const R=document.createRange(),tw=document.createTreeWalker(el,NodeFilter.SHOW_TEXT),tops=[];while(tw.nextNode()){const n=tw.currentNode;for(let i=0;i<n.length;i++){if(!n.data[i].trim())continue;R.setStart(n,i);R.setEnd(n,i+1);const r=R.getClientRects()[0];if(r&&r.width)tops.push(Math.round(r.top));}}
  if(!tops.length)return false;const rows=[...new Set(tops)].sort((a,b)=>a-b),last=rows[rows.length-1];return rows.length>1&&tops.filter(t=>Math.abs(t-last)<3).length===1;};"""
async def features(index):
    index = index or os.path.join(REPO, 'index.html')
    site = site_for(index); srv = serve(site, 9410)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
            ctx, pg, errs = await open_page(b, 9410, vp=(360, 760), ready=False)
            ev = pg.evaluate
            for _ in range(480):
                if await ev("typeof A!=='undefined'&&A.ready&&typeof DS!=='undefined'&&!!DS.base"): break
                await asyncio.sleep(0.5)
            await ev("A.saveStop=true;delete store.fold['s:WS'];delete store.fold['l:ws'];delete store.fold['l:wsrec']")
            # ---------- 1 ----------
            r1 = await ev("""(()=>{go('ws');render();const v=document.getElementById('view'),d=v.querySelector('details.setp[data-fold="s:WS"]');if(!d)return {};
              const card=document.getElementById('wsCard'),bd=v.querySelector('.board'),ls=document.getElementById('wsList');
              const pos=(a,c)=>!!(a&&c)&&!!(a.compareDocumentPosition(c)&Node.DOCUMENT_POSITION_FOLLOWING);
              const vt=v.getBoundingClientRect().top+scrollY;
              return {box:true,open:d.open,beforeCard:pos(d,card),beforeBoard:pos(d,bd),beforeList:pos(d,ls),y:Math.round(d.getBoundingClientRect().top+scrollY-vt),
                old:[...v.querySelectorAll(':scope>p.label')].filter(x=>x.textContent.trim()==='設定').length};})()""")
            chk(r1.get('box') and not r1.get('open') and r1.get('beforeCard') and r1.get('beforeBoard') and r1.get('beforeList') and r1.get('y', 9999) < 400 and r1.get('old') == 0,
                f"1 セット練習の設定の箱 {r1}")
            # ---------- 2 ----------
            r2 = await ev("""(()=>{const d=document.querySelector('details.setp[data-fold="s:WS"]');const t=d.textContent;
              const need=['1セットの長さ','セットのあと','1日の目標','新しいものの量','通勤コースの時間','仕上げ','テーマのあるセット','発音記号','文の強弱','まねして言う','まねする間'];
              const help=d.querySelector('details.sethelp');
              return {miss:need.filter(x=>!t.includes(x)),acts:[...new Set([...d.querySelectorAll('[data-act]')].map(x=>x.dataset.act))],help:!!help,
                loose:[...d.querySelectorAll('.setb>p.hint')].length,sps:(d.querySelector(':scope>summary .sps')||{}).textContent||''};})()""")
            chk(not r2['miss'] and 'wsset' in r2['acts'] and 'wsfin' in r2['acts'] and r2['help'] and r2['loose'] == 0 and r2['sps'],
                f"2 設定の中身 足りない {r2['miss']}・ボタン {r2['acts'][:8]}・説明を読む {r2['help']}・外に出た説明 {r2['loose']}・まとめ「{r2['sps'][:40]}」")
            # ---------- 3 ----------
            await pg.click('details.setp[data-fold="s:WS"]>summary')
            await asyncio.sleep(0.3)
            await pg.click('details.setp[data-fold="s:WS"] .setrow:has-text("1セットの長さ") button:text-is("5分")')
            await asyncio.sleep(0.4)
            r3 = await ev("""(()=>{const d=document.querySelector('details.setp[data-fold="s:WS"]');const b=[...d.querySelectorAll('.setrow')].find(r=>r.textContent.includes('1セットの長さ'));
              const on=b&&[...b.querySelectorAll('button')].find(x=>x.getAttribute('aria-pressed')==='true'||x.classList.contains('on'));
              return {mins:Number(store.wset.mins),open:d.open,fold:store.fold['s:WS'],on:on?on.textContent.trim():''};})()""")
            chk(r3['mins'] == 5 and r3['open'] and r3['fold'] == 1 and r3['on'] == '5分', f"3 5分を押す {r3}")
            # ---------- 4 ----------
            r4 = await ev("""(()=>{store.wset.auto='off';wsBuild(1);store.wset.done=false;go('ws');render();const v=document.getElementById('view');
              const ls=document.getElementById('wsList'),hs=document.getElementById('wsHist'),ch=document.getElementById('wsChart');
              const inD=(e,k)=>!!e&&!!e.closest('details.listp[data-fold="'+k+'"]');
              const rows=ls?ls.querySelectorAll('li[data-i]').length:0;
              const sum=(v.querySelector('details.listp[data-fold="l:ws"]>summary')||{}).textContent||'';
              store.wset.log[dayKey()]=(store.wset.log[dayKey()]||0);wsRefresh();
              const i=WS.units.findIndex(u=>u.kind!=='a');const keep=[PL.prog,WS.unitIdx];PL.prog=WS;WS.unitIdx=i;wsMark();
              const cur=ls&&ls.querySelector('li.cur');PL.prog=keep[0];WS.unitIdx=keep[1];
              return {list:inD(ls,'l:ws'),hist:inD(hs,'l:wsrec'),chart:inD(ch,'l:wsrec')&&!!ch.querySelector('svg,.bars,[role="img"]'),rows,sum,
                cur:!!cur&&Number(cur.dataset.i)===i,closed:!v.querySelector('details.listp[data-fold="l:ws"]').open};})()""")
            chk(r4['list'] and r4['hist'] and r4['chart'] and r4['rows'] > 3 and r4['cur'] and r4['closed'] and 'こ' in r4['sum'],
                f"4 一覧と記録は開閉式 {r4}")
            # ---------- 5 ----------
            r5 = await ev("""(()=>{store.fold['s:WS']=0;render();scrollTo(0,0);const v=document.getElementById('view');""" + LONE + """
              const S=document.documentElement;
              return {h:Math.round(v.scrollHeight),sw:[S.scrollWidth,S.clientWidth],bad:[...v.querySelectorAll('button')].filter(x=>x.offsetParent&&lone(x)).map(x=>x.textContent.trim()).slice(0,5)};})()""")
            r5b = await ev("""(()=>{document.querySelectorAll('#view details.setp,#view details.listp').forEach(d=>d.open=true);""" + LONE + """
              const v=document.getElementById('view'),S=document.documentElement;
              return {sw:[S.scrollWidth,S.clientWidth],bad:[...v.querySelectorAll('button')].filter(x=>x.offsetParent&&lone(x)).map(x=>x.textContent.trim()).slice(0,5)};})()""")
            await ev("store.fold['s:WS']=0;store.fold['l:ws']=0;store.fold['l:wsrec']=0;render()")
            chk(r5['h'] < 2600 and r5['sw'][0] <= r5['sw'][1] and not r5['bad'] and r5b['sw'][0] <= r5b['sw'][1] and not r5b['bad'],
                f"5 閉じたときの高さ {r5['h']}px・はみ出し {r5['sw']}／開いたとき {r5b['sw']}・1文字の折り返し {r5['bad'] + r5b['bad']}")
            # ---------- 6 ----------
            r6 = await ev("""(()=>{const out={};const pos=(a,c)=>!!(a&&c)&&!!(a.compareDocumentPosition(c)&Node.DOCUMENT_POSITION_FOLLOWING);
              const one=(name,fn)=>{fn();render();const v=document.getElementById('view'),d=v.querySelector('details.setp'),s=v.querySelector('details.scr'),g=v.querySelector('.bgmbox,[data-fold^="s:bgm"],#bgmBox'),bd=v.querySelector('.board');
                const vt=v.getBoundingClientRect().top+scrollY,bb=bd?Math.round(bd.getBoundingClientRect().bottom+scrollY-vt):-1,y=d?Math.round(d.getBoundingClientRect().top+scrollY-vt):-1;
                out[name]={box:!!d,scr:!!s,beforeScr:pos(d,s),beforeBgm:g?pos(d,g):null,gap:y-bb};};
              one('mot',()=>go('mot'));
              one('nat',()=>{store.tk.sub='nat';go('talk');});
              one('long',()=>{store.tk.sub='long';go('talk');});
              return out;})()""")
            good6 = all(x['box'] and x['scr'] and x['beforeScr'] and 0 <= x['gap'] < 60 for x in r6.values()) and r6['mot']['beforeBgm'] in (True, None)
            chk(good6, f"6 設定がスクリプトより上 {r6}")
            # ---------- 7 ----------
            r7 = await ev("""(async()=>{go('ws');render();const ls=document.getElementById('wsList');const li=ls&&[...ls.querySelectorAll('li[data-i]')][2];if(!li)return {};
              const i=Number(li.dataset.i);li.closest('details').open=true;li.click();await new Promise(r=>setTimeout(r,600));
              const o={i,prog:PL.prog===WS,idx:WS.unitIdx,cur:!!document.querySelector('#wsList li.cur[data-i="'+i+'"]')};try{pausePL();}catch(e){}return o;})()""")
            chk(r7.get('prog') and r7.get('idx') == r7.get('i') and r7.get('cur'), f"7 一覧から押して流す {r7}")
            # ---------- 8 ----------
            r8 = await ev("""(()=>{const w=WHATSNEW.find(x=>x.v==='2026-12-28e');return {wn:!!w&&/設定/.test(w.t)&&w.go==='tab:ws',appv:APPV};})()""")
            e = real_errors(errs)
            chk(r8['wn'] and r8['appv'] >= '2026-12-28e' and not e, f"8 お知らせ {r8['wn']}・版 {r8['appv']}・ページのエラー {e[:3]}")
            await b.close()
    finally:
        srv.terminate()
    print(f'==== OK {len(ok)} ／ NG {len(ng)}')
    return not ng
if __name__ == '__main__':
    sys.exit(0 if asyncio.run(features(sys.argv[1] if len(sys.argv) > 1 else None)) else 1)
