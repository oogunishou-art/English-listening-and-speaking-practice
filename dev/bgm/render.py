import sys, time, numpy as np
sys.path.insert(0, '.')
import soundfile as sf
from songs import SONGS
want = sys.argv[1:] or [s[0] for s in SONGS]
for sid, name, desc, fn in SONGS:
    if sid not in want: continue
    t = time.time(); x = fn(); sf.write(f'{sid}.wav', x, 24000)
    print(sid, name, round(len(x) / 24000, 1), 's', round(time.time() - t, 1), 'sec to render', 'peak', round(float(np.max(np.abs(x))), 3), flush=True)
