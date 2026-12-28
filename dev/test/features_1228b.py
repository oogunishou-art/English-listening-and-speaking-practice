"""2026-12-28b（モチベーション：コーチの言葉を16章ふやす・訳と発音記号・声と BGM の大きさ・一覧の中身・ドライブモードの再生）を、ヘッドレスのブラウザで確かめる
  python3 dev/test/features_1228b.py [index.html]
1 教材：29本（コーチの言葉27章 195文・表現112、声出し 15＋20）。どの設定でも音声がそろう。全部の文・表現・題名に発音記号
2 ドライブモードの表示：どの段でも英語と日本語訳（通して聞く・もう一度通して・シャドーイング・声出し）。発音記号も出る
3 ドライブモード：モチベーションの画面で開くとモチベーション。止めて再生すると、止めたところから続く（ほかの教材に移らない）。
  1語だけ聞いたあとでも、もとの番組に戻る
4 大きさ：global_gain の書きかえ（＋2段で約＋3dB）。声は モチベーションの番組と、その音声だけ。BGM は 1〜10（前の4段階から移す）。
  −／＋ で変わる・流しているあいだに変えると作り直す・BGM の音声の大きさが変わる
5 一覧の中身：モチベーション・長めのリスニング・自然な会話・文法・1文を広げる の一覧で文のところを押すと、中身が開く。
  文を押すとその文だけ（英語 → 日本語）、「最初から流す」でその章。流れている文に印。360px ではみ出さない
6 お知らせ・ページのエラー"""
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
    site = site_for(index); srv = serve(site, 9404)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch()
            ctx, pg, errs = await open_page(b, 9404, vp=(360, 760), ready=False)
            ev = pg.evaluate
            for _ in range(480):
                if await ev("typeof A!=='undefined'&&A.ready&&typeof DS!=='undefined'&&!!DS.base"): break
                await asyncio.sleep(0.5)
            await ev("A.saveStop=true")
            # ---------- 1 ----------
            r1 = await ev("""(()=>{const ch=MOTS.filter(u=>!u.call),cl=MOTS.filter(u=>u.call),miss=new Set(),o=store.mot,sv=JSON.stringify(o);
              for(const cfg of [{tr:'on',ex:'on',shadow:'on',again:'on'},{tr:'off',ex:'off',shadow:'off',again:'off'}]){Object.assign(o,cfg);for(const u of MOTS)for(const st of motSteps(u))if(!st.key.startsWith('s:')&&!AUDIO.index[st.key])miss.add(st.key);}
              Object.assign(o,JSON.parse(sv));
              const noIpa=[];for(const u of MOTS){if(!u.ti)noIpa.push(u.id+':t');u.ss.forEach(x=>{if(!x.ipa||!sIpa(x.en))noIpa.push(x.k);});(u.ex||[]).forEach(x=>{if(!x.ipa||!sIpa(x.en))noIpa.push(x.k);});}
              const chs=ch.map(u=>u.ch),ids=MOTS.map(u=>u.id);
              return {n:MOTS.length,ch:ch.length,lines:ch.reduce((a,u)=>a+u.ss.length,0),ex:ch.reduce((a,u)=>a+u.ex.length,0),call:cl.map(u=>u.ss.length),miss:[...miss],noIpa,
                seq:chs.every((c,i)=>c===i+1),uniq:new Set(ids).size===ids.length,t13:(MOTS.find(u=>u.id==='mo1-13')||{}).title};})()""")
            chk(r1['n'] == 29 and r1['ch'] == 27 and r1['lines'] == 195 and r1['ex'] == 112 and r1['call'] == [15, 20] and not r1['miss'] and not r1['noIpa'] and r1['seq'] and r1['uniq'],
                f"1 教材 {r1['n']}本・{r1['ch']}章 {r1['lines']}文・表現 {r1['ex']}・声出し {r1['call']}・足りない音声 {r1['miss'][:4]}・発音記号なし {r1['noIpa'][:4]}・第13章 {r1['t13']}")
            # ---------- 2 ----------
            r2 = await ev("""(()=>{const o=store.mot,sv=JSON.stringify(o);Object.assign(o,{tr:'on',ex:'on',shadow:'on',again:'on'});const bad=[],ph=new Set();
              for(const u of MOTS)for(const st of motSteps(u)){if(st.lang!=='en'||!st.dv)continue;ph.add(st.phase.replace(/ \\d+\\/\\d+$/,''));if(!st.dv.ja||!st.dv.en)bad.push(u.id+' '+st.phase);}
              Object.assign(o,JSON.parse(sv));
              // ドライブモードのボード：通して聞くの段で、日本語と発音記号が出る
              const u=MOTS[0],st=motSteps(u).find(x=>x.phase==='通して聞く');
              return {bad:bad.slice(0,5),nb:bad.length,ph:[...ph],ja:st.dv.ja,ipa:sIpaH(st.dv.en).length>0,title:motSteps(MOTS[12])[0].dv.ipaP&&motSteps(MOTS[12])[0].dv.ipaP.ipa};})()""")
            chk(r2['nb'] == 0 and all(x in r2['ph'] for x in ('通して聞く', 'もう一度通して', 'いっしょに言う', 'まねして言う')) and r2['ja'] and r2['ipa'] and r2['title'],
                f"2 どの段でも訳 {r2['nb']}件なし {r2['bad']}・段 {r2['ph'][:8]}・発音記号 {r2['ipa']}・題名 {r2['title']}")
            # ---------- 3 ----------
            r3 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms)),out={};store.bgm.on=false;
              go('mot');render();if(!MOT.units.length)MOT.rebuild(false);MOT.unitIdx=3;
              openDrive();out.open=driveProg()===MOT;
              document.getElementById('dvPlay').click();for(let i=0;i<80&&!(PL.S&&PL.prog===MOT&&!el.paused);i++)await W(250);await W(1500);
              out.play=[PL.prog===MOT,PL.playing,MOT.unitIdx];const t0=el.currentTime,ri=PL.ri;
              document.getElementById('dvPlay').click();await W(500);out.pause=[PL.playing,driveProg()===MOT];
              document.getElementById('dvPlay').click();await W(1200);out.resume=[PL.prog===MOT,PL.playing,MOT.unitIdx,el.currentTime>=t0-0.5];
              // 1語だけ聞く（単語を押す）→ 終わったあと「再生」でモチベーションに戻る
              const u=MOT.units[MOT.unitIdx],k='e:'+u.ss[0].k;playOne({key:k,lang:'en'});await W(300);out.one=PL.prog&&PL.prog.name;
              out.dp=driveProg()===MOT;pausePL();await W(200);document.getElementById('dvPlay').click();for(let i=0;i<60&&!(PL.prog===MOT&&PL.playing);i++)await W(250);
              out.back=[PL.prog===MOT,PL.playing,MOT.unitIdx];
              pausePL();closeDrive();
              // 止めた番組とちがう画面で開くと、その画面の番組（今までどおり）
              go('word');render();openDrive();out.other=driveProg()!==MOT;closeDrive();go('mot');render();return out;})()""")
            chk(r3['open'] and r3['play'][:2] == [True, True] and r3['pause'] == [False, True] and r3['resume'][:2] == [True, True] and r3['resume'][2] == r3['play'][2] and r3['resume'][3]
                and r3['one'] == 'one' and r3['dp'] and r3['back'] == [True, True, r3['play'][2]] and r3['other'],
                f"3 ドライブモード 開く {r3['open']}・流す {r3['play']}・止める {r3['pause']}・再生 {r3['resume']}・1語のあと {r3['one']} {r3['dp']} {r3['back']}・ほかの画面 {r3['other']}")
            # ---------- 4 ----------
            r4 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms)),out={};
              // global_gain：＋2段（＋3dB）で RMS が約1.41倍・−4段（−6dB）で約0.5倍
              const ix=AUDIO.index['e:mo1-01-1'],pb=await packBuf(ix[0]);const raw=new Uint8Array(pb,ix[1],ix[2]).slice();
              const ac=new OfflineAudioContext(1,24000,24000),dec=async u=>{const a=await ac.decodeAudioData(u.slice().buffer);const d=a.getChannelData(0);let s=0;for(let i=0;i<d.length;i++)s+=d[i]*d[i];return Math.sqrt(s/d.length);};
              const r0=await dec(raw),up=raw.slice();mp3Gain(up,2,SX.INFO);const r1=await dec(up),dn=raw.slice();mp3Gain(dn,-4,SX.INFO);const r2=await dec(dn);
              out.up=Math.round(r1/r0*100)/100;out.dn=Math.round(r2/r0*100)/100;
              store.bgm.en=-6;store.bgm.ja=3;out.st=[mvSteps(MOT,'e:mo1-01-1'),mvSteps(MOT,'j:lg-tr'),mvSteps({name:'one'},'e:mo1-13-2'),mvSteps({name:'one'},'t:mo1-13'),mvSteps(LG,'e:'+LONGS[0].ss[0].k),mvSteps({name:'one'},'e:'+LONGS[0].ss[0].k)];
              store.bgm.en=0;store.bgm.ja=0;
              // 前の4段階から
              const sv=store.bgm.v;delete store.bgm.v;store.bgm.lv=4;out.mig4=bgmLvN();delete store.bgm.v;store.bgm.lv=1;out.mig1=bgmLvN();delete store.bgm.v;store.bgm.lv=2;out.mig2=bgmLvN();store.bgm.v=3;
              // 箱：−／＋
              go('mot');render();const box=document.getElementById('bgmBox');out.rows=[...box.querySelectorAll('.mvrow')].map(r=>r.dataset.mv);
              const plus=k=>document.querySelector(`.mvrow[data-mv="${k}"] .mvb[data-arg="1"]`),minus=k=>document.querySelector(`.mvrow[data-mv="${k}"] .mvb[data-arg="-1"]`);
              plus('bgm').click();out.v=[store.bgm.v,document.querySelector('.mvrow[data-mv="bgm"] .mvt').textContent,document.querySelectorAll('.mvrow[data-mv="bgm"] .mvbar i.on').length];
              plus('en').click();out.en1=[store.bgm.en,!!plus('en').disabled];plus('en').click();out.en2=store.bgm.en;
              for(let i=0;i<6;i++)minus('ja').click();out.ja=[store.bgm.ja,!!minus('ja').disabled];
              store.bgm.en=0;store.bgm.ja=0;render();
              // 流しているあいだに声の大きさを変える：作り直す
              store.bgm.on=true;store.bgm.v=6;startProg(MOT);for(let i=0;i<80&&!(PL.S&&PL.prog===MOT&&BGM.el&&!BGM.el.paused);i++)await W(250);await W(1500);
              PL.pend=null;minus('en').click();await W(50);out.dirty=PL.dirty===true||!!PL.pendRun||!!PL.pend;for(let i=0;i<40&&!PL.pend;i++)await W(250);out.pend=!!PL.pend;
              // BGM の大きさ：音声の global_gain が変わる
              const gg=async u=>{const b=new Uint8Array(await (await fetch(u)).arrayBuffer());let i=SX.INFO+144*40;const s=i+4+((b[i+1]&1)?0:2);return ((b[s+3]&3)<<6)|(b[s+4]>>2);};
              await W(600);const g6=await gg(BGM.url),lv6=BGM.lv;plus('bgm').click();plus('bgm').click();await W(1500);const g8=await gg(BGM.url);out.bgm=[lv6,BGM.lv,g8-g6,!BGM.el.paused];
              store.bgm.en=0;pausePL();store.bgm.v=3;store.bgm.on=true;
              const S=document.documentElement;out.sw=[S.scrollWidth,S.clientWidth];return out;})()""")
            chk(1.33 <= r4['up'] <= 1.5 and 0.45 <= r4['dn'] <= 0.56, f"4 global_gain ＋3dB → {r4['up']}倍・−6dB → {r4['dn']}倍")
            chk(r4['st'] == [-4, 2, -4, 2, 0, 0] and r4['mig4'] == 6 and r4['mig1'] == 1 and r4['mig2'] == 3, f"4 声の段数 {r4['st']}・前の段階から {r4['mig1']} {r4['mig2']} {r4['mig4']}")
            chk(r4['rows'] == ['bgm', 'en', 'ja'] and r4['v'][0] == 4 and '4' in r4['v'][1] and r4['v'][2] == 4 and r4['en1'] == [3, True] and r4['en2'] == 3 and r4['ja'] == [-12, True] and r4['sw'][0] <= r4['sw'][1],
                f"4 −／＋ {r4['rows']}・BGM {r4['v']}・英語 {r4['en1']} {r4['en2']}・日本語 {r4['ja']}・はみ出し {r4['sw']}")
            chk(r4['dirty'] and r4['pend'] and r4['bgm'][0] == 6 and r4['bgm'][1] == 8 and r4['bgm'][2] == 4 and r4['bgm'][3], f"4 流しているあいだ：作り直す {r4['dirty']} {r4['pend']}・BGM {r4['bgm']}")
            os.makedirs('/tmp/shots', exist_ok=True)
            await ev("go('mot');render();document.getElementById('bgmBox').scrollIntoView({block:'start'})"); await asyncio.sleep(0.4)
            await pg.screenshot(path='/tmp/shots/1228b_bgm.png')
            # ---------- 5 ----------
            r5 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms)),out={};store.bgm.on=false;
              go('mot');render();const row=document.querySelector('#moList li.row .txt[data-act="unopen"]');out.act=!!row;row.click();await W(300);
              const d=document.getElementById('unDlg'),u=MOT.units[Number(row.dataset.arg)];out.open=d.open;out.n=[d.querySelectorAll('.unlist li').length,u.ss.length+(u.ex||[]).length];
              out.secs=[...d.querySelectorAll('.unsec')].map(e=>e.textContent);out.ipa=d.querySelectorAll('.unlist .ipa,.unlist .iw').length>0;out.ja=!!d.querySelector('.unlist .ja');
              const S=d.querySelector('.sheet');out.sw=[d.scrollWidth,d.clientWidth];
              // 文を押す
              const li=d.querySelectorAll('.unlist li')[2];li.click();await W(400);out.say=[PL.prog&&PL.prog.name,PL.prog&&PL.prog.steps.filter(x=>!x.key.startsWith('s:')).map(x=>x.key)];
              for(let i=0;i<40&&PL.playing;i++)await W(250);
              // 最初から流す
              document.getElementById('unGo').click();for(let i=0;i<80&&!(PL.S&&PL.prog===MOT&&!el.paused);i++)await W(250);await W(2500);
              out.go=[PL.prog===MOT,MOT.units[MOT.unitIdx]===u,document.getElementById('unGo').getAttribute('aria-label')];
              await W(8000);out.cur=d.querySelectorAll('.unlist li.cur').length;
              document.getElementById('unGo').click();await W(300);out.pause=[PL.playing,document.getElementById('unGo').getAttribute('aria-label')];
              d.close();
              // ほかの一覧
              const L=[];
              for(const [g,sub,P,id] of [['talk','long',LG,'lgList'],['talk','nat',NTX,'ntList'],['gram',null,GR,'grList'],['practice',null,GWP,'gwList']]){
                go(g);if(sub)store.tk.sub=sub;if(g==='practice'){store.tr.sub='gw';}render();await W(150);
                const r=document.querySelector('#'+id+' li.row .txt[data-act="unopen"]');if(!r){L.push(P.name+':なし');continue;}
                r.click();await W(200);const n=d.querySelectorAll('.unlist li').length;L.push(P.name+':'+n);
                d.querySelector('.unlist li').click();await W(300);L.push(PL.prog&&PL.prog.name);d.close();pausePL();
              }
              out.L=L;
              // 1つしか入っていない一覧（フレーズなど）は今までどおり
              go('listen');render();await W(100);out.ph=document.querySelectorAll('[data-act="unopen"]').length;
              go('mot');render();return out;})()""")
            chk(r5['act'] and r5['open'] and r5['n'][0] == r5['n'][1] and r5['secs'][0].startswith('コーチの言葉') and r5['ipa'] and r5['ja'] and r5['sw'][0] <= r5['sw'][1],
                f"5 中身が開く {r5['open']}・{r5['n']}・{r5['secs']}・発音記号 {r5['ipa']}・はみ出し {r5['sw']}")
            chk(r5['say'][0] == 'one' and len(r5['say'][1]) == 2 and r5['say'][1][0].startswith('e:mo1-') and r5['say'][1][1].startswith('j:mo1-'),
                f"5 文を押す {r5['say']}")
            chk(r5['go'][:2] == [True, True] and r5['go'][2] == '一時停止' and r5['cur'] == 1 and r5['pause'] == [False, '最初から流す'],
                f"5 最初から流す {r5['go']}・印 {r5['cur']}・止める {r5['pause']}")
            chk(all(':' in x and not x.endswith(':なし') and int(x.split(':')[1]) > 1 for x in r5['L'][0::2]) and all(x == 'one' for x in r5['L'][1::2]) and r5['ph'] == 0,
                f"5 ほかの一覧 {r5['L']}・1つの一覧は今までどおり {r5['ph']}")
            await ev("go('mot');render();document.querySelector('#moList li.row .txt[data-act=\"unopen\"]').click()"); await asyncio.sleep(0.5)
            await pg.screenshot(path='/tmp/shots/1228b_unit.png')
            await ev("document.getElementById('unDlg').close()")
            # ---------- 6 ----------
            r6 = await ev("""(()=>({wn:WHATSNEW[0].v==='2026-12-28b'&&/モチベーション/.test(WHATSNEW[0].t)&&WHATSNEW[0].go==='tab:mot',appv:APPV}))()""")
            e = real_errors(errs)
            chk(r6['wn'] and r6['appv'] == '2026-12-28b' and not e, f"6 お知らせ {r6['wn']}・版 {r6['appv']}・ページのエラー {e[:3]}")
            await b.close()
    finally:
        srv.terminate()
    print(f'==== OK {len(ok)} ／ NG {len(ng)}')
    return not ng
if __name__ == '__main__':
    sys.exit(0 if asyncio.run(features(sys.argv[1] if len(sys.argv) > 1 else None)) else 1)
