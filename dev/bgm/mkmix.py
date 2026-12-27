"""4曲を1本につなぎ（あいだに無音）、音量4段階の WAV を作る。seg.json に曲の始まりと終わり（秒）"""
import sys, json, numpy as np, soundfile as sf, pyloudnorm as pyln
sys.path.insert(0, '.')
from songs import SONGS
SR = 24000; REF = -16.0
LV = [(1, 'とても小さく', -44.0), (2, 'うっすら', -39.0), (3, 'ふつう', -34.0), (4, '大きめ', -29.0)]
parts = [np.zeros(int(1.0 * SR))]; segs = []; t = 1.0
for sid, name, desc, fn in SONGS:
    x, sr = sf.read(sid + '.wav'); L = pyln.Meter(SR).integrated_loudness(x); x = x * 10 ** ((REF - L) / 20)
    segs.append({'id': sid, 'name': name, 'desc': desc, 's': round(t, 3), 'e': round(t + len(x) / SR, 3)})
    parts += [x, np.zeros(int(2.0 * SR))]; t += len(x) / SR + 2.0
mix = np.concatenate(parts); M = pyln.Meter(SR)
for n, nm, tgt in LV:
    L = M.integrated_loudness(mix); y = mix * 10 ** ((tgt - L) / 20)
    sf.write(f'lv{n}.wav', y.astype(np.float32), SR, subtype='PCM_16')
    print(n, nm, tgt, 'peak', round(float(np.max(np.abs(y))), 4))
json.dump({'segs': segs, 'dur': round(len(mix) / SR, 3), 'lv': [{'n': n, 'name': nm, 'lufs': tgt} for n, nm, tgt in LV]}, open('seg.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps(segs, ensure_ascii=False), round(len(mix) / SR, 1))
