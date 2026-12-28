"""ハードロックの BGM 4曲（12/28c）。作曲・音づくりともに、すべてここで作ったオリジナル。
闘志（138・Eマイナー）／突撃（168・Aマイナー、ギャロップ）／鋼鉄（104・ドロップD、ヘビー）／勝利（150・Cメジャーのアンセム、最後に転調）"""
import numpy as np
from hrsynth import Song

def riff(S, bar, ev, bass=True, boff=-12, bv=1.0):
    """ev：(拍, 長さ, 根音, 種類)。種類 m＝ミュートの刻み、o＝鳴らすコード、n＝単音ミュート、N＝単音"""
    for b, d, r, k in ev:
        if k == 'm': S.pc(bar, b, r, d, mute=True, vel=1.0 if abs(b - round(b)) < 1e-6 else 0.85)
        elif k == 'o': S.pc(bar, b, r, d, vel=1.0)
        elif k == 'n': S.gnote(bar, b, r, d, mute=True)
        elif k == 'N': S.gnote(bar, b, r, d)
        if bass: S.bass(bar, b, r + boff, d, bv, mute=k in 'mn')

def strum(S, bar, r, pat=((0, 1.5, 1.0), (1.5, .5, .8), (2, 1, .95), (3, .5, .8), (3.5, .5, .85)), bass8=True, boff=-12, beats=4):
    for b, d, v in pat:
        if b < beats - 1e-6: S.pc(bar, b, r, d, vel=v, up=(abs(b * 2 - round(b * 2)) < 1e-6 and (b * 2) % 2 == 1 and v < 0.9))
    if bass8:
        for e in range(int(beats * 2)): S.bass(bar, e / 2, r + boff, 0.5, 0.95 if e % 2 == 0 else 0.8)

def mel(S, bar0, notes, oct_=0, vel=1.0, harm=None):
    """notes：(小節, 拍, 長さ, 音) か (小節, 拍, 長さ, 音, しゃくり上げ)。harm：音階（0〜11）を渡すと、3度上のハモりのギターも重ねる"""
    for n in notes:
        bar, b, d, m = n[:4]; bend = n[4] if len(n) > 4 else 0
        S.lead(bar0 + bar, b, m + oct_, d, vel, bend=bend, vib=0.4 if d >= 1 else 0.25)
        if harm is not None:
            h = m + oct_ + (3 if (m + oct_ + 3) % 12 in harm else 4)
            S.lead(bar0 + bar, b, h, d, vel * 0.6, bend=bend, vib=0.4 if d >= 1 else 0.25)
EM = {4, 6, 7, 9, 11, 0, 2}; AM = {9, 11, 0, 2, 4, 5, 7}; DM = {2, 4, 5, 7, 9, 10, 0}; CMJ = {0, 2, 4, 5, 7, 9, 11}; DMJ = {2, 4, 6, 7, 9, 11, 1}

# ============================================================ 1 闘志（138・Eマイナー）
def toushi():
    S = Song(138, 73)
    E, G, A, B, C, D = 40, 43, 45, 47, 48, 50
    R1 = [(0, .5, E, 'm'), (.5, .5, E, 'm'), (1, .5, G, 'o'), (1.5, .5, E, 'm'), (2, .5, A, 'o'), (2.5, .5, E, 'm'), (3, .5, D, 'o'), (3.5, .5, E, 'm')]
    R2 = [(0, .5, E, 'm'), (.5, .5, E, 'm'), (1, .5, G, 'o'), (1.5, .5, E, 'm'), (2, 1, B, 'o'), (3, .5, A, 'o'), (3.5, .5, G, 'o')]
    RUN = [(0, .5, E, 'm'), (.5, .5, E, 'm'), (1, .5, G, 'o'), (1.5, .5, E, 'm'), (2, .25, 40, 'N'), (2.25, .25, 43, 'N'), (2.5, .25, 45, 'N'), (2.75, .25, 46, 'N'),
           (3, .5, 47, 'N'), (3.5, .5, 45, 'N')]
    V1 = [(i / 2, .5, E, 'm') for i in range(6)] + [(3, .5, G, 'o'), (3.5, .5, A, 'o')]
    V2 = [(i / 2, .5, E, 'm') for i in range(6)] + [(3, 1, D, 'o')]
    CH = [E, C, G, D, E, C, G, D]
    HOOK = [(0, 0, 1.5, 76, 2), (0, 1.5, .5, 74), (0, 2, 1, 71), (0, 3, 1, 74),
            (1, 0, 2, 72), (1, 2, .5, 71), (1, 2.5, .5, 69), (1, 3, 1, 67),
            (2, 0, 1, 67), (2, 1, .5, 69), (2, 1.5, 1.5, 71, 2), (2, 3, 1, 74),
            (3, 0, 2, 74), (3, 2, 1, 76, 2), (3, 3, .5, 74), (3, 3.5, .5, 71),
            (4, 0, 1.5, 79, 2), (4, 1.5, .5, 78), (4, 2, 2, 76),
            (5, 0, 1, 74), (5, 1, 1, 72), (5, 2, 1, 71), (5, 3, 1, 72),
            (6, 0, 2, 74), (6, 2, 1, 79), (6, 3, 1, 78),
            (7, 0, 3, 76, 2)]
    SOLO = [(0, 0, .5, 76, 2), (0, .5, .5, 79), (0, 1, .25, 81), (0, 1.25, .25, 79), (0, 1.5, .5, 76), (0, 2, 1.5, 83, 2), (0, 3.5, .5, 81),
            (1, 0, .25, 79), (1, .25, .25, 81), (1, .5, .25, 79), (1, .75, .25, 76), (1, 1, 1, 74), (1, 2, .5, 76), (1, 2.5, .5, 79), (1, 3, 1, 81, 1),
            (2, 0, 2, 84, 2), (2, 2, .25, 83), (2, 2.25, .25, 81), (2, 2.5, .25, 79), (2, 2.75, .25, 76), (2, 3, 1, 79),
            (3, 0, .5, 78), (3, .5, .5, 76), (3, 1, .5, 74), (3, 1.5, .5, 76), (3, 2, 2, 78),
            (4, 0, .25, 64), (4, .25, .25, 67), (4, .5, .25, 69), (4, .75, .25, 71), (4, 1, .25, 74), (4, 1.25, .25, 76), (4, 1.5, .25, 79), (4, 1.75, .25, 81), (4, 2, 2, 88, 2),
            (5, 0, .25, 86), (5, .25, .25, 83), (5, .5, .25, 81), (5, .75, .25, 79), (5, 1, .25, 81), (5, 1.25, .25, 79), (5, 1.5, .25, 76), (5, 1.75, .25, 74), (5, 2, 2, 78),
            (6, 0, 1, 79, 2), (6, 1, 1, 79, 2), (6, 2, 1, 79, 2), (6, 3, 1, 81),
            (7, 0, 2, 83), (7, 2, 1, 78), (7, 3, 1, 75)]
    bar = 0
    # イントロ：ギターだけ 2小節 → タムで盛り上げて 2小節 → バンドで 4小節
    for i in range(4):
        riff(S, bar, R1 if i % 2 == 0 else R2, bass=i >= 2)
        if i == 2: [S.hat(bar, b / 2, 0.5) for b in range(8)]
        if i == 3: S.fill(bar, 'toms', 0)
        bar += 1
    for i in range(4):
        riff(S, bar, R1 if i % 2 == 0 else (RUN if i == 3 else R2)); S.rock(bar, kicks=(0, 1.5, 2), hv=0.6)
        if i == 0: S.crash(bar)
        if i == 3: S.fill(bar, 'snare', 3)
        bar += 1
    def verse(n):
        nonlocal bar
        for i in range(n):
            riff(S, bar, V1 if i % 2 == 0 else V2); S.rock(bar, kicks=(0, 1.5, 2) if i % 2 == 0 else (0, 2, 2.5), hv=0.55)
            if i == 0: S.crash(bar, 0, 0.8)
            if i == n - 1: S.fill(bar, 'toms', 3)
            bar += 1
    def pre():
        nonlocal bar
        for i, r in enumerate((C, D, C, D)):
            if i < 3: strum(S, bar, r, pat=((0, 2, 1.0), (2, 1, .85), (3, 1, .9)))
            else: riff(S, bar, [(j / 2, .5, D, 'm') for j in range(8)])
            S.rock(bar, kicks=(0, 2), hats='8', hv=0.5, open_end=True) if i < 3 else [S.kick(bar, b / 2) for b in range(8)]
            if i == 3: S.fill(bar, 'snare', 0)
            bar += 1
    def chorus(oct_=0, dbl=False, harm=None):
        nonlocal bar
        for i, r in enumerate(CH):
            strum(S, bar, r)
            S.rock(bar, kicks=(0, 0.5, 2, 2.5) if dbl else (0, 1.5, 2), hv=0.7, ride=True)
            if i % 2 == 0: S.crash(bar, 0, 0.8)
            if i == 7: S.fill(bar, 'toms', 2.5)
            bar += 1
        mel(S, bar - 8, HOOK, oct_, harm=harm)
    verse(8); pre(); chorus()
    for i in range(4):
        riff(S, bar, R1 if i % 2 == 0 else (RUN if i == 3 else R2)); S.rock(bar, kicks=(0, 1.5, 2), hv=0.6)
        if i == 0: S.crash(bar)
        bar += 1
    verse(8); pre(); chorus()
    # ソロ
    for i, r in enumerate((E, D, C, D, E, D, C, B)):
        strum(S, bar, r, pat=((0, 1, 1.0), (1, .5, .8), (1.5, .5, .8), (2, 1, .95), (3, .5, .8), (3.5, .5, .85)))
        S.rock(bar, kicks=(0, 1.5, 2, 2.5), hv=0.65, ride=True)
        if i in (0, 4): S.crash(bar)
        if i == 7: S.fill(bar, 'toms', 2)
        bar += 1
    mel(S, bar - 8, SOLO)
    chorus(0, dbl=True, harm=EM)
    for i in range(4):
        riff(S, bar, R1 if i % 2 == 0 else (RUN if i == 3 else R2)); S.rock(bar, kicks=(0, 1.5, 2), hv=0.6)
        if i == 0: S.crash(bar)
        if i == 3: S.fill(bar, 'toms', 2)
        bar += 1
    S.pc(bar, 0, E, 7, vel=1.0); S.bass(bar, 0, E - 12, 7); S.kick(bar, 0); S.crash(bar, 0, 1.0); S.snare(bar, 0)
    return S.mix(dict(lead=-14.0), g_drive=12.0)

# ============================================================ 2 突撃（168・Aマイナー、ギャロップ）
def totsugeki():
    S = Song(168, 78)
    A, C, D, E, F, G = 45, 48, 50, 40, 41, 43
    def gal(r, beats=(0, 1, 2)):
        out = []
        for b in beats: out += [(b, .5, r, 'm'), (b + .5, .25, r, 'm'), (b + .75, .25, r, 'm')]
        return out
    R1 = gal(A) + [(3, .5, F, 'o'), (3.5, .5, G, 'o')]
    R2 = gal(A, (0, 1)) + [(2, .5, C, 'o'), (2.5, .5, A, 'm'), (3, 1, G, 'o')]
    VER = [A, A, F, G]
    CHP = [F, G, A, A, F, G, C, E]
    HOOK = [(0, 0, 1, 72), (0, 1, 1, 74), (0, 2, 2, 76, 2),
            (1, 0, 1, 74), (1, 1, 1, 71), (1, 2, 2, 67),
            (2, 0, 1.5, 69), (2, 1.5, .5, 71), (2, 2, 1, 72), (2, 3, 1, 76),
            (3, 0, 3, 76, 2), (3, 3, 1, 74),
            (4, 0, 1, 72), (4, 1, 1, 74), (4, 2, 2, 76, 2),
            (5, 0, 1, 79), (5, 1, 1, 76), (5, 2, 2, 74),
            (6, 0, 1.5, 72), (6, 1.5, .5, 74), (6, 2, 2, 76),
            (7, 0, 2, 80), (7, 2, 2, 83, 1)]
    SOLO = [(0, 0, .25, 81), (0, .25, .25, 84), (0, .5, .25, 81), (0, .75, .25, 79), (0, 1, .25, 81), (0, 1.25, .25, 79), (0, 1.5, .25, 76), (0, 1.75, .25, 74), (0, 2, 2, 76, 2),
            (1, 0, .5, 77), (1, .5, .5, 76), (1, 1, .5, 74), (1, 1.5, .5, 72), (1, 2, 2, 74, 2),
            (2, 0, .25, 79), (2, .25, .25, 81), (2, .5, .25, 83), (2, .75, .25, 84), (2, 1, 1, 86, 2), (2, 2, .5, 84), (2, 2.5, .5, 83), (2, 3, 1, 79),
            (3, 0, 1, 80), (3, 1, 1, 83), (3, 2, 2, 88, 2),
            (4, 0, .25, 88), (4, .25, .25, 86), (4, .5, .25, 84), (4, .75, .25, 81), (4, 1, .25, 84), (4, 1.25, .25, 81), (4, 1.5, .25, 79), (4, 1.75, .25, 76), (4, 2, 2, 77, 1),
            (5, 0, 1, 79, 2), (5, 1, 1, 79, 2), (5, 2, .5, 81), (5, 2.5, .5, 79), (5, 3, 1, 76),
            (6, 0, .5, 72), (6, .5, .5, 74), (6, 1, .5, 76), (6, 1.5, .5, 79), (6, 2, 2, 84, 2),
            (7, 0, 2, 83), (7, 2, 1, 80), (7, 3, 1, 76)]
    bar = 0
    for i in range(4):
        riff(S, bar, R1 if i % 2 == 0 else R2)
        for b in (0, 1, 2): S.kick(bar, b); S.kick(bar, b + .5); S.kick(bar, b + .75)
        S.snare(bar, 1); S.snare(bar, 3); [S.hat(bar, b / 2, 0.55) for b in range(8)]
        if i == 0: S.crash(bar)
        if i == 3: S.fill(bar, 'snare', 3)
        bar += 1
    def verse(n=8):
        nonlocal bar
        for i in range(n):
            r = VER[(i // 2) % 4]
            nx = {A: (C, D), F: (A, G), G: (F, E)}[r]
            riff(S, bar, gal(r, (0, 1, 2, 3)) if i % 2 == 0 else gal(r, (0, 1, 2)) + [(3, .5, nx[0], 'o'), (3.5, .5, nx[1], 'o')])
            for b in (0, 2): S.kick(bar, b); S.kick(bar, b + .5); S.kick(bar, b + .75)
            S.snare(bar, 1); S.snare(bar, 3); [S.hat(bar, b / 2, 0.5) for b in range(8)]
            if i == 0: S.crash(bar, 0, 0.8)
            if i == n - 1: S.fill(bar, 'toms', 2)
            bar += 1
    def chorus(oct_=0, harm=None):
        nonlocal bar
        for i, r in enumerate(CHP):
            strum(S, bar, r, pat=tuple((b / 2, .5, 1.0 if b % 2 == 0 else .8) for b in range(8)))
            for b in range(8): S.kick(bar, b / 2, 0.9)
            S.snare(bar, 1); S.snare(bar, 3); [S.ride(bar, b, 0.6) for b in range(4)]
            if i % 2 == 0: S.crash(bar, 0, 0.85)
            if i == 7: S.fill(bar, 'toms', 3)
            bar += 1
        mel(S, bar - 8, HOOK, oct_, harm=harm)
    verse(); chorus()
    for i in range(4):
        riff(S, bar, R1 if i % 2 == 0 else R2)
        for b in (0, 1, 2): S.kick(bar, b); S.kick(bar, b + .5); S.kick(bar, b + .75)
        S.snare(bar, 1); S.snare(bar, 3); [S.hat(bar, b / 2, 0.55) for b in range(8)]
        if i == 0: S.crash(bar)
        bar += 1
    verse(); chorus()
    # ブレイク（半分の速さの感じ）
    BRK = [(0, .25, D, 'm'), (.25, .25, D, 'm'), (.75, .25, D, 'm'), (1, .5, F, 'o'), (1.5, .25, D, 'm'), (1.75, .25, D, 'm'), (2, 1, E, 'o'), (3, .25, D, 'm'), (3.25, .25, D, 'm'), (3.5, .5, F, 'o')]
    for i in range(8):
        riff(S, bar, BRK if i < 7 else [(0, 2, A, 'o'), (2, 2, E, 'o')])
        S.kick(bar, 0); S.kick(bar, .25); S.kick(bar, .75); S.kick(bar, 1.5); S.kick(bar, 1.75); S.snare(bar, 2)
        [S.hat(bar, b, 0.6, open_=(b == 3)) for b in range(4)]
        if i in (0, 4): S.crash(bar)
        if i == 7: S.fill(bar, 'snare', 2)
        bar += 1
    # ソロ
    for i, r in enumerate((A, F, G, E, A, F, G, E)):
        strum(S, bar, r, pat=tuple((b / 2, .5, 1.0 if b % 2 == 0 else .8) for b in range(8)))
        for b in range(8): S.kick(bar, b / 2, 0.85)
        S.snare(bar, 1); S.snare(bar, 3); [S.ride(bar, b, 0.6) for b in range(4)]
        if i in (0, 4): S.crash(bar)
        bar += 1
    mel(S, bar - 8, SOLO)
    # リフに戻る（リードは2度目の HOOK を低く）
    for i in range(8):
        riff(S, bar, R1 if i % 2 == 0 else R2)
        for b in (0, 1, 2): S.kick(bar, b); S.kick(bar, b + .5); S.kick(bar, b + .75)
        S.snare(bar, 1); S.snare(bar, 3); [S.hat(bar, b / 2, 0.55) for b in range(8)]
        if i == 0: S.crash(bar)
        if i == 7: S.fill(bar, 'toms', 2)
        bar += 1
    chorus(0, harm=AM)
    for i in range(4):
        riff(S, bar, R1 if i % 2 == 0 else R2)
        for b in (0, 1, 2): S.kick(bar, b); S.kick(bar, b + .5); S.kick(bar, b + .75)
        S.snare(bar, 1); S.snare(bar, 3); [S.hat(bar, b / 2, 0.55) for b in range(8)]
        if i == 3: S.fill(bar, 'toms', 2)
        bar += 1
    S.pc(bar, 0, A, 7); S.bass(bar, 0, A - 12, 7); S.kick(bar, 0); S.crash(bar, 0, 1.0); S.snare(bar, 0)
    return S.mix(dict(lead=-14.0, kick=-14.5), g_drive=16.0)

# ============================================================ 3 鋼鉄（104・ドロップD、ヘビー）
def koutetsu():
    S = Song(104, 65)
    D, Eb, F, G, A, C, Bb = 38, 39, 41, 43, 45, 48, 46
    R1 = [(0, .25, D, 'm'), (.25, .25, D, 'm'), (.75, .25, D, 'm'), (1, .5, F, 'o'), (1.5, .25, D, 'm'), (1.75, .25, D, 'm'), (2, .5, G, 'o'),
          (2.5, .25, D, 'm'), (2.75, .25, D, 'm'), (3, .25, Eb, 'o'), (3.25, .5, D, 'm')]
    R2 = [(0, .25, D, 'm'), (.25, .25, D, 'm'), (.75, .25, D, 'm'), (1, .5, F, 'o'), (1.5, .5, G, 'o'), (2, 1.5, A, 'o'), (3.5, .25, G, 'o'), (3.75, .25, F, 'o')]
    def grv(bar, ev):
        """キックをギターの刻みに合わせる"""
        for b, d, r, k in ev:
            if k == 'm' or b in (0, 1, 2): S.kick(bar, b, 0.95)
        S.snare(bar, 1); S.snare(bar, 3); [S.hat(bar, b / 2, 0.5, open_=(b == 7)) for b in range(8)]
    CHP = [D, D, F, F, G, G, A, A]
    HOOK = [(0, 0, 2, 74, 2), (0, 2, 1, 72), (0, 3, 1, 69),
            (1, 0, 3, 74), (1, 3, 1, 77),
            (2, 0, 2, 77, 2), (2, 2, 1, 76), (2, 3, 1, 72),
            (3, 0, 3, 72), (3, 3, .5, 74), (3, 3.5, .5, 72),
            (4, 0, 2, 79, 2), (4, 2, 1, 77), (4, 3, 1, 74),
            (5, 0, 3, 79), (5, 3, 1, 81),
            (6, 0, 2, 81, 2), (6, 2, 1, 79), (6, 3, 1, 77),
            (7, 0, 4, 76, 1)]
    bar = 0
    # イントロ：大きな一撃を 2小節ごとに、タムの連打
    for i in range(4):
        if i % 2 == 0: S.pc(bar, 0, D, 8, vel=1.0); S.bass(bar, 0, D - 12, 8); S.crash(bar, 0, 1.0); S.kick(bar, 0); S.snare(bar, 0)
        if i % 2 == 1:
            for j in range(8): S.tom(bar, 2 + j * 0.25, 3 if j < 4 else 2, 0.6 + 0.05 * j)
        bar += 1
    def riffs(n):
        nonlocal bar
        for i in range(n):
            ev = R1 if i % 2 == 0 else R2; riff(S, bar, ev); grv(bar, ev)
            if i == 0: S.crash(bar)
            if i == n - 1: S.fill(bar, 'flam')
            bar += 1
    def verse(n=8):
        nonlocal bar
        for i in range(n):
            ev = [(0, .25, D, 'm'), (.25, .25, D, 'm'), (.75, .25, D, 'm'), (1.5, .25, D, 'm'), (1.75, .25, D, 'm'), (2.25, .25, D, 'm'), (2.75, .25, D, 'm')] + \
                 ([(3, 1, F, 'o')] if i % 2 == 0 else [(3, .5, G, 'o'), (3.5, .5, Eb, 'o')])
            riff(S, bar, ev)
            for b, d, r, k in ev:
                if k == 'm': S.kick(bar, b, 0.9)
            S.snare(bar, 1); S.snare(bar, 3); [S.ride(bar, b, 0.55) for b in range(4)]
            if i == 0: S.crash(bar, 0, 0.8)
            if i == n - 1: S.fill(bar, 'toms', 2)
            bar += 1
    def chorus(oct_=0, harm=None):
        nonlocal bar
        for i, r in enumerate(CHP):
            strum(S, bar, r, pat=((0, 2, 1.0), (2, 1, .9), (3, .5, .85), (3.5, .5, .85)))
            S.kick(bar, 0); S.kick(bar, .5); S.kick(bar, 2); S.kick(bar, 2.5); S.snare(bar, 1); S.snare(bar, 3)
            [S.hat(bar, b / 2, 0.6, open_=(b % 2 == 1)) for b in range(8)]
            if i % 2 == 0: S.crash(bar, 0, 0.9)
            if i == 7: S.fill(bar, 'toms', 2)
            bar += 1
        mel(S, bar - 8, HOOK, oct_, harm=harm)
    riffs(8); verse(); chorus(); riffs(4); verse(); chorus()
    # ブレイクダウン：半分の速さ、間をあけて重く
    BD = [(0, .5, D, 'o'), (.75, .25, D, 'm'), (1, .25, D, 'm'), (1.5, .5, D, 'o'), (2.25, .25, D, 'm'), (2.5, .25, D, 'm'), (2.75, .25, D, 'm'), (3, 1, Eb, 'o')]
    for i in range(8):
        ev = BD if i < 6 else [(0, 2, Bb if i == 6 else C, 'o'), (2, 2, C if i == 6 else D, 'o')]
        riff(S, bar, ev)
        S.kick(bar, 0); S.kick(bar, .75); S.kick(bar, 1); S.kick(bar, 2.25); S.kick(bar, 2.5); S.kick(bar, 2.75); S.snare(bar, 2)
        S.crash(bar, 0, 0.7 if i % 2 == 0 else 0.5)
        if i == 7: S.fill(bar, 'snare', 2)
        bar += 1
    chorus(0, harm=DM)
    S.pc(bar, 0, D, 8); S.bass(bar, 0, D - 12, 8); S.kick(bar, 0); S.crash(bar, 0, 1.0); S.snare(bar, 0)
    return S.mix(dict(lead=-14.0, kick=-14.0, gtr=-12.5), g_drive=22.0, g_amp=dict(tight=140))

# ============================================================ 4 勝利（150・アンセム、最後に1音上げる）
def shouri():
    S = Song(150, 73)
    A, F, C, G, D, E, B = 45, 41, 48, 43, 50, 40, 47
    VER = [A, F, C, G]
    CHP = [C, G, A, F, C, G, A, F]
    HOOKI = [(0, 0, 1, 76), (0, 1, .5, 74), (0, 1.5, .5, 72), (0, 2, 2, 69, 2),
             (1, 0, 1, 72), (1, 1, 1, 74), (1, 2, 2, 72),
             (2, 0, 1, 76), (2, 1, .5, 74), (2, 1.5, .5, 72), (2, 2, 1.5, 79, 2), (2, 3.5, .5, 76),
             (3, 0, 3, 74, 2), (3, 3, 1, 71)]
    HOOK = [(0, 0, 1.5, 79, 2), (0, 1.5, .5, 76), (0, 2, 1, 74), (0, 3, 1, 72),
            (1, 0, 2, 74), (1, 2, 1, 71), (1, 3, 1, 74),
            (2, 0, 1.5, 76, 2), (2, 1.5, .5, 77), (2, 2, 1, 76), (2, 3, 1, 72),
            (3, 0, 3, 77, 1), (3, 3, 1, 76),
            (4, 0, 1.5, 79, 2), (4, 1.5, .5, 81), (4, 2, 1, 79), (4, 3, 1, 76),
            (5, 0, 2, 74), (5, 2, 1, 79), (5, 3, 1, 83, 1),
            (6, 0, 2, 84, 2), (6, 2, 1, 83), (6, 3, 1, 81),
            (7, 0, 4, 79, 2)]
    def chords(pat_bars, roots, kick8=False, shift=0):
        nonlocal bar
        for i, r in enumerate(roots):
            strum(S, bar, r + shift)
            if kick8: [S.kick(bar, b / 2, 0.85) for b in range(8)]
            else: S.kick(bar, 0); S.kick(bar, 1.5); S.kick(bar, 2)
            S.snare(bar, 1); S.snare(bar, 3); [S.ride(bar, b / 2, 0.55) for b in range(8)]
            if i % 2 == 0: S.crash(bar, 0, 0.85)
            if i == len(roots) - 1: S.fill(bar, 'toms', 2.5)
            bar += 1
    bar = 0
    # イントロ：フックのメロディ（8小節）
    chords(8, VER * 2); mel(S, bar - 8, HOOKI); mel(S, bar - 4, HOOKI, 0, harm=CMJ)
    def verse():
        nonlocal bar
        for i in range(8):
            r = VER[(i // 2) % 4]
            riff(S, bar, [(0, .5, r, 'o')] + [(j / 2, .5, r, 'm') for j in range(1, 8)])
            S.kick(bar, 0); S.kick(bar, 1.5); S.kick(bar, 2); S.snare(bar, 1); S.snare(bar, 3); [S.hat(bar, b / 2, 0.5) for b in range(8)]
            if i == 0: S.crash(bar, 0, 0.8)
            bar += 1
    def pre(shift=0):
        nonlocal bar
        for i, r in enumerate((F, G, F, G)):
            if i < 3: strum(S, bar, r + shift, pat=((0, 1.5, 1.0), (1.5, 1.5, .9), (3, 1, .9)))
            else: riff(S, bar, [(j / 2, .5, G + shift, 'm') for j in range(8)])
            S.kick(bar, 0); S.kick(bar, 1.5); S.snare(bar, 1); S.snare(bar, 3); [S.hat(bar, b / 2, 0.5, open_=(b % 2 == 1)) for b in range(8)]
            if i == 3: S.fill(bar, 'snare', 0)
            bar += 1
    def chorus(shift=0, harm=None):
        chords(8, CHP, kick8=True, shift=shift); mel(S, bar - 8, HOOK, shift, harm=harm)
    verse(); pre(); chorus()
    chords(4, VER); mel(S, bar - 4, HOOKI)
    verse(); pre(); chorus()
    # ブリッジ：静かに始めて盛り上げる
    for i in range(8):
        r = [A, F, C, G][(i // 2) % 4]
        riff(S, bar, [(j / 2, .5, r, 'm') for j in range(8)], bv=0.8)
        if i >= 2: S.kick(bar, 0); S.kick(bar, 2)
        if i >= 4: S.snare(bar, 1); S.snare(bar, 3)
        [S.hat(bar, b / 2, 0.35 + 0.04 * i) for b in range(8)]
        if i == 6: S.fill(bar, 'snare', 0)
        if i == 7: [S.tom(bar, b / 2, (b // 2) % 4, 0.7 + 0.04 * b) for b in range(8)]
        bar += 1
    chorus(2, harm=DMJ)   # 1音上げる
    chords(4, [x + 2 for x in VER]); mel(S, bar - 4, HOOKI, 2, harm=DMJ)
    S.pc(bar, 0, A + 2, 7); S.bass(bar, 0, A + 2 - 12, 7); S.kick(bar, 0); S.crash(bar, 0, 1.0); S.snare(bar, 0)
    return S.mix(dict(lead=-13.5), g_drive=13.0)

SONGS = [('hr1', '闘志', 'ハードロック・138', toushi), ('hr2', '突撃', 'スピード・168', totsugeki),
         ('hr3', '鋼鉄', 'ヘビー・104', koutetsu), ('hr4', '勝利', 'アンセム・150', shouri)]
