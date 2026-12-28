"""英会話アプリの教材（公開の教材）を、英語と日本語の文字起こしにする（Gemini に読み込ませる用、12/28）。
1つのドキュメントは 60KB まで（Google ドライブに作るときの1回の上限 64KB のため）。テーマごとに分ける"""
import json, html, os, hashlib, re, sys
# 使い方：LIMIT=2000000 OUT=作業フォルダ/big python3 dev/tools/gemdocs.py（リポジトリの index.html から作る）
#   → できた HTML を Google ドライブの create_file（contentMimeType text/html、base64Content にファイルの参照）で Google ドキュメントにする
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'lib'))
from codefile import read_full
from packlib import span
D = span(read_full(os.path.join(HERE, '..', '..', 'index.html')), 'DATA')[0]
E = lambda x: html.escape(x, quote=False)
LIMIT = int(os.environ.get('LIMIT', '60000'))
OUT = os.environ.get('OUT', 'docs'); os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT): os.remove(os.path.join(OUT, f))

SPK = {'you': 'You', 'coworker2': 'Coworker 2', 'inner': 'Inner voice（心の声）'}
def sp(x): return SPK.get(x, x[:1].upper() + x[1:])
def line(en, ja, who=None):
    w = f'{E(who)}: ' if who else ''
    return f'<p>{w}{E(en)}<br>{E(ja)}</p>'
def lv(n): return f'（Lv{n}）' if n else ''

HOWTO = {
 'conv': '会話の英語と日本語（You の行があなたの役、ほかの行が相手の役）',
 'phr': '短いフレーズの英語と日本語',
 'other': '英語と日本語',
 'mot': 'コーチの言葉（英語と日本語）',
}
docs = []   # (題, 説明, [(見出し, ブロック)])
FAM = []   # (家族の名前, 種類, [(グループ, h2, html)])
def pack(title, kind, blocks, fam=None):
    """同じ家族（会話・フレーズ など）のブロックは、続けて 60KB いっぱいまで詰める"""
    fam = fam or title
    if FAM and FAM[-1][0] == fam: FAM[-1][2].extend((title, h, b) for h, b in blocks)
    else: FAM.append((fam, kind, [(title, h, b) for h, b in blocks]))
def flush():
    for fam, kind, blocks in FAM:
        parts = []; cur = []; size = 0; last = None
        for g, h2, b in blocks:
            n = len(b.encode()) + (len(h2.encode()) + 9 if h2 != last else 0)
            if cur and size + n > LIMIT + 1800: parts.append(cur); cur = []; size = 0; n = len(b.encode()) + len(h2.encode()) + 9
            cur.append((g, h2, b)); size += n; last = h2
        if cur: parts.append(cur)
        for i, p in enumerate(parts):
            gs = list(dict.fromkeys(g for g, _, _ in p))
            sub = '・'.join(x.split('：', 1)[-1] for x in gs) if fam != gs[0] or len(gs) > 1 else ''
            t = fam if len(parts) == 1 else fam + f' {i + 1}' + (f'（{sub}）' if sub and sub != fam else '')
            docs.append((t, kind, [(h2, b) for _, h2, b in p]))

# ---- 1 会話（場面ごと） ----
tg = D['tgroups']; dcount = 0
for g in tg:
    blocks = []
    for cid, cname in g['cats']:
        for d in [x for x in D['dialogs'] if x['cat'] == cid]:
            b = f"<h3>{E(d['title'])}{lv(d.get('lv'))}</h3><p><i>{E(d.get('desc', ''))}</i></p>" + ''.join(line(l['en'], l['ja'], sp(l['sp'])) for l in d['lines'])
            blocks.append((cname, b)); dcount += 1
    pack('会話：' + g['name'], 'conv', blocks, fam='会話（場面別）')
assert dcount == len(D['dialogs']), (dcount, len(D['dialogs']))
# ---- 2 自然な会話 ----
pack('自然な会話', 'conv', fam='会話の練習（自然な会話・一日を話す・応答）', blocks=[('自然な会話', f"<h3>{E(u['title'])}{lv(u.get('lv'))}</h3><p><i>{E(u.get('desc', ''))}</i></p>" + ''.join(line(l['en'], l['ja'], l['sp']) for l in u['lines'])) for u in D['nat']['items']])
# ---- 3 一日を話す・応答 ----
bl = [('一日を話す（相手の質問と、自分の答え）', f"<h3>{E(u['t'])}{lv(u.get('lv'))}</h3><p><i>{E(u.get('sit', ''))}</i></p>" + ''.join(line(l['en'], l['ja'], 'Partner' if l['s'] == 'q' else 'You') for l in u['ls'])) for u in D['day']['stories']]
bl += [('応答（聞かれたら、こう返す）', f"<p><b>Q:</b> {E(r['q'])}<br>{E(r['ja'])}<br><b>A:</b> {E(r['a'])}<br>{E(r['aj'])}</p>") for r in D['resp']]
pack('一日を話す・応答', 'conv', bl, fam='会話の練習（自然な会話・一日を話す・応答）')
# ---- 4 長めのリスニング ----
lc = {c['id']: c['name'] for c in D['long']['cats']}
pack('長めのリスニング', 'other', [(lc.get(u['cat'], ''), f"<h3>{E(u['title'])}{lv(u.get('lv'))}</h3><p><i>{E(u.get('desc', ''))}</i></p>" + ''.join(line(l['en'], l['ja']) for l in u['ss'])
                               + ''.join(f"<p><b>Q:</b> {E(q['q'])}（{E(q['qj'])}）<br><b>A:</b> {E(q['a'])}（{E(q['aj'])}）</p>" for q in u.get('qs', []))) for u in D['long']['items']])
# ---- 5 モチベーション ----
mb = []
for u in D['mot']['items']:
    h = '声出し' if u.get('call') else f"第{u['ch']}章"
    b = f"<h3>{h}　{E(u['title'])}（{E(u['tj'].split('。')[1] if not u.get('call') and '。' in u['tj'] else u['tj'].rstrip('。'))}）</h3>" + ''.join(line(l['en'], l['ja']) for l in u['ss'])
    if u.get('ex'): b += '<p><b>大事な表現</b></p>' + ''.join(line(x['en'], x['ja']) for x in u['ex'])
    mb.append(('筋トレ編「限界を超えろ」（コーチの言葉）', b))
pack('モチベーション（筋トレ）', 'mot', mb)
# ---- 6 フレーズ ----
cat = {c['id']: c for c in D['cats']}
for g in D['groups1']:
    ps = [p for p in D['phrases'] if p.get('grp') == g['id']]
    if not ps: continue
    order = []; byc = {}
    for p in ps:
        if p['cat'] not in byc: byc[p['cat']] = []; order.append(p['cat'])
        byc[p['cat']].append(p)
    blocks = []
    for c in order:
        name = cat.get(c, {}).get('full') or cat.get(c, {}).get('name') or c
        items = byc[c]
        for i in range(0, len(items), 15):
            blocks.append((name, ''.join(line(p['en'], p['ja']) for p in items[i:i + 15])))
    pack('フレーズ：' + g['name'], 'phr', blocks, fam='フレーズ（場面別・言葉の働き別 ほか）')
assert sum(1 for p in D['phrases'] if p.get('grp') in {g['id'] for g in D['groups1']}) == len(D['phrases'])
# ---- 7 構文（型） ----
c2 = {c['id']: c for c in D['cats2']}
order = []; byc = {}
for p in D['phrases2']:
    if p['cat'] not in byc: byc[p['cat']] = []; order.append(p['cat'])
    byc[p['cat']].append(p)
bl = [('よく使う構文（頭のかたまり）', ''.join(f"<p><b>{E(k['en'])}</b>　{E(k['ja'])}</p>" for k in D['kb']['items']))]
for c in order:
    bl.append((c2[c].get('full') or c2[c]['name'], ''.join(line(p['en'], p['ja']) for p in byc[c])))
pack('構文と例文', 'phr', bl, fam='構文と文法の例文')
# ---- 8 文法の例文 ----
gc = {c['id']: c['name'] for c in D['gram']['cats']}
pack('文法の例文', 'other', fam='構文と文法の例文', blocks=[(gc.get(g['cat'], ''), f"<h3>{E(g['title'])}　<i>{E(g.get('pat', ''))}</i></h3>" + ''.join(line(x['en'], x['ja']) for x in g.get('ex', []) + g.get('qz', []))) for g in D['gram']['items']])
# ---- 9 言いかえ・広げる・つなげる ----
bl = [('言いかえ（同じ意味のいろいろな言い方）', f"<h3>{E(p['en'])}（{E(p['ja'])}）</h3>" + ''.join(line(a['en'], a['ja']) for a in p['alts'])) for p in D['para']]
bl += [('1文を広げる（短い文 → 長い文）', f"<h3>{E(u['topic'])}</h3>" + ''.join(line(x['en'], x['ja']) for x in u['ss'])) for u in D['grow']]
bl += [('積み上げ（語 → かたまり → 文）', ''.join(f"<p>{' → '.join(E(x) for x in u['ss'])}<br>{E(u['ja'])}</p>" for u in D['stack'][i:i + 20])) for i in range(0, len(D['stack']), 20)]
bl += [('かたまりでつなげて言う文', ''.join(line(x['en'], x['ja']) for x in D['blk']['sents'][i:i + 20])) for i in range(0, len(D['blk']['sents']), 20)]
bl += [('くだけた言い方（音の変化）', ''.join(f"<p>{E(u['en'])} → {E(u['cas'])}<br>{E(u['ja'])}</p>" for u in D['red']['units'][i:i + 20])) for i in range(0, len(D['red']['units']), 20)]
nc = {c['id']: c['name'] for c in D['num']['cats']}
bl += [('数字・値段・時間（' + nc.get(c, c) + '）', ''.join(line(u['en'], u['ja']) for u in D['num']['units'] if u['cat'] == c)) for c in nc]
pack('言いかえ・文を広げる・つなげて言う', 'other', bl)
flush()

# ---- 書き出し ----
ASK = {
 'conv': '「このドキュメントの会話を1つ選んで、あなたは相手の役、私は You の役で練習させてください。私が詰まったら、日本語の意味を言ってヒントをください。」',
 'phr': '「このドキュメントの日本語を1つずつ言ってください。私が英語で言うので、合っているか、もっと自然な言い方があれば教えてください。」',
 'other': '「このドキュメントの英語を使って、日本語から英語に言いかえる練習をさせてください。私の英語が不自然なら、直してください。」',
 'mot': '「あなたはジムのコーチです。このドキュメントの言葉を使って、英語で私を励ましてください。私も英語で返すので、不自然なところは直してください。」',
}
INTRO = ('<p><i>英会話アプリ「Everyday English」の教材の、{n}の文字起こしです。'
         'Gemini に読み込ませて、話す練習に使えます。頼み方の例：{a}</i></p>')
manifest = []
for i, (t, kind, parts) in enumerate(docs, 1):
    title = f'英会話の文字起こし {i:02d} {t}'
    body = f'<h1>{E(title)}</h1>' + INTRO.format(n=HOWTO[kind], a=ASK[kind])
    last = None
    for h2, b in parts:
        if h2 != last: body += f'<h2>{E(h2)}</h2>'; last = h2
        body += b
    doc = f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>{E(title)}</title></head><body>{body}</body></html>'
    fn = os.path.join(OUT, f'{i:02d}.html'); open(fn, 'w', encoding='utf-8').write(doc)
    raw = doc.encode(); assert len(raw) < LIMIT + 3500, (fn, len(raw))
    manifest.append({'n': i, 'title': title, 'file': os.path.abspath(fn), 'bytes': len(raw), 'sha': hashlib.sha256(raw).hexdigest(),
                     'secs': list(dict.fromkeys(h for h, _ in parts))})
json.dump(manifest, open(OUT + '_manifest.json', 'w'), ensure_ascii=False, indent=1)
for m in manifest: print(m['n'], m['bytes'], m['title'], '|', '・'.join(m['secs'])[:80])
print(len(manifest), 'docs', sum(m['bytes'] for m in manifest) // 1024, 'KB')
