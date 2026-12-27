"""12/28a：モチベーションの教材（DATA.mot・音声）と BGM（DATA.bgm・4段階の音声）を入れた full_audio.html を作る"""
import sys, os, json
REPO = '/home/claude/english-listening-and-speaking-practice'; W = '/home/claude/work/v42'; TAG = '20261228a'
sys.path.insert(0, REPO + '/dev/lib'); sys.path.insert(0, REPO + '/dev/tools'); sys.path.insert(0, W + '/mot')
from packlib import encode_all, build_packs, span, put
from audio import encode, verify, read_wav
from tts import ja, save_wav
from codefile import read_full
import content_v1 as content
s = read_full(REPO + '/index.html')
D, d0, d1 = span(s, 'DATA'); assert 'mot' not in D and 'bgm' not in D
D['mot'] = content.build()
seg = json.load(open(W + '/bgm/seg.json'))
D['bgm'] = {'lv': [{'n': l['n'], 'name': l['name'], 'k': f"bgm:l{l['n']}"} for l in seg['lv']], 'segs': seg['segs'], 'dur': seg['dur']}
s = put(s, 'DATA', D, d0, d1)
# 声
res = json.load(open(W + '/mot/res.json')); assert all(v.get('ok') for v in res.values()), [k for k, v in res.items() if not v.get('ok')]
os.makedirs(W + '/aud/wav', exist_ok=True); jobs = []
for k, t in (('j:mo-ex', '大事な表現です。'), ('j:mo-call', 'まねして、声に出しましょう。')):
    f = f"{W}/aud/wav/{k.replace(':', '_')}.wav"
    if not os.path.exists(f): a, sr = ja(t); save_wav(f, a, sr)
    jobs.append((k, f, f"{TAG}_{k.replace(':', '_')}"))
for k, l, say, disp in content.audio_jobs():
    jobs.append((k, f"{W}/mot/wav/{k.replace(':', '_')}.wav", f"{TAG}_{k.replace(':', '_')}"))
A, a0, a1 = span(s, 'AUDIO')
for k, _, _ in jobs: assert k not in A['index'], k
ms = encode_all(jobs, W + '/aud/mp3'); packs = build_packs(A, jobs, ms, W + '/aud/mp3', W + '/aud/packs', TAG, sep=2)
# BGM（音量をそろえない・切らない。段階ごとに別のファイル）
bp = []
for l in seg['lv']:
    n = l['n']; name = f'{TAG}_bgm_l{n}'; mp = f"{W}/aud/bgm/{name}.mp3"; os.makedirs(W + '/aud/bgm', exist_ok=True)
    sr, x = read_wav(f"{W}/bgm/lv{n}.wav"); encode(x, sr, mp); v = verify(mp, len(x) / sr); assert v, name
    bp += build_packs(A, [(f'bgm:l{n}', f"{W}/bgm/lv{n}.wav", name)], {name: v}, W + '/aud/bgm', f"{W}/aud/packs_bgm{n}", f'{TAG}bgm{n}')
s = put(s, 'AUDIO', A, a0, a1, ascii=True)
open(W + '/aud/full_audio.html', 'w', encoding='utf-8').write(s)
print('voice packs', [(p['file'], p['size']) for p in packs]); print('bgm packs', [(p['file'], p['size']) for p in bp])
