"""2026-12-27a（セット練習：区切りの声をなくし、次のセットへ自動で進む・区切りの案内を短く）を、ヘッドレスのブラウザで確かめる
  python3 dev/test/features_1227a.py [index.html]
1 区切りの案内は短い声（おさらいです・新しいものです・確認です など）。「まねして言ってみましょう」はなし。次のセット・セット完了は声なし
2 区切りの声（今日の◯セット目・ふり返り・目標）は、つなげる音声の合図にも入らない（progCueNames が空・設定の行もなし）
3 自動で次のセットへ：一覧の最後まで来ると、次の1セットを組んで後ろに足す（「続けるときは」の声はなし）。
  同じ新しいものは入らない。設定「止まる」・「3分だけ」「今日の長さで選ぶ」は足さない
4 声のない区切りを通りすぎても、前のセットを1セットに数え（記録・今日のセット数）、次のセットの始まりを記録する。声は出さない
5 本当に流す：つなげる音声に、2つ目のセットより先まで入る（画面が消えていても止まらない）
6 画面：設定「セットのあと」・一覧は、いまのセットの次まで＋「このあとも自動で」・続きからのボタンの字・360px ではみ出さない
7 お知らせ・記録の設定に「セットの終わりを声で」がない・ページのエラー"""
import asyncio, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
from pwh import site_for, serve, open_page, real_errors
from playwright.async_api import async_playwright
ng = []; ok = []
def chk(c, m):
    (ok if c else ng).append(m); print(('OK ' if c else 'NG ') + m)
SPY = "(()=>{window.__q=[];const f=window.queueCue;window.queueCue=function(k){window.__q.push(k);return f.apply(this,arguments);};})()"
async def features(index):
    index = index or os.path.join(REPO, 'index.html')
    site = site_for(index); srv = serve(site, 9402)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch()
            ctx, pg, errs = await open_page(b, 9402, vp=(360, 760), ready=False)
            ev = pg.evaluate
            for _ in range(480):
                if await ev("typeof A!=='undefined'&&A.ready&&typeof DS!=='undefined'&&!!DS.base"): break
                await asyncio.sleep(0.5)
            await ev("A.saveStop=true")
            await ev(SPY)
            # ---------- 1 ----------
            r1 = await ev("""(()=>{const k={};for(const s of ['rv','nw','ck','th','fth','ffit','ffitp','fday'])k[s]=WSEC[s][0];
              const has=Object.values(k).every(x=>!!AUDIO.index['j:'+x]),txt=Object.values(k).map(x=>DATA.ann[x]);
              store.wset.mim='on';const nw=WS.build({kind:'a',sec:'nw',key:'j:'+WSEC.nw[0]}).map(s=>s.key);
              const sil=['nx','ok'].map(s=>WS.build({kind:'a',sec:s,key:'j:'+WSEC[s][0]}).every(x=>x.key.startsWith('s:')));
              const bk=/c-wsbk2/.test(mixSteps.toString())||/c-wsbk2/.test(document.documentElement.innerHTML);
              return {k,has,txt,nw,sil,bk,go:WSEC.go[0]};})()""")
            chk(r1['k'] == {'rv': 'c-wsrv3', 'nw': 'c-wsnw2', 'ck': 'c-wsck2', 'th': 'c-wsth2', 'fth': 'c-wsthd2', 'ffit': 'c-wsffit3', 'ffitp': 'c-wsffit3', 'fday': 'c-wsfday2'}
                and r1['has'] and all(len(t) <= 16 for t in r1['txt']) and not any('j:c-wsrep' == x for x in r1['nw']) and r1['sil'] == [True, True] and r1['bk'],
                f"1 短い案内 {r1['txt']}・新しく覚えるの前 {r1['nw']}・次のセット／セット完了は声なし {r1['sil']}")
            # ---------- 2 ----------
            r2 = await ev("""(()=>{store.wset.auto='on';store.wset.once=false;wsBuild(2);const a=progCueNames(WS),b=progOn();
              return {a,b,end:store.wset.items.some(x=>x.k==='a'&&x.sec==='end')};})()""")
            chk(r2['a'] == [] and r2['b'] is False and not r2['end'], f"2 区切りの声の合図なし {r2['a']}・progOn {r2['b']}・「続けるときは」なし {not r2['end']}")
            # ---------- 3 ----------
            r3 = await ev("""(()=>{const w=store.wset;w.auto='on';wsBuild(1);const n0=WS.units.length,i0=w.items.length;
              const t0=performance.now();let pos={list:WS.units,idx:WS.units.length-1},grow=0;
              for(let j=0;j<8;j++){const nx=sxNext(WS,{list:WS.units,idx:WS.units.length-1});if(!nx)break;grow++;}
              const ms=performance.now()-t0,n1=WS.units.length;
              const sets=[];let cur=null;for(const it of w.items){if(it.k==='a'&&(it.sec==='go'||it.sec==='nx')){cur={s:it.sec,nw:[]};sets.push(cur);continue;}if(it.k==='a')continue;if(cur&&it.sec==='nw')cur.nw.push(it.id);}
              const all=sets.flatMap(s=>s.nw),dup=all.length-new Set(all).size;
              const same=w.items.length===WS.units.length&&w.items.every((it,i)=>it.k==='a'?WS.units[i].kind==='a'&&WS.units[i].sec===it.sec:WS.units[i].id===it.id);
              const end=w.items.some(x=>x.k==='a'&&x.sec==='end');
              // 止まる・3分だけ・今日の長さ
              w.auto='off';wsBuild(1);const offEnd=w.items.some(x=>x.k==='a'&&x.sec==='end'),offNx=sxNext(WS,{list:WS.units,idx:WS.units.length-1});
              w.auto='on';wsTimeGo(3,'3分だけ',true);try{pausePL();}catch(e){}const once=w.once,onceNx=sxNext(WS,{list:WS.units,idx:WS.units.length-1});
              w.auto='on';wsBuild(1);
              return {n0,n1,i0,grow,ms:Math.round(ms),sets:sets.map(s=>s.s),dup,same,end,offEnd,offNx:!!offNx,once,onceNx:!!onceNx,ext:w.ext,cnt:w.cnt};})()""")
            chk(r3['grow'] == 8 and r3['n1'] > r3['n0'] and r3['sets'][0] == 'go' and all(s == 'nx' for s in r3['sets'][1:]) and len(r3['sets']) == 9 and r3['dup'] == 0 and r3['same'] and not r3['end'],
                f"3 自動で足す：{r3['n0']}→{r3['n1']}項目・{len(r3['sets'])}セット・同じ新しいもの {r3['dup']}・一覧と記録がそろう {r3['same']}・{r3['ms']}ms")
            chk(r3['offEnd'] and not r3['offNx'] and r3['once'] and not r3['onceNx'] and r3['ms'] < 4000,
                f"3 止まる（「続けるときは」あり {r3['offEnd']}・足さない {not r3['offNx']}）・3分だけ（once {r3['once']}・足さない {not r3['onceNx']}）")
            # ---------- 4 ----------
            await ev("window.__q=[]")
            r4 = await ev("""(()=>{const w=store.wset;w.auto='on';wsBuild(1);sxNext(WS,{list:WS.units,idx:WS.units.length-1});const U=WS.units,k=dayKey();
              const ok1=U.findIndex(u=>u.kind==='a'&&u.sec==='ok'),nx=ok1+1;const first=U.findIndex((u,i)=>i>nx&&!(u.kind==='a'&&(u.sec==='ok'||u.sec==='nx')));
              const n0=w.n||0,l0=w.log[k]||0;
              // 1つ目のセットの始まり（go）に入る
              w.idx=0;WS.unitIdx=0;WS.onUnit(WS);const t0=w.t0;
              // 1つ目のセットを聞いたことにする
              for(const id of wsSetIds(1))store.plays[id]=(store.plays[id]||0)+1;
              // 最後の項目にいて、声のない「セット完了」「次のセット」を通りすぎて、2つ目のセットの最初の声に入る
              w.idx=ok1-1;WS.unitIdx=ok1-1;WS.onUnit(WS);
              const before=w.cs;WS.unitIdx=first;WS.onUnit(WS);
              return {ok1,nx,first,gap:first-(ok1-1),c:!!w.items[ok1].c,n:(w.n||0)-n0,l:(w.log[k]||0)-l0,newSet:w.cs!==before&&w.t0>=t0,hist:(w.hist||[])[0]&&w.hist[0].nw.length>=0,q:window.__q.slice()};})()""")
            chk(r4['c'] and r4['n'] == 1 and r4['l'] == 1 and r4['newSet'] and r4['gap'] <= 4 and not r4['q'],
                f"4 声のない区切りを通りすぎて：1セットに数える（{r4['n']}・今日 +{r4['l']}）・次のセットの始まり {r4['newSet']}・声 {r4['q']}")
            # 最後のセットの「セット完了」で終わったとき（止まる設定）
            r4b = await ev("""(()=>{const w=store.wset;w.auto='off';wsBuild(1);const U=WS.units,ok=U.findIndex(u=>u.kind==='a'&&u.sec==='ok');
              w.idx=0;WS.unitIdx=0;WS.onUnit(WS);for(const id of wsSetIds(1))store.plays[id]=(store.plays[id]||0)+1;
              const n0=w.n;w.idx=ok-1;WS.unitIdx=ok-1;WS.onUnit(WS);WS.unitIdx=U.length-1;WS.onUnit(WS);
              const a={c:!!w.items[ok].c,n:w.n-n0,last:U[U.length-1].sec};
              wsBuild(1);const ok2=WS.units.findIndex(u=>u.kind==='a'&&u.sec==='ok');WS.units.splice(ok2+1);w.items.splice(ok2+1);
              w.idx=0;WS.unitIdx=0;WS.onUnit(WS);for(const id of wsSetIds(1))store.plays[id]=(store.plays[id]||0)+1;const n1=w.n;
              WS.onEnd(WS);a.endC=!!w.items[ok2].c;a.endN=w.n-n1;w.auto='on';return a;})()""")
            chk(r4b['c'] and r4b['n'] == 1 and r4b['last'] == 'end' and r4b['endC'] and r4b['endN'] == 1,
                f"4 止まる設定：「続けるときは」に入ったときに数える {r4b}")
            # ---------- 5 ----------
            r5 = await ev("""(async()=>{const w=store.wset;w.auto='on';w.mins=3;go('ws');render();const t0=performance.now();ACT.wsgo(1);const ms=Math.round(performance.now()-t0);
              for(let i=0;i<120&&!(PL.S&&PL.prog===WS);i++)await new Promise(r=>setTimeout(r,500));
              const S_=PL.S;if(!S_)return {none:true};
              const sets=new Set(S_.recs.map(r=>{let n=0;for(let k=0;k<=r.idx;k++){const u=r.list[k];if(u.kind==='a'&&(u.sec==='go'||u.sec==='nx'))n++;}return n;}));
              const silent=S_.recs.some(r=>r.unit.kind==='a'&&(r.unit.sec==='ok'||r.unit.sec==='nx'));
              const min=Math.round((S_.contentEnd)/60);const keys=S_.recs.flatMap(r=>r.steps.map(s=>s.key));
              const res={ms,ext:w.ext,n1:WS.units.length,sets:sets.size,complete:S_.complete,min,silent,cues:Object.keys(S_.cue),wsend:keys.includes('j:c-wsend'),rep:keys.includes('j:c-wsrep'),pset:keys.some(k=>/c-pset|c-wsrn|c-wsok|c-wsnx/.test(k))};
              pausePL();return res;})()""")
            chk(not r5.get('none') and r5['sets'] >= 3 and r5['ext'] >= 2 and r5['ms'] < 3000 and not r5['complete'] and not r5['silent'] and not r5['wsend'] and not r5['rep'] and not r5['pset']
                and all(c in ('ok', 'again') for c in r5['cues']),
                f"5 つなげる音声：{r5.get('sets')}セット分（自動で足した {r5.get('ext')}・{r5.get('ms')}ms）・約{r5.get('min')}分・最後まで組み終わりにしない {not r5.get('complete')}・区切りの声なし・合図 {r5.get('cues')}")
            # ---------- 6 ----------
            await ev("go('ws');render()"); await asyncio.sleep(0.5)
            r6 = await ev("""(()=>{const rows=[...view.querySelectorAll('.setrow')].map(e=>e.textContent);const w=store.wset;
              const auto=rows.find(t=>/セットのあと/.test(t))||'';
              const secs=[...view.querySelectorAll('#wsList .wssec')].length,note=/このあとも、自動で次のセット/.test((document.getElementById('wsList')||{}).textContent||'');
              const lt=wsLeftText({set:5,of:1,t:130}),lt2=wsLeftText({set:2,of:3,t:400});
              const SW=document.documentElement.scrollWidth,W=document.documentElement.clientWidth;
              const segs=[...view.querySelectorAll('[data-key="auto"]')].map(b=>({t:b.textContent,h:Math.round(b.getBoundingClientRect().height)}));
              return {auto,secs,note,lt,lt2,SW,W,segs,units:WS.units.length,hint:/「セットのあと」：/.test(view.textContent),old:/セットの終わりを声で/.test(view.textContent)};})()""")
            chk('自動で次へ' in r6['auto'] and '止まる' in r6['auto'] and r6['hint'] and r6['note'] and r6['secs'] <= 2 and r6['lt'].startswith('続けて5セット目')
                and r6['lt2'].startswith('3セット中の2セット目') and r6['SW'] <= r6['W'] and len(set(s['h'] for s in r6['segs'])) == 1 and not r6['old'],
                f"6 設定の行 {r6['auto']}・一覧 {r6['secs']}セット＋このあとも {r6['note']}（全 {r6['units']}項目）・ボタン {r6['lt']} ／ {r6['lt2']}・はみ出し {r6['SW']}/{r6['W']}・{r6['segs']}")
            await ev("document.querySelector('[data-key=\"auto\"]').scrollIntoView({block:'center'})"); await asyncio.sleep(0.3)
            os.makedirs('/tmp/shots', exist_ok=True); await pg.screenshot(path='/tmp/shots/1227a_set.png')
            # ---------- 7 ----------
            await ev("store.rec.sub='sum';go('rec');render()"); await asyncio.sleep(0.4)
            r7 = await ev("(w=>!!w&&/自動で進む/.test(w.t))(WHATSNEW.find(x=>x.v==='2026-12-27a'))&&APPV>='2026-12-27a'&&/進み具合を表示/.test(view.textContent)&&!/セットの終わりを声で/.test(view.textContent)")
            e = real_errors(errs)
            chk(r7 and not e, f"7 お知らせ {r7}・ページのエラー {e[:3]}")
            await b.close()
    finally:
        srv.terminate()
    print(f'==== OK {len(ok)} ／ NG {len(ng)}')
    return not ng
if __name__ == '__main__':
    sys.exit(0 if asyncio.run(features(sys.argv[1] if len(sys.argv) > 1 else None)) else 1)
