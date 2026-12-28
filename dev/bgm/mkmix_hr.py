"""12/28c：ハードロック4曲を1本につなぐ（あいだに無音2秒）。曲ごとに大きさをそろえ、全体を -29 LUFS（アプリの大きさ 6）にする。
アプリは BGM の大きさ 1〜10 を、この1本の global_gain を書きかえて作る（1段 3dB）"""
import sys, json, numpy as np, soundfile as sf, pyloudnorm as pyln
import hrsongs
SR = 24000; REF = -16.0; TOP = -29.0
parts = [np.zeros(int(1.0 * SR))]; segs = []; t = 1.0; M = pyln.Meter(SR)
for sid, name, desc, fn in hrsongs.SONGS:
    x, sr = sf.read(sid + '.wav'); assert sr == SR
    L = M.integrated_loudness(x); x = x * 10 ** ((REF - L) / 20)
    segs.append({'id': sid, 'name': name, 'desc': desc, 's': round(t, 3), 'e': round(t + len(x) / SR, 3)})
    parts += [x, np.zeros(int(2.0 * SR))]; t += len(x) / SR + 2.0
mix = np.concatenate(parts); L = M.integrated_loudness(mix); y = mix * 10 ** ((TOP - L) / 20)
sf.write('hr_top.wav', y.astype(np.float32), SR, subtype='PCM_16')
print('peak at -29 LUFS', round(float(np.max(np.abs(y))), 4), '→ +12dB', round(float(np.max(np.abs(y))) * 3.98, 3))
json.dump({'segs': segs, 'dur': round(len(mix) / SR, 3), 'lufs': TOP}, open('seg_hr.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps(segs, ensure_ascii=False), round(len(mix) / SR, 1))
