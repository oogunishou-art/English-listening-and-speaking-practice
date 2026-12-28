"""12/28b：モチベーションの教材を増やす（第13〜28章・声出し2）。全部の文・表現・題名に発音記号をつける。
新しい音声だけを新しいファイル（20261228b）に入れる。前からある音声のキーは使い回さない"""
import sys, os, json
REPO = '/home/claude/english-listening-and-speaking-practice'; W = '/home/claude/work/v43'; TAG = '20261228b'
sys.path.insert(0, REPO + '/dev/lib'); sys.path.insert(0, REPO + '/dev/tools'); sys.path.insert(0, W + '/mot')
import tts
tts.use_hetero()
import ipa_ja
from packlib import encode_all, build_packs, span, put
from codefile import read_full
import content_v1 as content
s = read_full(REPO + '/index.html')
D, d0, d1 = span(s, 'DATA'); assert 'mot' in D and 'bgm' in D
old = {it['id']: it for it in D['mot']['items']}
M = content.build()
# 前からある章は、文も表現もそのまま（音声と合っていること）
for it in M['items']:
    o = old.get(it['id'])
    if o:
        assert [x['en'] for x in o['ss']] == [x['en'] for x in it['ss']], it['id']
        assert [x['en'] for x in o.get('ex', [])] == [x['en'] for x in it.get('ex', [])], it['id']
IP = lambda t: ipa_ja.for_text(t, single=False)[0]
for it in M['items']:
    it['ti'] = IP(it['title'])
    for x in it['ss']: x['ipa'] = IP(x['en'])
    for x in it.get('ex', []): x['ipa'] = IP(x['en'])
D['mot'] = M
s = put(s, 'DATA', D, d0, d1)
# 声：まだない音声だけ
res = json.load(open(W + '/mot/res.json'))
A, a0, a1 = span(s, 'AUDIO')
jobs = []
for k, l, say, disp in content.audio_jobs():
    if k in A['index']: continue
    assert res.get(k, {}).get('ok'), k
    jobs.append((k, f"{W}/mot/wav/{k.replace(':', '_')}.wav", f"{TAG}_{k.replace(':', '_')}"))
print('new clips', len(jobs))
os.makedirs(W + '/aud', exist_ok=True)
ms = encode_all(jobs, W + '/aud/mp3'); packs = build_packs(A, jobs, ms, W + '/aud/mp3', W + '/aud/packs', TAG, sep=2)
s = put(s, 'AUDIO', A, a0, a1, ascii=True)
open(W + '/aud/full_audio.html', 'w', encoding='utf-8').write(s)
print('voice packs', [(p['file'], p['size']) for p in packs])
print('items', len(M['items']), 'lines', sum(len(i['ss']) for i in M['items']), 'ex', sum(len(i.get('ex', [])) for i in M['items']))
