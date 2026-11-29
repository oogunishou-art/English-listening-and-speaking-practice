"""同じつづりで読み方が変わる語（close・live・read・increase など）を、文の中の品詞で読み分ける。
espeak-ng は品詞をほとんど見ないので、たとえば「Please close the door.」の close を /klóus/（形容詞の読み）にしてしまう。
spaCy（en_core_web_sm）で品詞を見て、espeak の音素を直す。辞書（CMU）とくらべてアクセントがずれていた語も、ここで直す。

  from hetero import phonemize_fixed
  phonemize_fixed(['Please close the door.'])          # → ['plˈiːz klˈoʊz ðə dˈoːɹ.']
  phonemize_fixed(['live'], hints=['VB'])              # 1語だけのとき：品詞（VB 動詞・NN 名詞・JJ 形容詞）を渡す

tts.use_hetero() を呼ぶと、tts.en()・tts.word()・ipa_ja.for_text() がこれを使うようになる（音声も発音記号もそろう）。
準備：pip install spacy と en_core_web_sm（GitHub の spacy-models のリリースから。dev/setup.sh に入っている）。"""
import re

_NLP = None
def nlp():
    global _NLP
    if _NLP is None:
        import spacy
        _NLP = spacy.load('en_core_web_sm', disable=['ner', 'parser'])
    return _NLP

VERB = {'VB', 'VBP', 'VBZ', 'VBD', 'VBN', 'VBG'}
STRESS_MARK = 'ˈˌ'

# ---- 品詞で読みが変わる語：名詞・形容詞の読み ／ 動詞の読み（espeak の音素の形で） ----
# 2音節の「名詞は前・動詞は後ろを強く」読む語。原形だけここで決め、変化形（-s・-ed・-ing）はアクセントの位置を動かして直す
PAIR = {
    'record': ('ɹˈɛkɚd', 'ɹᵻkˈoːɹd'), 'present': ('pɹˈɛzənt', 'pɹɪzˈɛnt'), 'object': ('ˈɑːbdʒɛkt', 'əbdʒˈɛkt'),
    'project': ('pɹˈɑːdʒɛkt', 'pɹədʒˈɛkt'), 'produce': ('pɹˈoʊduːs', 'pɹədˈuːs'), 'conduct': ('kˈɑːndʌkt', 'kəndˈʌkt'),
    'permit': ('pˈɜːmɪt', 'pɚmˈɪt'), 'progress': ('pɹˈɑːɡɹɛs', 'pɹəɡɹˈɛs'), 'suspect': ('sˈʌspɛkt', 'səspˈɛkt'),
    'contract': ('kˈɑːntɹækt', 'kəntɹˈækt'), 'conflict': ('kˈɑːnflɪkt', 'kənflˈɪkt'), 'contrast': ('kˈɑːntɹæst', 'kəntɹˈæst'),
    'export': ('ˈɛkspoːɹt', 'ɛkspˈoːɹt'), 'import': ('ˈɪmpoːɹt', 'ɪmpˈoːɹt'), 'protest': ('pɹˈoʊtɛst', 'pɹətˈɛst'),
    'rebel': ('ɹˈɛbəl', 'ɹᵻbˈɛl'), 'survey': ('sˈɜːveɪ', 'sɚvˈeɪ'), 'transfer': ('tɹˈænsfɜː', 'tɹænsfˈɜː'),
    'extract': ('ˈɛkstɹækt', 'ɛkstɹˈækt'), 'convert': ('kˈɑːnvɜːt', 'kənvˈɜːt'), 'convict': ('kˈɑːnvɪkt', 'kənvˈɪkt'),
    'desert': ('dˈɛzɚt', 'dᵻzˈɜːt'), 'refuse': ('ɹˈɛfjuːs', 'ɹᵻfjˈuːz'), 'increase': ('ˈɪŋkɹiːs', 'ɪŋkɹˈiːs'),
    'decrease': ('dˈiːkɹiːs', 'dᵻkɹˈiːs'), 'insert': ('ˈɪnsɜːt', 'ɪnsˈɜːt'), 'escort': ('ˈɛskɔːɹt', 'ɛskˈɔːɹt'),
    'refund': ('ɹˈiːfʌnd', 'ɹᵻfˈʌnd'), 'refill': ('ɹˈiːfɪl', 'ɹᵻfˈɪl'), 'insult': ('ˈɪnsʌlt', 'ɪnsˈʌlt'),
    'reject': ('ɹˈiːdʒɛkt', 'ɹᵻdʒˈɛkt'), 'recall': ('ɹˈiːkɔːl', 'ɹᵻkˈɔːl'), 'update': ('ˈʌpdeɪt', 'ʌpdˈeɪt'),
    'upset': ('ˈʌpsɛt', 'ʌpsˈɛt'), 'contest': ('kˈɑːntɛst', 'kəntˈɛst'), 'exploit': ('ˈɛksplɔɪt', 'ɛksplˈɔɪt'),
    'attribute': ('ˈætɹɪbjuːt', 'ɐtɹˈɪbjuːt'), 'construct': ('kˈɑːnstɹʌkt', 'kənstɹˈʌkt'), 'digest': ('dˈaɪdʒɛst', 'daɪdʒˈɛst'),
    'torment': ('tˈoːɹmɛnt', 'toːɹmˈɛnt'), 'transport': ('tɹˈænspoːɹt', 'tɹænspˈoːɹt'), 'compound': ('kˈɑːmpaʊnd', 'kəmpˈaʊnd'),
    'subject': ('sˈʌbdʒɛkt', 'səbdʒˈɛkt'),
}
# 形容詞として後ろを強く読む語（名詞は前）
ADJ_LATE = {'content': 'kəntˈɛnt', 'upset': 'ʌpsˈɛt', 'minute': 'maɪnˈuːt'}
# 動詞の変化形の強い音節の位置（何番目の母音か。0 から）
VSTRESS = {k: 1 for k in PAIR}
VSTRESS.update({'attribute': 1, 'construct': 1})
# -ate で終わる語：動詞は /-eit/、形容詞・名詞は /-ət/
ATE = {'estimate', 'graduate', 'separate', 'moderate', 'appropriate', 'associate', 'delegate', 'duplicate', 'approximate',
       'deliberate', 'elaborate', 'coordinate', 'alternate', 'advocate', 'articulate', 'affiliate', 'subordinate', 'aggregate',
       'intimate', 'degenerate', 'underestimate', 'overestimate', 'designate', 'animate', 'certificate', 'syndicate'}
ATE_NOUN_ONLY = {'certificate'}

# 品詞にかかわらず、辞書とくらべて espeak のアクセント・母音がずれていた語（原形と変化形）
OVR = {
    'interrupt': 'ˌɪntɚɹˈʌpt', 'interrupts': 'ˌɪntɚɹˈʌpts', 'interrupted': 'ˌɪntɚɹˈʌptᵻd', 'interrupting': 'ˌɪntɚɹˈʌptɪŋ',
    'internship': 'ˈɪntɜːnʃɪp', 'internships': 'ˈɪntɜːnʃɪps',
    'whereas': 'wɛɹˈæz', 'whereby': 'wɛɹbˈaɪ', 'hereby': 'hɪɹbˈaɪ',
    'distribute': 'dɪstɹˈɪbjuːt', 'distributes': 'dɪstɹˈɪbjuːts', 'distributed': 'dɪstɹˈɪbjuːɾᵻd', 'distributing': 'dɪstɹˈɪbjuːɾɪŋ',
    'kangaroo': 'kˌæŋɡɚɹˈuː', 'kangaroos': 'kˌæŋɡɚɹˈuːz',
    'idiosyncrasy': 'ˌɪdioʊsˈɪŋkɹəsi', 'flamboyant': 'flæmbˈɔɪənt', 'supersede': 'sˌuːpɚsˈiːd',
    'trustee': 'tɹʌstˈiː', 'trustees': 'tɹʌstˈiːz',
    'frustrate': 'fɹˈʌstɹeɪt', 'frustrates': 'fɹˈʌstɹeɪts', 'frustrated': 'fɹˈʌstɹeɪɾᵻd', 'frustrating': 'fɹˈʌstɹeɪɾɪŋ',
    'spectator': 'spˈɛkteɪɾɚ', 'spectators': 'spˈɛkteɪɾɚz', 'duration': 'dʊɹˈeɪʃən',
    'supervisory': 'sˌuːpɚvˈaɪzɚɹi', 'versatile': 'vˈɜːsətəl', 'buffet': 'bəfˈeɪ', 'buffets': 'bəfˈeɪz',
    # 音節が足りない・強勢がずれている・つづり読みになる語（CMU 発音辞書とくらべて見つけたもの）
    'copier': 'kˈɑːpiɚ', 'copiers': 'kˈɑːpiɚz', 'nuclear': 'nˈuːkliɚ', 'linear': 'lˈɪniɚ',
    'subsidiary': 'səbsˈɪdiˌɛɹi', 'subsidiaries': 'səbsˈɪdiˌɛɹiz',
    'contractor': 'kˈɑːntɹæktɚ', 'contractors': 'kˈɑːntɹæktɚz', 'subcontractor': 'sʌbkˈɑːntɹæktɚ', 'subcontractors': 'sʌbkˈɑːntɹæktɚz',
    'isle': 'ˈaɪl', 'culinary': 'kˈʌlᵻnˌɛɹi', 'pta': 'pˌiːtˌiːˈeɪ',
}
# 品詞で母音・子音が変わる語（原形）：(名詞・形容詞, 動詞)
VOW = {
    'close': ('klˈoʊs', 'klˈoʊz'), 'use': ('jˈuːs', 'jˈuːz'), 'excuse': ('ɛkskjˈuːs', 'ɛkskjˈuːz'),
    'house': ('hˈaʊs', 'hˈaʊz'), 'abuse': ('ɐbjˈuːs', 'ɐbjˈuːz'), 'alternate': ('ˈɔːltɚnət', 'ˈɔːltɚnˌeɪt'),
    'live': ('lˈaɪv', 'lˈɪv'), 'lives': ('lˈaɪvz', 'lˈɪvz'), 'wind': ('wˈɪnd', 'wˈaɪnd'), 'winds': ('wˈɪndz', 'wˈaɪndz'),
    'tear': ('tˈɪɹ', 'tˈɛɹ'), 'tears': ('tˈɪɹz', 'tˈɛɹz'), 'wound': ('wˈuːnd', 'wˈaʊnd'),
}
VERB_ONLY = {'lived': 'lˈɪvd', 'living': 'lˈɪvɪŋ', 'winding': 'wˈaɪndɪŋ', 'tearing': 'tˈɛɹɪŋ'}
PAST_HINT = re.compile(r"\b(yesterday|last (night|week|month|year|time|weekend|sunday|monday|tuesday|wednesday|thursday|friday|saturday)|ago|"
                       r"this morning|earlier today|when i was|back then|in (19|20)\d\d)\b", re.I)

def _vowels(ph):
    from ipa_ja import VOW as V
    out = []; i = 0
    while i < len(ph):
        for t in V:
            if ph.startswith(t, i): out.append((i, t)); i += len(t); break
        else: i += 1
    return out

def _stress_index(ph):
    vs = _vowels(ph); k = ph.find('ˈ')
    if k < 0: return None
    for n, (i, t) in enumerate(vs):
        if i > k: return n
    return None

FULL = {'ᵻ': 'ɪ', 'ə': 'ʌ', 'ɐ': 'æ', 'ɚ': 'ɜː'}
def move_stress(ph, idx):
    """主アクセントを idx 番目の母音に移す（あいまい母音に移すときは、はっきりした母音にする）。移せないときは None"""
    core = ph.replace('ˈ', '').replace('ˌ', '')
    vs = _vowels(core)
    if idx >= len(vs): return None
    i, t = vs[idx]
    if t in FULL: core = core[:i] + FULL[t] + core[i + len(t):]
    return core[:i] + 'ˈ' + core[i:]

def _target(tok, tag, low, lemma, sent_text, prev_words):
    """この語の正しい音素（直さなくてよいときは None）。tok はいまの espeak の音素"""
    if low in OVR: return OVR[low]
    verb = tag in VERB; noun = tag in ('NN', 'NNS', 'NNP'); adj = tag in ('JJ', 'JJR', 'JJS', 'RB')
    # read：過去・過去分詞は /red/。I・you・we・they のあとの read は、過去を表す語がなければ今のこと（/riːd/）
    if low == 'read':
        pv = [w for w in prev_words[-3:] if w not in ("let's",)]
        if prev_words and prev_words[-1] in ('to', "let's", 'please', 'can', 'will', "'ll", 'could', 'should', 'must', 'would'): return 'ɹˈiːd'
        perf = any(w in ("have", "has", "had", "having", "been", "was", "were", "be", "is", "are", "being") or w.endswith(("'ve", "'d", "'s", "'re")) for w in pv)
        modal = any(w in ('will', "'ll", 'to', 'can', 'could', 'should', 'must', 'do', 'does', 'did', "didn't", "don't", "doesn't", 'please', "let's", 'would', 'might', 'may') for w in pv[-2:])
        third = bool(prev_words) and (prev_words[-1] in ('he', 'she', 'it', 'who', 'that', 'everyone', 'nobody', 'someone') or (tag == 'VBD' and prev_words[-1] not in ('i', 'you', 'we', 'they')))
        past = perf or (not modal and (bool(PAST_HINT.search(sent_text)) or (tag == 'VBD' and third and len(prev_words) > 0)))
        return 'ɹˈɛd' if past else 'ɹˈiːd'
    # close：「close to」「is close」などは形容詞（/s/）、「do you close」「close the door」などは動詞（/z/）
    if low == 'close':
        pv = prev_words[-1] if prev_words else ''; nx = (sent_text.lower().split(low, 1)[1].split() or [''])[0].strip('.,!?') if low in sent_text.lower() else ''
        if nx in ('to', 'by', 'friend', 'friends', 'call', 'look', 'relationship', 'family', 'attention', 'contact', 'second', 'up?') or pv in (
                'is', 'are', 'was', 'were', 'be', 'been', "it's", "that's", 'so', 'very', 'too', 'pretty', 'really', 'quite', 'getting', 'get', 'got', 'come',
                'came', 'stay', 'keep', 'a', 'the', 'this', 'that', 'how', 'as', 'really', 'it', 'up') and nx != 'the':
            return 'klˈoʊs'
        if tag in VERB or pv in ('do', 'does', 'did', 'will', 'would', 'can', 'could', 'should', 'must', 'to', "'ll", "don't", "doesn't", "didn't", "won't", 'please',
                                 "let's", 'we', 'they', 'you', 'i', 'stores', 'shops', 'banks', 'usually', 'always', 'often', 'and'):
            return 'klˈoʊz'
        return 'klˈoʊs'
    if low in VERB_ONLY: return VERB_ONLY[low] if verb else None
    if low in VOW:
        n, v = VOW[low]
        if low in ('live', 'lives'):
            if verb: return v
            if adj or (low == 'live' and tag in ('JJ', 'RB')): return n
            if low == 'lives' and noun: return n
            return None
        if low in ('wound',):
            return v if tag in ('VBD', 'VBN') else (n if noun else None)
        if verb: return v
        if noun or adj: return n
        return None
    if lemma in ADJ_LATE and low == lemma and tag in ('JJ',): return ADJ_LATE[lemma]
    if lemma in PAIR:
        n, v = PAIR[lemma]
        kind = 'v' if verb else ('n' if noun or (adj and lemma != 'upset') else ('v' if adj and lemma == 'upset' else None))
        if kind is None: return None
        base = v if kind == 'v' else n
        want = _stress_index(base); cur = _stress_index(tok)
        if cur == want: return None                       # 強い音節が合っていれば espeak のまま
        if low == lemma:
            return base + ('ɹ' if tok.endswith('ɹ') and not base.endswith('ɹ') else '')
        m = re.search(r'(ᵻz|ɪz|s|z|ᵻd|ɪd|d|t|ɪŋ)$', tok)
        if m and (low.startswith(lemma) or low.startswith(lemma[:-1])):
            suf = m.group(1); b = base
            if suf in ('ᵻd', 'ɪd') and b.endswith('t'): b = b[:-1] + 't'
            return b + suf
        return None
    if low.endswith('ate') and low in ATE:
        if verb and low not in ATE_NOUN_ONLY:
            return re.sub(r'(ə|ɪ|ᵻ)t$', 'ˌeɪt', tok) if not tok.endswith('eɪt') else None
        if noun or adj:
            if tok.endswith('eɪt'): return re.sub(r'ˌ?eɪt$', 'ət', tok)
        return None
    return None

KEYS = None
def _keys():
    global KEYS
    if KEYS is None: KEYS = set(OVR) | set(PAIR) | set(VOW) | set(VERB_ONLY) | ATE | set(ADJ_LATE) | {'read'}
    return KEYS
def _cand(w):
    w = w.lower().replace('’', "'")
    return w in _keys() or any(w.startswith(p) and len(w) - len(p) <= 3 for p in PAIR)

_FORMS = {}
def _forms(words, lang='en-us'):
    """語ごとに、espeak がその語に出しうる音素の形（いろいろな前後で読ませる）を集めておく"""
    import tts
    need = [w for w in set(words) if w not in _FORMS]
    if not need: return
    ctx = []
    for w in need: ctx += [w, 'to ' + w, 'the ' + w, 'I ' + w + ' it', 'it is ' + w, 'very ' + w]
    ph = tts._phonemize_raw(ctx, lang)
    for i, w in enumerate(need):
        fs = set()
        for n, p in enumerate(ph[i * 6:(i + 1) * 6]):
            ws = p.split(' ')
            fs.add(re.sub(r'[.?!,]+$', '', ws[{0: 0, 1: 1, 2: 1, 3: 1, 4: 2, 5: 1}[n]] if len(ws) > 1 or n == 0 else ws[-1]))
        for d in (OVR, VERB_ONLY):
            if w in d: fs.add(d[w])
        if w in VOW: fs |= set(VOW[w])
        if w in PAIR: fs |= set(PAIR[w])
        if w in ADJ_LATE: fs.add(ADJ_LATE[w])
        _FORMS[w] = fs | {x.replace('ˌ', '') for x in fs}

def fix_one(text, ph, hint=None):
    """text（1文）と、その espeak の音素 ph から、直した音素を返す"""
    words = re.findall(r"[A-Za-z][A-Za-z'’\-]*", text)
    low = [w.lower().replace('’', "'") for w in words]
    if not any(_cand(w) for w in low): return ph
    if re.match(r"^\s*read\s*[–—-]\s*read\s*[–—-]\s*read\b", text, re.I):
        return re.sub(r'ɹˈiːd', '§', ph, count=1).replace('ɹˈiːd', 'ɹˈɛd').replace('§', 'ɹˈiːd')
    if re.search(r"\bcut it close\b", text, re.I): return ph
    toks = ph.split(' ')
    if len(words) == 1 and len(toks) == 1:       # 1語だけ（単語の読み）
        tag = hint or 'NN'; lemma = low[0]
        if hint is None:
            d = nlp()(text); tag = d[0].tag_; lemma = d[0].lemma_.lower()
        end = re.search(r'[.?!,]+$', toks[0]); core = toks[0][:end.start()] if end else toks[0]
        t = _target(core, tag, low[0], lemma, text, [])
        return (t + (end.group(0) if end else '')) if t and t.replace('ˌ', '') != core.replace('ˌ', '') else ph
    d = nlp()(text)
    sp = [(t.text, t.tag_, t.lemma_.lower()) for t in d if re.search(r"[A-Za-z]", t.text)]
    tags = []; j = 0
    for w in words:                                # spaCy の語（I'm → I + 'm など）を、文の語にまとめる
        wl = w.lower().replace('’', "'"); acc = ''; first = None
        while j < len(sp) and len(acc) < len(wl):
            if first is None: first = sp[j]
            acc += sp[j][0].lower().replace('’', "'"); j += 1
        tags.append(first if first else (w, 'NN', wl))
    targets = [k for k, w in enumerate(low) if _cand(w)]
    _forms([low[k] for k in targets])
    out = toks[:]; pos = 0
    for k in targets:
        w = low[k]; fs = _FORMS.get(w, set()); q = None
        for i in range(pos, len(out)):
            core = re.sub(r'[.?!,]+$', '', out[i])
            if core in fs or core.replace('ˌ', '') in fs: q = i; break
        if q is None: continue
        pos = q + 1
        m = re.search(r'[.?!,]+$', out[q]); core = out[q][:m.start()] if m else out[q]
        t = _target(core, tags[k][1], w, tags[k][2], text, low[:k])
        if t and t.replace('ˌ', '') != core.replace('ˌ', ''): out[q] = t + (m.group(0) if m else '')
    return ' '.join(out)

BE_GET = {'be', 'is', 'are', 'was', 'were', 'am', 'been', 'being', "i'm", "you're", "we're", "they're", "he's", "she's", "it's",
          "that's", "isn't", "aren't", "wasn't", "weren't", 'get', 'gets', 'got', 'getting', 'gotten', 'become', 'became', 'becoming'}
USED_OBJ = {'it', 'this', 'that', 'these', 'those', 'the', 'a', 'an', 'my', 'your', 'his', 'her', 'its', 'our', 'their', 'him', 'them',
            'me', 'us', 'you', 'people', 'life', 'things', 'all', 'such', 'so', 'no'}
def _used_to(text, ph):
    """used to（以前は〜した・〜に慣れている）は jˈuːst、did(n't)/never use to の use は jˈuːs と読む（espeak は z で読む）。
    受け身の be used to＋動詞（〜するのに使われる）は z のまま。11/29c に足した（イギリス英語の声にも使う）"""
    low = [w.lower().replace('’', "'") for w in re.findall(r"[A-Za-z][A-Za-z'’]*", text)]
    if 'to' not in low or not ({'used', 'use'} & set(low)): return ph
    kinds = []
    for i, w in enumerate(low):
        if w not in ('used', 'use'): continue
        nxt = low[i + 1] if i + 1 < len(low) else ''; nx2 = low[i + 2] if i + 2 < len(low) else ''
        prv = low[i - 1] if i > 0 else ''
        if nxt != 'to': kinds.append((w, None)); continue
        if w == 'use':
            kinds.append((w, 's' if {'did', "didn't", 'never', 'didnt'} & set(low[max(0, i - 3):i]) else None)); continue
        if prv in BE_GET and nx2 and not (nx2.endswith('ing') or nx2 in USED_OBJ):
            kinds.append((w, None))                 # It's used to open cans. （受け身）
        else: kinds.append((w, 's'))
    if not any(k for _, k in kinds): return ph
    toks = ph.split(' '); j = 0
    for i, t in enumerate(toks):
        if j >= len(kinds): break
        core = re.sub(r'[.?!,]+$', '', t); bare = core.replace('ˈ', '').replace('ˌ', '')
        w, k = kinds[j]
        if (w == 'used' and bare in ('juːzd', 'juːst')) or (w == 'use' and bare in ('juːz', 'juːs')):
            if k: toks[i] = core.replace('uːzd', 'uːst').replace('uːz', 'uːs') + t[len(core):]
            j += 1
    return ' '.join(toks)

def phonemize_fixed(texts, lang='en-us', hints=None, _orig=None):
    """tts.phonemize と同じ使い方。品詞で読み分けた音素を返す（イギリス英語の声は used to だけ直す）"""
    import tts
    base = (_orig or tts._phonemize_raw)(texts, lang)
    if not lang.startswith('en-us'): return [_used_to(t, p) for t, p in zip(texts, base)]
    return [_used_to(t, fix_one(t, p, (hints or [None] * len(texts))[i])) for i, (t, p) in enumerate(zip(texts, base))]
