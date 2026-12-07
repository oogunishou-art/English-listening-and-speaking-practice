"""語ごとの始まりの時刻（カラオケ表示・リズムの音に使う DATA.wt）を作る道具（2026-12-07a から）。

■ DATA.wt の形：{キー: 文字列}。語の始まり（10ミリ秒）の、前の語との差を36進数2けたずつつないだもの
    例 [0, 31, 71] → "000v14"。アプリは wtOf(キー) で数の列にもどす（前の形「0,31,71」も読める）
  「語」は、英文を空白で区切ったもののうち、英字か数字をふくむもの（○ × → ／ — などの記号だけの語は数えない）。
  アプリ（kgLocate）は、流れている音声の語の数と同じ数の原稿の候補（kgCands：dv.en・区切ったかたまり・後ろから少しずつ・
  textOfKey・「A → B」をわけたもの・大文字の強い語だけ・DATA.wtx）を探し、ボードの英文の中で同じ語が続くところに色をつける。
■ DATA.wtx：{キー: 原稿}。アプリが自分で原稿を見つけられない音声（説明の中の英語など）だけ。
■ 1語だけの音声には作らない。認識が合わないものは作らない（色がつかないだけ）。

  python3 dev/tools/wtime.py 候補.json 出力.json [index.html]
    候補.json：{キー: [アプリが表示する英文の候補, …]} か {キー: {"rt": [アプリの候補], "x": [ほかの原稿（音声を作ったときの文）]}}
    出力.json：{"wt": {キー: 時刻}, "wtx": {キー: 原稿}, "low": [[キー, 一致率, 原稿, 聞き取った語], …]}
  音声は index.html（どちらの形でも）の AUDIO から、リポジトリの .bin を読む。認識は NeMo CTC（sherpa-onnx）。
  短い音声は、前に「The next word is,」を付けて聞き取り直す（短いと認識がくずれる）。"""
import json, re, difflib, os, io, sys
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'dev', 'lib')); sys.path.insert(0, HERE)
def norm(w): return re.sub(r'[^a-z0-9]', '', w.lower().replace('’', "'").replace('‘', "'"))
def toks(t): return [x for x in (norm(w) for w in str(t).split()) if x]
NUMW = set('zero oh one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand million first second third fourth fifth half quarter dollars dollar cents percent'.split())
def align(T, hw, dur):
    """T：原稿の語（記号だけの語を除いて正規化したもの）。返り値：(時刻[10ms], 文字の一致率, 合った語の割合, 聞き取った文字の量の比, 全部の語に手がかりがあるか)"""
    H = [norm(w) for w, _ in hw]
    tw = ''.join(T); th = ''.join(H)
    if not tw or not th: return None, 0.0, 0, 0, False
    hpos = []
    for i, h in enumerate(H): hpos.extend([i] * len(h))
    sm = difflib.SequenceMatcher(None, tw, th, autojunk=False); mp = {}
    for a, b, n in sm.get_matching_blocks():
        for k in range(n): mp[a + k] = b + k
    hi, p, cov, touch = [], 0, 0, True
    numh = any(h in NUMW or any(h.startswith(n) for n in NUMW if len(n) >= 3 and n not in ('first', 'second', 'half')) for h in H)
    for w in T:
        ks = [k for k in range(len(w)) if p + k in mp]
        hi.append(hpos[mp[p + ks[0]]] if ks else None)
        dg = w.isdigit() and numh
        cov += dg or len(ks) >= max(1, len(w) * 0.5)
        if not ks and w.isdigit() and not numh: touch = False     # 読まない番号（「1 light」の 1）
        p += len(w)
    out = [hw[h][1] if h is not None else None for h in hi]; orphan = 0
    # 合わなかった語：前後の合った語のあいだにある、聞き取った語の時刻を順に使う（なければ前後のまん中）
    i = 0
    while i < len(T):
        if out[i] is not None: i += 1; continue
        j = i
        while j < len(T) and out[j] is None: j += 1
        ph = max([h for h in hi[:i] if h is not None], default=-1); nh = min([h for h in hi[j:] if h is not None], default=len(hw))
        free = list(range(ph + 1, nh)); m = j - i
        prv = next((out[q] for q in range(i - 1, -1, -1) if out[q] is not None), 0.0)
        nxt = next((out[q] for q in range(j, len(T)) if out[q] is not None), dur)
        if not free: orphan += m
        for q in range(m):
            out[i + q] = hw[free[q * len(free) // m]][1] if free else prv + (nxt - prv) * (q + 1) / (m + 1)
        i = j
    out = [max(0.0, min(dur, v)) for v in out]
    for i in range(1, len(out)): out[i] = max(out[i], out[i - 1])
    dig = numh and any(w.isdigit() for w in T) and len(H) >= len(T)
    # 短い原稿で、聞き取った語がまったく当たらない語があるとき（1語の音声に2語の原稿を当てたときなど）は使わない
    if orphan and len(T) <= 3: touch = False
    return [int(round(v * 100)) for v in out], sm.ratio(), cov / len(T), len(th) / max(1, len(tw)), (touch, dig, len(T))
def good(r, cov, lr, touch=(True, False, 9)):
    touch, dig, nt = touch
    if not touch: return False     # 「1 light」のような番号つきの表示（番号は読まない）
    if dig and touch and cov >= 0.75: return True     # 数字（3:45 など）は、読み方の語で聞き取れていればよい
    return r >= 0.8 or (r >= 0.55 and cov >= 0.75 and lr >= 0.7) or (r >= 0.55 and cov >= 1 and lr >= 0.55) or (r >= 0.65 and cov >= 0.5 and lr >= 0.7)
SEP = re.compile(r'\s*(?:→|／|｜|\s/\s|\s\|\s)\s*')
def pieces(t):
    r = [re.sub(r'^\d+\s+(?=[A-Za-z])', '', x) for x in SEP.split(t) if x] if SEP.search(t) else []
    w = t.split(); u = [x for x in w if re.search(r'[A-Z]{2}', x) and not re.search(r'[a-z]', x)]
    if len(u) >= 2 and len(u) < len(w): r.append(' '.join(u))
    return r
def syl(w):
    n = len(re.findall(r'[aeiouy]+', w))
    if w.endswith('e') and n > 1 and not w.endswith('le'): n -= 1
    return max(1, n) if not w.isdigit() else 2 * len(w)
def estimate(T, dur):
    """聞き取れなかった短い音声：音節の数の割合で、語の始まりを見つもる"""
    S = [syl(w) for w in T]; tot = sum(S); a, b = 0.02, max(0.1, dur - 0.08); out = []; c = 0
    for x in S: out.append(int(round((a + (b - a) * c / tot) * 100))); c += x
    return out
D36 = '0123456789abcdefghijklmnopqrstuvwxyz'
def enc(a):
    s, c = [], 0
    for v in a:
        d = max(0, min(1295, v - c)); c += d; s.append(D36[d // 36] + D36[d % 36])
    return ''.join(s)
def dec(s):
    a, c = [], 0
    for i in range(0, len(s), 2): c += int(s[i:i + 2], 36); a.append(c)
    return a

_R = None
def asr(a16, pre=False):
    """16kHz の音声 → [[聞き取った語, 始まり(秒)], …]"""
    global _R
    import numpy as np, sherpa_onnx
    from check import M, with_pre
    if _R is None: _R = sherpa_onnx.OfflineRecognizer.from_nemo_ctc(model=M + '/model.onnx', tokens=M + '/tokens.txt', num_threads=2, decoding_method='greedy_search')
    if pre:
        x0, _ = with_pre(np.zeros(1600, np.float32), 16000); off = (len(x0) - 1600) / 16000
        x, _ = with_pre(a16, 16000); x = np.concatenate([x, np.zeros(4000, np.float32)])
    else:
        off = 0.25; x = np.concatenate([np.zeros(4000, np.float32), a16 / (np.max(np.abs(a16)) + 1e-9) * 0.5, np.zeros(4000, np.float32)])
    s = _R.create_stream(); s.accept_waveform(16000, x); _R.decode_stream(s); hw = []
    for t, tm in zip(s.result.tokens, s.result.timestamps):
        if t.startswith('▁') or t.startswith(' ') or not hw: hw.append([t.replace('▁', '').strip(), round(tm - off, 3)])
        else: hw[-1][0] += t
    return [[w, max(0.0, t)] for w, t in hw if t >= -0.08]
def make(cands, A):
    """cands：{キー: {"rt": [...], "x": [...]}}、A：AUDIO → (wt, wtx, low)"""
    import numpy as np, soundfile as sf
    from scipy.signal import resample_poly
    wt, wtx, low = {}, {}, []
    for k, c in cands.items():
        if k not in A['index']: continue
        rt = list(c['rt']); allc = rt + [x for x in c.get('x', []) if x not in rt]
        for t in list(allc):
            for y in pieces(t):
                if y not in allc: allc.append(y)
                if t in rt and y not in rt: rt.append(y)
        allc = [t for t in allc if len(toks(t)) >= 2 and not re.search(r'[぀-ヿ一-鿿]', t)]
        if not allc: continue
        p, off, nb, _ = A['index'][k]
        with open(os.path.join(REPO, A['packs'][p]['file']), 'rb') as f: f.seek(off); b = f.read(nb)
        a, sr = sf.read(io.BytesIO(b), dtype='float32'); a = a.mean(1) if a.ndim > 1 else a
        a16 = resample_poly(a, 16000, sr).astype(np.float32); dur = len(a16) / 16000
        hws = [asr(a16)]; best = None
        for rnd in (0, 1):
            for hw in hws[-1:]:
                for t in allc:
                    al, r, cv, lr, to = align(toks(t), hw, dur)
                    if al is None: continue
                    sc = (1 if good(r, cv, lr, to) else 0) + r + (0.001 if t in rt else 0)
                    if best is None or sc > best[0]: best = (sc, r, t, al, good(r, cv, lr, to))
            if (best and best[4]) or rnd or dur > 3.0: break
            hws.append(asr(a16, pre=True))
        if best is None: continue
        sc, r, t, al, ok = best
        mw = {tuple(toks(x)) for x in rt if not re.search(r'[぀-ヿ一-鿿]', x) and toks(x)}
        if not ok and len(mw) == 1 and all(len(x) >= 2 for x in mw) and tuple(toks(t)) in mw and dur <= 2.5 and len(toks(t)) <= 7 and dur >= 0.13 * sum(syl(w) for w in toks(t)):
            if r < 0.45: al = estimate(toks(t), dur)
            ok = True
        if not ok: low.append([k, round(r, 2), t, ' '.join(w for w, _ in hws[0])]); continue
        wt[k] = enc(al)
        if not any(toks(x) == toks(t) for x in rt): wtx[k] = t
    return wt, wtx, low
if __name__ == '__main__':
    from packlib import span
    from codefile import read_full
    C = json.load(open(sys.argv[1])); C = {k: (v if isinstance(v, dict) else {'rt': v}) for k, v in C.items()}
    s = read_full(sys.argv[3] if len(sys.argv) > 3 else os.path.join(REPO, 'index.html')); A, _, _ = span(s, 'AUDIO')
    wt, wtx, low = make(C, A)
    json.dump({'wt': wt, 'wtx': wtx, 'low': low}, open(sys.argv[2], 'w'), ensure_ascii=False)
    print('wt', len(wt), 'wtx', len(wtx), 'low', len(low))
