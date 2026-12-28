"""ハードロックの BGM を作る小さな音源（12/28c）。すべてここで作るオリジナルの音。
弦（ギター・ベース）は Karplus-Strong（ks.c）、歪みはアンプとスピーカーのまね、ドラムは合成。内部は 48kHz、仕上げで 24kHz。"""
import os, ctypes
import numpy as np
from scipy.signal import butter, sosfilt, resample_poly, fftconvolve, lfilter

SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
_lib = ctypes.CDLL(os.path.join(HERE, 'libks.so'))
_lib.ks.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_double, ctypes.c_double, ctypes.c_double, ctypes.c_double,
                    ctypes.c_double, ctypes.c_double, ctypes.c_double, ctypes.c_uint, ctypes.c_int]
RNG = np.random.default_rng(1228)

def hz(m): return 440.0 * 2 ** ((m - 69) / 12)

# ---------------- フィルター ----------------
def _sos(b, a): b = np.asarray(b, float) / a[0]; a = np.asarray(a, float) / a[0]; return np.array([[b[0], b[1], b[2], 1.0, a[1], a[2]]])
def peak(fc, db, q=1.0, sr=SR):
    A = 10 ** (db / 40); w = 2 * np.pi * fc / sr; al = np.sin(w) / (2 * q); c = np.cos(w)
    return _sos([1 + al * A, -2 * c, 1 - al * A], [1 + al / A, -2 * c, 1 - al / A])
def shelf(fc, db, high=False, sr=SR):
    A = 10 ** (db / 40); w = 2 * np.pi * fc / sr; c = np.cos(w); al = np.sin(w) / 2 * np.sqrt(2); k = 2 * np.sqrt(A) * al
    if high: return _sos([A * ((A + 1) + (A - 1) * c + k), -2 * A * ((A - 1) + (A + 1) * c), A * ((A + 1) + (A - 1) * c - k)],
                         [(A + 1) - (A - 1) * c + k, 2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - k])
    return _sos([A * ((A + 1) - (A - 1) * c + k), 2 * A * ((A - 1) - (A + 1) * c), A * ((A + 1) - (A - 1) * c - k)],
                [(A + 1) + (A - 1) * c + k, -2 * ((A - 1) + (A + 1) * c), (A + 1) + (A - 1) * c - k])
def lp(x, fc, o=2, sr=SR): return sosfilt(butter(o, min(fc, sr * 0.45), 'low', fs=sr, output='sos'), x)
def hp(x, fc, o=2, sr=SR): return sosfilt(butter(o, fc, 'high', fs=sr, output='sos'), x)
def bp(x, lo, hi, o=2, sr=SR): return sosfilt(butter(o, [lo, min(hi, sr * 0.45)], 'band', fs=sr, output='sos'), x)
def eq(x, *bands):
    for s in bands: x = sosfilt(s, x)
    return x

# ---------------- 弦 ----------------
def ks(buf, t0, dur, m, t60=2.5, damp=0.18, bright=0.8, pick=0.13, amp=0.33, rel=0.012, cents=0.0):
    i = int(round(t0 * SR)); n = int(dur * SR)
    if i < 0 or i >= len(buf): return
    n = min(n, len(buf) - i)
    if n <= 8: return
    f = hz(m) * 2 ** (cents / 1200)
    _lib.ks(buf.ctypes.data + i * 4, n, float(SR), f, t60, damp, bright, pick, amp, int(RNG.integers(1, 2 ** 31)), int(rel * SR))

# ---------------- アンプとスピーカー ----------------
def cab(x):
    """4x12 のスピーカーのまね：低いところの胴鳴り・中高域の山・5kHz より上を落とす"""
    x = hp(x, 70, 2)
    x = eq(x, peak(110, 3.0, 1.1), peak(1800, 1.0, 1.2), peak(3200, 1.0, 1.6), peak(4600, -5.0, 2.0))
    x = lp(x, 5200, 4); x = lp(x, 7500, 2)
    return x

def amp(x, drive=14.0, bias=0.18, tight=120, hump=(850, 6.0, 0.8), scoop=(420, -1.5, 1.0), presence=(2600, 1.0, 0.9), stage2=2.2, body=(190, 4.0, 0.8)):
    """歪み：入力の低い音をしぼる → 中域を持ち上げる → 2倍に上げて非対称に歪ませる（2段） → 音色 → スピーカー"""
    y = hp(x, tight, 2); y = eq(y, peak(*hump))
    u = resample_poly(y, 2, 1)
    u = np.tanh(drive * u + bias) - np.tanh(bias)
    u = lp(u, 11000, 2, sr=SR * 2); u = hp(u, 40, 1, sr=SR * 2)
    u = np.tanh(stage2 * u) / np.tanh(stage2)
    y = resample_poly(u, 1, 2)
    y = eq(y, peak(*scoop), peak(*presence), peak(*body))
    return cab(y)

# ---------------- 響き・やまびこ・圧縮 ----------------
_IR = {}
def reverb(x, sec=1.3, damp=4500, pre=0.015):
    if sec not in _IR:
        n = int(sec * SR); t = np.arange(n) / SR
        ir = RNG.normal(0, 1, n) * np.exp(-t / (sec / 6.9)); ir = lp(ir, damp, 2); ir = hp(ir, 200, 1)
        ir[: int(pre * SR)] = 0; _IR[sec] = (ir / np.sqrt(np.sum(ir ** 2))).astype(np.float32)
    return fftconvolve(x, _IR[sec])[: len(x)]

def delay(x, t, fb=0.3, n=4, damp=3500):
    out = x.copy(); d = int(t * SR); y = x
    for _ in range(n):
        y = lp(np.concatenate([np.zeros(d, np.float32), y[:-d]]), damp, 1) * fb; out = out + y
    return out

def comp(x, thr_db=-18, ratio=4.0, att=0.004, rel=0.12, makeup=0.0):
    """簡単な圧縮（RMS に近い包絡）。att と rel の平均の速さで追う"""
    tau = (att + rel) / 2; a = np.exp(-1 / (tau * SR))
    env = np.sqrt(np.maximum(lfilter([1 - a], [1, -a], x.astype(np.float64) ** 2), 1e-12))
    db = 20 * np.log10(env); over = np.maximum(0, db - thr_db)
    g = 10 ** ((-over * (1 - 1 / ratio) + makeup) / 20)
    return (x * g).astype(np.float32)

def soft_limit(x, ceil=0.95, drive=1.6):
    pk = np.max(np.abs(x)) + 1e-9; y = x / pk * drive
    return (np.tanh(y) / np.tanh(drive) * ceil).astype(np.float32)

# ---------------- ドラム ----------------
def _t(d): return np.arange(int(d * SR)) / SR
def _nz(d): return RNG.uniform(-1, 1, int(d * SR))
def _metal(d, base=1.0):
    t = _t(d); x = np.zeros_like(t)
    for f in (205.3, 304.4, 369.6, 522.7, 540.0, 800.0):
        x += np.sign(np.sin(2 * np.pi * f * base * 1.62 * t + RNG.random() * 6.28))
    return x / 6

def kick_s(v=1.0):
    d = 0.5; t = _t(d); f = 56 + 120 * np.exp(-t / 0.028) + 60 * np.exp(-t / 0.004)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.22)
    click = hp(_nz(0.01), 2500, 2) * np.exp(-_t(0.01) / 0.0025) * 0.9
    beat = np.sin(2 * np.pi * 1600 * _t(0.006)) * np.exp(-_t(0.006) / 0.0015) * 0.5
    body[: len(click)] += click; body[: len(beat)] += beat
    x = np.tanh(body * 1.8) / np.tanh(1.8)
    return (eq(hp(x, 40, 2), peak(80, 3, 1.0), peak(380, -5, 1.2), peak(3500, 4, 1.0)) * v).astype(np.float32)

def snare_s(v=1.0, rim=False):
    d = 0.55; t = _t(d)
    f1 = 185 * (1 + 0.25 * np.exp(-t / 0.01)); body = np.sin(2 * np.pi * np.cumsum(f1) / SR) * np.exp(-t / 0.055) * 0.8
    body += np.sin(2 * np.pi * 330 * t) * np.exp(-t / 0.035) * 0.35
    wires = bp(_nz(d), 1500, 10000, 2) * np.exp(-t / (0.2 if not rim else 0.12)) * 0.9
    crack = hp(_nz(d), 3500, 2) * np.exp(-t / 0.006) * 0.8
    x = np.tanh((body + wires + crack) * 1.5) / np.tanh(1.5)
    return (eq(x, peak(200, 2.5, 1.0), peak(900, -3, 1.0), peak(5000, 3, 0.8)) * v).astype(np.float32)

def tom_s(f0, v=1.0):
    d = 0.9; t = _t(d); f = f0 * (1 + 0.6 * np.exp(-t / 0.04))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.32) + hp(_nz(d), 2000, 1) * np.exp(-t / 0.01) * 0.3
    return (np.tanh(x * 1.4) * 0.8 * v).astype(np.float32)

def hat_s(open_=False, v=1.0):
    d = 0.4 if open_ else 0.09; t = _t(d)
    x = _metal(d) * 0.7 + _nz(d) * 0.5
    x = bp(x, 6500, 16000, 2) * np.exp(-t / (0.14 if open_ else 0.022)) * np.minimum(1, t / 0.0006)
    return (x * v).astype(np.float32)

def crash_s(v=1.0, d=2.6):
    t = _t(d); x = _metal(d, 1.37) * 0.6 + _nz(d)
    x = hp(x, 3000, 2) * (np.exp(-t / 0.7) * 0.85 + np.exp(-t / 0.08) * 0.6) * np.minimum(1, t / 0.002)
    return (lp(x, 14000, 2) * v * 0.7).astype(np.float32)

def ride_s(v=1.0):
    d = 1.0; t = _t(d); x = _metal(d, 2.1) * 0.8 + _nz(d) * 0.25
    bell = np.sin(2 * np.pi * 2350 * t) * np.exp(-t / 0.25) * 0.3
    x = bp(x, 3500, 15000, 2) * np.exp(-t / 0.4) + bell * np.exp(-t / 0.3)
    return (x * v * 0.6).astype(np.float32)

# ---------------- リードギター（歪ませる前の音） ----------------
def _saw(fhz):
    ph = np.cumsum(fhz) / SR % 1.0; dt = fhz / SR; y = 2 * ph - 1
    m = ph < dt; x = ph[m] / dt[m]; y[m] -= x + x - x * x - 1
    m = ph > 1 - dt; x = (ph[m] - 1) / dt[m]; y[m] -= x * x + x + x + 1
    return y

def lead_di(m, d, bend=0.0, bend_t=0.09, vib=0.35, vib_on=0.18, slide_to=None):
    """bend：下から何半音しゃくり上げるか（0 でなし）。vib：ビブラートの深さ（半音）。slide_to：最後に滑らせる先の音"""
    t = _t(d); semi = np.zeros_like(t)
    if bend: semi -= bend * np.clip(1 - t / bend_t, 0, 1) ** 1.5
    if slide_to is not None:
        st = max(0.0, d - 0.12); semi += (slide_to - m) * np.clip((t - st) / 0.1, 0, 1)
    v = vib * np.sin(2 * np.pi * 5.6 * t) * np.clip((t - vib_on) / 0.25, 0, 1)
    f = hz(m) * 2 ** ((semi + v) / 12)
    x = _saw(f) * 0.75 + _saw(f * 2.003) * 0.12 + np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.3
    env = np.minimum(1, t / 0.004) * (0.75 + 0.25 * np.exp(-t / 0.08))
    nr = min(len(t), int(0.02 * SR)); env[-nr:] *= np.linspace(1, 0, nr)
    pickn = hp(_nz(0.02), 2000, 1) * np.exp(-_t(0.02) / 0.004) * 0.4
    x[: len(pickn)] += pickn[: len(x)]
    return (lp(x, 6000, 2) * env).astype(np.float32)

# ---------------- 曲を組み立てる ----------------
class Song:
    def __init__(s, bpm, bars, swing=0.0):
        s.bpm = bpm; s.beat = 60.0 / bpm; s.bar = s.beat * 4; s.bars = bars
        s.n = int((bars * s.bar + 4.0) * SR)
        s.bus = {}; s._cache = {}
    def b(s, k):
        if k not in s.bus: s.bus[k] = np.zeros(s.n, np.float32)
        return s.bus[k]
    def t(s, bar, beat=0.0): return bar * s.bar + beat * s.beat
    def put(s, k, t0, x, g=1.0):
        buf = s.b(k); i = int(round(t0 * SR))
        if i < 0 or i >= s.n: return
        m = min(len(x), s.n - i); buf[i: i + m] += x[:m] * g
    def hum(s, ms=3.0): return RNG.normal(0, ms / 1000)
    # --- ギター（2本重ね） ---
    def pc(s, bar, beat, root, dur, mute=False, vel=1.0, shape=(0, 7, 12), up=False):
        """パワーコード。mute＝ブリッジミュート（刻み）。2本のギター（gA・gB）に少しずらして入れる"""
        t0 = s.t(bar, beat); d = dur * s.beat
        for k, cents in (('gA', -3.0), ('gB', 4.0)):
            tk = t0 + s.hum(4.0)
            notes = list(shape)[::-1] if up else list(shape)
            for j, iv in enumerate(notes):
                off = j * (0.004 if not mute else 0.002)
                if mute: ks(s.b(k), tk + off, d + 0.01, root + iv, t60=0.16, damp=0.45, bright=0.55 * vel + 0.2, pick=0.11, amp=0.36 * vel, rel=0.008, cents=cents + RNG.normal(0, 1.5))
                else: ks(s.b(k), tk + off, d + 0.02, root + iv, t60=3.2, damp=0.12, bright=0.7 + 0.25 * vel, pick=0.13, amp=0.33 * vel, rel=0.02, cents=cents + RNG.normal(0, 1.5))
    def gnote(s, bar, beat, m, dur, mute=False, vel=1.0):
        """1音（単音のリフ）"""
        t0 = s.t(bar, beat); d = dur * s.beat
        for k, cents in (('gA', -3.0), ('gB', 4.0)):
            if mute: ks(s.b(k), t0 + s.hum(4.0), d + 0.01, m, t60=0.18, damp=0.42, bright=0.7, pick=0.1, amp=0.5 * vel, rel=0.008, cents=cents)
            else: ks(s.b(k), t0 + s.hum(4.0), d + 0.02, m, t60=2.5, damp=0.12, bright=0.9, pick=0.12, amp=0.5 * vel, rel=0.02, cents=cents)
    # --- ベース ---
    def bass(s, bar, beat, m, dur, vel=1.0, mute=False):
        t0 = s.t(bar, beat) + s.hum(2.0); d = dur * s.beat
        ks(s.b('bass'), t0, d + 0.01, m, t60=0.35 if mute else 1.8, damp=0.3, bright=0.65, pick=0.2, amp=0.8 * vel, rel=0.012)
    # --- リード ---
    def lead(s, bar, beat, m, dur, vel=1.0, **kw):
        x = lead_di(m, dur * s.beat, **kw); s.put('lead', s.t(bar, beat) + s.hum(3.0), x, vel)
    # --- ドラム ---
    def _hit(s, kind, v, f):
        key = (kind, round(v * 4) / 4, int(RNG.integers(0, 3)))
        if key not in s._cache: s._cache[key] = f()
        return s._cache[key]
    def kick(s, bar, beat, v=1.0): s.put('kick', s.t(bar, beat) + s.hum(2), s._hit('k', v, lambda: kick_s(1.0)), v * RNG.uniform(0.93, 1.0))
    def snare(s, bar, beat, v=1.0):
        s.put('snare', s.t(bar, beat) + s.hum(2.5), s._hit('s', v, lambda: snare_s(1.0)), v * RNG.uniform(0.92, 1.0))
    def hat(s, bar, beat, v=0.7, open_=False):
        s.put('cym', s.t(bar, beat) + s.hum(3), s._hit('ho' if open_ else 'hc', 1, lambda: hat_s(open_)), v * RNG.uniform(0.85, 1.0))
    def crash(s, bar, beat=0.0, v=1.0): s.put('cym', s.t(bar, beat) + s.hum(2), s._hit('cr', 1, crash_s), v)
    def ride(s, bar, beat, v=0.7): s.put('cym', s.t(bar, beat) + s.hum(3), s._hit('rd', 1, ride_s), v * RNG.uniform(0.85, 1.0))
    def tom(s, bar, beat, which=1, v=1.0):
        f0 = {0: 210.0, 1: 160.0, 2: 115.0, 3: 85.0}[which]
        s.put('tom', s.t(bar, beat) + s.hum(2.5), s._hit('t%d' % which, 1, lambda: tom_s(f0)), v)
    # --- よく使う形 ---
    def rock(s, bar, kicks=(0, 2), snares=(1, 3), hats='8', hv=0.6, open_end=False, ride=False):
        for b in kicks: s.kick(bar, b)
        for b in snares: s.snare(bar, b)
        step = {'8': 0.5, '4': 1.0, '16': 0.25}[hats]
        k = 0; b = 0.0
        while b < 4 - 1e-6:
            acc = abs(b - round(b)) < 1e-6
            if ride: s.ride(bar, b, hv * (1.0 if acc else 0.7))
            elif open_end and abs(b - 3.5) < 1e-6: s.hat(bar, b, hv * 0.9, open_=True)
            else: s.hat(bar, b, hv * (1.0 if acc else 0.65))
            b += step
    def fill(s, bar, kind='toms', start=2.0):
        """小節の後ろ（start 拍目から）にフィル"""
        if kind == 'toms':
            seq = [(0, 1.0), (0, .8), (1, 1.0), (1, .8), (2, 1.0), (2, .85), (3, 1.0), (3, .9)]
            n = int((4 - start) / 0.25)
            for i in range(n):
                w, v = seq[int(i * len(seq) / n)]; s.tom(bar, start + i * 0.25, w, v)
            s.kick(bar, start);
        elif kind == 'snare':
            n = int((4 - start) / 0.25)
            for i in range(n): s.snare(bar, start + i * 0.25, 0.55 + 0.45 * i / max(1, n - 1))
        elif kind == 'flam':
            for b, w in ((2.0, 's'), (2.5, 's'), (3.0, 1), (3.25, 1), (3.5, 2), (3.75, 3)):
                (s.snare(bar, b) if w == 's' else s.tom(bar, b, w))
    def mix(s, gains=None, g_drive=14.0, g_amp=None, lead_amp=None, verb=0.14):
        """混ぜる：パートごとに大きさ（鳴っているところの RMS）をそろえてから、dB で足す。
        ギター2本はそれぞれアンプへ、ベースは軽く歪ませて中域を出す（小さなイヤホンでも聞こえるように）、ドラムは部屋の響き"""
        G = dict(gtr=-13.0, bass=-16.0, lead=-17.0, kick=-15.0, snare=-17.0, tom=-19.0, cym=-25.0); G.update(gains or {})
        A = dict(drive=g_drive); A.update(g_amp or {})
        out = np.zeros(s.n, np.float32); stems = {}
        if 'gA' in s.bus:
            g = amp(s.bus['gA'], **A) + amp(s.bus['gB'], **dict(A, bias=A.get('bias', 0.18) * 0.7, hump=(950, 5.5, 0.8)))
            stems['gtr'] = eq(g, shelf(2200, -3.0, high=True)).astype(np.float32)
        if 'bass' in s.bus:
            x = hp(s.bus['bass'], 35, 2)
            lo = lp(x, 220, 2) * 2.5                                   # 低い音はきれいなまま
            hi = np.tanh(hp(x, 220, 2) * 4.0) / np.tanh(4.0)           # 中域は歪ませて（うなり）
            hi = lp(eq(hi, peak(800, 3, 1.0)), 3200, 2)
            stems['bass'] = comp((lo + hi * 0.22).astype(np.float32), -24, 4, 0.005, 0.1)
        if 'lead' in s.bus:
            L = dict(drive=40.0, bias=0.1, tight=180, hump=(1000, 7.0, 0.9), presence=(2800, 1.0, 1.0), body=(400, 2.0, 0.8)); L.update(lead_amp or {})
            x = amp(s.bus['lead'], **L).astype(np.float32); x = delay(x, s.beat * 0.75, 0.28, 3, 3000); stems['lead'] = x + reverb(x, 1.8, 4500) * 0.35
        for k in ('kick', 'snare', 'tom', 'cym'):
            if k in s.bus: stems[k] = s.bus[k]
        s.stems = {}
        for k, x in stems.items():
            x = norm(x, G[k]); s.stems[k] = x
        dr = sum(s.stems[k] for k in ('kick', 'snare', 'tom', 'cym') if k in s.stems)
        room = reverb(dr - s.stems.get('kick', 0), 1.1, 5500)
        dr = comp((dr + room * verb).astype(np.float32), -14, 3.0, 0.003, 0.08, 1.0)
        for k in ('gtr', 'bass', 'lead'):
            if k in s.stems: out += s.stems[k]
        out += dr
        out = comp(out, -12, 2.0, 0.01, 0.2, 0.0)
        out = hp(out, 32, 2).astype(np.float32)
        y = resample_poly(out, 1, 2).astype(np.float32)
        y = soft_limit(y, 0.95, 1.5)
        end = int((s.bars * s.bar + 3.0) * 24000); y = y[:end]
        nf = int(0.05 * 24000); y[:nf] *= np.linspace(0, 1, nf); y[-int(1.5 * 24000):] *= np.linspace(1, 0, int(1.5 * 24000))
        return y

def norm(x, target_db):
    """鳴っているところ（最大から -45dB より大きいところを 50ms ごとに見る）の RMS を target_db にそろえる"""
    n = int(0.05 * SR); m = len(x) // n
    if m == 0: return x
    r = np.sqrt(np.mean(x[: m * n].astype(np.float64).reshape(m, n) ** 2, axis=1) + 1e-20)
    act = r > r.max() * 10 ** (-45 / 20)
    rms = np.sqrt(np.mean(r[act] ** 2)) if act.any() else 1e-9
    return (x * (10 ** (target_db / 20) / rms)).astype(np.float32)
