"""自分専用（12/08a）の教材のファイルを作る道具。教材は持ち主の「公開の鍵」だけで暗号化する（パスワードは使わないし、知らない）。
  python3 dev/tools/mypack.py key 'GEMYKEY1:…'                      … 鍵の情報を確かめて、MEKEY に入れる形（JSON）を出す
  python3 dev/tools/mypack.py build 教材.json 出力フォルダ 版 --key 鍵 … 暗号化した教材のファイル mypk-<版>-<番号>-<sha8>.bin を作り、MEFILES の形（JSON）を出す
  python3 dev/tools/mypack.py set code.html [--key 鍵] [--files files.json]  … code.html の MEKEY・MEFILES を書きかえる
     鍵＝「GEMYKEY1:…」（アプリの自分専用の画面に出る鍵の情報）か、その JSON か、MEKEY の入った code.html／index.html のパス
■ 鍵：持ち主が自分の端末で作る（アプリの renderMe → meCreate）。ECDH P-256 の鍵の組で、秘密の鍵はパスワードから作った鍵で包んである
   （PBKDF2-SHA256・it 回 → AES-GCM、追加データ＝公開の鍵）。鍵の情報（v・t・pub・salt・it・iv・wpk）は公開してよい（パスワードがないと開けない）。
■ 教材.json：{"cats":[{"id","name"}], "units":[{"id":"me-0001","cat","lv","en","ja","note","ipa"}],
              "clips":{"e:me-0001":"MP3 のパス" または {"path","ms"}, "f:me-0001":…, "j:me-0001":…}, "wt":{"e:me-0001":"…"}}
   clips のパスは絶対パスか、教材.json のあるフォルダからの相対パス（dev/tools/megen.py が作る教材.json は相対パス）。
   MP3 はアプリの音声と同じ形（packlib.encode_all で作ったもの：24kHz・48kbps・はじめに Info のフレーム 192 バイト、そのあと 144 バイトのフレーム）。
   キーは e:（英語）・f:（英語の女性の声。なければ e: で流れる）・j:（日本語）＋ me- で始まる id。wt は語ごとの時刻（カラオケ表示。dev/tools/wtime.py の形）。
■ ファイルの形：'GEMY0001'＋header の長さ（4バイト・LE）＋header（JSON：v・epk・salt・iv）＋暗号文（AES-GCM、追加データ＝header のバイト列）。
   鍵＝HKDF-SHA256(ECDH(使い捨ての秘密の鍵, 持ち主の公開の鍵), salt, 'ge-my-v1')。
   中身＝JSON の長さ（4バイト・LE）＋JSON（v・cats・units・index：{キー:[位置,バイト数,長さms]}・wt）＋音声（'GEPK0001'＋0 が8バイト＋MP3。位置はここから数える）。
   1ファイル 9MB をこえるときは、教材を分けて何ファイルかにする（それぞれのファイルだけで開ける）。
■ 会話（12/11a〜）：units[] に t（題）・sit（場面）・ls＝[{s:'q'|'a',en,ja,kana,ipa}] があるものは会話。音声は e:/f:/j:<id>-<行>・j:<id>t（どれも <id> のもの）。
■ 言いかえ（12/09b〜）：units[].alts＝[{id:"me-0001-a1",k,en,ja,kana,note,ipa}]。音声 e:/f:/j:me-0001-a1 は me-0001 と同じファイルに入る。
   me-cue- で始まるキー（言いかえの前に流す日本語）は、どの文のものでもないので、どのファイルにも入れる。
   "tps"（話題）・"patch"（前のファイルの文に足す項目 [{id,tp}]。アプリは同じ id の文に重ねる）は、1つめのファイルに入る（12/12a〜）。"hbs"（クセ。12/15b〜）も同じ。
   "update": true の教材.json は、前のファイルにある文の差しかえ（同じ id の文はあとのファイルのものになる）。もとの文の英語の音声がなくてもよい。
■ 教材のもと（教材.json と MP3）はリポジトリに入れない（リポジトリは公開）。もとは持ち主の Google ドライブに置き、作り直すときに使う。"""
import sys, os, re, json, base64, hashlib, struct
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

MAGIC = b'GEMY0001'; PACK = b'GEPK0001' + b'\0' * 8; INFO = 192; FB = 144; MAXF = 9 * 1024 * 1024; HKINFO = b'ge-my-v1'
b64 = lambda b: base64.b64encode(b).decode()
KEYRE = re.compile(r'^[a-z]:me-')

def check_key(k):
    for f in ('pub', 'salt', 'iv', 'wpk', 'it'): assert f in k, f'鍵の情報に {f} がありません'
    pub = base64.b64decode(k['pub']); assert len(pub) == 65 and pub[0] == 4, '公開の鍵の形がちがいます'
    ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), pub)   # P-256 の曲線の上の点か
    assert len(base64.b64decode(k['salt'])) == 16 and len(base64.b64decode(k['iv'])) == 12, 'salt・iv の長さがちがいます'
    assert len(base64.b64decode(k['wpk'])) > 100, '包んだ秘密の鍵が短すぎます'
    assert int(k['it']) >= 100000, 'PBKDF2 の回数が少なすぎます'
    return {'v': int(k.get('v', 1)), 't': int(k.get('t', 0)), 'pub': k['pub'], 'salt': k['salt'], 'it': int(k['it']), 'iv': k['iv'], 'wpk': k['wpk']}

def parse_key(t):
    t = t.strip()
    if os.path.exists(t):
        s = open(t, encoding='utf-8').read(); m = re.search(r'const MEKEY=(\{[^;]*\});', s)
        assert m, f'{t} に MEKEY がありません（まだ鍵の情報が入っていない）'; return check_key(json.loads(m.group(1)))
    if t.startswith('GEMYKEY1:'): return check_key(json.loads(base64.b64decode(t[len('GEMYKEY1:'):])))
    return check_key(json.loads(t))

def clip_of(v):
    p, ms = (v, None) if isinstance(v, str) else (v['path'], v.get('ms'))
    b = open(p, 'rb').read()
    assert len(b) > INFO and (len(b) - INFO) % FB == 0, f'MP3 の形がアプリの音声とちがいます：{p}'
    return p, b, int(ms if ms is not None else (len(b) - INFO) // FB * 24)

def owns(u, k): return k[2:] == u['id'] or (k[2:].startswith(u['id']) and not k[2 + len(u['id'])].isdigit())

def payload(cats, units, clips, wt, extra=None):
    pack = bytearray(PACK); index = {}; placed = {}
    for k, v in clips.items():
        assert KEYRE.match(k), f'キーは e:/f:/j: ＋ me- で始めます：{k}'
        p, b, ms = clip_of(v)
        if p not in placed: placed[p] = len(pack); pack += b
        index[k] = [placed[p], len(b), ms]
    J = {'v': 1, 'cats': cats, 'units': units, 'index': index, 'wt': {k: v for k, v in (wt or {}).items() if KEYRE.match(k) and k in index}}
    J.update(extra or {})
    j = json.dumps(J, ensure_ascii=False, separators=(',', ':')).encode()
    return struct.pack('<I', len(j)) + j + bytes(pack)

def seal(pt, pub_b64):
    pub = ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), base64.b64decode(pub_b64))
    eph = ec.generate_private_key(ec.SECP256R1())
    salt, iv = os.urandom(16), os.urandom(12)
    key = HKDF(algorithm=hashes.SHA256(), length=32, salt=salt, info=HKINFO).derive(eph.exchange(ec.ECDH(), pub))
    epk = eph.public_key().public_bytes(serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint)
    h = json.dumps({'v': 1, 'epk': b64(epk), 'salt': b64(salt), 'iv': b64(iv)}, separators=(',', ':')).encode()
    return MAGIC + struct.pack('<I', len(h)) + h + AESGCM(key).encrypt(iv, pt, h)

def unseal(buf, priv):
    """（点検用）秘密の鍵で開く。アプリの meOpen と同じ手順"""
    assert buf[:8] == MAGIC; hl = struct.unpack('<I', buf[8:12])[0]; hb = buf[12:12 + hl]; h = json.loads(hb)
    epk = ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), base64.b64decode(h['epk']))
    key = HKDF(algorithm=hashes.SHA256(), length=32, salt=base64.b64decode(h['salt']), info=HKINFO).derive(priv.exchange(ec.ECDH(), epk))
    pt = AESGCM(key).decrypt(base64.b64decode(h['iv']), buf[12 + hl:], hb)
    jl = struct.unpack('<I', pt[:4])[0]; return json.loads(pt[4:4 + jl]), pt[4 + jl:]

def build(M, outdir, tag, key):
    """教材 M を暗号化したファイルにする。返り値：MEFILES に足す [{file,size,sha}]"""
    k = key if isinstance(key, dict) else parse_key(key)
    units = M['units']; ids = set()
    for u in units:
        assert re.match(r'^me-[0-9a-z-]+$', u.get('id', '')) and u.get('en') and u.get('ja'), f'教材の形がちがいます：{u}'
        assert u['id'] not in ids, f'id が重なっています：{u["id"]}'; ids.add(u['id'])
        if u.get('ls'):   # 会話（12/11a〜）：行ごとの音声（自分 e:<id>-<行>、相手 f: か e:）
            for i, l in enumerate(u['ls']):
                ks = [f"{p}:{u['id']}-{i}" for p in ('e', 'f')]
                assert l.get('s') in ('q', 'a') and any(k in M['clips'] for k in (ks if l['s'] == 'q' else ks[:1])), f'会話の音声がありません：{u["id"]} の {i} 行目'
        else: assert M.get('update') or ('e:' + u['id']) in M['clips'], f'英語の音声がありません：{u["id"]}'
        for x in u.get('alts') or []:
            assert x.get('id', '').startswith(u['id'] + '-') and x.get('en') and x.get('ja'), f'言いかえの形がちがいます：{x}'
            assert x['id'] not in ids, f'id が重なっています：{x["id"]}'; ids.add(x['id'])
            assert ('e:' + x['id']) in M['clips'], f'言いかえの英語の音声がありません：{x["id"]}'
    groups, cur, size = [], [], 0
    for u in units:
        s = sum(len(open(clip_of(v)[0], 'rb').read()) for kk, v in M['clips'].items() if owns(u, kk))
        if cur and size + s > MAXF: groups.append(cur); cur, size = [], 0
        cur.append(u); size += s
    if cur: groups.append(cur)
    os.makedirs(outdir, exist_ok=True); out = []
    for n, g in enumerate(groups, 1):
        cl = {kk: v for kk, v in M['clips'].items() if kk[2:].startswith('me-cue-') or any(owns(u, kk) for u in g)}
        cs = sorted({u.get('cat') for u in g if u.get('cat')}); cats = [c for c in M.get('cats', []) if c['id'] in cs]
        ex = {x: M[x] for x in ('tps', 'hbs', 'patch') if M.get(x)} if n == 1 else {}   # 12/12a：話題と、前の文に足す項目は1つめのファイルに（12/15b：クセ hbs も）
        buf = seal(payload(cats, g, cl, M.get('wt'), ex), k['pub'])
        sha = hashlib.sha256(buf).hexdigest(); fn = f'mypk-{tag}-{n}-{sha[:8]}.bin'
        open(os.path.join(outdir, fn), 'wb').write(buf); out.append({'file': fn, 'size': len(buf), 'sha': sha})
    return out

def set_code(path, key=None, files=None):
    s = open(path, encoding='utf-8').read()
    if key is not None:
        k = key if isinstance(key, dict) else parse_key(key)
        s, n = re.subn(r'const MEKEY=(null|\{[^;]*\});', 'const MEKEY=' + json.dumps(k, separators=(',', ':')) + ';', s, count=1); assert n == 1, 'MEKEY の行がありません'
    if files is not None:
        s, n = re.subn(r'const MEFILES=\[[^;]*\];', 'const MEFILES=' + json.dumps(files, separators=(',', ':')) + ';', s, count=1); assert n == 1, 'MEFILES の行がありません'
    open(path, 'w', encoding='utf-8').write(s)

def opt(a, name):
    if name in a: i = a.index(name); v = a[i + 1]; del a[i:i + 2]; return v
    return None

if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit()
    key = opt(a, '--key'); files = opt(a, '--files')
    if a[0] == 'key': print(json.dumps(parse_key(a[1]), separators=(',', ':')))
    elif a[0] == 'build':
        M = json.load(open(a[1], encoding='utf-8')); base = os.path.dirname(os.path.abspath(a[1]))
        for kk, v in M['clips'].items():   # 音声のパスが相対パスなら、教材.json のあるフォルダから（12/09〜。megen.py の教材.json）
            p = v if isinstance(v, str) else v['path']
            if not os.path.isabs(p): p = os.path.join(base, p); M['clips'][kk] = p if isinstance(v, str) else dict(v, path=p)
        out = build(M, a[2], a[3], key); print(json.dumps(out))
    elif a[0] == 'set':
        set_code(a[1], key, json.load(open(files)) if files else None); print('ok', a[1])
    else: print(__doc__)
