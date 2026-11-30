"""日本語の音声（j:）の点検（12/01a）。
1. 読みの点検：VOICEVOX の読み（tts.ja_reading）と、別の辞書（fugashi＋unidic-lite）の読みをくらべ、ちがうものを人が見る。
   読みまちがい（実を言うと→じつをいうと、元夫→もとおっと、角のテーブル→かどのテーブル など）は、読ませる文をかなにする。
2. 音声認識（ReazonSpeech の zipformer）で聞かせる：recognize(a16)。短い音声は頭が欠けて認識されるので、
   前置き「つぎのことばは。」の音声のあとにつないで聞かせ、前置きの分を取りのぞく。点数 score() が 0.8 未満のものを人が聞く
   （残るのはほとんど同音語や認識のまちがい：例 「市バス」→「C バス」）。
3. 作り直しとの突き合わせ：same(text, a16)。VOICEVOX は同じ文なら毎回同じ音声になるので、読ませた文（かなに書きかえた文）で
   もう一度作り、長さ（差 0.03 秒以内）と音の形（メル周波数の DTW、似ている度合い 0.995 以上）が同じかを見る。
   ちがう音声が入っていないか・途中で切れていないかが、認識のまちがいに左右されずに確かめられる（ほかの文なら 0.98 前後）。
先に bash dev/setup.sh（ReazonSpeech のモデルは GE_TOOLS の下）。12/01a は 2,997本すべてが同じだった。

  from check_ja import recognize, score, same
  a16 = dec16(clip(repo, A, 'j:w-1351c2'))   # 16kHz の音声（numpy float32）
  score('市バス', a16)     # → (0.0〜1.0, 聞き取った文)
  same('しバス', a16)      # → {'dp':…, 'df':…, 'sim':…, 'ok': True}"""
import os, re, difflib, numpy as np
from tts import ja, ja_reading
from audio import trim, normalize, fade
T = os.environ.get('GE_TOOLS', '/tmp/getools')
M = f'{T}/sherpa-onnx-zipformer-ja-reazonspeech-2024-08-01'
_R = _P = None

def _16k(a, sr):
    import librosa
    return librosa.resample(np.asarray(a, np.float32), orig_sr=sr, target_sr=16000)

def _rec():
    global _R, _P
    if _R is None:
        import sherpa_onnx
        _R = sherpa_onnx.OfflineRecognizer.from_transducer(
            encoder=f'{M}/encoder-epoch-99-avg-1.int8.onnx', decoder=f'{M}/decoder-epoch-99-avg-1.int8.onnx',
            joiner=f'{M}/joiner-epoch-99-avg-1.int8.onnx', tokens=f'{M}/tokens.txt', num_threads=2, decoding_method='greedy_search')
        p, sr = ja('つぎのことばは。'); _P = _16k(p, sr)
    return _R

def kana(t):
    """くらべるためのカタカナ（のばす音・記号を除く）"""
    return re.sub(r'[^ァ-ヴ]', '', ja_reading(t).replace('ー', ''))

def recognize(a16):
    """前置き「つぎのことばは。」のあとにつないで聞かせ、聞き取った文全体を返す"""
    R = _rec(); a = a16 / (np.max(np.abs(a16)) + 1e-9) * np.max(np.abs(_P))
    z = lambda n: np.zeros(n, np.float32)
    st = R.create_stream(); st.accept_waveform(16000, np.concatenate([z(8000), _P, z(4800), a, z(12800)])); R.decode_streams([st])
    return st.result.text.strip()

def score(text, a16):
    """原稿（〜は除く）と聞き取った文を、かなでくらべた点数（0〜1）と、聞き取った文"""
    h = recognize(a16); hk = kana(h) if h else ''; pre = kana('次の言葉は')
    hk = hk[len(pre):] if hk.startswith(pre) else re.sub('^.*?ハ', '', hk, count=1) if 'コトバ' in hk else hk
    return round(difflib.SequenceMatcher(None, kana(text.replace('〜', '')), hk).ratio(), 2), h

def same(text, a16):
    """読ませた文（かなに書きかえたものはそのかな）でもう一度作り、パックの音声と同じかをくらべる"""
    import librosa
    x, sr = ja(text); y = _16k(fade(normalize(trim(np.asarray(x, np.float64), sr), sr), sr), sr)
    mel = lambda a: librosa.power_to_db(librosa.feature.melspectrogram(y=np.asarray(a, np.float32), sr=16000, n_mels=40, hop_length=160), ref=np.max)
    D, wp = librosa.sequence.dtw(X=mel(a16), Y=mel(y), metric='cosine'); sim = float(1 - D[-1, -1] / len(wp))
    dp, df = len(a16) / 16000, len(y) / 16000
    return dict(dp=round(dp, 3), df=round(df, 3), sim=round(sim, 4), ok=abs(dp - df) <= 0.03 and sim >= 0.995)

_TG = None
_V = {c: v for v, cs in (('ア', 'アカサタナハマヤラワガザダバパャァ'), ('イ', 'イキシチニヒミリギジヂビピィ'), ('ウ', 'ウクスツヌフムユルグズヅブプュゥヴ'),
                         ('エ', 'エケセテネヘメレゲゼデベペェ'), ('オ', 'オコソトノホモヨロヲゴゾドボポョォ')) for c in cs}
def _longv(x):
    o = ''
    for ch in x: o += (_V.get(o[-1], '') if o else '') if ch == 'ー' else ch
    return re.sub(r'[^ァ-ヴ]', '', o.replace('ヲ', 'オ'))

def reading_diff(text):
    """VOICEVOX の読みと UniDic（fugashi＋unidic-lite の発音形）の読みがちがえば、両方を返す（同じなら None）。
    ちがっても多くは UniDic 側のゆれ（数字・英字は ? にする）なので、人が見て決める"""
    global _TG
    import fugashi
    if _TG is None: _TG = fugashi.Tagger()
    u = ''.join(w.feature.pron if w.feature.pron not in (None, '*') else ('?' if re.search(r'[0-9０-９A-Za-z]', w.surface) else w.surface) for w in _TG(text))
    k1, k2 = _longv(ja_reading(text)), _longv(u)
    return None if k1 == k2 else (k1, k2)
