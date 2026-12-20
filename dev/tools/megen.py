"""自分専用の教材のもとを作る道具（2026-12-09〜）。文の一覧 → 音声（点検つき）→ MP3・語ごとの時刻 → 教材.json（mypack.py build に渡す形）
  python3 dev/tools/megen.py 文.json 作業フォルダ
  文.json：{"cats":[{"id","name"}], "units":[{"id":"me-0001","cat","lv","en","ja","note","src"?,"say"?,"jtts"?}]}
     say ＝英語を読ませる文（略語など表示とちがう読み方のとき。例 BCAA → "B C A-A"）
     jtts＝日本語を読ませる文（読みまちがいの直し。なければ dev/lib/ja_rules.fix の結果）
     kana＝聞こえ方（カタカナ。つなげて読むかたまりごとに空白で区切る）
     alts＝言いかえ（12/09b〜）：[{"id":"me-0001-a1","k":"easy|alt|nat|join","en","ja","kana","note","say"?,"jtts"?}]
           k：easy＝やさしく言うと（かんたんな単語）・alt＝ほかの言い方・nat＝こなれた言い方・join＝つなげて言うと（easy＜alt＜nat・join）
           音声は e:／f:／j: ＋ 言いかえの id（me-0001-a1 は me-0001 のもの。mypack.py が同じファイルに入れる）
     ls＝会話（12/11a〜。「会話で練習」）：{"id","cat","lv","t"（題）,"sit"（場面。日付は「12月11日」のように書く＝読み上げるので）,"tjtts"?（題の読み）,"en","ja","note","ls":[{"s":"q"（相手）,"en","ja","jtts"?}|{"s":"a"（自分）,"en","ja","kana","say"?,"jtts"?}]}
           音声は 題 j:<id>t、相手 f:<id>-<行>（女性の声。合格しなければ男性の声 e:）・j:、自分 e:<id>-<行>・j:。会話の文そのものの e:<id> は作らない
  "cues"：{"me-cue-easy":"やさしく言うと", …}＝言いかえの前に流す日本語（j: だけ。どのファイルにも入る）
  "core": 1（文に）＝自分専用で再生を始めるとき、いつも最初に流す文（12/13a〜。合図 j:me-cue-core は "cues" に）
  "tps"：[{"id":"tp-…","name"}]＝話題（12/12a〜。units[].tp で文に話題をつける）。"patch"：[{"id","tp"}]＝前のファイルの文に足す項目（アプリが同じ id の文に重ねる）
  "hbs"：[{"id":"hb-…","name","sub"?}]＝クセ（12/15b〜。units[].hb＝["hb-…",…] で文にクセをつける。前のファイルの文には patch で hb を足す。12/21a〜 patch の hbAdd＝["hb-…"] は、自分の hb がある文にもクセを足す。hbs[].o＝タイルの並び）
  "skip_base": true＝もとの文の音声は前のファイルにあるので作らない（文に kana・alts を足して差しかえるとき）。教材.json に "update": true
  作業フォルダに wav/・mp3/・res.json（途中から再開できる）・教材.json（音声のパスは作業フォルダからの相対パス）を書く。
  ipa は say（なければ en）から作る（tts.use_hetero() のあとの ipa_ja.for_text）。
■ 音声の決まり（これまでの教材と同じ）
  英語：e:＝Ryan、f:＝LibriTTS 話者60。seed 3通りで、音声認識 0.95 以上・文の途中に 0.3 秒以上の不自然な間なし（4語以下は前置きのあとに読ませる読み方も）
        → だめなら seed をかえて → 3つの音声認識（check2）で合格2つ以上。疑問文の文末は上げる／下げる。
        女性の声が合格しなければ f: は入れない（アプリは男性の声で流す）。男性の声が合格しなければ止める（文か say を直して作り直す）。
  日本語：j:＝VOICEVOX 冥鳴ひまり。点検は check_ja（読みのくらべ・音声認識）で人が見る。
■ 文.json・作業フォルダはリポジトリに入れない（リポジトリは公開）。持ち主の Google ドライブの「自分専用の教材のもと」に置く。
  あとは mypack.py build 教材.json 出力フォルダ 版 --key 鍵 → set --files（前からの MEFILES に足す）→ 公開。"""
import sys, os, re, json
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'dev', 'lib')); sys.path.insert(0, HERE)
import numpy as np, librosa, tts
tts.use_hetero()
from tts import en, word, save_wav
from check import recognize, score, with_pre, qtype, reshape
from audio import gaps
import check2, ipa_ja, ja_rules

SEEDS = [dict(seed=0), dict(seed=1), dict(seed=2, noise=0.5), dict(seed=3, noise=0.4, noise_w=0.5), dict(seed=4, noise=0.6), dict(seed=5, noise=0.3, noise_w=0.3),
         dict(seed=6), dict(seed=7, noise=0.4, length=1.05), dict(seed=8, noise=0.4, length=1.05)]
VOICES = {'e': {'voice': 'ryan'}, 'f': {'voice': 'libritts', 'spk': 60}}

def vnorm(s):
    s = s.lower().replace('’', "'")
    for a, b in ((r"gunna|guna|gona|gonna|going to", 'gonna'), (r"wanna|wana|want to", 'wanna'), (r"gotta|gota|got to", 'gotta'), (r"i am", "i'm"), (r"it is", "it's")):
        s = re.sub(r'\b(' + a + r')\b', b, s)
    return s
def best_score(texts, h): return max(score(vnorm(t), vnorm(h)) for t in texts)
def is_word(t): return ' ' not in t.strip()
def bad_gaps(a, sr, text): return len(gaps(a, sr)) > len(re.findall(r'[,.;:!?—–]', text.strip().rstrip('.?!')))
def heard(a, sr, short):
    if short:
        h = recognize([with_pre(a, sr)])[0]; m = re.search(r'word(?: it)? is', h); return h[m.end():].strip() if m else h
    return recognize([(a, sr)])[0]
def synth(say, vo, kw, mode):
    v = dict(vo); v.update(kw); return word(say, **v) if mode == 'word' else en(say, **v)
def make(texts, say, vo, tries, modes):
    single = is_word(say); short = single or len(say.split()) <= 3; q = None if single else qtype(texts[0]); best = None
    for mode in modes:
        for kw in tries:
            a, sr = synth(say, vo, kw, 'word' if single else mode)
            if q == 'yn': r = reshape(a, sr, 'rise'); a = r if r is not None else a
            elif q in ('wh', 'choice', 'whabout'): r = reshape(a, sr, 'fall'); a = r if r is not None else a
            if not single and mode == 'en' and bad_gaps(a, sr, say): sc, h = 0.0, '(gap)'
            else: h = heard(a, sr, short); sc = best_score(texts, h)
            if best is None or sc > best[0]: best = (sc, a, sr, h)
            if sc >= 0.95: return best
        if single: break
    return best
def fjudge(texts, a, sr, need=2):
    a16 = librosa.resample(np.asarray(a, np.float32), orig_sr=sr, target_sr=16000); pre, _ = with_pre(a16, 16000); res = []
    for name, R in (('ctc', None), ('parakeet', check2.rp), ('whisper', check2.rw)):
        hs = recognize([(a16, 16000), (pre, 16000)]) if R is None else check2._run(R(), [a16, pre])
        for fr, h in zip(('alone', 'carrier'), hs):
            if fr == 'carrier': h = check2._after(h)
            h = re.sub(r'[.?!,]+$', '', h).strip()
            sc, t = max(((score(vnorm(t), vnorm(h)), t) for t in texts), key=lambda x: x[0])
            res.append(dict(m=name, fr=fr, heard=h, sc=round(sc, 3), homo=sc < 0.95 and check2.homo(t, h)))
        if check2.passes(res) >= need: break
    return check2.passes(res), [r['heard'] for r in res]
def gen_en(text, say, vo):
    texts = [text] + ([say] if say and say != text else []); say = say or text
    modes = ['en', 'word'] if len(say.split()) <= 4 else ['en']; best = None
    for tries in (SEEDS[:3], SEEDS[3:6], SEEDS[6:]):
        sc, a, sr, h = make(texts, say, vo, tries, modes)
        if sc >= 0.95: return dict(sc=round(sc, 3), p=9, heard=[h]), a, sr
        if h == '(gap)': continue
        p, hs = fjudge(texts, a, sr)
        if best is None or p > best[0]['p']: best = (dict(sc=round(sc, 3), p=p, heard=hs), a, sr)
        if p >= 2: return best
    return best

def main(src, wd):
    S = json.load(open(src, encoding='utf-8')); os.makedirs(wd + '/wav', exist_ok=True)
    out = wd + '/res.json'; R = json.load(open(out)) if os.path.exists(out) else {}
    fn = lambda k: wd + '/wav/' + k.replace(':', '_') + '.wav'
    skip = bool(S.get('skip_base')); items = []   # (id, en, ja, say, jtts, 作る英語の声：'ef'・'e'・'f'（相手。だめなら e）・''（日本語だけ）)
    for u in S['units']:
        assert re.match(r'^me-[0-9a-z-]+$', u['id']) and u.get('en') and u.get('ja'), u
        if u.get('ls'):   # 会話
            assert u.get('t') and u.get('sit'), u
            items.append((u['id'] + 't', '', f"{u['t']}。{u['sit']}。", None, u.get('tjtts'), ''))   # tjtts＝題の読みを直すとき
            for i, l in enumerate(u['ls']):
                assert l.get('s') in ('q', 'a') and l.get('en') and l.get('ja'), l
                if l['s'] == 'a': l['ipa'] = l.get('ipa') or ipa_ja.for_text(l.get('say') or l['en'], single=False)[0]
                items.append((f"{u['id']}-{i}", l['en'], l['ja'], l.get('say'), l.get('jtts'), 'f' if l['s'] == 'q' else 'e'))
            continue
        u['ipa'] = u.get('ipa') or ipa_ja.for_text(u.get('say') or u['en'], single=False)[0]
        if not skip: items.append((u['id'], u['en'], u['ja'], u.get('say'), u.get('jtts'), 'ef'))
        for x in u.get('alts') or []:
            assert x['id'].startswith(u['id'] + '-') and x.get('en') and x.get('ja') and x.get('k') in ('easy', 'alt', 'nat', 'join'), x
            x['ipa'] = x.get('ipa') or ipa_ja.for_text(x.get('say') or x['en'], single=False)[0]
            items.append((x['id'], x['en'], x['ja'], x.get('say'), x.get('jtts'), 'ef'))
    for cid, t in (S.get('cues') or {}).items():
        assert re.match(r'^me-cue-[a-z]+$', cid), cid; items.append((cid, '', t, None, None, ''))
    for iid, te, tj, say, jtts, ev in items:
        jobs = [(p + ':', 'en', te, say, VOICES[p]) for p in ev] + [('j:', 'ja', tj, jtts or ja_rules.fix(tj), None)]
        if ev == 'f' and ('f:' + iid) in R and not R['f:' + iid].get('wav'): jobs.append(('e:', 'en', te, say, VOICES['e']))   # 相手の声が合格しなかった
        for px, lang, text, say2, vo in jobs:
            k = px + iid; sig = dict(t=text, say=say2)
            if k in R and all(R[k].get(x) == y for x, y in sig.items()): continue
            if lang == 'ja':
                a, sr = tts.ja(say2 or text); save_wav(fn(k), a, sr); R[k] = dict(wav=fn(k), p=9, **sig)
            else:
                r = gen_en(text, say2, vo)
                if r is None or r[0]['p'] < 2: R[k] = dict(wav=None, p=r[0]['p'] if r else 0, heard=r[0]['heard'] if r else [], **sig)
                else: info, a, sr = r; save_wav(fn(k), a, sr); info.update(wav=fn(k), **sig); R[k] = info
            print(k, R[k].get('p'), R[k].get('sc'), (R[k].get('heard') or [''])[:1], flush=True)
            json.dump(R, open(out, 'w'), ensure_ascii=False)
            if ev == 'f' and px == 'f:' and not R[k].get('wav') and not any(j[0] == 'e:' for j in jobs): jobs.append(('e:', 'en', te, say, VOICES['e']))
    ok = lambda k: bool((R.get(k) or {}).get('wav'))
    bad = [i[0] for i in items if ('e' in i[5] and not ok('e:' + i[0])) or (i[5] == 'f' and not ok('f:' + i[0]) and not ok('e:' + i[0]))]
    if bad: sys.exit(f'男性の声が合格しなかった文：{bad}（en か say を直して、もう一度動かす）')
    from packlib import encode_all
    import wtime
    jobs = [(k, R[k]['wav'], k.replace(':', '_')) for i in items for k in (p + i[0] for p in ('e:', 'f:', 'j:')) if (R.get(k) or {}).get('wav')]
    ms = encode_all(jobs, wd + '/mp3')
    clips = {k: {'path': 'mp3/' + n + '.mp3', 'ms': ms[n]} for k, w, n in jobs}
    pack = wd + '/wtpack.bin'; idx = {}; buf = bytearray()
    for k, c in clips.items():
        if k.startswith('j:'): continue
        b = open(wd + '/' + c['path'], 'rb').read(); idx[k] = [0, len(buf), len(b), c['ms']]; buf += b
    open(pack, 'wb').write(buf)
    cands = {k: {'rt': [i[1]], 'x': [i[3]] if i[3] else []} for i in items if i[1] for k in ('e:' + i[0], 'f:' + i[0]) if k in idx}
    wt, wtx, low = wtime.make(cands, {'packs': [{'file': pack}], 'index': idx}); os.remove(pack)
    F = ('id', 'cat', 'lv', 'en', 'ja', 'note', 'ipa', 'src', 'kana', 'tp', 'hb', 'core')
    units = []
    for u in S['units']:
        v = {x: u[x] for x in F if x in u}
        if u.get('alts'): v['alts'] = [{x: a[x] for x in ('id', 'k', 'en', 'ja', 'kana', 'note', 'ipa') if x in a} for a in u['alts']]
        if u.get('ls'): v.update(t=u['t'], sit=u['sit'], ls=[{x: l[x] for x in ('s', 'en', 'ja', 'kana', 'ipa') if x in l} for l in u['ls']])
        units.append(v)
    M = {'cats': S['cats'], 'units': units, 'clips': clips, 'wt': wt}
    for x in ('tps', 'hbs', 'patch'):   # 12/12a：話題（tps）と、前のファイルの文に足す項目（patch）。12/15b：クセ（hbs）
        if S.get(x): M[x] = S[x]
    if skip: M['update'] = True
    json.dump(M, open(wd + '/教材.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    nof = [i[0] for i in items if 'f' in i[5] and 'f:' + i[0] not in clips]
    print(f"教材.json：{len(units)}文（言いかえ {sum(len(u.get('alts') or []) for u in units)}・会話の行 {sum(len(u.get('ls') or []) for u in units)}）・音声{len(clips)}・語ごとの時刻{len(wt)}（合わなかったもの {[x[0] for x in low]}）・女性の声なし {nof}")

if __name__ == '__main__':
    if len(sys.argv) < 3: print(__doc__); sys.exit()
    main(sys.argv[1], sys.argv[2])
