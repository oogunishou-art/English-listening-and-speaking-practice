"""トレーニング向けのオリジナル BGM 4曲（パワー・ビート・ロック・ラン）。すべてこのファイルで作曲・合成した音。"""
import numpy as np
from synth import *

def finish(T, mix, fin=0.8, fout=2.5, tail=1.5):
    """バスをまとめて、はじめと終わりをフェードし、長さを曲の終わり＋余韻に切る"""
    x = np.zeros(T.n)
    for k, g in mix.items():
        if k in T.bus: x += T.bus[k] * g
    end = int(min(T.n, (T.total + tail) * SR)); x = x[:end]
    # 小さく流すので、低音を抑えて中音（コード・メロディ）を聞こえやすく
    x = hp(x, 50); low = lp(x, 160); x = x - 0.6 * low; x = x + 0.5 * bp(x, 900, 4000)
    x = limiter(x, 0.9)
    a = int(fin * SR); x[:a] *= np.linspace(0, 1, a) ** 1.5
    b = int(fout * SR); x[-b:] *= np.linspace(1, 0, b) ** 1.5
    return x.astype(np.float32)

# ---------------------------------------------------------------- 1 パワー（ハウス 126）
def power():
    T = Track(126, 64); T.total = 64 * T.bar
    CH = [[57, 60, 64], [57, 60, 65], [55, 60, 64], [55, 59, 62]]; RT = [45, 41, 48, 43]
    LEAD = [[(0, 76, .5), (.5, 74, .5), (1, 72, 1), (2.5, 69, .5), (3, 72, 1)], [(0, 77, .75), (.75, 76, .75), (1.5, 72, 1), (3, 69, 1)],
            [(0, 76, .5), (.5, 79, .5), (1, 76, 1), (2.5, 72, .5), (3, 74, 1)], [(0, 74, 1), (1, 71, .5), (1.5, 74, .5), (2, 79, 1.5), (3.5, 77, .5)]]
    K, CL, HO, HC = kick(), clap(), hat(True, .55), hat(False, .5)
    kicks = []
    for bar in range(64):
        c = bar % 4; intro, build, drop1, brk, drop2, outro = bar < 8, 8 <= bar < 16, 16 <= bar < 32, 32 <= bar < 40, 40 <= bar < 56, bar >= 56
        if not brk:
            for bt in range(4): T.add('kick', T.at(bar, bt), K); kicks.append(T.at(bar, bt))
            for bt in range(4): T.add('hat', T.at(bar, bt + .5), HO if (build or drop1 or drop2) else HC)
        if drop1 or drop2 or build:
            T.add('clap', T.at(bar, 1), CL); T.add('clap', T.at(bar, 3), CL)
        if drop1 or drop2:
            for s16 in range(16):
                if s16 % 2: T.add('hat', T.at(bar, s16 / 4), HC, .45)
        # ベース（裏拍）
        if build or drop1 or drop2 or (outro and bar < 60):
            for bt in range(4):
                T.add('bass', T.at(bar, bt + .5), bass_saw(RT[c], T.beat * .45, fc=520 + (300 if (drop1 or drop2) else 0)), .9)
        # パッド（イントロはフィルターを開く）
        if intro or brk or build:
            p = pad(CH[c], T.bar + .05, fc=2200)
            if intro: p = lp_sweep(p, 300 + 220 * bar, 520 + 220 * bar, 8)
            T.add('pad', T.at(bar), p, .55)
        # コードの刻み（ドロップ）
        if drop1 or drop2:
            for bt in (0.5, 1.5, 2.5, 3.5): T.add('stab', T.at(bar, bt), sum(supersaw(m, T.beat * .38, fc=3200, r=0.06) for m in CH[c]) / 3, .6)
        # アルペジオ
        if drop1 or brk or drop2:
            nts = [CH[c][0] + 12, CH[c][1] + 12, CH[c][2] + 12, CH[c][0] + 24]
            for s16 in range(16): T.add('arp', T.at(bar, s16 / 4), pluck(nts[s16 % 4], T.beat * .3, fc=3000, dec=.12), .32)
        if drop2:
            for bt, m, d in LEAD[c]: T.add('lead', T.at(bar, bt), lead(m, T.beat * d, fc=3400), .45)
        if bar == 36: T.add('fx', T.at(bar), riser(T.bar * 4), .35)
        if bar in (38, 39):
            for s in range(16 if bar == 39 else 8):
                step = 4 / (16 if bar == 39 else 8); T.add('clap', T.at(bar, s * step), snare(220, .08), .35 + .3 * (s / 16))
        if bar in (16, 40): T.add('fx', T.at(bar), crash(), .5)
    n = T.n; sc = sidechain(n, kicks, .65, .14)
    for k in ('bass', 'pad', 'stab', 'arp'): T.b(k)[:] *= sc
    T.bus['rev'] = reverb(T.b('clap') * .5 + T.b('lead') * .6 + T.b('arp') * .5 + T.b('pad') * .4, 1.6)
    T.bus['lead'] = delay(T.b('lead'), T.beat * .75, .3, 3)
    return finish(T, {'kick': .55, 'clap': .5, 'hat': .32, 'bass': .4, 'pad': .5, 'stab': .38, 'arp': .4, 'lead': .42, 'fx': .5, 'rev': .35})

# ---------------------------------------------------------------- 2 ビート（ヒップホップ 90）
def beat():
    T = Track(90, 52); T.total = 52 * T.bar; sw = 0.62
    CH = [[53, 57, 60, 64], [53, 57, 58, 62], [53, 55, 58, 62], [55, 57, 61, 64]]; RT = [38, 46, 43, 45]
    HOOK = [[(0, 74, .5), (.62, 72, .38), (1, 69, 1), (2.5, 72, .5), (3, 74, .75)], [(0, 74, .5), (.62, 77, .38), (1, 74, 1.5), (3, 70, .75)],
            [(0, 70, .5), (.62, 69, .38), (1, 67, 1), (2.5, 69, .5), (3, 70, .75)], [(0, 69, 1), (1, 73, 1), (2, 76, 1.5), (3.5, 73, .5)]]
    K, S, HC, HO = kick(.8, 46, .45), snare(185, .2, .9), hat(False, .5), hat(True, .35)
    def e8(bar, i): return T.at(bar, i // 2 + (sw if i % 2 else 0))
    for bar in range(52):
        c = bar % 4; intro, v1, hk1, v2, hk2, out = bar < 4, 4 <= bar < 20, 20 <= bar < 28, 28 <= bar < 40, 40 <= bar < 48, bar >= 48
        # キーボード（エレピ）
        for bt in ((0, 1.62) if not intro else (0,)):
            for m in CH[c]: T.add('keys', T.at(bar, bt) + RNG.random() * .012, epiano(m, T.beat * (1.6 if bt else 1.9), .8), .35)
        if intro or out:
            if out and bar >= 50: continue
            if intro and bar < 2: continue
        if not intro:
            for i in (0, 3, 5) if bar % 2 == 0 else (0, 4, 7):
                T.add('kick', e8(bar, i), K)
            T.add('snare', T.at(bar, 1), S); T.add('snare', T.at(bar, 3), S)
            for i in range(8): T.add('hat', e8(bar, i), HC, .9 if i % 2 == 0 else .55)
            if bar % 4 == 3: T.add('hat', e8(bar, 7), HO)
            if v2 or hk2:
                for s16 in range(16): T.add('shk', T.at(bar, s16 / 4 + (0.06 if s16 % 2 else 0)), shaker(.5 if s16 % 2 else .8))
            # ベース（サブ）
            for bt, d in ((0, 1.4), (1.5, .45), (2.5, 1.2)):
                T.add('bass', T.at(bar, bt), sub(RT[c], T.beat * d), .9)
        if hk1 or hk2:
            for bt, m, d in HOOK[c]: T.add('lead', T.at(bar, bt), pluck(m, T.beat * d + .1, fc=2400, dec=.3) * .9 + epiano(m + 12, T.beat * d + .1, .5) * .25, .5)
    T.bus['rev'] = reverb(T.b('snare') * .35 + T.b('keys') * .3 + T.b('lead') * .5, 1.3, 3000)
    return finish(T, {'kick': .6, 'snare': .55, 'hat': .28, 'shk': .25, 'bass': .45, 'keys': .55, 'lead': .45, 'rev': .35})

# ---------------------------------------------------------------- 3 ロック（146）
def rock():
    T = Track(146, 72); T.total = 72 * T.bar
    PW = [[40, 47, 52], [36, 43, 48], [43, 50, 55], [38, 45, 50]]
    RIFF = [[(0, 64, .5), (.5, 67, .5), (1, 69, 1), (2, 71, .5), (2.5, 69, .5), (3, 67, 1)], [(0, 64, 2), (2, 62, 1), (3, 64, 1)],
            [(0, 67, .5), (.5, 69, .5), (1, 71, 1), (2, 74, 1), (3, 71, 1)], [(0, 69, 1.5), (1.5, 67, .5), (2, 69, 2)]]
    K, S, HC, CR = kick(1.1, 52, .3), snare(200, .15, 1.1), hat(False, .55), crash()
    for bar in range(72):
        c = (bar // 2) % 4; intro, v1, ch1, v2, ch2, out = bar < 4, 4 <= bar < 20, 20 <= bar < 36, 36 <= bar < 52, 52 <= bar < 68, bar >= 68
        chorus = ch1 or ch2
        if bar in (4, 20, 36, 52): T.add('cym', T.at(bar), CR, .8)
        if out:
            if bar == 68: T.add('gtr', T.at(bar), guitar(PW[0], T.bar * 3.5), .9); T.add('cym', T.at(bar), CR, .9); T.add('kick', T.at(bar), K); T.add('bass', T.at(bar), bass_saw(PW[0][0], T.bar * 3, fc=500, dec=1.2), .8)
            continue
        if not intro:
            for bt in ((0, 2, 2.5) if not chorus else (0, 1.5, 2, 2.5)): T.add('kick', T.at(bar, bt), K)
            T.add('snare', T.at(bar, 1), S); T.add('snare', T.at(bar, 3), S)
            for e in range(8): T.add('hat', T.at(bar, e / 2), HC, .9 if e % 2 == 0 else .6)
            for e in range(8): T.add('bass', T.at(bar, e / 2), bass_saw(PW[c][0], T.beat * .45, fc=650, dec=.15), .7)
        if chorus:
            for bt in (0, 2): T.add('gtr', T.at(bar, bt), guitar(PW[c], T.beat * 2 + .02), .75)
            if ch2:
                for bt, m, d in RIFF[c] if bar % 2 == 0 else []: T.add('lead', T.at(bar, bt), lead(m + 12, T.beat * d, fc=3200, vib=.25), .38)
        else:
            for e in range(8):
                acc = e in (0, 3, 6)
                T.add('gtr', T.at(bar, e / 2), guitar(PW[c][:2], T.beat * .48, mute=True, drive=9 if acc else 6), .8 if acc else .55)
    T.bus['rev'] = reverb(T.b('snare') * .3 + T.b('lead') * .5 + T.b('gtr') * .15, 1.1, 3200)
    T.bus['lead'] = delay(T.b('lead'), T.beat * .5, .25, 2)
    return finish(T, {'kick': .6, 'snare': .6, 'hat': .25, 'cym': .3, 'bass': .4, 'gtr': .5, 'lead': .38, 'rev': .3})

# ---------------------------------------------------------------- 4 ラン（シンセウェーブ 124）
def run():
    T = Track(124, 68); T.total = 68 * T.bar
    CH = [[54, 57, 61], [54, 57, 62], [52, 57, 61], [52, 56, 59]]; RT = [42, 38, 45, 40]
    MEL = [[(0, 73, 1), (1, 76, .5), (1.5, 78, 1), (3, 76, .5), (3.5, 73, .5)], [(0, 74, 1.5), (1.5, 73, .5), (2, 69, 1.5), (3.5, 71, .5)],
           [(0, 73, 1), (1, 69, .5), (1.5, 73, .5), (2, 76, 1.5), (3.5, 78, .5)], [(0, 76, 2), (2, 75, 1), (3, 71, 1)]]
    K, S, HC, HO = kick(.9, 50, .33), snare(180, .2, 1.0), hat(False, .4), hat(True, .4)
    kicks = []
    for bar in range(68):
        c = bar % 4; intro, vs, ch1, brk, ch2, out = bar < 8, 8 <= bar < 24, 24 <= bar < 40, 40 <= bar < 48, 48 <= bar < 64, bar >= 64
        if bar in (24, 48): T.add('fx', T.at(bar), crash(), .45)
        # アルペジオ（16分・2オクターブ）
        nts = [CH[c][0] + 12, CH[c][1] + 12, CH[c][2] + 12, CH[c][1] + 24, CH[c][2] + 24, CH[c][1] + 12]
        if not out or bar < 66:
            for s16 in range(16):
                a = pluck(nts[s16 % 6], T.beat * .28, fc=2200 if intro else 3200, dec=.1)
                T.add('arp', T.at(bar, s16 / 4), a, .3)
        if intro or brk or out:
            T.add('pad', T.at(bar), pad(CH[c], T.bar + .05, fc=1600 if intro else 2400, a=.4), .55)
        if vs or ch1 or ch2:
            for bt in range(4): T.add('kick', T.at(bar, bt), K); kicks.append(T.at(bar, bt))
            T.add('snare', T.at(bar, 1), S); T.add('snare', T.at(bar, 3), S)
            for s16 in range(16): T.add('hat', T.at(bar, s16 / 4), HO if s16 % 4 == 2 else HC, .7 if s16 % 4 == 2 else .45)
            for s16 in range(16):
                m = RT[c] + (12 if s16 % 4 == 2 else 0)
                T.add('bass', T.at(bar, s16 / 4), bass_saw(m, T.beat * .22, fc=800, dec=.06), .75 if s16 % 4 == 0 else .55)
            T.add('pad', T.at(bar), pad(CH[c], T.bar + .05, fc=2000, a=.15), .3)
        if ch1 or ch2:
            for bt, m, d in MEL[c]: T.add('lead', T.at(bar, bt), lead(m, T.beat * d, fc=3600, vib=.18), .45)
        if bar == 44: T.add('fx', T.at(bar), riser(T.bar * 4), .3)
    sc = sidechain(T.n, kicks, .45, .15)
    for k in ('bass', 'pad', 'arp'): T.b(k)[:] *= sc
    T.bus['rev'] = reverb(T.b('snare') * .6 + T.b('lead') * .5 + T.b('arp') * .3 + T.b('pad') * .3, 1.8, 3200)
    T.bus['lead'] = delay(T.b('lead'), T.beat * .75, .3, 3)
    return finish(T, {'kick': .55, 'snare': .5, 'hat': .25, 'bass': .4, 'pad': .45, 'arp': .42, 'lead': .42, 'fx': .45, 'rev': .4})

SONGS = [('pw', 'パワー', 'ハウスの4つ打ち・126', power), ('bt', 'ビート', 'ヒップホップ・90', beat), ('rk', 'ロック', 'ギターとドラム・146', rock), ('rn', 'ラン', 'シンセウェーブ・124', run)]
