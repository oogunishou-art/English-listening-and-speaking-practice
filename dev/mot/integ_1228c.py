"""12/28c：BGM をハードロック4曲（闘志・突撃・鋼鉄・勝利）に入れかえる。新しいキー bgm2:l4（geadd-20261228cbgm-*.bin）。
前の BGM（bgm:l1〜l4）の音声のファイルは残し、AUDIO.packs に off:1 をつけて「すべて保存」に入れない"""
import sys, os, json
REPO = '/home/claude/english-listening-and-speaking-practice'; W = '/home/claude/work/v44'; TAG = '20261228c'
sys.path.insert(0, REPO + '/dev/lib'); sys.path.insert(0, REPO + '/dev/tools')
from packlib import build_packs, span, put
from audio import encode, verify, read_wav
from codefile import read_full
s = read_full(REPO + '/index.html')
D, d0, d1 = span(s, 'DATA'); seg = json.load(open(W + '/hr/seg_hr.json'))
D['bgm'] = {'lv': [{'n': 4, 'name': 'もとの大きさ', 'k': 'bgm2:l4'}], 'segs': seg['segs'], 'dur': seg['dur'], 'set': 'hr'}
s = put(s, 'DATA', D, d0, d1)
A, a0, a1 = span(s, 'AUDIO'); assert 'bgm2:l4' not in A['index']
for k in ('bgm:l1', 'bgm:l2', 'bgm:l3', 'bgm:l4'):
    i = A['index'][k][0]; assert [x for x, v in A['index'].items() if v[0] == i] == [k]; A['packs'][i]['off'] = 1
name = f'{TAG}_bgm2'; mp = f'{W}/aud/bgm/{name}.mp3'; os.makedirs(W + '/aud/bgm', exist_ok=True)
sr, x = read_wav(W + '/hr/hr_top.wav'); encode(x, sr, mp); v = verify(mp, len(x) / sr); assert v, name
bp = build_packs(A, [('bgm2:l4', W + '/hr/hr_top.wav', name)], {name: v}, W + '/aud/bgm', W + '/aud/packs_bgm', f'{TAG}bgm')
s = put(s, 'AUDIO', A, a0, a1, ascii=True)
open(W + '/aud/full_audio.html', 'w', encoding='utf-8').write(s)
print('bgm packs', [(p['file'], p['size']) for p in bp])
