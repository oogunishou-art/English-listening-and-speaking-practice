# 開発用の道具（アプリの動きには関係しないファイル）

くわしい引き継ぎ書は、Claude のプロジェクト「総合」の資料 `claude/一般英会話アプリ_引き継ぎ書.md` にある。

| ファイル | 中身 |
|---|---|
| `setup.sh` | 音声づくり・点検の道具をそろえる（`bash dev/setup.sh`、1分ほど） |
| `lib/tts.py` | 英語（Piper：Ryan・LibriTTS）と日本語（VOICEVOX 冥鳴ひまり）の音声合成 |
| `lib/check.py` | 音声認識で原稿どおりに聞こえるかの点検、疑問文の文末の上げ下げ |
| `lib/audio.py` | 無音を切る・音量をそろえる・MP3 にする・確かめる |
| `lib/packlib.py` | 追加の音声ファイル `geadd-*.bin` づくり、index.html（ひとつのファイルの形）の DATA・AUDIO の読み書き |
| `lib/ipa_ja.py` | 表示用の発音記号（英和辞典ふう）づくり |
| `lib/hetero.py` | 品詞で読みが変わる語（use・record・close・read など）と、espeak の読みがおかしい語を直す。`tts.use_hetero()` で `en()`・`word()`・`for_text()` にまとめて効く |
| `lib/check_ja.py` | 日本語の音声の点検：VOICEVOX と UniDic の読みのくらべ（`reading_diff`）・日本語の音声認識（`score`）・同じ文で作り直した音声とのくらべ（`same`） |
| `lib/ja_rules.py` | 日本語の読みまちがいの決まり（12/05a の総点検。`fix(文)` → 読ませる文。漢字をカタカナに置きかえる） |
| `tools/pdf_fonts.py` | PDF 用の字形ファイル `pdf-fonts-*.bin` の点検と作り直し |
| `tools/codefile.py` | index.html の「コードだけのファイル」を作る（split）・元に戻す（join）。コードは直接書きかえる。12/02a から公開する形は3つのファイル（`index.html`＝コード・`ge-data-<sha8>.js`＝教材データ・`ge-audio-<sha8>.js`＝音声の目次）。dev の道具とテストは「ひとつのファイルの形」を使い、`full` で作る・`pub` で公開する形にする |
| `test/smoke.py` | 全タブを3つの画面サイズで開き、エラーと横のはみ出しを確かめる |
| `test/srv.py` | テスト用サーバー（Range 対応） |
| `test/crawl.py` | 総点検：全タブのボタンを2段まで自動で押し、エラー・はみ出し・ほかのタブが開けなくなる不具合を出す（20〜30分） |
| `test/ear.py` | 総点検：音声を流して、イヤホンの次へ・前へ・猶予・連打・一時停止と、声のお知らせ7種を確かめる |
| `test/nav.py` | 総点検：戻るボタン（タブ・設定・検索・ドライブモード・座学モード） |
| `test/drive_fit.py` | ドライブモードの見切れ：横・縦・回転・注意書きあり × 画面の大きさ × 長い文37件で、枠からはみ出さないか |
| `test/pdf_all.py` | 総点検：PDF を種類×用紙×テストで作り、「?」になった文字と確認テストの抜けを出す（/tmp/ge-pdf） |
| `test/snap.py` | コードを整理した前と後で、全タブ＋1段目のボタンの画面の HTML が同じかくらべる |
| `test/make_store.py` | 2か月ほど使った人の記録（store_rich.json）を作る。crawl.py --store などに渡す |
| `test/pwh.py` | 上のテストの共通部品（テスト用サイト・サーバー・ページを開く） |
| `test/features_1202a.py` | 12/02a の点検。`--update 公開する形のフォルダ` で、前の版（12/01c）からの更新・コードだけの更新・教材データが変わる更新を、sw.js を動かして確かめる |
| `test/features_1205a.py` | 12/05a の点検（文の強弱・まねして言う・いろいろな声・カタカナ語・新しい聞き分けの組・読みを直した音声） |
| `test/features_1206a.py` | 12/06a の点検（ブロックの5つの練習・セット練習のブロック・流し方の型・場面・カラオケ表示・リズムの音・文の頭の弱い音・音の変化の新しい種類と印・型とつなぎ・差し替えノック・くだけた⇔ていねい・まぎらわしい表現・1文を広げる・キーワード・今日の長さ・寝る前と朝） |
| `test/features_1206b.py` | 12/06b の点検（構文コース：構文116と音声・例文の頭の位置・言いかえ、画面と範囲、レッスンの流れ、実際に流して頭のかたまりの色とカラオケ表示、済み・続きから・今日やること、セット練習のおさらい、頭の早押し、ドライブモード、360px） |
| `test/features_1207b.py` | 12/07b の点検（ブロック｜つなげて聞く：長い文の数・種類・難易度とブロック・止めるフレーム、手順と設定、タブの6つのボタン・範囲・いまのブロックの色と これから足すブロック（薄く・伏せる）、実際に流して区切りのところで止まる長さ・カラオケ表示がつないだ分の語まで・ドライブモード、お知らせから開く） |
| `tools/lcblocks.py` | つなげて聞く（12/07b）の教材を作る道具：長い文を選ぶ → ブロックに分ける（spaCy の構文解析）→ 区切りで音声を止める位置（MP3 のフレーム）を音の小さいところに決め、止めた音声を音声認識で確かめる → DATA.lc の行 |
| `test/features_1208a.py` | 12/08a の点検（自分専用：タブ・パスワードを決める画面、鍵を作る（短い・ちがうパスワードでは作らない、秘密の鍵は取り出せない形で IndexedDB）、mypack.py で暗号化したテスト用の教材を入れて開く（音声はメモリだけ・localStorage に教材の文を書かない）・流す・カラオケ表示・ドライブモード、ロック・ちがうパスワード、ほかの端末（パスワードを聞く・読み込むボタン）、こわれたファイル、鍵を作り直す）。ポートは 9365 |
| `test/features_1208b.py` | 12/08b の点検（ブロック6つの練習と構文コース・頭の早押しの「読み上げの順番」と「回数」の手順（はじめの設定・セット練習から呼ぶときはこれまでどおり）、耳トレの数字の速さ・範囲、設定の箱（はじめは閉じて見出しに今の設定・開くと覚える・範囲と説明はもう一段たたむ・押すと見出しが変わる）、一覧の開閉と検索・タップで再生、会話の場面の一覧、360px で全画面・設定と一覧を開いて1文字だけの折り返しとはみ出しがない、お知らせ） |
| `test/features_1209a.py` | 12/09a の点検（自分専用に持ち主の鍵の情報と第1回の教材を入れた版：MEKEY の形と MEFILES、画面は「パスワードを入れる」、教材のファイルを読める〈大きさ・sha・GEMY0001〉、ちがうパスワードでは開かない、教材の文はページにない）。パスワードは知らないので、解いて開くところは features_1208a.py（テスト用の鍵）で試す。features_1208a.py は、テストのページで MEKEY・MEFILES を空にもどしてから試すようにした |
| `tools/mypack.py` | 自分専用（12/08a）の教材のファイル mypk-*.bin を作る道具：持ち主の公開の鍵（アプリの画面に出る「鍵の情報」GEMYKEY1:…）だけで暗号化する（パスワードは使わない）。`key`（鍵の情報を確かめる）・`build`（教材.json → 暗号化したファイルと MEFILES）・`set`（code.html の MEKEY・MEFILES を書きかえる）。教材のもとはリポジトリに入れない |
| `tools/megen.py` | 自分専用の教材のもとを作る道具（12/09〜）：文の一覧（文.json：cats・units〈id・cat・lv・en・ja・note・say・jtts〉）から、英語2つの声（音声認識で確かめる。いつもの決まり）と日本語の音声、MP3・語ごとの時刻を作り、`mypack.py build` に渡す教材.json（音声は相対パス）を書く。文.json と作業フォルダはリポジトリに入れず、持ち主の Google ドライブ「自分専用の教材のもと」に置く |
| `test/features_1207a.py` | 12/07a の点検（カラオケ表示を1語だけのもの以外のすべての英語に：語ごとの時刻の数と形・位置合わせ（○×・A → B・区切ったかたまり・強く読む語だけ・後ろから少しずつ）・全番組のボードとドライブモード・実際に流して色（セット練習・会話と台本・女性の声の例文・長めのリスニング・ドライブモード）・確認クイズの答え・360px） |
| `examples/integrate_code.py` | 見本：画面・動きだけを変えるときの組み込み方（codefile.py で書きかえたコードに、版とお知らせを入れる） |
| `examples/integrate_audio.py` | 見本：フレーズを音声つきで足すときの組み込み方 |

```bash
git clone https://github.com/oogunishou-art/English-listening-and-speaking-practice.git
cd English-listening-and-speaking-practice
python3 dev/test/smoke.py                      # いまのアプリを確かめる
python3 dev/tools/codefile.py full full.html   # ひとつのファイルの形（dev の道具・テスト用）
python3 dev/tools/codefile.py split full.html code.html   # コードだけのファイル（ここを書きかえる）
python3 dev/tools/codefile.py join code.html full.html out/full.html --appv 新しい版 --wn お知らせ.txt
python3 dev/tools/codefile.py pub out/full.html out/pub   # 公開する形（index.html・ge-*.js・version.txt・update.json）
python3 dev/test/smoke.py --index out/pub/index.html      # 新しい版を確かめる
bash dev/setup.sh                              # 音声を作るときだけ
```
