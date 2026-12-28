"""モチベーション 第1弾の音声を作る（英語 ryan・日本語 VOICEVOX）。
英語：文ごとに読み、疑問文は文末の上げ下げを直す（Yes/No・ふつうの疑問は上げる、疑問詞・A or B は下げる）。
seed・noise を変えて数本読み、音声認識の点数と不自然な間で選ぶ。0.95 未満は check2 で確かめる。
  python3 gen_audio.py            → wav/ と res.json
"""
import sys, os, json, re
import numpy as np
L = '/home/claude/english-listening-and-speaking-practice/dev/lib'; sys.path.insert(0, L)
import tts
tts.use_hetero()
from tts import en, ja, save_wav, sentences, straight
from check import recognize, score, with_pre, qtype, reshape
from audio import gaps
from content_v1 import audio_jobs   # 次の弾は content_v2.py などを作って、ここを変える
W = os.path.dirname(os.path.abspath(__file__)); os.makedirs(W + '/wav', exist_ok=True)
NOSHAPE = {'So what if you miss the last rep?', 'What if?'}

def say_en(text):
    return straight(text).replace('—', ', ')

ALT = {'Get up. Keep getting up.': 'Get up! Keep getting up!',
       "You don't feel like training? Good. Train anyway.": "You don't feel like training? Good, train anyway.",
       'You earned it.': 'You urned it.', 'out-train a bad diet': 'out train a bad diet',
       'Breathe in. Tighten your core. Lift.': 'Breathe in, tighten your core, lift.'}

def line(text, seed, noise, length=None):
    """文ごとに読み（en と同じ 0.2 秒の間）、疑問文の文末を直す"""
    ss = sentences(say_en(ALT.get(text, text))); out = []; sr = 22050
    for i, s in enumerate(ss):
        a, sr = en(s, seed=seed, noise=noise, length=length)
        q = qtype(s)
        if q and s.strip() not in NOSHAPE:
            mode = 'fall' if q in ('wh', 'choice', 'whabout') else 'rise' if q in ('yn', 'other') else None
            if mode:
                b = reshape(a, sr, mode)
                if b is not None and len(b): a = np.clip(b / max(0.01, float(np.max(np.abs(b)))) * 0.95, -1, 1)
        if i: out.append(np.zeros(int(sr * 0.2), np.float32))
        out.append(a.astype(np.float32))
    return np.concatenate(out), sr

def punct(text):
    return len(re.findall(r'[,.;:!?—]', text.strip().rstrip('.!?"')))

def judge(text, a, sr):
    short = len(text.split()) <= 3
    if short:
        b, bsr = with_pre(a, sr); h = recognize([(b, bsr)])[0]; h = re.sub(r"^.*?\bword(?:'s| is)?\b[ ,.:]*", '', h)
    else: h = recognize([(a, sr)])[0]
    sc = score(text, h); g = len(gaps(a, sr)); bad = g > punct(text)
    return sc, h, bad

res = {}
if os.path.exists(W + '/res.json'): res = json.load(open(W + '/res.json'))
jobs = audio_jobs()
for k, lang, say, disp in jobs:
    f = f"{W}/wav/{k.replace(':', '_')}.wav"
    if k in res and os.path.exists(f): continue
    if lang == 'ja':
        a, sr = ja(say); save_wav(f, a, sr); res[k] = {'ok': True}; continue
    best = None
    for seed, noise, length in ((0, None, None), (1, None, None), (2, 0.5, None), (3, 0.6, None), (4, 0.4, None), (5, 0.7, None),
                                (6, 0.5, 1.1), (7, 0.3, 1.15), (8, 0.667, 1.05), (9, 0.8, 1.2)):
        a, sr = line(say, seed, noise, length); sc, h, bad = judge(say_en(disp), a, sr)
        key = (sc >= 0.95 and not bad, sc - (0.1 if bad else 0))
        if best is None or key > best[0]: best = (key, a, sr, sc, h, bad, seed)
        if sc >= 0.95 and not bad: break
    _, a, sr, sc, h, bad, seed = best
    save_wav(f, a, sr); res[k] = {'sc': round(sc, 3), 'heard': h, 'gap': bad, 'seed': seed, 'ok': sc >= 0.95 and not bad}
    if not res[k]['ok']: print('※', k, sc, bad, '|', disp, '|', h, flush=True)
    json.dump(res, open(W + '/res.json', 'w'), ensure_ascii=False, indent=0)
json.dump(res, open(W + '/res.json', 'w'), ensure_ascii=False, indent=0)
ng = [k for k, v in res.items() if not v.get('ok')]
print('done', len(res), 'NG', len(ng), ng)
