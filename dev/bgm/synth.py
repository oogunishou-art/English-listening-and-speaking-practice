"""BGM 用の小さなシンセ（オリジナルの曲を numpy で作る）。24kHz・モノラル。"""
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR = 24000
RNG = np.random.default_rng(7)

def hz(m): return 440.0 * 2 ** ((m - 69) / 12)
def tt(d): return np.arange(int(d * SR)) / SR

def blep(ph, dt):
    """polyBLEP（折り返しノイズを減らす）。dt は ph と同じ長さの配列"""
    out = np.zeros_like(ph)
    m = ph < dt; x = ph[m] / dt[m]; out[m] = x + x - x * x - 1
    m2 = ph > 1 - dt; x = (ph[m2] - 1) / dt[m2]; out[m2] = x * x + x + x + 1
    return out

def saw(f, d, ph0=0.0):
    f = np.broadcast_to(np.asarray(f, float), (int(d * SR),)).copy() if np.ndim(f) == 0 else f
    ph = (ph0 + np.cumsum(f) / SR) % 1.0; dt = f / SR
    return 2 * ph - 1 - blep(ph, dt)

def square(f, d, pw=0.5, ph0=0.0):
    f = np.broadcast_to(np.asarray(f, float), (int(d * SR),)).copy() if np.ndim(f) == 0 else f
    ph = (ph0 + np.cumsum(f) / SR) % 1.0; dt = f / SR
    s = np.where(ph < pw, 1.0, -1.0); s += blep(ph, dt); s -= blep((ph - pw) % 1.0, dt)
    return s

def sine(f, d, ph0=0.0):
    if np.ndim(f) == 0: return np.sin(2 * np.pi * (f * tt(d) + ph0))
    return np.sin(2 * np.pi * (np.cumsum(f) / SR + ph0))

def noise(d): return RNG.uniform(-1, 1, int(d * SR))

def adsr(d, a=0.005, dc=0.1, s=0.7, r=0.05, n=None):
    n = n or int(d * SR); e = np.full(n, s, float)
    na, nd, nr = int(a * SR), int(dc * SR), int(r * SR)
    na = min(na, n); e[:na] = np.linspace(0, 1, na, endpoint=False) if na else e[:na]
    nd = min(nd, n - na); e[na:na + nd] = np.linspace(1, s, nd, endpoint=False) if nd else e[na:na + nd]
    if nr: e[-min(nr, n):] *= np.linspace(1, 0, min(nr, n))
    return e

def expd(d, tau): return np.exp(-tt(d) / tau)

def lp(x, fc, order=2):
    fc = min(fc, SR * 0.45); return sosfilt(butter(order, fc, 'low', fs=SR, output='sos'), x)
def hp(x, fc, order=2):
    fc = min(fc, SR * 0.45); return sosfilt(butter(order, fc, 'high', fs=SR, output='sos'), x)
def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, min(hi, SR * 0.45)], 'band', fs=SR, output='sos'), x)

def lp_sweep(x, f0, f1, blocks=48, order=2):
    """カットオフを f0 → f1 に動かす（ブロックごと・状態を引きつぐ）"""
    out = np.zeros_like(x); n = len(x); zi = None; edges = np.linspace(0, n, blocks + 1).astype(int)
    for i in range(blocks):
        a, b = edges[i], edges[i + 1]; fc = f0 * (f1 / f0) ** (i / max(1, blocks - 1))
        sos = butter(order, min(fc, SR * 0.45), 'low', fs=SR, output='sos')
        if zi is None: zi = np.zeros((sos.shape[0], 2))
        out[a:b], zi = sosfilt(sos, x[a:b], zi=zi)
    return out

_IR = {}
def reverb(x, sec=1.4, damp=3500, mix=1.0):
    if sec not in _IR:
        n = int(sec * SR); ir = RNG.normal(0, 1, n) * np.exp(-np.arange(n) / SR / (sec / 5.5)); ir = lp(ir, damp); ir[:int(0.012 * SR)] *= 0.2
        _IR[sec] = ir / np.sqrt(np.sum(ir ** 2))
    return fftconvolve(x, _IR[sec])[:len(x)] * mix

def delay(x, t, fb=0.35, n=4, damp=3000):
    out = x.copy(); d = int(t * SR); y = x
    for i in range(1, n + 1):
        y = lp(np.concatenate([np.zeros(d), y[:-d]]), damp, 1) * fb; out += y
    return out

class Track:
    def __init__(s, bpm, bars, beats=4):
        s.bpm = bpm; s.beat = 60.0 / bpm; s.bar = s.beat * beats; s.n = int((bars * s.bar + 3.0) * SR)
        s.bus = {}
    def b(s, name):
        if name not in s.bus: s.bus[name] = np.zeros(s.n)
        return s.bus[name]
    def at(s, bar, beat=0.0): return bar * s.bar + beat * s.beat
    def add(s, name, t0, sig, g=1.0):
        buf = s.b(name); i = int(round(t0 * SR))
        if i >= s.n: return
        m = min(len(sig), s.n - i); buf[i:i + m] += sig[:m] * g

# ---------- ドラム ----------
def kick(punch=1.0, tone=48, dec=0.38):
    d = 0.5; t = tt(d); f = tone + (125 - tone) * np.exp(-t / 0.035) + 30 * np.exp(-t / 0.006)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / dec)
    cl = hp(noise(0.012), 2500) * np.linspace(1, 0, int(0.012 * SR)) * 0.5 * punch
    x[:len(cl)] += cl
    return np.tanh(x * 1.6) / np.tanh(1.6)

def snare(tone=190, dec=0.16, bright=1.0):
    d = 0.4; t = tt(d)
    body = np.sin(2 * np.pi * tone * t) * np.exp(-t / 0.05) * 0.6
    nz = bp(noise(d), 1200, 9000) * np.exp(-t / dec) * bright
    return np.tanh((body + nz) * 1.4) * 0.8

def clap():
    d = 0.35; x = np.zeros(int(d * SR))
    for k, o in enumerate((0, 0.009, 0.018, 0.026)):
        i = int(o * SR); seg = noise(0.3) * np.exp(-tt(0.3) / (0.012 if k < 3 else 0.09)); x[i:i + len(seg)] += seg[:len(x) - i]
    return bp(x, 900, 5000) * 0.9

def hat(open_=False, amt=1.0):
    d = 0.3 if open_ else 0.06; x = hp(noise(d), 7000, 3) * np.exp(-tt(d) / (0.09 if open_ else 0.016))
    return x * amt

def crash():
    d = 2.2; return hp(noise(d), 4500) * np.exp(-tt(d) / 0.55) * 0.6

def shaker(amt=1.0):
    d = 0.08; e = np.minimum(1, tt(d) / 0.015) * np.exp(-tt(d) / 0.03); return bp(noise(d), 5000, 11000) * e * amt

def riser(d):
    x = noise(d); out = np.zeros_like(x); edges = np.linspace(0, len(x), 33).astype(int)
    for i in range(32):
        fc = 400 * (9000 / 400) ** (i / 31); a, b = edges[i], edges[i + 1]; out[a:b] = bp(x[a:b], fc * 0.7, fc * 1.3, 1)
    return out * np.linspace(0, 1, len(x)) ** 2

# ---------- 音色 ----------
def supersaw(m, d, voices=5, det=0.12, a=0.01, r=0.12, fc=3000):
    f = hz(m); x = np.zeros(int(d * SR))
    for k in range(voices):
        c = (k - (voices - 1) / 2) / ((voices - 1) / 2 or 1) * det; x += saw(f * 2 ** (c / 12), d, RNG.random())
    x /= voices
    return lp(x, fc) * adsr(d, a, 0.2, 0.8, r)

def pluck(m, d, fc=2600, dec=0.25):
    x = saw(hz(m), d) * 0.6 + square(hz(m) * 2, d, 0.3) * 0.2
    return lp(x, fc) * np.exp(-tt(d) / dec) * np.minimum(1, tt(d) / 0.003)

def epiano(m, d, vel=1.0):
    f = hz(m); t = tt(d); idx = 2.2 * np.exp(-t / 0.25) * vel
    mod = np.sin(2 * np.pi * f * t) * idx
    x = np.sin(2 * np.pi * f * t + mod) * 0.8 + np.sin(2 * np.pi * 2 * f * t) * 0.08 * np.exp(-t / 0.4)
    trem = 1 + 0.12 * np.sin(2 * np.pi * 4.5 * t)
    return x * np.exp(-t / 1.4) * np.minimum(1, t / 0.004) * adsr(d, 0.001, 0.01, 1.0, 0.08) * trem * vel

def bass_saw(m, d, fc=700, dec=0.2, glide=None):
    x = saw(hz(m), d) * 0.7 + sine(hz(m), d) * 0.5
    env = np.exp(-tt(d) / dec) * 0.6 + 0.4
    return lp(x, fc, 2) * env * adsr(d, 0.003, 0.05, 1.0, 0.03)

def sub(m, d, dec=0.6):
    t = tt(d); return np.sin(2 * np.pi * hz(m) * t) * (np.exp(-t / dec) * 0.5 + 0.5) * adsr(d, 0.004, 0.05, 1.0, 0.05)

def pad(ms, d, fc=1800, a=0.5, r=0.8):
    x = np.zeros(int(d * SR))
    for m in ms:
        for c in (-0.07, 0.0, 0.08): x += saw(hz(m) * 2 ** (c / 12), d, RNG.random())
    return lp(x / (len(ms) * 3), fc) * adsr(d, a, 0.3, 0.85, r)

def lead(m, d, fc=3000, vib=0.15):
    t = tt(d); f = hz(m) * 2 ** (vib / 12 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1, t / 0.25))
    x = saw(f, d) * 0.6 + square(f, d, 0.45) * 0.4
    return lp(x, fc) * adsr(d, 0.01, 0.1, 0.75, 0.08)

def guitar(ms, d, mute=False, drive=7.0):
    x = np.zeros(int(d * SR))
    for m in ms:
        for c in (-0.06, 0.06): x += saw(hz(m) * 2 ** (c / 12), d, RNG.random())
    x = hp(x / (len(ms) * 2), 90)
    env = np.exp(-tt(d) / (0.09 if mute else 0.9)) * np.minimum(1, tt(d) / 0.003)
    y = np.tanh(x * env * drive)
    y = lp(y, 2600 if mute else 3800, 2)
    return y * adsr(d, 0.001, 0.02, 1.0, 0.03)

def sidechain(n, times, depth=0.6, rel=0.16):
    g = np.ones(n); L = int(0.45 * SR); env = 1 - depth * np.exp(-np.arange(L) / SR / rel)
    for t0 in times:
        i = int(t0 * SR)
        if i >= n: continue
        m = min(L, n - i); g[i:i + m] = np.minimum(g[i:i + m], env[:m])
    return g

def limiter(x, ceil=0.9):
    pk = np.max(np.abs(x)) + 1e-9; x = x / pk * 1.4
    return np.tanh(x) / np.tanh(1.4) * ceil
