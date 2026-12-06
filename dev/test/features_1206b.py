"""2026-12-06b（構文コース）を、ヘッドレスのブラウザで確かめる
  python3 dev/test/features_1206b.py [index.html]   （index はひとつのファイルの形でも、公開する形でもよい）
1 教材：構文116（ステップ 50・44・22、働き13）・頭のかたまりの音声・例文（頭の位置）・言いかえ例文・新しい型31
2 画面：タブ「構文コース」・ステップの進み具合・続きから・一覧（見出し・言いかえ）・範囲
3 レッスンの流れ：説明 → 頭のかたまり → まねする → 会話の音（縮んだ形）か女性の声 → 例文（頭に色）→ 言いかえ → 言ってみる → おしまい
4 実際に流す：例文で頭のかたまりに色・カラオケ表示・言いかえの一覧
5 済み・続きから・今日やること・ホーム、セット練習のおさらいに構文、頭の早押し、ドライブモード、一覧から開く、360px"""
import asyncio, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pwh import site_for, serve, open_page, real_errors
from playwright.async_api import async_playwright
ng = []; ok = []
def chk(c, m):
    (ok if c else ng).append(m); print(('OK ' if c else 'NG ') + m)

async def features(index):
    site = site_for(index); srv = serve(site, 9362)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
            ctx, pg, errs = await open_page(b, 9362, vp=(390, 844))
            ev = pg.evaluate
            # ---------- 1 教材 ----------
            r = await ev("""(()=>{const miss=[],bad=[];let nex=0,npa=0,alt=0,altk=0;
              KBF.forEach(u=>{for(const k of [u.sk,u.fk,'j:'+u.id])if(!AUDIO.index[k])miss.push(k);if(u.rk&&!AUDIO.index[u.rk])miss.push(u.rk);
                u.ex.forEach(x=>{const p=BYID[x.id];nex++;if(!p||!AUDIO.index['e:'+x.id]||!AUDIO.index['j:'+x.id]){miss.push(x.id);return;}
                  const t=x.parts.map(q=>q.t).join(' ');if(t!==p.en||x.parts.filter(q=>q.s).length!==1)bad.push(x.id);});
                u.pa.forEach(x=>{npa++;if(!AUDIO.index[x.k])miss.push(x.k);});alt+=u.alt.length;altk+=u.alt.filter(a=>a.k&&KBID[a.k]).length;});
              const st=[1,2,3].map(r=>KBF.filter(u=>u.r===r).length);
              return {n:KBF.length,g:KB.groups.length,st,miss:miss.slice(0,6),nmiss:miss.length,bad:bad.slice(0,5),nex,npa,alt,altk,
                pa2:KBF.every(u=>u.pa.length>=2&&u.pa[0].tag==='base'),ex2:KBF.every(u=>u.ex.length>=2),red:KBF.filter(u=>u.rk).map(u=>u.red),
                cats:DS.jba.cats.length,ph:DS.jba.phrases.length,ptmiss:DS.jba.phrases.filter(p=>!AUDIO.index['e:'+p.id]||!AUDIO.index['j:'+p.id]).length,
                tab:TABS.some(t=>t.id==='kb'),cues:['c-kbintro','c-kbred','c-kbex','c-kbpara','c-kbsay','c-kbquick','c-kbt-pol','c-kbt-cas','c-kbt-sim','c-kbt-str','c-kbt-soft'].filter(c=>!AUDIO.index['j:'+c])};})()""")
            print('   ', r)
            chk(r['n'] == 116 and r['g'] == 13 and r['st'] == [50, 44, 22] and r['tab'], f"1 構文 {r['n']}（ステップ {r['st']}・働き {r['g']}）とタブ")
            chk(r['nmiss'] == 0 and not r['cues'], f"1 音声がそろっている（頭・説明・例文 {r['nex']}・言いかえ {r['npa']}・知らせる声） {r['miss']} {r['cues']}")
            chk(not r['bad'] and r['ex2'] and r['pa2'], f"1 例文の頭の位置（1か所に色・区切りをつなぐと元の文）・言いかえは もとの文＋2つ以上 {r['bad']}")
            chk(len(r['red']) >= 5 and r['altk'] >= 60, f"1 会話で縮んだ形（ブロックの音声） {r['red']}・ほかの構文を指す言いかえ {r['altk']}/{r['alt']}")
            chk(r['cats'] >= 117 and r['ph'] >= 720 and r['ptmiss'] == 0, f"1 型で覚える：{r['cats']}種類・{r['ph']}文（新しい型31をふくむ。音声つき）")
            # ---------- 2 画面 ----------
            r = await ev("""(()=>{store.kb.done={};store.kbc.pos=0;store.kbc.scope='all';store.kbc.order='seq';KBP.units=[];go('kb');store.kb.sub='course';render();
              const st=document.querySelectorAll('.kbst').length,go_=document.querySelector('[data-act=kbgo]'),h=document.querySelectorAll('#kcList .kbh').length,gh=document.querySelectorAll('#kcList .kbgh').length;
              const rows=document.querySelectorAll('#kcList .kbrow').length,alt=document.querySelectorAll('#kcList .kbalt').length,chips=document.querySelectorAll('[data-act=scope][data-for=KBP]').length;
              const sub=document.querySelectorAll('[data-act=kbsub]').length;return {st,go:go_?go_.textContent.replace(/\\s+/g,' ').trim():'',h,gh,rows,alt,chips,sub,u0:KBP.units[KBP.unitIdx].id,board:!!document.getElementById('kcEn')};})()""")
            print('   ', r)
            chk(r['st'] == 3 and 'はじめる' in r['go'] and '構文 1' in r['go'] and r['board'] and r['u0'] == 'kb-001', f"2 ステップ3つの進み具合・「はじめる：構文 1」・ボード {r['go'][:40]}")
            chk(r['h'] >= 1 and r['gh'] >= 5 and r['rows'] >= 30 and r['alt'] >= 30 and r['chips'] >= 20 and r['sub'] == 2, f"2 一覧（ステップ・働きの見出し・言いかえ）・範囲のボタン {r}")
            r = await ev("""(()=>{const bt=document.createElement('button');bt.dataset.for='KBP';const out={};for(const sc of ['r1','r2','r3','g-req','todo']){ACT.scope(sc,bt);out[sc]=KBP.units.length;}ACT.scope('all',bt);return out;})()""")
            chk(r['r1'] == 50 and r['r2'] == 44 and r['r3'] == 22 and r['g-req'] >= 6 and r['todo'] == 116, f"2 範囲：ステップ・働き・まだのもの {r}")
            # ---------- 3 レッスンの流れ ----------
            r = await ev("""(()=>{store.kb.ex=3;store.kb.para='on';store.kb.say=1;store.kb.ja='on';
              const u=KBID['kb-001'],s=kbSteps(u,KBP),k=s.map(x=>x.key).filter(x=>!x.startsWith('s:'));
              const v=KBF.find(x=>!x.rk&&x.fk&&x.fk.startsWith('f:')),s2=kbSteps(v,KBP).map(x=>x.key).filter(x=>!x.startsWith('s:'));
              return {k,u:u.id,sk:u.sk,rk:u.rk,mim:s.filter(x=>x.mim).length,think:s.filter(x=>x.think==='p').length,ans:s.filter(x=>x.ans).length,done:s[s.length-1].kbdone,
                exParts:s.filter(x=>x.dv&&x.dv.parts).length,pa:s.filter(x=>x.dv&&x.dv.pa).length,v:v.id,vsk:v.sk,vfk:v.fk,s2:s2.slice(0,4)};})()""")
            print('   ', r['k'])
            k = r['k']
            seq_ok = (k[0] == 'j:c-kbintro' and k[1] == 'j:kb-001' and k[2] == r['sk'] and k[3] == 'j:c-kbred' and k[4] == r['rk'] and k[5] == 'j:c-kbex'
                      and k.index('j:c-kbpara') > k.index('j:c-kbex') and 'j:c-kbt-pol' in k and k.index('j:c-kbsay') > k.index('j:c-kbpara'))
            chk(seq_ok, '3 流れ：コースの案内 → 説明 → 頭のかたまり → 「会話では」→ 縮んだ形（I wanna）→ 例文 → 言いかえ（ていねいに など）→ 言ってみる')
            chk(r['mim'] >= 6 and r['think'] == 1 and r['ans'] == 1 and r['done'] == 'kb-001' and r['exParts'] >= 7 and r['pa'] >= 5, f"3 まねする間 {r['mim']}・考える間（次へ＝言えた）・例文に頭の色 {r['exParts']}・言いかえの一覧 {r['pa']}・最後に「おしまい」")
            chk(r['s2'][1:3] == [r['vsk'], r['vfk']], f"3 縮んだ形のない構文は、頭のかたまり → 女性の声 {r['s2']}")
            r = await ev("""(()=>{const u=KBID['kb-020'],a=kbSteps(u,WS,{pattern:'jpe',rep:1,xshort:true}),b=kbSteps(u,WS,{pattern:'epj',rep:1,xshort:true});
              return {a:a.map(x=>x.key).filter(x=>!x.startsWith('s:')),at:a.filter(x=>x.think==='p').length,b:b.map(x=>x.key).filter(x=>!x.startsWith('s:')),bt:b.filter(x=>x.think==='m').length,sk:u.sk,m:mixUnit('kb-020').kind,i:unitInfo(mixUnit('kb-020')).who,say:sayKey('kb-020')};})()""")
            print('   ', r)
            chk(r['a'][:2] == ['j:kb-020', r['sk']] and r['at'] == 1 and r['b'][:2] == [r['sk'], 'j:kb-020'] and r['bt'] == 1 and r['m'] == 'kb' and '構文 20' in r['i'] and r['say'] == r['sk'], '3 おさらいの短い形：日→間→英（説明 → 頭）・英→間→日')
            # ---------- 4 実際に流す ----------
            await ev("""(()=>{store.settings.kara='on';store.kb.ex=2;go('kb');store.kb.sub='course';render();KBP.unitIdx=KBP.units.findIndex(u=>u.id==='kb-010');startProg(KBP);})()""")
            got = None
            for _ in range(80):
                await pg.wait_for_timeout(500)
                r = await ev("""(()=>{const e=document.getElementById('kcEn');if(!e)return null;const s=e.querySelector('.kbs');const c=e.querySelector('.kgc');return {ph:KBP.phase,kbs:s?s.textContent.trim():'',kgc:c?+c.dataset.i:-1,t:e.textContent.trim()};})()""")
                if r and r['kbs'] and r['kgc'] >= 2: got = r; break
            print('   ', r)
            chk(bool(got) and got['kbs'].lower().startswith('i need to'), f"4 例文：頭のかたまり（I need to）に色、読んでいる語にも色 {got}")
            r = await ev("""(()=>{const u=KBP.units[KBP.unitIdx],pa=u.pa.filter(x=>AUDIO.index[x.k]);KBP.cur={phase:'言いかえ',dv:kbPaDv(u,pa,1)};updKbBoard(KBP);const n=document.getElementById('kcNote');
              return {li:n.querySelectorAll('.kbpa li').length,cur:(n.querySelector('.kbpa li.cur .en')||{}).textContent||'',tag:(n.querySelector('.kbpa li.cur .kbtag')||{}).textContent||'',en:document.getElementById('kcEn').textContent.trim(),want:pa[1].en};})()""")
            chk(r['li'] >= 3 and r['cur'] == r['want'] and r['en'] == r['want'] and r['tag'], f"4 言いかえ：一覧（いまの文に色・ていねいに などの印）{r['tag']} {r['cur']}")
            await ev("pausePL()")
            # ---------- 5 済み・続きから・今日やること ----------
            r = await ev("""(()=>{KBP.onStep({phase:'おしまい',kbdone:'kb-001',dv:{}});const d=!!store.kb.done['kb-001'],nx=kbNext().id;go('kb');render();
              const g=document.querySelector('[data-act=kbgo]').textContent;const n1=document.querySelector('.kbst small').textContent;
              go('home');render();const td=[...document.querySelectorAll('#todoCard .tdi')].map(x=>x.textContent).find(t=>t.includes('構文コース'))||'';const hb=!!document.querySelector('.hbig[data-arg=kb]');
              ACT.kbgo();const u=KBP.units[KBP.unitIdx].id,pl=PL.prog===KBP;pausePL();return {d,nx,g:g.replace(/\\s+/g,' '),n1,td:td.replace(/\\s+/g,' ').slice(0,60),hb,u,pl};})()""")
            print('   ', r)
            chk(r['d'] and r['nx'] == 'kb-002' and '続きから' in r['g'] and '構文 2' in r['g'] and r['n1'].startswith('1'), f"5 おしまいで「済み」・進み具合・続きから構文 2 {r['g'][:30]}")
            chk('構文 2' in r['td'] and r['hb'] and r['u'] == 'kb-002' and r['pl'], f"5 ホームの今日やること（次の構文）・ホームのボタン・続けるで構文 2 から {r['td']}")
            r = await ev("""(()=>{const y=shiftDay(dayKey(),-3);store.srs['kb-001']={b:2,d:shiftDay(dayKey(),-1),n:1,f:y,t:y};store.wset.mins=5;store.wset.n=0;store.wset.theme='0';wsBuild(1);
              const it=store.wset.items,rv=it.filter(x=>x.sec==='rv').map(x=>x.id);const u=WS.units.find(x=>x.id==='kb-001');const s=u?WS.build(u):[];
              return {rv,has:rv.includes('kb-001'),th:s.filter(x=>x.think).length,first:s.map(x=>x.key).filter(x=>!x.startsWith('s:')).slice(0,3)};})()""")
            print('   ', r)
            chk(r['has'] and r['th'] == 1, f"5 セット練習のおさらいに構文（頭のかたまりを思い出す） {r['first']}")
            r = await ev("""(()=>{store.kb.done={};store.kbq.scope='done';store.kb.sub='quick';go('kb');render();const P=KBQ;const n0=P.units.length;const u=P.units[0],s=kbqSteps(u,P),k=s.map(x=>x.key).filter(x=>!x.startsWith('s:'));
              store.kb.done={'kb-001':dayKey(),'kb-002':dayKey()};P.rebuild(false);const n1=P.units.length;
              return {n0,n1,k,ticks:s.filter(x=>x.key==='e:c-tick').length,th:s.filter(x=>x.think==='p').length,ans:s.filter(x=>x.ans&&x.key===u.sk).length,board:!!document.getElementById('kqEn'),dp:driveProg()===KBQ};})()""")
            print('   ', r)
            chk(r['n0'] == 50 and r['n1'] == 2 and r['k'][0] == 'j:c-kbquick' and r['ticks'] == 3 and r['th'] == 1 and r['ans'] == 1 and r['board'] and r['dp'], f"5 頭の早押し：説明 → カウント3つ → 頭のかたまり（範囲：済み。まだないときはステップ1） {r['k'][:4]}")
            r = await ev("""(()=>{store.kb.sub='course';go('kb');render();DV.sig='';openDrive();dvUpdate();const t=document.getElementById('dvEn').textContent,l=document.getElementById('dvLabel').textContent;closeDrive();
              openItem('kb-030');const o=[tab,KBP.units[KBP.unitIdx].id];return {t,l,o};})()""")
            chk(bool(r['t']) and '構文' in r['l'] and r['o'] == ['kb', 'kb-030'], f"5 ドライブモード（構文コースの画面から）・一覧から開く {r}")
            await pg.set_viewport_size({'width': 360, 'height': 740})
            over = await ev("""(()=>{const out=[];const W=document.documentElement.clientWidth;for(const [t,f] of [['kb',()=>{store.kb.sub='course';}],['kb',()=>{store.kb.sub='quick';}],['home',()=>{}],['jba',()=>{store.jb.sub2='phrase';}]]){f();go(t);render();
              if(document.documentElement.scrollWidth>W+1)out.push(t+':'+document.documentElement.scrollWidth);}
              store.kb.sub='course';go('kb');render();const u=KBP.units[0],pa=u.pa;PL.prog=KBP;KBP.cur={dv:kbPaDv(u,pa,2)};updKbBoard(KBP);if(document.documentElement.scrollWidth>W+1)out.push('pa');PL.prog=null;return out;})()""")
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
