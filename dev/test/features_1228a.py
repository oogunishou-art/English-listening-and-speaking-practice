"""2026-12-28a（新しいタブ「モチベーション」：第1弾 筋トレ「限界を超えろ」・BGM）を、ヘッドレスのブラウザで確かめる
  python3 dev/test/features_1228a.py [index.html]
1 タブ：TABS・もっと・画面（第1弾の見出し・ボード・BGM の箱・設定・一覧）・360px ではみ出さない・ボタンの字が1文字で折り返さない
2 教材：12章（コーチの言葉11章 67文・表現48、声出し15）。どの設定でも、流す音声がそろっている
3 流れ：タイトル → 通して聞く → 訳つき → 大事な表現（英語 → 説明 → 例の文） → もう一度通して。設定でなくせる。声出しは 英 → 日 → 英 → 声に出す間
4 速さ：ほかの教材と同じ設定（種類ごとの速さなら「モチベーション」）
5 BGM：流すと鳴る・止めると止まる・大きさを変えると段階の音声に切りかわる・曲を選ぶ・シャッフルで曲の終わりにほかの曲へ・
  ほかの番組では鳴らない・「流さない」なら鳴らない・試し聴き
6 2つ同時に流せない端末：BGM の直後に声が止まったら、BGM をやめて声を続ける
7 単語の意味の「この語が出てくる教材」に入る・お知らせ・ページのエラー"""
import asyncio, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
from pwh import site_for, serve, open_page, real_errors
from playwright.async_api import async_playwright
ng = []; ok = []
def chk(c, m):
    (ok if c else ng).append(m); print(('OK ' if c else 'NG ') + m)
async def features(index):
    index = index or os.path.join(REPO, 'index.html')
    site = site_for(index); srv = serve(site, 9403)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch()
            ctx, pg, errs = await open_page(b, 9403, vp=(360, 760), ready=False)
            ev = pg.evaluate
            for _ in range(480):
                if await ev("typeof A!=='undefined'&&A.ready&&typeof DS!=='undefined'&&!!DS.base"): break
                await asyncio.sleep(0.5)
            await ev("A.saveStop=true")
            # ---------- 1 ----------
            await ev("go('mot');render()"); await asyncio.sleep(0.5)
            r1 = await ev("""(()=>{const t=TABS.find(x=>x.id==='mot'),more=navChoices().some(x=>x.id==='mot');
              const rows=[...view.querySelectorAll('.setrow')].map(e=>e.querySelector('span').textContent);
              const SW=document.documentElement.scrollWidth,W=document.documentElement.clientWidth;
              const bad=[...view.querySelectorAll('.seg button')].filter(b=>{const r=b.getBoundingClientRect(),lh=parseFloat(getComputedStyle(b).lineHeight)||16;return r.height>lh*2.6;}).map(b=>b.textContent);
              return {t:t&&t.label,more,sets:view.querySelector('.motsets')&&view.querySelector('.motsets').textContent,board:!!document.getElementById('moBtn'),bgm:!!document.getElementById('bgmBox'),rows,list:view.querySelectorAll('#moList li.row').length,mv:view.querySelectorAll('#bgmBox .mvrow').length,SW,W,bad,desc:TABDESC.mot};})()""")
            chk(r1['t'] == 'モチベーション' and r1['more'] and '第1弾' in (r1['sets'] or '') and r1['board'] and r1['bgm'] and r1['list'] >= 12
                and all(x in r1['rows'] for x in ('BGM', '曲', '訳つき', '大事な表現', '最後にもう一度', '順番')) and r1['mv'] == 3
                and r1['SW'] <= r1['W'] and not r1['bad'], f"1 タブ {r1['t']}・もっと {r1['more']}・{r1['sets']}・一覧 {r1['list']}・はみ出し {r1['SW']}/{r1['W']}・折り返し {r1['bad']}")
            os.makedirs('/tmp/shots', exist_ok=True); await pg.screenshot(path='/tmp/shots/1228a_top.png')
            await ev("document.getElementById('bgmBox').scrollIntoView({block:'start'})"); await asyncio.sleep(0.3)
            await pg.screenshot(path='/tmp/shots/1228a_bgm.png')
            # ---------- 2 ----------
            r2 = await ev("""(()=>{const ch=MOTS.filter(u=>!u.call),cl=MOTS.filter(u=>u.call),miss=new Set(),o=store.mot,sv=JSON.stringify(o);
              for(const cfg of [{tr:'on',ex:'on',shadow:'on',again:'on'},{tr:'off',ex:'off',shadow:'off',again:'off'}]){Object.assign(o,cfg);for(const u of MOTS)for(const st of motSteps(u))if(!st.key.startsWith('s:')&&!AUDIO.index[st.key])miss.add(st.key);}
              Object.assign(o,JSON.parse(sv));
              return {n:MOTS.length,ch:ch.length,lines:ch.reduce((a,u)=>a+u.ss.length,0),ex:ch.reduce((a,u)=>a+u.ex.length,0),call:cl.length&&cl[0].ss.length,miss:[...miss],bgm:BGMD.lv.map(l=>!!AUDIO.index[l.k]),sets:MOTSETS.map(s=>s.name)};})()""")
            chk(r2['n'] >= 12 and r2['ch'] >= 11 and r2['lines'] >= 67 and r2['ex'] >= 48 and r2['call'] == 15 and not r2['miss'] and all(r2['bgm']),
                f"2 教材 {r2['ch']}章 {r2['lines']}文・表現 {r2['ex']}・声出し {r2['call']}・足りない音声 {r2['miss'][:5]}・BGM の音声 {r2['bgm']}")
            # ---------- 3 ----------
            r3 = await ev("""(()=>{const o=store.mot,u=MOTS[0],c=MOTS.find(x=>x.call);Object.assign(o,{tr:'on',ex:'on',shadow:'off',again:'on'});
              const ph=s=>{const out=[];for(const st of s){if(!st.phase||st.key.startsWith('s:'))continue;const p=st.phase.replace(/ \\d+\\/\\d+$/,'');if(out[out.length-1]!==p)out.push(p);}return out;};
              const a=ph(motSteps(u));Object.assign(o,{tr:'off',ex:'off',again:'off'});const b=ph(motSteps(u));Object.assign(o,{tr:'on',ex:'on',again:'on'});
              const cs=motSteps(c).filter(x=>!x.key.startsWith('s:')||x.phase==='声に出して').slice(0,8).map(x=>x.key.slice(0,2)+(x.phase==='声に出して'?'gap':''));
              // 表現の例の文：表現と同じ文なら流さない
              const u3=MOTS[2],k3=motSteps(u3).filter(x=>x.phase&&/表現|例の文/.test(x.phase)).map(x=>x.key);
              const ex=u.ex.map(x=>x.ln),okln=MOTS.every(m=>(m.ex||[]).every(x=>x.ln>=0&&x.ln<m.ss.length));
              return {a,b,cs,k3:k3.length,okln,meta:motSteps(u)[0].meta};})()""")
            want = ['タイトル', '通して聞く', '訳つき', '大事な表現', '表現', '例の文', '表現', '例の文']
            chk(r3['a'][:3] == ['タイトル', '通して聞く', '訳つき'] and '大事な表現' in r3['a'] and r3['a'][-1] == 'もう一度通して' and r3['b'] == ['タイトル', '通して聞く']
                and r3['cs'][:2] == ['t:', 'e:'] and r3['okln'] and r3['meta']['album'] == 'モチベーション',
                f"3 流れ {r3['a'][:6]}…{r3['a'][-1]}・なくすと {r3['b']}・声出し {r3['cs']}")
            r3b = await ev("""(()=>{const c=MOTS.find(x=>x.call),s=motSteps(c),i=s.findIndex(x=>x.phase&&x.phase.startsWith('声出し 1/'));const seq=s.slice(i,i+7).filter(x=>!x.key.startsWith('s:')||x.phase==='声に出して').map(x=>x.key.startsWith('s:')?'gap':x.key.slice(0,2));return seq;})()""")
            chk(r3b[:4] == ['e:', 'j:', 'e:', 'gap'], f"3 声出し：英 → 日 → 英 → 声に出す間 {r3b}")
            # ---------- 4 ----------
            r4 = await ev("""(()=>{const u=MOTS[0],S2=store.settings,sv=[S2.kindSpeed,JSON.stringify(S2.ks||{}),S2.enSpeed];
              const k=kindOf(MOT,u),st=finalizeSteps(motSteps(u),MOT,u).find(x=>x.lang==='en');
              S2.kindSpeed=true;S2.ks=S2.ks||{};S2.ks.mot=0.8;const r=enRate('mot');S2.kindSpeed=false;S2.enSpeed=0.9;const r2=enRate('mot');
              S2.kindSpeed=sv[0];S2.ks=JSON.parse(sv[1]);S2.enSpeed=sv[2];return {k,sk:st&&st.sk,r,r2,name:KSNAME.mot,home:homeTabOf(MOT)};})()""")
            chk(r4['k'] == 'mot' and r4['sk'] == 'mot' and r4['r'] == 0.8 and r4['r2'] == 0.9 and r4['name'] == 'モチベーション' and r4['home'] == 'mot',
                f"4 速さ：種類 {r4['k']}・種類ごと {r4['r']}・ふだん {r4['r2']}・{r4['name']}")
            # ---------- 5 ----------
            r5 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms)),out={},B=k=>{const d=document.createElement('div'),b=document.createElement('button');d.className='seg';b.dataset.key=k;d.appendChild(b);return b;};store.bgm.on=true;store.bgm.v=3;store.bgm.sty='shuf';go('mot');render();
              ACT.pbtn('',document.getElementById('moBtn'));for(let i=0;i<80&&!(PL.S&&PL.prog===MOT);i++)await W(250);await W(2500);
              out.play=[PL.playing,!el.paused,!!BGM.el&&!BGM.el.paused,BGM.lv,BGM.seg];
              const u0=BGM.url;document.querySelector('.mvrow[data-mv="bgm"] .mvb[data-arg="1"]').click();await W(1500);out.lv=[BGM.lv,BGM.url!==u0,!BGM.el.paused];
              const s2=BGMD.segs[2].id;ACT.bgmset(s2,B('sty'));await W(600);out.sty=[BGM.seg,BGMD.segs[BGM.seg].id===s2?'rk':BGMD.segs[BGM.seg].id,BGM.el.currentTime>=BGMD.segs[2].s-0.5];
              ACT.bgmset('shuf',B('sty'));await W(300);
              const g=BGMD.segs[BGM.seg],s0=BGM.seg;BGM.el.currentTime=g.e-0.1;await W(700);bgmTick();await W(300);out.shuf=[s0,BGM.seg,BGM.seg!==s0,BGM.el.currentTime<BGMD.segs[BGM.seg].e];
              pausePL();await W(400);out.pause=BGM.el.paused;
              resumePL();await W(1500);out.resume=!BGM.el.paused;
              ACT.bgmset('off',B('on'));await W(400);out.off=BGM.el.paused;
              ACT.bgmset('on',B('on'));await W(1200);out.on=!BGM.el.paused;
              // ほかの番組
              go('talk');store.tk.sub='long';render();if(!LG.units.length)LG.rebuild(false);startProg(LG);await W(2500);out.other=[PL.prog===LG,BGM.el.paused];pausePL();
              // 試し聴き
              go('mot');render();await ACT.bgmtry();await W(600);out.tryOn=!BGM.el.paused&&!!BGM.tryT;clearTimeout(BGM.tryTm);BGM.tryT=0;BGM.el.pause();
              store.bgm.v=3;store.bgm.sty='shuf';return out;})()""")
            chk(r5['play'][:3] == [True, True, True] and r5['play'][3] == 3 and r5['play'][4] >= 0, f"5 流すと BGM も鳴る {r5['play']}")
            chk(r5['lv'] == [4, True, True] and r5['sty'][1] == 'rk' and r5['sty'][2] and r5['shuf'][2] and r5['shuf'][3],
                f"5 大きさ {r5['lv']}・曲 {r5['sty']}・シャッフル {r5['shuf']}")
            chk(r5['pause'] and r5['resume'] and r5['off'] and r5['on'] and r5['other'] == [True, True] and r5['tryOn'],
                f"5 止める {r5['pause']}・再開 {r5['resume']}・流さない {r5['off']}・流す {r5['on']}・ほかの番組では鳴らない {r5['other']}・試し聴き {r5['tryOn']}")
            # ---------- 6 ----------
            r6 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));store.bgm.on=true;go('mot');render();startProg(MOT);
              for(let i=0;i<80&&!(PL.S&&PL.prog===MOT&&BGM.el&&!BGM.el.paused);i++)await W(250);await W(800);
              const before=[PL.playing,!BGM.el.paused];BGM.t=Date.now();BGM.user=0;PL.quiet=0;el.pause();await W(1200);
              const r={before,on:store.bgm.on,ng:!!store.bgm.ng,bgm:BGM.el.paused,main:PL.playing&&!el.paused,box:/前に BGM と声をいっしょに流せなかった/.test((document.getElementById('bgmBox')||{}).textContent||'')};
              pausePL();store.bgm.on=true;store.bgm.ng=0;
              // 自分で止めたときは BGM を切らない
              startProg(MOT);for(let i=0;i<80&&!(BGM.el&&!BGM.el.paused);i++)await W(250);await W(600);BGM.t=Date.now();pauseUser();await W(1000);r.user=store.bgm.on;pausePL();return r;})()""")
            chk(r6['before'] == [True, True] and r6['on'] is False and r6['ng'] and r6['bgm'] and r6['main'] and r6['box'] and r6['user'] is True,
                f"6 同時に流せないとき：BGM を止めて声を続ける {r6}")
            # ---------- 7 ----------
            r7 = await ev("""(()=>{cxIndex();const n=CXS.filter(x=>x.src.startsWith('モチベーション｜')).length;return {n,wn:(w=>!!w&&/モチベーション/.test(w.t)&&w.go==='tab:mot')(WHATSNEW.find(x=>x.v==='2026-12-28a')),appv:APPV};})()""")
            e = real_errors(errs)
            chk(r7['n'] >= 80 and r7['wn'] and r7['appv'] >= '2026-12-28a' and not e, f"7 この語が出てくる教材 {r7['n']}文・お知らせ {r7['wn']}・ページのエラー {e[:3]}")
            await b.close()
    finally:
        srv.terminate()
    print(f'==== OK {len(ok)} ／ NG {len(ng)}')
    return not ng
if __name__ == '__main__':
    sys.exit(0 if asyncio.run(features(sys.argv[1] if len(sys.argv) > 1 else None)) else 1)
