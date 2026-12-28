"""モチベーション 第1弾「限界を超えろ（筋トレ）」の教材（オリジナルの英文。もとの資料のテーマと表現を使う）
U：章ごと。lines＝(英語, 日本語)、ex＝(英語の表現, 表示する説明, 読ませる説明 or None, 例の文の番号 1〜)
"""
SET = {'id': 'v1', 'name': '第1弾 限界を超えろ（筋トレ）', 'en': 'Push Past Your Limits'}
CATS = [{'id': 'gym', 'name': '筋トレ'}]
U = [
 dict(n=1, en='The Grind Mindset', ja='泥臭くやり抜く', desc='近道はない。重いウエイトと、毎日の積み重ね。',
  lines=[
   ("You want to get stronger? Then you've got to train like you mean it.", '強くなりたい？ それなら、本気で鍛えるしかない。'),
   ("Light weights and lazy reps won't change your body.", '軽い重さと、気の抜けた回数では、体は変わらない。'),
   ("If you want to get bigger, you've got to lift some heavy weights.", '大きくなりたいなら、重いウエイトを挙げるしかない。'),
   ("There's no shortcut. You just have to grind.", '近道はない。ひたすら、やり抜くしかないんだ。'),
   ("Most people quit when it gets hard. That's your chance to get ahead.", 'たいていの人は、きつくなるとやめる。そこが、前に出るチャンスだ。'),
   ("There's never been a better time to start than right now.", '始めるのに、今ほどいいときはない。'),
  ],
  ex=[
   ("have got to", '〜しなければならない。会話では gotta（ガタ）と短く言うことが多い。', 'しなければならない。会話では、ガタと短く言うことが多い。', 1),
   ("train like you mean it", '本気で鍛える。like you mean it は「本気で」という決まった言い方。', '本気で鍛える。ライク・ユー・ミーン・イットは、本気で、という決まった言い方。', 1),
   ("grind", 'グラインド。きつくても、地道にやり続けること。', None, 4),
   ("There's never been a better time to start.", '始めるのに、今ほどいいときはない。〜than right now で「今ほど」。', '始めるのに、今ほどいいときはない。ザン・ライト・ナウで、今ほど、という意味。', 6),
  ]),
 dict(n=2, en='The Last Five Percent', ja='最後の5%', desc='もう無理だと思ってからの、あと少しが体を変える。',
  lines=[
   ("When you think you're done, you probably have five percent left.", 'もう終わりだと思ったとき、たぶん、まだ5%残っている。'),
   ("Never leave the gym knowing you still have more to give.", 'まだ力が残っていると分かったまま、ジムを出るな。'),
   ("That last five percent is where the real change happens.", '本当の変化が起きるのは、その最後の5%だ。'),
   ("If you want it bad enough, you'll find a way to push through.", '本気で欲しいなら、やり抜く方法は見つかる。'),
   ("So what if you miss the last rep? Who cares? You'll get it next time.", '最後の1回が挙がらなかったら？ 気にするな。次は挙がる。'),
   ("Results don't come from wishing. You've got to put in the work.", '結果は、願うだけでは来ない。やるべき努力を積み上げるんだ。'),
  ],
  ex=[
   ("have more to give", 'まだ出せる力がある。give は「力を出す」。', 'まだ出せる力がある。ギブは、力を出す、という意味。', 2),
   ("want it bad enough", '心から強く望む。会話では badly のかわりに bad をよく使う。', '心から強く望む。会話では、バッドリーのかわりに、バッドをよく使う。', 4),
   ("push through", 'きつくても、最後までやり抜く。', None, 4),
   ("Who cares?", '誰が気にする？ つまり「気にするな」。', '誰が気にする？ つまり、気にするな、ということ。', 5),
   ("put in the work", '必要な努力を、きちんと積み上げる。スポーツでも仕事でも使う。', None, 6),
  ]),
 dict(n=3, en='Never Settle', ja='平凡で満足しない', desc='「十分やった」と言えるのは、やり切ったときだけ。',
  lines=[
   ("Stop telling yourself that you're doing enough.", '「もう十分やっている」と、自分に言い聞かせるのはやめよう。'),
   ("It's not enough until you know you've outworked everyone around you.", '周りの誰よりもやったと分かるまでは、十分じゃない。'),
   ("I'd rather go too far than not far enough.", 'やり足りないくらいなら、やり過ぎるほうがいい。'),
   ("Taking it easy feels good, but only for a moment.", '楽をするのは気持ちいい。でも、それは一瞬だけだ。'),
   ("If you catch yourself slacking off, fix it right away.", 'サボっている自分に気づいたら、すぐに立て直そう。'),
   ("Saying you want results is easy. Showing it is what counts.", '結果が欲しいと言うのは簡単だ。行動で示すことが大事なんだ。'),
  ],
  ex=[
   ("outwork", 'アウトワーク。誰よりも多く、ハードに努力する。', None, 2),
   ("I'd rather", 'I\'d rather A than B で「B するくらいなら、A したい」。日常会話でとてもよく使う形。', 'アイド・ラザーは、するくらいなら、むしろこうしたい、という形。日常会話で、とてもよく使う。', 3),
   ("take it easy", '楽をする、力を抜く。「テイキリージー」のように、つながって聞こえる。', '楽をする、力を抜く。テイキリージーのように、つながって聞こえる。', 4),
   ("catch yourself slacking off", 'サボっている自分に、ふと気づく。slack off は「手を抜く」。', 'サボっている自分に、ふと気づく。スラック・オフは、手を抜く、という意味。', 5),
  ]),
 dict(n=4, en='Train Close to Failure', ja='限界の近くまで追い込む', desc='体力を温存しない。毎日、自分に問いかける。',
  lines=[
   ("Why'd you stop? You had at least two more reps in you.", 'なんで止めたんだ？ まだ少なくとも2回はできたはずだ。'),
   ("Don't save your energy for the next set. Give everything you've got right now.", '次のセットのために、体力を温存するな。今、持っている力を全部出そう。'),
   ("How are you going to make progress if you never get close to failure?", '限界の近くまで追い込まずに、どうやって成長するんだ？'),
   ("Three more! Two more! One more! That's it. That's how you do it.", 'あと3回！ あと2回！ あと1回！ そう、それでいい。'),
   ("Push-ups, squats, or a short run—do something every single day.", '腕立て、スクワット、短いランニング。毎日欠かさず、何かをやろう。'),
   ('At the end of every day, ask yourself, "Did I do enough?"', '毎日の終わりに、自分に問いかけよう。「十分やったか？」と。'),
  ],
  ex=[
   ("Why'd you stop?", 'なんで止めたの？ Why did you の短い形で、「ワイジュ」のように聞こえる。', 'なんで止めたの？ ワイ・ディッド・ユーの短い形で、ワイジュのように聞こえる。', 1),
   ("have two more reps in you", 'まだ2回できる力が残っている。', None, 1),
   ("close to failure", '限界の近く。筋トレの failure は、もう1回も挙がらない状態のこと。', '限界の近く。筋トレのフェイリャーは、もう1回も挙がらない状態のこと。', 3),
   ("every single day", '1日も欠かさず、毎日。every day を強めた言い方。', '1日も欠かさず、毎日。エブリデイを強めた言い方。', 5),
  ]),
 dict(n=5, en='No Excuses', ja='言い訳しない', desc='どこまで追い込むかを決めるのは、自分だけ。',
  lines=[
   ("Every time you walk in here, give it a hundred and ten percent.", 'ここに来るたびに、110%を出し切ろう。'),
   ("If you're only giving ninety-nine, you've still got one more to give.", '99%しか出していないなら、まだあと1つ出せる。'),
   ("Nobody can tell you how hard you're able to push.", 'どこまで追い込めるかは、誰にも決められない。'),
   ("The only person who makes that decision is you.", 'それを決められるのは、自分だけだ。'),
   ("Do you actually want this or not? 'Cause if you do, nothing can stop you.", '本当にこれが欲しいのか、どうなんだ？ 欲しいなら、何にも止められない。'),
   ('"Just take a day off," your friends say. No. Put on your gym clothes and go.', '「今日くらい休めよ」と友だちは言う。いや、トレーニングウェアに着替えて、行くんだ。'),
  ],
  ex=[
   ("give it a hundred and ten percent", '110%の力を出す。持っている以上の力を出し切る、という言い方。', None, 1),
   ("make that decision", 'それを決める。decision は「決断」。', 'それを決める。ディシジョンは、決断、という意味。', 4),
   ("'Cause if you do", '\'Cause（カズ）は because を短くした、くだけた言い方。「だって、そうなら」。', 'カズは、ビコーズを短くした、くだけた言い方。だって、そうなら、という意味。', 5),
   ("take a day off", '1日休む。仕事でもトレーニングでもよく使う。', None, 6),
  ]),
 dict(n=6, en='Tired Is a Feeling', ja='疲れは心から', desc='疲れたと言うほど、疲れる。痛みには2つある。',
  lines=[
   ("Tired? Day thirteen or day fourteen, it doesn't matter.", '疲れた？ 13日目でも14日目でも、関係ない。'),
   ("A lot of tiredness starts in your head.", '疲れの多くは、頭の中から始まる。'),
   ("Keep telling yourself you're tired, and you'll feel even more tired.", '疲れたと自分に言い続けると、もっと疲れてくる。'),
   ("Nobody's coming to push you. That's where my drive comes from.", '背中を押してくれる人は来ない。そこから、自分の原動力が湧いてくる。'),
   ("There's pain that wears you down, and there's pain that makes you stronger.", '人をすり減らす痛みもあれば、人を強くする痛みもある。'),
   ("What you feel in this set is the pain of progress.", 'このセットで感じているのは、成長の痛みだ。'),
  ],
  ex=[
   ("It doesn't matter.", '関係ない。どうでもいい。', None, 1),
   ("That's where my drive comes from.", 'そこから原動力が生まれる。drive は「やる気、原動力」。', 'そこから原動力が生まれる。ドライブは、やる気、原動力のこと。', 4),
   ("wear you down", '少しずつ、すり減らす。', None, 5),
   ("the pain of progress", '成長の痛み。', None, 6),
  ]),
 dict(n=7, en='Own Your Life', ja='人生の主導権を握る', desc='ジムでも仕事でも、その場でいちばんの努力家に。',
  lines=[
   ('Years from now, the hardest thing would be thinking, "I could have done more."', '何年も先、いちばんつらいのは「もっとやれたはずだ」と思うことだ。'),
   ("Own your life. You still have every chance in front of you.", '自分の人生の主導権を握ろう。チャンスは、まだ全部目の前にある。'),
   ("Be the hardest worker in the room—at the gym, at work, everywhere.", 'その場でいちばんの努力家になろう。ジムでも、仕事でも、どこでも。'),
   ("Sore muscles don't last. In a day or two, the pain will fade.", '筋肉痛は長く続かない。1日か2日で、痛みは引いていく。'),
   ("When the pain fades, pride takes its place.", '痛みが引くと、誇りがその代わりになる。'),
   ("On days you feel sorry for yourself, show up anyway.", '自分をかわいそうに思う日こそ、とにかく顔を出そう。'),
  ],
  ex=[
   ("I could have done more.", 'もっとやれたはずだ。could have ＋ 過去分詞は「〜できたはずなのに」。後悔を言う大切な形。', 'もっとやれたはずだ。クッド・ハブと過去分詞で、できたはずなのに、という意味。後悔を言う大切な形。', 1),
   ("Own your life.", '自分の人生に責任を持ち、自分でハンドルを握る。', None, 2),
   ("the hardest worker in the room", 'その場でいちばんの努力家。', None, 3),
   ("take its place", 'それに取って代わる。', None, 5),
   ("show up", 'その場に来る、顔を出す。続けることの第一歩。', None, 6),
  ]),
 dict(n=8, en='Love the Hard Part', ja='きついことを好きになる', desc='考えるより、動く。人が避けることを楽しむ。',
  lines=[
   ("Stop thinking and start moving. Your instincts will kick in.", '考えるのをやめて、動き出そう。本能にスイッチが入る。'),
   ("Learn to love the things everyone else avoids.", 'ほかのみんなが避けることを、好きになろう。'),
   ("That's how you pull ahead of the people around you.", 'それが、周りから一歩抜け出す方法だ。'),
   ("Clean eating, cardio, early mornings—learn to enjoy them.", '体にいい食事、有酸素運動、早起き。それを楽しめるようになろう。'),
   ("No dessert for twelve weeks? You can handle that.", '12週間デザートなし？ 大丈夫、乗り越えられる。'),
   ("Life will test you. The way you respond will shape the rest of your life.", '人生は必ず試してくる。そこでどう応えるかが、残りの人生を形づくる。'),
  ],
  ex=[
   ("kick in", '効き始める、スイッチが入る。薬や本能について、日常でも使う。', None, 1),
   ("That's how you pull ahead.", 'それが前に抜け出す方法だ。That\'s how 〜 は「それが〜する方法だ」。', 'それが前に抜け出す方法だ。ザッツ・ハウは、それがする方法だ、という意味。', 3),
   ("You can handle that.", 'それくらい乗り越えられる。handle は「うまく対処する」。', 'それくらい乗り越えられる。ハンドルは、うまく対処する、という意味。', 5),
   ("the rest of your life", '残りの人生。the rest of は「残りの〜」。', '残りの人生。ザ・レスト・オブは、残りの、という意味。', 6),
  ]),
 dict(n=9, en='Keep Going', ja='それでも続ける', desc='プロじゃなくても、失敗しても、やり続ける。',
  lines=[
   ("Regardless of what's in front of you, keep going.", '目の前に何があっても、進み続けよう。'),
   ("You may never be a pro athlete. Still, you can train like one.", 'プロのアスリートにはなれないかもしれない。それでも、アスリートのように鍛えることはできる。'),
   ("You'll fail at plenty of things. Get up and try again.", '失敗はたくさんする。立ち上がって、もう一度やろう。'),
   ("It's okay. Breathe. This is what you're here for.", '大丈夫。息を整えて。このためにここに来たんだ。'),
   ("Listen to the bar. It's telling you to keep going.", 'バーの声を聞こう。続けろと言っている。'),
   ("Right now, you're fighting more than just this weight.", '今戦っているのは、この重さだけじゃない。'),
  ],
  ex=[
   ("regardless of", '〜に関係なく。仕事の話でもそのまま使える。', 'に関係なく。仕事の話でも、そのまま使える。', 1),
   ("Still, you can train like one.", 'それでも、アスリートのように鍛えられる。文の頭の Still は「それでも」。', 'それでも、アスリートのように鍛えられる。文の頭のスティルは、それでも、という意味。', 2),
   ("This is what you're here for.", 'このためにここにいる。目的を言い切る言い方。', None, 4),
   ("more than just this weight", 'この重さだけではないもの。more than just は「単なる〜以上」。', 'この重さだけではないもの。モア・ザン・ジャストは、単なる、以上、という意味。', 6),
  ]),
 dict(n=10, en='Fail and Grow', ja='失敗して伸びる', desc='怖い目標の先に、成長がある。鍛えるほど、自信がつく。',
  lines=[
   ("What I learned in the gym is simple: you have to be willing to fail.", 'ジムで学んだことはシンプルだ。失敗をいとわないこと。'),
   ("Most people who win big have failed big first.", '大きく勝つ人の多くは、先に大きく失敗している。'),
   ("If your goals don't scare you a little, they're too easy.", '目標が少しも怖くないなら、それは簡単すぎる。'),
   ("Growth lives right where the fear and doubt are.", '成長は、恐れと迷いのあるところにある。'),
   ("The fitter you get, the more confident you become.", '体を鍛えるほど、自信がついていく。'),
   ("The fitter you get, the more energy you have for work and family.", '鍛えるほど、仕事にも家族にも使えるエネルギーが増える。'),
   ("Lean into the challenge, and become the best version of yourself.", '挑戦から逃げずに踏み込んで、最高の自分になろう。'),
  ],
  ex=[
   ("be willing to fail", '失敗をいとわない。be willing to は「進んで〜する」。', '失敗をいとわない。ビー・ウィリング・トゥは、進んで、する、という意味。', 1),
   ("win big, fail big", '大きく勝つ、大きく失敗する。', None, 2),
   ("The fitter you get, the more confident you become.", '〜すればするほど、ますます〜。The ＋ 比べる形を2回くり返す。そのまま口に出して覚えたい形。', 'すればするほど、ますます、という形。ザと比べる形を2回くり返す。そのまま口に出して覚えたい形。', 5),
   ("lean into", '逃げずに、前向きに踏み込む。', None, 7),
   ("the best version of yourself", '最高の自分。', None, 7),
  ]),
 dict(n=11, en="It's Up to You", ja='すべては自分次第', desc='チャンスは待ってくれない。転んでも、起き上がり続ける。',
  lines=[
   ("Opportunities don't wait. If you don't take this one, someone else will.", 'チャンスは待ってくれない。自分がつかまなければ、ほかの誰かがつかむ。'),
   ("This could be the opportunity of a lifetime.", 'これは、一生に一度のチャンスかもしれない。'),
   ("It's going to be scary, and you might fall on your face.", '怖いだろうし、顔から転ぶこともあるかもしれない。'),
   ("Get up. Keep getting up.", '起き上がろう。何度でも起き上がろう。'),
   ('Don\'t spend the rest of your life wondering, "What if?"', '「もしあのとき」と考えながら、残りの人生を過ごさないように。'),
   ("Push past your limits. It's up to you.", '限界を超えろ。すべては自分次第だ。'),
  ],
  ex=[
   ("the opportunity of a lifetime", '一生に一度の、大きなチャンス。', None, 2),
   ("fall on your face", '顔から転ぶ。大失敗する、というたとえにも使う。', None, 3),
   ("Keep getting up.", '起き上がり続けろ。keep 〜ing は「〜し続ける」。', '起き上がり続けろ。キープと、イングの形で、し続ける、という意味。', 4),
   ("What if?", 'もし〜だったら？ 後悔や心配を言うときに使う。', 'もし、だったら？ 後悔や心配を言うときに使う。', 5),
   ("It's up to you.", 'あなた次第。日常でも仕事でも使える。', None, 6),
  ]),
]
CALL = dict(n=12, en='Gym Call-Outs', ja='声出しの15フレーズ', desc='筋トレやランニングの前に、まねして声に出す短いひとこと。',
  lines=[
   ("Let's get it!", 'よし、やろう！'),
   ("One more rep!", 'あと1回！'),
   ("Keep going!", '続けろ！'),
   ("Push through!", 'やり抜け！'),
   ("You've got this!", '絶対いける！'),
   ("Don't stop now!", '今は止まるな！'),
   ("Finish strong!", '最後まで力強く！'),
   ("There's no shortcut.", '近道はない。'),
   ("Put in the work.", '努力を積み上げろ。'),
   ("Earn it today.", '今日、自分の力でつかみ取れ。'),
   ("Stay focused.", '集中しろ。'),
   ("Breathe and reset.", '息を整えて、立て直せ。'),
   ("Pain is temporary.", '痛みは一時的だ。'),
   ("Did I do enough today?", '今日、十分やったか？'),
   ("It's up to me.", 'すべては自分次第。'),
  ])
from content_v1b import U2, CALL2   # 12/28b：力強いコーチの言葉 16章と、声出し2（content_v1b.py）
ALL = U + [CALL] + U2 + [CALL2]
CALLS = (CALL, CALL2)
def kanji(n):
    d = '〇一二三四五六七八九'
    if n < 10: return d[n]
    t, o = divmod(n, 10)
    return ('' if t == 1 else d[t]) + '十' + (d[o] if o else '')
EN = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
def numen(n):
    if n < 20: return EN[n]
    t, o = divmod(n, 10); w = {2: 'twenty', 3: 'thirty'}[t]
    return w + ('-' + EN[o] if o else '')
NUMJA = [kanji(i) for i in range(40)]
def chno(u):
    """章の番号（12本目は声出しなので、13本目からは1つ前の番号）"""
    return u['n'] if u['n'] < 12 else u['n'] - 1
NUMEN = [numen(i) for i in range(40)]

def build():
    """アプリの DATA.mot の形にする"""
    items = []
    for u in ALL:
        uid = f"mo1-{u['n']:02d}"; call = u in CALLS
        it = {'id': uid, 'set': SET['id'], 'cat': 'gym', 'lv': 3 if call else 4, 'no': u['n'], 'title': u['en'], 'tj': u['ja'], 'desc': u['desc'],
              'ss': [{'k': f'{uid}-{i+1}', 'en': e, 'ja': j} for i, (e, j) in enumerate(u['lines'])]}
        if call: it['call'] = 1
        else:
            it['ch'] = chno(u)
            it['ex'] = [{'k': f'{uid}-x{i+1}', 'en': e, 'ja': j, 'ln': ln - 1} for i, (e, j, s, ln) in enumerate(u['ex'])]
        items.append(it)
    return {'sets': [SET], 'cats': CATS, 'items': items}

# 日本語の読みの直し（表示はそのまま、読ませる文だけ）
JSAY = {'t:mo1-14': '第十三章。居心地のいい場所を、でろ。', 'j:mo1-23-8': 'だから、たて。誰も、代わりには、やってくれない。',
        'j:mo1-25-x4': '来続けろ、続けて顔をだせ。', 'j:mo1-28-5': '持っている力を全部だせ。何ひとつ残すな。',
        'j:mo1-21-3': 'ひと晩ななじかん。それもトレーニングの1回だと思え。', 'j:mo1-20-3': '毎食たんぱく質。いちにちじゅう、水。言い訳はなし。'}

def audio_jobs():
    """読ませる文：[(キー, 言語, 読ませる文, 表示の文)]"""
    out = []
    for u in ALL:
        uid = f"mo1-{u['n']:02d}"; call = u in CALLS
        if u is CALL: tj, te = '声出し。トレーニング前の15フレーズ。', 'Gym call-outs.'
        elif u is CALL2: tj, te = '声出し、その2。セット中の20フレーズ。', 'Gym call-outs, part two.'
        else: tj, te = f"第{NUMJA[chno(u)]}章。{u['ja']}。", f"Chapter {NUMEN[chno(u)]}. {u['en']}."
        out += [(f't:{uid}', 'ja', tj, tj), (f'e:{uid}-t', 'en', te, te)]
        for i, (e, j) in enumerate(u['lines']):
            out += [(f'e:{uid}-{i+1}', 'en', e, e), (f'j:{uid}-{i+1}', 'ja', j, j)]
        for i, (e, j, s, ln) in enumerate(u.get('ex', [])):
            out += [(f'e:{uid}-x{i+1}', 'en', e, e), (f'j:{uid}-x{i+1}', 'ja', s or j, j)]
    return [(k, l, JSAY.get(k, say), d) for k, l, say, d in out]

if __name__ == '__main__':
    import json
    d = build(); n = sum(len(x['ss']) for x in d['items']); x = sum(len(x.get('ex', [])) for x in d['items'])
    print(len(d['items']), 'units', n, 'lines', x, 'expressions', len(audio_jobs()), 'clips')
    for it in d['items']:
        for e in it.get('ex', []):
            assert 0 <= e['ln'] < len(it['ss']), (it['id'], e)
