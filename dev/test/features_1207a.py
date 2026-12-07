"""2026-12-07a（カラオケ表示を、1語だけのもの以外のすべての英語に）を、ヘッドレスのブラウザで確かめる
  python3 dev/test/features_1207a.py [index.html]   （index はひとつのファイルの形でも、公開する形でもよい）
1 語ごとの時刻：数（約7万）・新しい形（36進数2けたの差）を読める・前の形（0,15,31）も読める・時刻が音声の長さの中で順に並ぶ
2 位置合わせ：○×の印・「A → B」・区切ったかたまり（いまのかたまり）・強く読む語だけの音声・ちがう文には色をつけない
3 どの番組でも：番組ごとに英文（2語以上）を流したときのボードとドライブモードで、時刻のある英文はすべて位置が合う
4 実際に流す：セット練習・会話（台本の行にも）・単語の例文（女性の声）・長めのリスニング・ドライブモードで、読んでいる語に色
5 確認クイズの答え（答えの英文をボードに）・止めると色が消える・360px"""
import asyncio, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pwh import site_for, serve, open_page, real_errors
from playwright.async_api import async_playwright
ng = []; ok = []
def chk(c, m):
    (ok if c else ng).append(m); print(('OK ' if c else 'NG ') + m)

# 番組を順に開いて、英文（2語以上）を流したときのボードを確かめる（音は流さない）
AUDIT = r"""((N)=>{
const out={},seen=new Set(),errs=[];
const SET=[['listen',()=>{store.ls.sub='phrase';}]];
for(const e of ['red','mp','pr','num','hv','kt'])SET.push(['listen',()=>{store.ls.sub='ear';store.ear.sub=e;}]);
for(const e of ['talk','long','nat'])SET.push(['talk',()=>{store.tk.sub=e;}]);
SET.push(['jba',()=>{store.jb.sub2='';}],['jba',()=>{store.jb.sub2='knock';}]);
for(const [k] of BLSUB)SET.push(['blk',()=>{store.blk.sub=k;}]);
SET.push(['kb',()=>{store.kb.sub='course';}],['kb',()=>{store.kb.sub='quick';}]);
for(const e of ['word','idiom','poly'])SET.push(['word',()=>{store.wd.sub=e;}]);
SET.push(['gram',()=>{}]);
for(const e of ['st','pa','rp','gw'])SET.push(['practice',()=>{store.tr.sub=e;}]);
const vis=e=>!!(e&&e.offsetParent);
let unitsOf=P=>lvFree(()=>{if(P===WS){const ids=[...Object.keys(BYID).filter((x,i)=>i%41===0),...Object.keys(DLG).filter((x,i)=>i%17===0),...Object.keys(BLID).filter((x,i)=>i%5===0),...Object.keys(KBID).filter((x,i)=>i%5===0)];
    const U=[];ids.forEach(id=>['nw','rv'].forEach(sec=>{const it={id,sec};if(sec==='rv')it.o=wsRvO(id);const u=wsUnit(it);if(u)U.push(u);}));return U;}
  if(P.pool)return P.pool('all');if(P.kind==='phrase')return P.ds.phrases;if(P.kind==='talk')return P.ds.dialogs;return [];});
function audit(P,box){
  const R=out[P.name]={n:0,box:0,dv:0,fail:[]};
  const U=unitsOf(P),step=Math.max(1,Math.floor(U.length/N)),S=U.filter((u,i)=>i%step===0).slice(0,N);P.units=S;
  S.forEach((u,ui)=>{P.unitIdx=ui;PL.prog=P;PL.playing=true;try{P.onUnit&&P.onUnit(P);}catch(e){errs.push(P.name+' onUnit '+e);}
    let st0=[];try{st0=lvFree(()=>P.build(u))||[];}catch(e){errs.push(P.name+' build '+e);return;}
    for(const st of st0){if(st.lang!=='en'||!st.key||st.key.startsWith('s:')||st.cue||!AUDIO.index[st.key])continue;
      let a=wtOf(st.key);if(a&&st.wn>0&&st.wn<a.length)a=a.slice(0,st.wn);   // 12/07b：つなげて聞く（区切りまで）は wn 語まで
      if(!a||a.length<2||(st.dv&&st.dv.mask))continue;
      PL.cst=st;if(st.phase!==undefined)PL.pst=st;PL.segs=[{st,start:0,clip:true}];PL.segIdx=0;
      try{P.onStep&&P.onStep(st,P);}catch(e){errs.push(P.name+' onStep '+e);continue;}
      const b=document.getElementById(box);
      if(b&&!b.querySelector('[data-i]')&&/[぀-ヿ一-鿿]/.test(b.textContent))continue;   // 問題のあいだ（英語を伏せて日本語の案内）
      R.n++;const W=b&&vis(b)?kgLocate(b,st,a.length):null;
      if(W&&W.length===a.length)R.box++;else if(R.fail.length<6)R.fail.push([st.key,st.phase||'',b?b.textContent.slice(0,60):'(no box)']);
      try{DV.on=true;DV.sig='';dvUpdate();if(kgLocate(document.getElementById('dvEn'),st,a.length))R.dv++;}catch(e){errs.push('dv '+e);}finally{DV.on=false;}
    }
  });
  PL.playing=false;PL.prog=null;PL.segs=[];
}
for(const [t,f] of SET){try{f();tab=t;render();}catch(e){errs.push('render '+t+' '+e);continue;}
  const P=driveProg();if(!P||seen.has(P.name))continue;seen.add(P.name);try{audit(P,P.pfx+'En');}catch(e){errs.push(P.name+' '+e);}}
try{store.wset.mins=10;wsBuild(1);tab='ws';render();audit(WS,'wsEn');seen.add('WS');}catch(e){errs.push('WS '+e);}
return {out,errs:errs.slice(0,8),seen:[...seen]};
})"""

async def wait_kg(ev, pg, sel, need=1, n=120):
    """sel の中で、読んでいる語（.kgc）が need 番目より後ろに進むまで待つ"""
    for _ in range(n):
        r = await ev("""(s=>{const e=document.querySelector(s);if(!e)return null;const c=e.querySelector('.kgc');return c?{i:[...e.querySelectorAll('[data-i]')].indexOf(c),d:e.querySelectorAll('.kgd').length,t:e.textContent.trim().slice(0,60),k:(KG.g&&KG.g.st||{}).key}:null;})""", sel)
        if r and r['i'] >= need: return r
        await pg.wait_for_timeout(250)
    return None

async def features(index):
    site = site_for(index); srv = serve(site, 9363)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
            ctx, pg, errs = await open_page(b, 9363, vp=(390, 844))
            ev = pg.evaluate
            # ---------- 1 語ごとの時刻 ----------
            r = await ev("""(()=>{const ks=Object.keys(DATA.wt),px={};ks.forEach(k=>{px[k.slice(0,2)]=(px[k.slice(0,2)]||0)+1;});
              let bad=[],n=0;ks.filter((k,i)=>i%13===0).forEach(k=>{n++;const a=wtOf(k),ix=AUDIO.index[k];
                if(!a||a.length<2||!ix||a.some((v,i)=>i&&v<a[i-1])||a[a.length-1]>ix[3]/10+5)bad.push(k);});
              const raw=String(DATA.wt[ks[0]]);DATA.wt['__t']='0,15,31';delete WTC['__t'];const old=wtOf('__t');delete DATA.wt['__t'];
              return {n:ks.length,px,bad:bad.slice(0,5),nbad:bad.length,checked:n,fmt:/^[0-9a-z]+$/.test(raw)&&raw.length%2===0,old,wtx:Object.keys(DATA.wtx||{}).length};})()""")
            print('   ', r)
            chk(r['n'] >= 70000 and all(r['px'].get(x, 0) > 1000 for x in ('e:', 'f:', 'v:', 'b:')), f"1 語ごとの時刻 {r['n']}（男性・女性・いろいろな人・イギリス英語の声 {r['px']}）")
            chk(r['fmt'] and r['old'] == [0, 15, 31] and r['nbad'] == 0, f"1 新しい形（36進数2けたの差）・前の形も読める・時刻が音声の長さの中で順に並ぶ（{r['checked']}本を確かめた） {r['bad']}")
            # ---------- 2 位置合わせ ----------
            r = await ev("""(()=>{const box=document.createElement('p');box.className='board-en';document.body.appendChild(box);const T=(en,st,n)=>{box.innerHTML=enHTML(en);const W=kgLocate(box,st,n);return W?W.map(w=>w.textContent).join(' '):null;};
              const o={mark:T('○ I like it.',{key:'e:zz',dv:{en:'○ I like it.'}},3),arrow:T('want to → wanna',{key:'e:zz',dv:{en:'want to → wanna'}},2),
                parts:(()=>{const st={key:'e:zz-p1',dv:{id:'zz',parts:[{t:'I want to'},{t:'go home'}],cur:1}};box.innerHTML=enHTML('I want to',0)+' '+enHTML('go home',3);const W=kgLocate(box,st,2);return W?W.map(w=>w.textContent).join(' '):null;})(),
                caps:T('I WANT to GO to the STORE.',{key:'e:zz',dv:{en:'I WANT to GO to the STORE.'}},3),
                label:T('1 light ／ 2 right',{key:'e:zz',dv:{en:'1 light ／ 2 right'}},2),
                other:T('Hello there.',{key:'e:zz',dv:{en:'Good morning.'}},2),
                frag:T('Could you turn off the light?',{key:'e:zz~1',bk:'the light?'},2)};box.remove();return o;})()""")
            print('   ', r)
            chk(r['mark'] == 'I like it.' and r['arrow'] == 'want to' and r['parts'] == 'go home', f"2 ○×の印・「A → B」・区切ったかたまり（いまのかたまり） {r['mark']} ／ {r['arrow']} ／ {r['parts']}")
            chk(r['caps'] == 'WANT GO STORE.' and r['frag'] == 'the light?' and r['label'] is None and r['other'] is None, f"2 強く読む語だけ・後ろから少しずつ・番号（読まない）・ちがう文には色をつけない {r}")
            # ---------- 3 どの番組でも ----------
            r = await ev(AUDIT + '(25)')
            tot = [sum(v['n'] for v in r['out'].values()), sum(v['box'] for v in r['out'].values()), sum(v['dv'] for v in r['out'].values())]
            bad = {k: v['fail'] for k, v in r['out'].items() if v['box'] < v['n']}
            print('   ', {k: (v['n'], v['box']) for k, v in r['out'].items()})
            chk(len(r['seen']) >= 28 and tot[0] >= 3000 and tot[1] == tot[0] and not r['errs'], f"3 どの番組でも、時刻のある英文はボードで位置が合う（{len(r['seen'])}番組・{tot[1]}/{tot[0]}） {bad} {r['errs']}")
            chk(tot[2] == tot[0], f"3 ドライブモードの英文でも位置が合う {tot[2]}/{tot[0]}")
            # ---------- 4 実際に流す ----------
            await ev("""(()=>{store.settings.kara='on';store.wset.mins=5;store.wset.n=0;store.wset.theme='0';wsBuild(1);go('ws');render();
              WS.unitIdx=Math.max(0,WS.units.findIndex(u=>u.kind==='p'&&u.p.en.split(' ').length>=4));startProg(WS);})()""")
            r = await wait_kg(ev, pg, '#wsEn', 1)
            chk(bool(r), f"4 セット練習：読んでいる語に色 {r}")
            await ev("pausePL()")
            chk(await ev("document.querySelectorAll('.kgc,.kgd').length") == 0, '4 止めると色が消える')
            await ev("""(()=>{store.tk.voice='mix';store.tk.sub='talk';go('talk');render();const P=TK;P.unitIdx=Math.max(0,P.units.findIndex(d=>d.lines.length>=4&&d.lines[0].en.split(' ').length>=4));P.onUnit(P);startProg(P);})()""")
            r = await wait_kg(ev, pg, '#tkEn', 1)
            r2 = await wait_kg(ev, pg, '#tkScript .line.now .kgt', 1, 20)
            chk(bool(r) and bool(r2) and r['k'][:2] in ('v:', 'f:', 'm:', 'e:'), f"4 会話（いろいろな声）：ボードと台本の行に色 {r} {r2}")
            await ev("pausePL()")
            await ev("""(()=>{store.settings.voice='female';store.wd.sub='word';store.lt.pattern='e';go('word');render();const P=LT4;P.unitIdx=Math.max(0,P.units.findIndex(p=>p.xe&&p.xe.split(' ').length>=6&&AUDIO.index['f:'+p.id+'x']));P.onUnit(P);startProg(P);})()""")
            r = await wait_kg(ev, pg, '#wlEn', 2, 160)
            chk(bool(r) and str(r['k']).startswith('f:'), f"4 単語の例文（女性の声）：読んでいる語に色 {r}")
            await ev("pausePL();store.settings.voice='ryan'")
            await ev("""(()=>{store.tk.sub='long';go('talk');render();const P=LG;P.unitIdx=0;P.onUnit(P);startProg(P);})()""")
            r = await wait_kg(ev, pg, '#lgEn', 2, 160)
            chk(bool(r), f"4 長めのリスニング：読んでいる語に色 {r}")
            await ev("openDrive()")
            r = await wait_kg(ev, pg, '#dvEn', 1, 80)
            chk(bool(r), f"4 ドライブモードの大きな英文にも色 {r}")
            await ev("closeDrive();pausePL()")
            # ---------- 5 確認クイズの答え ----------
            r = await ev("""(()=>{const d=DS.base.dialogs.find(x=>DATA.cq&&DATA.cq[x.id]);const c=DATA.cq[d.id];const P={line:-2,qa:'a'};const a=qaText(d,P);P.qa='q';const q=qaText(d,P);
              return {a:a.en===esc(c.a)&&a.ja.includes(esc(c.q)),q:q.en===esc(c.q)};})()""")
            chk(r['a'] and r['q'], f"5 確認クイズ：答えのあいだは答えの英文をボードに（質問は下に小さく） {r}")
            await pg.set_viewport_size({'width': 360, 'height': 740})
            over = await ev("""(()=>{const out=[];const W=document.documentElement.clientWidth;for(const [t,f] of [['ws',()=>{}],['talk',()=>{store.tk.sub='talk';}],['word',()=>{store.wd.sub='word';}]]){f();go(t);render();
              if(document.documentElement.scrollWidth>W+1)out.push(t+':'+document.documentElement.scrollWidth);}return out;})()""")
            chk(not over, f'360px で横にはみ出さない {over}')
            e = real_errors(errs)
            chk(not e, f'エラーなし {e[:3]}')
            await b.close()
    finally:
        srv.terminate()
    print(f'\n==== OK {len(ok)} ／ NG {len(ng)}')
    for m in ng: print('NG:', m)

if __name__ == '__main__':
    idx = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(HERE), '..', 'index.html')
    asyncio.run(features(idx))
