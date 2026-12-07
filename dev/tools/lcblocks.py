"""つなげて聞く（ブロック｜12/07b）の教材を作る道具。
  python3 dev/tools/lcblocks.py index.html 出力.json [--keys keys.json]
■ 流れ
  1 長い文を選ぶ：会話の行・長めのリスニング・自然な会話・フレーズ（場面別・型）・単語と熟語の例文のうち、8語以上で、
    英語の音声・語ごとの時刻（DATA.wt）・日本語の音声があるもの。同じ英文は1つだけ。会話の行の音声は v: → f:/m: → e:（アプリの会話と同じ声）。
  2 ブロックに分ける（chunk）：spaCy（en_core_web_sm）の構文解析で、語の前で切るときの点をつける
    （文の終わり 6・句読点 5・接続詞（節をつなぐ and/but など）4・because/if など 4・関係詞（who/which/that）3.5・副詞節 3.5・
     長い主語のあと 3〜3.5・前置詞句 3（動詞と結びつきの強い前置詞・a lot of などは低く）・to 不定詞 1.5・長い目的語 1.5）。
    句読点で切り、6語以上のところは3点以上で切り、長すぎる（7語以上）ところを分ける。ブロックは句読点のところ以外は3語以上（3.5点以上なら2語）。
    ブロックが3つ以上の文だけ使う。
  3 止める位置（cut）：区切り（次のブロックの最初の語の始まり＝DATA.wt）の少し前（前の語の始まり＋0.08秒〜次の語の始まり）で、
    音のいちばん小さいところ T（20ミリ秒の窓）を探し、MP3 のフレームの数 F＝round((T×24000＋1105)÷576)。
    アプリは音声のはじめ（Info のフレームのあと）から F フレームだけを流す（sxMake の st.fr）。文の頭から切るので、つなぎ目の雑音は出ない。
    1105 は、Info のフレームを除いてつないだ MP3 を読んだときのずれ（サンプル）。
  4 確かめ：はじめから F フレーム＋無音を ffmpeg で読み、NeMo CTC で聞き取る。最後の語まで聞こえるか（last）・次の語が入っていないか（late）。
    合わなければ F±1 を試す。次の語が入ってしまう区切り（late）は、前後のブロックをまとめる（stage で）。
■ 出力：{items:[{k, jk, en, ja, lv, cat, b（ブロックの先頭の語の番号）, cut:{f（止めるフレーム）, ok, late}}], rows}。DATA.lc の行は
  [k, jk, en, ja, lv, cat, 'b,…', 'f,…']（late の区切りを除き、ブロックが3つ以上のもの。並びは 難易度 → ブロックの数 → 語の数）。"""
import sys, os, re, json, io, subprocess, difflib
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'dev', 'lib')); sys.path.insert(0, HERE)
import spacy
NLP = spacy.load('en_core_web_sm')
MAXW = 6
def wtoks(t): return t.split()
def has_al(w): return bool(re.search(r'[A-Za-z0-9]', w))
PV = set('look listen depend rely wait talk think worry care deal agree apply belong count focus insist laugh pay point refer reply respond stare succeed belong ask call come get go put take turn set give run pick figure find hang hold keep make carry check fill work'.split())
def chunk(text):
    W = wtoks(text); n = len(W)
    if n < 2: return [0]
    # 語の番号 ← spaCy のトークン
    starts = []; p = 0
    for w in W:
        p = text.index(w, p); starts.append(p); p += len(w)
    doc = NLP(text); tw = []
    for t in doc:
        wi = max(i for i, s in enumerate(starts) if s <= t.idx); tw.append(wi)
    first = {}
    for t in doc: first.setdefault(tw[t.i], t)
    sc = [0.0] * n  # sc[i]：語 i の前で切るときの点
    for i in range(1, n):
        prev = W[i - 1]
        if re.search(r'[.?!]["”’)]*$', prev): sc[i] = max(sc[i], 6)
        elif re.search(r'[,;:—–]["”’)]*$', prev) or W[i] in ('—', '–'): sc[i] = max(sc[i], 5)
    def sub_lo(t): return tw[min(x.i for x in t.subtree)]
    def sub_len(t): return len({tw[x.i] for x in t.subtree})
    for t in doc:
        i = tw[t.i]
        if i == 0 or first.get(i) is not t: 
            pass
        d = t.dep_
        if d == 'mark' or (t.pos_ == 'SCONJ' and d != 'prep'):
            sc[i] = max(sc[i], 4) if i > 0 else sc[i]
        if d == 'cc' and i > 0:
            h = t.head; conj = [c for c in h.children if c.dep_ == 'conj']
            clause = any(c.pos_ in ('VERB', 'AUX') and any(g.dep_ in ('nsubj', 'nsubjpass', 'expl') for g in c.children) for c in conj)
            sc[i] = max(sc[i], 4 if clause else (3 if any(c.pos_ in ('VERB', 'AUX') for c in conj) else 1))
        if d in ('relcl', 'advcl', 'ccomp', 'acl') and t.i > 0:
            lo = sub_lo(t)
            v = {'relcl': 3.5, 'advcl': 3.5, 'ccomp': 3, 'acl': 2.5}[d]
            # 関係詞のない関係節（the documents you requested）は、前の名詞とひとまとまりに
            if d == 'relcl' and not any(x.tag_ in ('WDT', 'WP', 'WP$', 'WRB') or x.lower_ == 'that' for x in t.subtree if tw[x.i] == lo): v = 1.5
            if lo > 0 and lo > tw[t.head.i]: sc[lo] = max(sc[lo], v)
        if d == 'xcomp' and t.i > 0:
            lo = sub_lo(t)
            if lo > 0 and lo > tw[t.head.i]: sc[lo] = max(sc[lo], 1.5)
        if d in ('prep', 'agent', 'dative') and i > 0 and t.pos_ == 'ADP':
            L = sub_len(t)
            tight = t.head.pos_ == 'VERB' and tw[t.head.i] == i - 1 and t.head.lemma_ in PV
            adj = t.head.pos_ in ('ADJ',) and tw[t.head.i] == i - 1
            s = 3 if L >= 2 else 1
            if tight or adj: s = 1.5
            if t.lower_ == 'of' and t.head.pos_ in ('NOUN', 'PRON', 'NUM', 'DET', 'ADJ') : s = 0.5   # a lot of / some of / most of
            sc[i] = max(sc[i], s)
        if d in ('nsubj', 'nsubjpass', 'csubj') and t.head.pos_ in ('VERB', 'AUX'):
            L = sub_len(t); hi = max(tw[x.i] for x in t.subtree) + 1
            if L >= 3 and hi < n and hi > 0: sc[hi] = max(sc[hi], 3.5 if d == 'csubj' or L >= 4 else 3)
        if d == 'dobj':
            L = sub_len(t); lo = sub_lo(t)
            if L >= 4 and lo > 0: sc[lo] = max(sc[lo], 1.5)
        if d in ('npadvmod', 'advmod') and t.head.pos_ in ('VERB', 'AUX'):
            lo = sub_lo(t); L = sub_len(t)
            if lo > 0 and lo > tw[t.head.i] + 1 and L >= 2: sc[lo] = max(sc[lo], 2)
    # 語の数（英字・数字のある語）で数える
    al = [1 if has_al(w) else 0 for w in W]
    def nwords(a, b): return sum(al[a:b])
    cuts = {0, n}
    def can(i):
        lo = max(c for c in cuts if c < i); hi = min(c for c in cuts if c > i)
        mn = 1 if sc[i] >= 5 else 2 if sc[i] >= 3.5 else 3
        return nwords(lo, i) >= mn and nwords(i, hi) >= mn
    for i in sorted(range(1, n), key=lambda i: -sc[i]):
        if sc[i] >= 5 and can(i): cuts.add(i)
    for i in sorted(range(1, n), key=lambda i: -sc[i]):
        if 3 <= sc[i] < 5 and can(i):
            lo = max(c for c in cuts if c < i); hi = min(c for c in cuts if c > i)
            if nwords(lo, hi) >= 6: cuts.add(i)
    # 長すぎるブロックを分ける
    changed = True
    while changed:
        changed = False
        cs = sorted(cuts)
        for a, b in zip(cs, cs[1:]):
            if nwords(a, b) <= MAXW: continue
            best = None
            for i in range(a + 1, b):
                # 7〜8語なら、はっきりした切れ目（2.5点以上）があるときだけ分ける
                if sc[i] < (1 if nwords(a, b) > 8 else 2.5) or not can(i): continue
                bal = -abs(nwords(a, i) - nwords(i, b))
                key = (sc[i] >= 3, sc[i], bal)
                if best is None or key > best[0]: best = (key, i)
            if best: cuts.add(best[1]); changed = True; break
    return sorted(cuts)[:-1]

# ---------- 止める位置 ----------
import numpy as np, soundfile as sf
from scipy.signal import resample_poly
FB, INFO, DLY, FS = 144, 192, 1105, 576
def norm(w): return re.sub(r'[^a-z0-9]', '', w.lower().replace('’', "'"))
def toks(t): return [x for x in (norm(w) for w in str(t).split()) if x]
def dec36(s):
    if ',' in str(s): return [int(x) for x in str(s).split(',')]
    a, c = [], 0
    for i in range(0, len(s), 2): c += int(s[i:i + 2], 36); a.append(c)
    return a
_R = None
def asr(a24):
    global _R
    import sherpa_onnx
    from check import M
    if _R is None: _R = sherpa_onnx.OfflineRecognizer.from_nemo_ctc(model=M + '/model.onnx', tokens=M + '/tokens.txt', num_threads=2, decoding_method='greedy_search')
    x = resample_poly(a24, 2, 3).astype(np.float32); x = np.concatenate([np.zeros(4000, np.float32), x / (np.max(np.abs(x)) + 1e-9) * 0.5, np.zeros(4000, np.float32)])
    s = _R.create_stream(); s.accept_waveform(16000, x); _R.decode_stream(s); w = []
    for t in s.result.tokens:
        if t.startswith('▁') or t.startswith(' ') or not w: w.append(t.replace('▁', '').strip())
        else: w[-1] += t
    return [norm(x) for x in w if norm(x)]
def ffdec(b):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'mp3', '-i', '-', '-f', 'f32le', '-ac', '1', '-ar', '24000', '-'], input=b, capture_output=True)
    return np.frombuffer(r.stdout, np.float32)
def ratio(a, b): return difflib.SequenceMatcher(None, ''.join(a), ''.join(b), autojunk=False).ratio()
def quiet(g, lo, hi):
    best = None
    for t in np.arange(lo, hi, 0.0025):
        a, b = int((t - 0.01) * 24000), int((t + 0.01) * 24000)
        if a < 0 or b > len(g): continue
        e = float(np.sqrt(np.mean(g[a:b] ** 2)))
        if best is None or e < best[0]: best = (e, t)
    return best[1] if best else (lo + hi) / 2
def check(frames, F, P, nxt, sil):
    h = asr(ffdec(frames[:F * FB] + sil * 12))
    if not h: return False, True
    last_ok = ratio(P[-1:], h[-2:]) >= 0.5 or (len(P) >= 2 and ratio(P[-2:], h[-3:]) >= 0.6)
    return last_ok, not (ratio(P + [nxt], h) > ratio(P, h) + 0.03)
def cuts(x, clipb, wt, sil):
    frames = clipb[INFO:]; NF = len(frames) // FB
    g, sr = sf.read(io.BytesIO(clipb), dtype='float32'); g = g if g.ndim == 1 else g.mean(1)
    W = x['en'].split(); al = [bool(re.search(r'[A-Za-z0-9]', w)) for w in W]; T = toks(x['en'])
    if len(wt) != len(T): return None
    Fs, oks, late = [], [], []
    for j in range(1, len(x['b'])):
        i = sum(al[:x['b'][j]]); t_on, t_prev = wt[i] / 100, wt[i - 1] / 100
        lo, hi = max(t_prev + 0.08, t_on - 0.25), t_on + 0.005
        if lo >= hi: lo, hi = (t_prev + t_on) / 2 - 0.03, (t_prev + t_on) / 2 + 0.03
        F = int(round((quiet(g, lo, hi) * 24000 + DLY) / FS)); F = max(F, (Fs[-1] + 2) if Fs else 2); F = min(F, NF - 2)
        lok, nok = check(frames, F, T[:i], T[i], sil)
        for _ in range(2):
            if lok and nok: break
            F2 = F - 1 if not nok else F + 1; l2, n2 = check(frames, F2, T[:i], T[i], sil)
            if (l2 and n2) or (l2 + n2) > (lok + nok): F, lok, nok = F2, l2, n2
            else: break
        Fs.append(F); oks.append(int(lok and nok)); late.append(int(not nok))
    return {'f': Fs, 'ok': oks, 'late': late}
def candidates(D, I, WT):
    def nw(t): return len([w for w in t.split() if re.search(r'[A-Za-z0-9]', w)])
    out, seen = [], set()
    def add(cat, k, jk, en, ja, lv):
        if nw(en) < 8 or k not in I or k not in WT or jk not in I: return
        key = re.sub(r'[^a-z0-9]', '', en.lower())
        if key in seen: return
        seen.add(key); out.append(dict(k=k, jk=jk, en=en, ja=ja, lv=lv, cat=cat))
    for x in D['long']['items']:
        for t in x['ss']: add('lg', 'e:' + t['k'], 'j:' + t['k'], t['en'], t['ja'], x['lv'])
    for x in D['nat']['items']:
        for t in x['lines']: add('nt', 'e:' + t['k'], 'j:' + t['k'], t['en'], t['ja'], x['lv'])
    for d in D['dialogs']:
        for i, l in enumerate(d['lines']):
            b = d['id'] + '-' + str(i); k = next((p + b for p in ('v:', 'f:', 'm:') if p + b in I), 'e:' + b)
            add('d', k, 'j:' + b, l['en'], l['ja'], d['lv'])
    for p in D['phrases']: add('ph', 'e:' + p['id'], 'j:' + p['id'], p['en'], p['ja'], p['lv'])
    for p in D['phrases2']: add('ph', 'e:' + p['id'], 'j:' + p['id'], p['en'], p['ja'], p.get('lv', 3))
    for grp in ('phrases4', 'phrases5'):
        for p in D[grp]:
            if p.get('xe'): add('ex', 'e:' + p['id'] + 'x', 'j:' + p['id'] + 'x', p['xe'], p.get('xj', ''), p['lv'])
    return out
def rows(items):
    """late の区切りを除き、ブロックが3つ以上のものを DATA.lc の行に"""
    R = []
    for x in items:
        c = x.get('cut')
        if not c: continue
        b, f = [x['b'][0]], []
        for j in range(1, len(x['b'])):
            if not c['late'][j - 1]: b.append(x['b'][j]); f.append(c['f'][j - 1])
        if len(b) >= 3: R.append([x['k'], x['jk'], x['en'], x['ja'], x['lv'], x['cat'], ','.join(map(str, b)), ','.join(map(str, f))])
    R.sort(key=lambda r: (r[4], len(r[6].split(',')), len(r[2].split())))
    return R
if __name__ == '__main__':
    import base64
    from packlib import span
    from codefile import read_full
    s = read_full(sys.argv[1]); D = span(s, 'DATA')[0]; A = span(s, 'AUDIO')[0]; I = A['index']; WT = D['wt']
    m = re.search(r"const s=atob\('([^']+)'\)", s); sil = base64.b64decode(m.group(1))   # アプリの無音のフレーム
    items = candidates(D, I, WT)
    if '--keys' in sys.argv: K = set(json.load(open(sys.argv[sys.argv.index('--keys') + 1]))); items = [x for x in items if x['k'] in K]
    out = []
    for n, x in enumerate(items):
        x['b'] = chunk(x['en'])
        if len(x['b']) < 3: continue
        p, off, nb, _ = I[x['k']]
        with open(os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), A['packs'][p]['file']) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), A['packs'][p]['file'])) else os.path.join(REPO, A['packs'][p]['file']), 'rb') as f: f.seek(off); cb = f.read(nb)
        x['cut'] = cuts(x, cb, dec36(WT[x['k']]), sil); out.append(x)
        if n % 200 == 0: print(n, len(items), flush=True)
    json.dump({'items': out, 'rows': rows(out)}, open(sys.argv[2], 'w'), ensure_ascii=False)
    print('items', len(out), 'rows', len(rows(out)))
