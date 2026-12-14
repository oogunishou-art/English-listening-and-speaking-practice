"""単語をタップしたときの英和辞書のファイルを作る（2026-12-12d〜。12/14c から意味を全部・空白のある見出し・似た語と反対の語）
  python3 dev/tools/dictgen.py EJDictのフォルダ 出力フォルダ [Open English WordNet の src/yaml のフォルダ]
  もと：EJDict-hand（https://github.com/kujirahand/EJDict 、パブリックドメイン）の src/*.txt（見出し語<TAB>意味。意味は「 / 」で区切り、先頭に《名》《自》《他》《形》《C》《U》などの印）
  出力：dict-ej-<sha8>.txt（1行1語：見出し語<TAB>発音記号<TAB>品詞ごとの意味）と、アプリの DICTF に入れる {file,size,sha}（標準出力の最後の行）
    品詞ごとの意味：品詞の印1文字＋意味を \\x1f でつなぎ、品詞ごとに \\x1e でつなぐ。
    品詞の印：n 名詞・v 動詞・a 形容詞・d 副詞・p 前置詞・c 接続詞・r 代名詞・i 間投詞・x 助動詞・t 冠詞・k 短縮形・f 接頭辞・s 接尾辞・q 固有名詞・o その他
    動詞の意味の先頭に〔自〕〔他〕、名詞に〔C〕〔U〕（数えられる・数えられない）、地域・使い方の印（米・英・話・俗・文・古）は〔米〕などで残す。
    12/14c から：意味は全部（1つの意味が120文字をこえるときだけ短く切る）。品詞は辞書に出てくる順。
    12/14c から：空白のある見出し（staff meeting・put up with など）も入れる。5つめ・6つめの欄に、似た語と反対の語（Open English WordNet。CC BY 4.0／Princeton WordNet License。
    https://github.com/globalwordnet/english-wordnet 。いくつかは「,」でつなぐ）。4つめの欄（もとの書き方）は、なければ空。発音記号は dev/lib/ipa_ja（アプリの発音記号と同じ表記。espeak の読み）
  見出し語が「armor,armour」のようにいくつかあるときは、それぞれの語で引けるようにする（中身は同じ）。空白のある見出し語（熟語）は入れない（タップは1語ずつ）"""
import sys, os, re, glob, hashlib, json
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'dev', 'lib')); sys.path.insert(0, HERE)

POS = {'名': 'n', '代': 'r', '動': 'v', '自': 'v', '他': 'v', '形': 'a', '副': 'd', '前': 'p', '接': 'c', '間': 'i', '助': 'x', '接頭': 'f', '接尾': 's',
       '固': 'q', '冠': 't', '縮': 'k', 'C': 'n', 'U': 'n'}
SUB = {'自': '自', '他': '他', 'C': 'C', 'U': 'U'}
REG = {'米': '米', '英': '英', '話': '話', '俗': '俗', '文': '文', '古': '古', 'まれ': 'まれ'}
ORDER = 'vnadprcxtkifsqo'
MAXS, MAXL = 60, 120

def clean(t):
    t = re.sub(r'《\+[^》]*》', '', t)            # 《+『of』+『名』》 などの形の説明
    t = re.sub(r'《[^》]*》', '', t)
    t = t.replace('『', '').replace('』', '').replace('〈', '').replace('〉', '')
    t = re.sub(r'\s+', ' ', t).strip(' ,;')
    if len(t) > MAXL:
        cut = max(t.rfind(',', 0, MAXL), t.rfind(';', 0, MAXL))
        t = (t[:cut] if cut >= 12 else t[:MAXL]) + '…'
    return t

def parse(defs):
    groups = {}
    for s in defs.split(' / '):
        tags = re.findall(r'《([^》+]*)》', s.split('》')[0] + '》') if s.startswith('《') else []
        tags = re.findall(r'^((?:《[^》]*》)+)', s)
        tl = re.findall(r'《([^》]*)》', tags[0]) if tags else []
        pos = next((POS[x] for x in tl if x in POS), 'o')
        sub = ''.join(f'〔{SUB[x]}〕' for x in tl if x in SUB and pos in 'vn')
        reg = ''.join(f'〔{REG[x]}〕' for x in re.findall(r'《([^》]*)》', s) if x in REG)
        m = clean(s)
        if not m: continue
        g = groups.setdefault(pos, [])
        if len(g) < MAXS and (sub + reg + m) not in g: g.append(sub + reg + m)
    return groups

def wordnet(ydir, want):
    """見出し語（小文字）→（似た語のリスト, 反対の語のリスト）。Open English WordNet の YAML から"""
    import yaml
    L = yaml.CLoader if hasattr(yaml, 'CLoader') else yaml.Loader
    SY = {}
    for f in glob.glob(os.path.join(ydir, '*.yaml')):
        b = os.path.basename(f)
        if b.startswith('entries-') or b.startswith('frames'): continue
        d = yaml.load(open(f, encoding='utf-8'), Loader=L) or {}
        for sid, v in d.items():
            if isinstance(v, dict) and 'members' in v: SY[sid] = v
    EN = {}
    for f in glob.glob(os.path.join(ydir, 'entries-*.yaml')):
        if '-name' in f: continue
        d = yaml.load(open(f, encoding='utf-8'), Loader=L) or {}
        for lemma, pv in d.items():
            k = str(lemma).lower()
            if k not in want: continue
            for pos, e in (pv or {}).items():
                for sn in (e or {}).get('sense', []) or []:
                    EN.setdefault(k, []).append(sn)
    lem = lambda sk: sk.split('%')[0].replace('_', ' ')
    R = {}
    for k, senses in EN.items():
        syn, ant = [], []
        def add(arr, w, n):
            w = str(w)
            if w.lower() != k and w.lower() not in [x.lower() for x in arr] and len(arr) < n and re.match(r"^[A-Za-z][A-Za-z'\- \.]*$", w): arr.append(w)
        for sn in senses:
            for m in (SY.get(sn.get('synset')) or {}).get('members', []): add(syn, m, 8)
            for a in sn.get('antonym', []) or []: add(ant, lem(a), 4)
        if len(syn) < 3 and senses:
            s0 = SY.get(senses[0].get('synset')) or {}
            for h in (s0.get('similar') or []) + (s0.get('hypernym') or []):
                for m in (SY.get(h) or {}).get('members', []): add(syn, m, 6)
        if syn or ant: R[k] = (syn, ant)
    return R

def main(src, outdir, wn=None):
    import tts; tts.use_hetero()
    from tts import phonemize, fix
    import ipa_ja
    E = {}
    for f in sorted(glob.glob(os.path.join(src, 'src', '*.txt'))):
        for line in open(f, encoding='utf-8'):
            if '\t' not in line: continue
            hw, defs = line.rstrip('\n').split('\t', 1)
            for w in hw.split(','):
                w = w.strip()
                if not w or not re.match(r"^[A-Za-z][A-Za-z'\-\. ]*[A-Za-z\.]$", w) or len(w) > 40 or '  ' in w: continue
                g = parse(defs)
                if not g: continue
                k = w.lower() if w != 'I' else 'i'
                d = E.setdefault(k, {'w': w, 'g': {}})
                for p, ss in g.items():
                    t = d['g'].setdefault(p, [])
                    for s in ss:
                        if len(t) < MAXS and s not in t: t.append(s)
    keys = sorted(E)
    words = [k for k in keys if re.match(r"^[a-z][a-z'\- ]*$", k)]
    ipa = {}
    B = 400
    for i in range(0, len(words), B):
        ch = words[i:i + B]
        try:
            ph = phonemize([w.replace('-', ' ') for w in ch])
            for w, p in zip(ch, ph):
                p = fix(p).replace('ʔn̩', 'tən').replace('ʔ', 't').replace('n̩', 'ən').replace('l̩', 'əl')
                try: ipa[w] = ipa_ja.display(p)[0]
                except Exception: pass
        except Exception as e:
            print('phonemize skip', i, e, flush=True)
        if i % 8000 == 0: print(i, len(words), flush=True)
    WN = wordnet(wn, set(keys)) if wn else {}
    print('wordnet', len(WN), flush=True)
    out = []
    for k in keys:
        d = E[k]; g = d['g']
        if len(g) > 1: g = {p: v for p, v in g.items() if not all(x.lstrip('〔米英〕').startswith('=') for x in v)}   # 「=armor」だけの品詞は、ほかがあれば外す
        body = '\x1e'.join(p + '\x1f'.join(g[p]) for p in g)
        sy, an = WN.get(k, ([], []))
        tail = [d['w'] if d['w'] != k else '', ','.join(sy), ','.join(an)]
        while tail and not tail[-1]: tail.pop()
        out.append('\t'.join([k, ipa.get(k, ''), body] + tail))
    txt = '\n'.join(out) + '\n'
    b = txt.encode('utf-8'); sha = hashlib.sha256(b).hexdigest(); fn = f'dict-ej-{sha[:8]}.txt'
    os.makedirs(outdir, exist_ok=True); open(os.path.join(outdir, fn), 'wb').write(b)
    print(len(out), 'words', len(ipa), 'ipa', len(b), 'bytes')
    print(json.dumps({'file': fn, 'size': len(b), 'sha': sha, 'n': len(out)}))

if __name__ == '__main__':
    if len(sys.argv) < 3: print(__doc__); sys.exit()
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
