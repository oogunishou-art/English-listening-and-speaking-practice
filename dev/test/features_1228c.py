"""2026-12-28c（BGM をハードロック4曲に入れかえ）を、ヘッドレスのブラウザで確かめる
  python3 dev/test/features_1228c.py [index.html]
1 データ：曲は 闘志・突撃・鋼鉄・勝利（hr1〜hr4）、音声は bgm2:l4。前の BGM の音声（bgm:l1〜l4）は off で「すべて保存」に入れない・保存の合計にも数えない
2 流す：モチベーションを流すと新しい BGM が鳴る。曲を選ぶとその曲の位置へ。大きさ 6 はもとの音声のまま、3 は global_gain が 6 下がる
3 BGM の箱：見出し・4曲の名前・360px ではみ出さない・ボタンの字が1文字で折り返さない
4 お知らせ・ページのエラー"""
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
    site = site_for(index); srv = serve(site, 9405)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch()
            ctx, pg, errs = await open_page(b, 9405, vp=(360, 760), ready=False)
            ev = pg.evaluate
            for _ in range(480):
                if await ev("typeof A!=='undefined'&&A.ready&&typeof DS!=='undefined'&&!!DS.base"): break
                await asyncio.sleep(0.5)
            await ev("A.saveStop=true")
            r1 = await ev("""(()=>{const off=AUDIO.packs.map((p,i)=>p.off?i:-1).filter(i=>i>=0),oldK=['bgm:l1','bgm:l2','bgm:l3','bgm:l4'].map(k=>AUDIO.index[k][0]);
              const miss=netMissing(),tot=AUDIO.packs.reduce((s,p)=>s+p.size,0);
              return {segs:BGMD.segs.map(g=>g.id+':'+g.name),top:bgmTop().k,off,oldK,inMiss:off.some(i=>miss.includes(i)),totB:A.totalB,tot,
                newOn:!AUDIO.packs[AUDIO.index['bgm2:l4'][0]].off,dur:BGMD.dur,ord:BGMD.segs.every((g,i)=>g.s<g.e&&(!i||g.s>BGMD.segs[i-1].e))};})()""")
            chk(r1['segs'] == ['hr1:闘志', 'hr2:突撃', 'hr3:鋼鉄', 'hr4:勝利'] and r1['top'] == 'bgm2:l4' and sorted(r1['off']) == sorted(r1['oldK']) and not r1['inMiss']
                and r1['totB'] < r1['tot'] - 12e6 and r1['newOn'] and r1['ord'] and 480 < r1['dur'] < 600,
                f"1 曲 {r1['segs']}・音声 {r1['top']}・保存しない {r1['off']}（前の BGM {r1['oldK']}）・合計 {round(r1['totB']/1e6)}MB／{round(r1['tot']/1e6)}MB・長さ {r1['dur']}")
            r2 = await ev("""(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms)),out={};store.bgm.on=true;store.bgm.v=6;store.bgm.sty='shuf';go('mot');render();
              startProg(MOT);for(let i=0;i<80&&!(PL.S&&PL.prog===MOT&&BGM.el&&!BGM.el.paused);i++)await W(250);await W(1200);
              out.play=[PL.playing,!BGM.el.paused,BGM.seg>=0];
              const gg=async(u,o)=>{const b=new Uint8Array(await (await fetch(u)).arrayBuffer());const i=SX.INFO+144*o,s=i+4+((b[i+1]&1)?0:2);return ((b[s+3]&3)<<6)|(b[s+4]>>2);};
              const ix=AUDIO.index['bgm2:l4'],pb=await packBuf(ix[0]),raw=new Uint8Array(pb,ix[1],ix[2]),rg=o=>{const i=SX.INFO+144*o,s=i+4;return ((raw[s+3]&3)<<6)|(raw[s+4]>>2);};
              const o=2000;out.g6=[await gg(BGM.url,o),rg(o)];
              store.bgm.v=3;bgmSync();await W(1500);out.g3=[(await gg(BGM.url,o))-rg(o),BGM.lv];
              const picks=[];for(const g of BGMD.segs){const d=document.createElement('div'),bt=document.createElement('button');d.className='seg';bt.dataset.key='sty';d.appendChild(bt);ACT.bgmset(g.id,bt);await W(500);picks.push([BGMD.segs[BGM.seg].id===g.id,BGM.el.currentTime>=g.s-0.5&&BGM.el.currentTime<g.e]);}
              out.picks=picks;store.bgm.sty='shuf';store.bgm.v=3;pausePL();await W(300);out.stop=BGM.el.paused;return out;})()""")
            chk(r2['play'] == [True, True, True] and r2['g6'][0] == r2['g6'][1] and r2['g3'] == [-6, 3] and all(a and b for a, b in r2['picks']) and r2['stop'],
                f"2 流す {r2['play']}・大きさ6 {r2['g6']}・大きさ3 {r2['g3']}・曲を選ぶ {r2['picks']}・止める {r2['stop']}")
            r3 = await ev("""(()=>{go('mot');render();const b=document.getElementById('bgmBox'),t=b.textContent;
              const bad=[...b.querySelectorAll('.seg button,.mvb')].filter(x=>{const r=x.getBoundingClientRect(),lh=parseFloat(getComputedStyle(x).lineHeight)||16;return r.height>lh*2.6;}).map(x=>x.textContent);
              const S=document.documentElement;return {lab:/ハードロック/.test(t),names:['闘志','突撃','鋼鉄','勝利'].every(n=>t.includes(n)),old:/パワー|ヒップホップ|シンセウェーブ/.test(t),bad,sw:[S.scrollWidth,S.clientWidth]};})()""")
            chk(r3['lab'] and r3['names'] and not r3['old'] and not r3['bad'] and r3['sw'][0] <= r3['sw'][1], f"3 BGM の箱 {r3}")
            os.makedirs('/tmp/shots', exist_ok=True)
            await ev("document.getElementById('bgmBox').scrollIntoView({block:'start'})"); await asyncio.sleep(0.3)
            await pg.screenshot(path='/tmp/shots/1228c_bgm.png')
            r4 = await ev("""(()=>({wn:WHATSNEW[0].v==='2026-12-28c'&&/ハードロック/.test(WHATSNEW[0].t)&&WHATSNEW[0].go==='tab:mot',appv:APPV}))()""")
            e = real_errors(errs)
            chk(r4['wn'] and r4['appv'] == '2026-12-28c' and not e, f"4 お知らせ {r4['wn']}・版 {r4['appv']}・ページのエラー {e[:3]}")
            await b.close()
    finally:
        srv.terminate()
    print(f'==== OK {len(ok)} ／ NG {len(ng)}')
    return not ng
if __name__ == '__main__':
    sys.exit(0 if asyncio.run(features(sys.argv[1] if len(sys.argv) > 1 else None)) else 1)
