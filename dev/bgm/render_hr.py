import sys, time, numpy as np, soundfile as sf, pyloudnorm as pyln
import hrsongs, bands_of as BO
want = sys.argv[1:] or [s[0] for s in hrsongs.SONGS]
for sid, name, desc, fn in hrsongs.SONGS:
    if sid not in want: continue
    t = time.time(); y = fn(); sf.write(f'{sid}.wav', y, 24000)
    L = pyln.Meter(24000).integrated_loudness(y.astype(np.float64))
    print(sid, name, round(len(y) / 24000, 1), 's', round(time.time() - t, 1), 'sec', 'peak', round(float(np.abs(y).max()), 3), 'LUFS', round(L, 1),
          '| ' + ' '.join(f'{z:.1f}' for z in BO.bands(y.astype(float), 24000)), flush=True)
