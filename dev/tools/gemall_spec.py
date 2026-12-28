"""英会話アプリの公開の教材を「すべて」1つの Word ファイルにするための中身（JSON）を作る（12/28）。
使い方：OUT=作業フォルダ/gemall_spec.json python3 dev/tools/gemall_spec.py → node dev/tools/gemall_docx.js 作業フォルダ/gemall_spec.json 出力.docx
単語・熟語・使い分け・発音の教材も入れる。Node の all_docx.js が Word にする"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
if False:
    D = json.load(open('/tmp/DATA.json'))
else:
    REPO = os.path.join(HERE, '..', '..'); sys.path.insert(0, os.path.join(REPO, 'dev', 'tools')); sys.path.insert(0, os.path.join(REPO, 'dev', 'lib'))
    from codefile import read_full
    from packlib import span
    D = span(read_full(os.path.join(REPO, 'index.html')), 'DATA')[0]
B = []
def h1(t): B.append({'t': 'h1', 'x': t})
def h2(t): B.append({'t': 'h2', 'x': t})
def h3(t): B.append({'t': 'h3', 'x': t})
def note(t): B.append({'t': 'note', 'x': t})
def pair(en, ja, who=None, ipa=None): B.append({'t': 'pair', 'en': en, 'ja': ja, 'who': who, 'ipa': ipa})
def qa(q, qj, a, aj): B.append({'t': 'qa', 'q': q, 'qj': qj, 'a': a, 'aj': aj})
lv = lambda n: f'（Lv{n}）' if n else ''
SPK = {'you': 'You', 'coworker2': 'Coworker 2', 'inner': 'Inner voice（心の声）'}
sp = lambda x: SPK.get(x, x[:1].upper() + x[1:])
cnt = {}

# ---------- 1 会話（場面別） ----------
h1('1 会話（場面別）'); note('You の行があなたの役、ほかの行が相手の役です。会話のあとに、内容についての質問と答えがあります。')
for g in D['tgroups']:
    h2(g['name'])
    for cid, cname in g['cats']:
        ds = [x for x in D['dialogs'] if x['cat'] == cid]
        if not ds: continue
        h3(cname)
        for d in ds:
            B.append({'t': 'h4', 'x': d['title'] + lv(d.get('lv'))}); note(d.get('desc', ''))
            for l in d['lines']: pair(l['en'], l['ja'], sp(l['sp']))
            q = D['cq'].get(d['id'])
            if q: qa(q['q'], q['qj'], q['a'], q['aj'])
cnt['会話'] = len(D['dialogs'])
# ---------- 2 自然な会話 ----------
h1('2 自然な会話（くだけた会話）')
for u in D['nat']['items']:
    h3(u['title'] + lv(u.get('lv'))); note(u.get('desc', ''))
    for l in u['lines']: pair(l['en'], l['ja'], l['sp'])
# ---------- 3 一日を話す ----------
h1('3 一日を話す（相手の質問と、自分の答え）')
for u in D['day']['stories']:
    h3(u['t'] + lv(u.get('lv'))); note(u.get('sit', ''))
    for l in u['ls']: pair(l['en'], l['ja'], 'Partner' if l['s'] == 'q' else 'You')
# ---------- 4 応答 ----------
h1('4 応答（聞かれたら、こう返す）')
for r in D['resp']: qa(r['q'], r['ja'], r['a'], r['aj'])
# ---------- 5 長めのリスニング ----------
h1('5 長めのリスニング')
lc = {c['id']: c['name'] for c in D['long']['cats']}
for c in D['long']['cats']:
    us = [u for u in D['long']['items'] if u['cat'] == c['id']]
    if not us: continue
    h2(c['name'])
    for u in us:
        h3(u['title'] + lv(u.get('lv'))); note(u.get('desc', ''))
        for l in u['ss']: pair(l['en'], l['ja'])
        for q in u.get('qs', []): qa(q['q'], q['qj'], q['a'], q['aj'])
# ---------- 6 モチベーション ----------
h1('6 モチベーション（筋トレ編「限界を超えろ」コーチの言葉）')
for u in D['mot']['items']:
    if u.get('call'): h3('声出し　' + u['title'])
    else: h3(f"第{u['ch']}章　{u['title']}（{u['tj'].split('。')[1] if '。' in u['tj'] else u['tj']}）")
    for l in u['ss']: pair(l['en'], l['ja'])
    if u.get('ex'):
        B.append({'t': 'h4', 'x': '大事な表現'})
        for x in u['ex']: pair(x['en'], x['ja'])
# ---------- 7 フレーズ ----------
h1('7 フレーズ')
cat = {c['id']: c for c in D['cats']}
for g in D['groups1']:
    ps = [p for p in D['phrases'] if p.get('grp') == g['id']]
    if not ps: continue
    h2(g['name']); last = None
    for p in ps:
        if p['cat'] != last:
            c = cat.get(p['cat'], {}); h3(c.get('full') or c.get('name') or p['cat']); last = p['cat']
        pair(p['en'], p['ja'])
# ---------- 8 構文 ----------
h1('8 構文（型）と例文')
h2('よく使う構文（頭のかたまり）')
for k in D['kb']['items']: pair(k['en'], k['ja'])
h2('構文ごとの例文')
c2 = {c['id']: c for c in D['cats2']}; last = None
for p in D['phrases2']:
    if p['cat'] != last: h3(c2[p['cat']].get('full') or c2[p['cat']]['name']); last = p['cat']
    pair(p['en'], p['ja'])
# ---------- 9 文法 ----------
h1('9 文法の例文')
gc = {c['id']: c['name'] for c in D['gram']['cats']}; last = None
for g in D['gram']['items']:
    if g['cat'] != last: h2(gc.get(g['cat'], '')); last = g['cat']
    h3(g['title'] + ('　' + g['pat'] if g.get('pat') else ''))
    for x in g.get('ex', []) + g.get('qz', []): pair(x['en'], x['ja'])
# ---------- 10 言いかえ・広げる・つなげる ----------
h1('10 言いかえ・文を広げる・つなげて言う')
h2('言いかえ（同じ意味のいろいろな言い方）')
for p in D['para']:
    h3(f"{p['en']}（{p['ja']}）")
    for a in p['alts']: pair(a['en'], a['ja'])
h2('1文を広げる（短い文 → 長い文）')
for u in D['grow']:
    h3(u['topic'])
    for x in u['ss']: pair(x['en'], x['ja'])
h2('積み上げ（語 → かたまり → 文）')
for u in D['stack']: pair(' → '.join(u['ss']), u['ja'])
h2('かたまりでつなげて言う文')
for x in D['blk']['sents']: pair(x['en'], x['ja'])
h2('くだけた言い方（音の変化）')
for u in D['red']['units']: pair(f"{u['en']} → {u['cas']}", u['ja'])
h2('数字・値段・時間')
nc = {c['id']: c['name'] for c in D['num']['cats']}
for c in nc:
    h3(nc[c])
    for u in D['num']['units']:
        if u['cat'] == c: pair(u['en'], u['ja'])
# ---------- 11 発音 ----------
h1('11 発音（まぎらわしい音・アクセント・カタカナ語）')
note('/ / の中は発音記号です。')
mc = {c['id']: c['name'] for c in D['mp']['cats']}; last = None
h2('まぎらわしい音の組（L と R など）')
for u in D['mp']['units']:
    if u['cat'] != last: h3(mc.get(u['cat'], '')); last = u['cat']
    for sd in ('a', 'b'):
        x = u[sd]; en = x['w'] + ('　' + x['xe'] if x.get('xe') else ''); ja = x['ja'] + ('　' + x['xj'] if x.get('xj') else '')
        pair(en, ja, ipa=x.get('ipa') or None)
pc = {c['id']: c['name'] for c in D['pr']['cats']}; last = None
h2('アクセント・強く読むところ・上げ下げ')
DIR = {'fall': '（下げ調子）', 'rise': '（上げ調子）'}
for u in D['pr']['units']:
    if u['cat'] != last: h3(pc.get(u['cat'], '')); last = u['cat']
    t = u['type']
    if t == 'pair':
        for sd in ('a', 'b'):
            x = u[sd]; pair(f"{u['w']}（{x.get('pos', '')}）　{x.get('xe', '')}", f"{x['ja']}　{x.get('xj', '')}", ipa=x.get('ipa'))
    elif t == 'tone':
        for sd in ('a', 'b'):
            x = u[sd]; pair(x['en'] + DIR.get(x.get('dir'), ''), x['ja'])
    elif t == 'rhythm':
        pair(f"{u['en']}　（強く：{u['disp']}）", u['ja'])
    elif t == 'focus':
        pair(u['en'], u['ja'])
        for v in u['vs']: pair(v['disp'], v['ja'])
    elif t == 'group':
        h4 = u.get('name', ''); B.append({'t': 'h4', 'x': h4}); note(u.get('exp', ''))
        for w in u.get('ws', []): pair(w['w'] + ('　' + w['xe'] if w.get('xe') else ''), w.get('ja', '') + ('　' + w['xj'] if w.get('xj') else ''), ipa=w.get('ipa'))
h2('カタカナ語と英語の発音のちがい')
for u in D['kt']: pair(f"{u['en']}（カタカナ：{u['kana']}）", f"{u['ja']}。{u['x']}", ipa=u.get('ipa'))
# ---------- 12 単語 ----------
h1('12 単語'); note('語 /発音記号/ 品詞・意味、その下に例文と訳。')
c4 = {c['id']: c for c in D['cats4']}; last = None
g4 = {g['id']: g['name'] for g in D.get('groups4', [])}; lastg = None
def grouped(ws):
    """グループ → 分類 の順にまとめる（最初に出てきた順。分類の中は元の順）"""
    order = []; by = {}
    for w in ws:
        k = (w.get('grp'), w['cat'])
        if k not in by: by[k] = []; order.append(k)
        by[k].append(w)
    go = list(dict.fromkeys(k[0] for k in order))
    return [w for g in go for k in order if k[0] == g for w in by[k]]
for w in grouped(D['phrases4']):
    if w.get('grp') != lastg: h2(g4.get(w.get('grp'), '単語')); lastg = w.get('grp')
    if w['cat'] != last: h3(c4.get(w['cat'], {}).get('full') or c4.get(w['cat'], {}).get('name') or w['cat']); last = w['cat']
    B.append({'t': 'word', 'en': w['en'], 'ipa': w.get('ipa'), 'pos': w.get('pos', ''), 'ja': w['ja'], 'xe': w.get('xe', ''), 'xj': w.get('xj', '')})
# ---------- 13 熟語 ----------
h1('13 熟語（句動詞・よく使う言い回し）')
c5 = {c['id']: c for c in D['cats5']}; g5 = {g['id']: g['name'] for g in D.get('groups5', [])}; last = None; lastg = None
for w in grouped(D['phrases5']):
    if w.get('grp') != lastg: h2(g5.get(w.get('grp'), '熟語')); lastg = w.get('grp')
    if w['cat'] != last: h3(c5.get(w['cat'], {}).get('full') or c5.get(w['cat'], {}).get('name') or w['cat']); last = w['cat']
    B.append({'t': 'word', 'en': w['en'], 'ipa': w.get('ipa'), 'pos': w.get('pos', ''), 'ja': w['ja'], 'xe': w.get('xe', ''), 'xj': w.get('xj', '')})
# ---------- 14 使い分け ----------
h1('14 1つの語のいろいろな意味（使い分け）')
for u in D['poly']['units']:
    h3(u['en'])
    for s in u['senses']: pair(s['xe'], f"〔{s['ja']}〕{s['xj']}")

json.dump(B, open(os.environ.get('OUT', 'gemall_spec.json'), 'w'), ensure_ascii=False)
n = {}
for b in B: n[b['t']] = n.get(b['t'], 0) + 1
chars = sum(len(json.dumps(b, ensure_ascii=False)) for b in B)
print(n, 'approx chars', chars)
