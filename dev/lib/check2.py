"""英語の音声の点検（2つ目・3つ目の意見）：NeMo CTC（check.py）に加えて、Parakeet TDT 0.6B と Whisper small.en でも聞かせる（11/30c）。
短い語は NeMo CTC だけだと聞きまちがいが多い（the→death、than→then など）。3つの音声認識 × 2通り（そのまま／「The next word is」の前置きつき）
の6つの結果のうち、2つ以上が合格（0.95 以上、または聞き取った語が原稿と同じ発音＝CMU 発音辞書の同音語）なら「確かめがとれた」とする。
先に bash dev/setup.sh（モデルは GE_TOOLS の下）。

  from check2 import judge, passes
  best, res = judge('banana', a16)     # a16：16kHz の音声（numpy float32）
  passes(res) >= 2                     # 確かめがとれた"""
import os, re, numpy as np
from check import score, norm, with_pre, recognize as rec_ctc
T = os.environ.get('GE_TOOLS', '/tmp/getools')
_P = _W = _CMU = None
def rp():
    global _P
    if _P is None:
        import sherpa_onnx
        d = T + '/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8'
        _P = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=d + '/encoder.int8.onnx', decoder=d + '/decoder.int8.onnx', joiner=d + '/joiner.int8.onnx',
                                                           tokens=d + '/tokens.txt', model_type='nemo_transducer', num_threads=2)
    return _P
def rw():
    global _W
    if _W is None:
        import sherpa_onnx
        d = T + '/sherpa-onnx-whisper-small.en'
        _W = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=d + '/small.en-encoder.int8.onnx', decoder=d + '/small.en-decoder.int8.onnx',
                                                        tokens=d + '/small.en-tokens.txt', language='en', task='transcribe', num_threads=2)
    return _W
def _run(R, batch):
    ss = []
    for a in batch:
        a = np.concatenate([np.zeros(4000, np.float32), a / (np.max(np.abs(a)) + 1e-9) * 0.5, np.zeros(4000, np.float32)]).astype(np.float32)
        s = R.create_stream(); s.accept_waveform(16000, a); ss.append(s)
    R.decode_streams(ss)
    return [s.result.text.strip().lower() for s in ss]
def _pron(words):
    global _CMU
    if _CMU is None:
        import cmudict; _CMU = cmudict.dict()
    out = ['']
    for w in words:
        p = _CMU.get(w)
        if not p: return None
        out = [o + ' ' + ' '.join(re.sub(r'\d', '', x) for x in q) for o in out for q in p[:3]][:20]
    return set(o.strip() for o in out)
def homo(text, heard):
    a, b = _pron(norm(text)), _pron(norm(heard))
    return bool(a and b and a & b)
def _after(h):
    m = re.search(r"\bword(?:'s| is)?\b[ ,.:]*(.*)$", h)
    return m.group(1) if m else h
def judge(text, a16):
    """いちばん良い結果と、6つの結果 [{m, fr, heard, sc, homo}] を返す"""
    pre, _ = with_pre(a16, 16000); res = []
    for name, R in (('ctc', None), ('parakeet', rp()), ('whisper', rw())):
        hs = rec_ctc([(a16, 16000), (pre, 16000)]) if R is None else _run(R, [a16, pre])
        for fr, h in zip(('alone', 'carrier'), hs):
            if fr == 'carrier': h = _after(h)
            h = re.sub(r'[.?!,]+$', '', h).strip(); sc = score(text, h)
            res.append(dict(m=name, fr=fr, heard=h, sc=round(sc, 3), homo=sc < 0.95 and homo(text, h)))
    return max(res, key=lambda r: (r['sc'] >= 0.95 or r['homo'], r['sc'])), res
def passes(res): return sum(1 for r in res if r['sc'] >= 0.95 or r['homo'])
