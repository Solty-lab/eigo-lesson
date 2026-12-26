# 親子の英会話レッスン（サイトの元ファイル）

公開ページ: claude.ai の artifact として公開（アドレスは下の「公開先」）。
このフォルダが元ファイル。ページを直すときはここを直して、同じ artifact に publish_files で再公開する（アドレスが変わらないように slug と base_version を渡す）。

## 構成

```
site/
  index.html                  本棚（目次）とレッスン画面。中身はすべて JSON から描く
  lessons/lessons.json        レッスンの一覧（本棚に並ぶ順は no の小さい順）
  lessons/lesson-01/
    lesson.json               会話・IPA・単語・発音ポイントなど
    dialogue_normal.mp3       ふつうの速さ
    dialogue_slow.mp3         ゆっくり
    words_48.mp3              単語リスト
```

URL の `#lesson-01` で各レッスンを直接開ける（`#` だけなら本棚）。

## レッスンの足し方

1. `lessons/lesson-02/` を作り、mp3 と `lesson.json` を置く。
   - mp3 は固定ビットレート（例: `ffmpeg -i in.mp3 -codec:a libmp3lame -b:a 96k out.mp3`）にすると、1行ずつ再生の頭出しがずれにくい。
2. `lesson.json` は lesson-01 と同じ形。使わない項目は省いてよい（その欄は表示されない）。
   - `characters`: `{key, en, ja, desc}`。`lines[].who` に key を入れる。
   - `audio`: `{normal|slow|words: {file, label, segs:[[開始秒,終了秒],...]}}`。
     `normal` / `slow` の segs は `lines` と同じ数、`words` の segs は `words` と同じ数にする。
     音声は `tools/tts.py`（下）で作ると segs も自動で入る。外で作った音声なら無音検出で作れる（`tools/segs.py`）。
   - `lines`: `{who, en, ipa, ja}` / `words`: `{w, ipa, seg}` / `points`, `notes`: `{t, d}` / `caveats`: 文字列の配列。
   - 文章項目: `title, subtitle, intro, ipaNote, wordsTitle, wordsNote, notesTitle, notesLead`。
3. `lessons/lessons.json` の `lessons` に `{id, no, title, subtitle, date, path, tags}` を1件足す。
4. 同じ artifact に publish_files で再公開（mode は patch のまま。新しいファイルと lessons.json だけ送ればよい）。

lesson-01 は最初 `tools/build_l1.py` で JSON を作ったが、その後 `tools/tts.py` で音声と区切りを作り直し、注意書きも直したので、今は lesson.json が正本（build_l1.py を流し直すと古い区切りと注意書きに戻るので使わない）。

## 公開先

- artifact slug: 81232bba-764f-4d42-90db-b6da8f94b081
- URL: https://claude.ai/artifact/GwtopVRxJreihNeU9G9t9N

## アカウントなしで使う形（2026-12-13 追加）

- `offline/英会話レッスン.html`: 全レッスン・音声・アイコンを1ファイルに入れたもの。`python3 -I tools/build_offline.py` で作り直す（レッスンを足したら毎回作り直す）。
  中身は普通のHTMLとして書いてあるので、スクリプトが動かない所でも読める。スクリプトが動けば画面切り替えと1行ずつ再生が使える。
  音声は48kbpsモノラルに落として埋め込み（レッスン1つで約2.5MB）。
- アイコン: `icon-1024/512/192/180.png`（`tools/icon.py` で描き直せる）。`index.html` に apple-touch-icon と `manifest.json` を設定済み。
  ただし claude.ai の artifact はclaude.aiのページの中で表示されるので、Safariの「ホーム画面に追加」で使われるのはclaude.ai側のアイコンになるはず（未確認）。
  自前のアイコンを効かせるには、site/ をそのまま自分のアドレス（例: GitHub Pages）に置く必要がある。

## tools/

- `tts.py` lesson.json の **ipa 欄から直接** 音声3本（ふつう・ゆっくり・単語）と segs を作る。
  `KOKORO_DIR=<モデルの場所> python3 tools/tts.py lessons/lesson-XX`。モデル（kokoro-v1.0.onnx / voices-v1.0.bin）は kokoro-onnx の GitHub リリースにある。
  英文をそのまま読ませると about の ə が [ɐ]、and・can が [æn(d)]・[kæn] と強く読まれるため、IPAから読ませている（12月13日に lesson-01 を作り直し）。
  アクセントのない ə は Kokoro の弱いシュワ「ᵊ」にしている。
  Kokoro は発話の最初の子音（b・k・d・tʃ・f など）の前に短い余計な声を付けるので、前に say を付けて作り、子音の直前で切り取っている。
  区切りの開始は声の 0.3 秒前（iPad で途中から再生したときに頭が欠けないように）。声：レン af_bella、ロボ am_michael、モチ af_heart、単語 af_bella。
- 表示：会話の英文・発音記号・日本語訳は最初ぼかしてあり、触った所だけはっきり見える（もう一度触るとぼける）。名前を触るとその行の3つをまとめて切りかえ。単語はぼかさない。ボタンは使わない（12月13日の希望）。開き直すとまたぼかした状態から始まる。
- 今読んでいる所を光らせる（12月14日の希望「podcastのように」）：上の再生ボタンで通して聞くと、今の行が青く、今の単語が黄色く光り、
  その行が画面の中ほどに来るように自動で送る。指で画面を動かすと8秒は送らず、下のバーの「今の場所へ」でもどる。
  バーには一時停止・何行目か・✕（やめる）がある。1行ずつ再生（▶）のときはその行の単語だけ光る。単語48語の音声では単語カードが光る。
  単語の時刻は tts.py が `audio.normal/slow.words`（各行の、空白で区切った語ごとの読み始め、秒）に書く。
  元のモデルはこの値を出さないので、出口を1つ足したコピー kokoro-dur.onnx を tts.py が自動で作る（pip の onnx が要る）。音は元と同じ。
  ライブラリの返す時刻は1記号ぶん遅れていたので、1つ前の記号（空白）の時刻を語の始まりにしている（図で声の出だしと比べて決めた）。
  英文と発音記号は、空白で区切った語の数が同じである必要がある（違うと tts.py が「!! 単語の時刻が取れない」と出す）。
  この部分のコードは index.html の `/*FOLLOW*/` と `/*/FOLLOW*/` の間にあり、build_offline.py もそこを読み込んで1ファイル版に入れる。
- れんしゅう（12月25日「継続的に改善を進めよ」を受けて追加）：会話の上の「まねっこ」で、1行鳴らすごとに、まねして言う時間
  （その行の長さ×1.2＋1秒、黄色い線が縮む）をとる。「〇〇役」で、その役のセリフは鳴らさず「あなたの番」にして言う時間（×1.3＋1.2秒）をとる。
  速さは1行ずつ再生の「ふつう・ゆっくり」に合わせる。下のバーで一時停止・やめる。同じボタンをもう一度押してもやめる。行には data-who が要る。
  コードは同じ `/*FOLLOW*/` の中（pr で始まる関数）。各版は prAudio・prData・prKind・prBefore だけを用意する。
- 感覚でつかむ工夫（12月25日「感覚的に捉える工夫を施すこと」）：
  - リズム：会話の英文と発音記号で、強勢（ˈ）のある語を大きく、ない語を小さく薄く表示（ぼかしたままでも形で分かる）。
  - くらべっこ：lesson.json の pairs（似た音の2語・絵文字・説明）。音声は `tools/pairs.py` で pairs.mp3 を作る（audio.pairs は hidden で再生バーに出さない）。
    絵を触るとその語、「？」でどちらかが流れ、次に触った絵で答え合わせ（ちがうと選んだ語→正しい語の順に鳴る）。
  - 音のかたち：`tools/ipa_chart.py` が lesson.json の symbols（記号・なかま・説明・口の形 m・色 c・例 ex）と pairs の印を作る。
    口の絵は前から見た口の目安（ページの mouthSVG が m から描く）。子音には「声／息」の印。例は単語カード優先、無ければ会話の中の単語（会話音声の単語の時刻で鳴らす）。
  - 使い方の説明・発音のポイント・メモ・正確さは、たたんで（details）おく。
  - 「会話をぜんぶ聞く」の大きなボタン1つ（はやさはふつう・ゆっくり）。再生バー3本は「使い方・メモ・再生バー」の中へ。単語の上に「48語を順に聞く」。
  - 音のかたちは、口の形でなく「のど・舌（w は唇）のどこに・どんな感覚で」と「息の量・吐き方」が中心（12月25日の希望）。
    横から見た口の絵（sideSVG、舌の形は TG の5点）で、意識する所を青い丸、声をオレンジのギザギザ、息の量を点線の太さで示す。
    唇をはっきり動かすのは w だけとして描く（p b m は軽く閉じる、f v は下くちびるがふれるだけ）。r は舌の奥（根もと）をのどへ寄せる形（bunched）。
- `segs.py` 無音検出で行・単語の区切り秒を出す / `build_l1.py` lesson-01 のJSONを作る / `icon.py` アイコン / `build_offline.py` 1ファイル版
  - 息の流れ（12月26日「息が先がイメージできない…息の流れが視覚的に分かるデモンストレーション」）：lesson.json の breath（カード→行→ph=[種類,ミリ秒]）。
    種類は hold 止める・burst パッ・air 息だけ（声を遅らせる）・voice 声・flow 息を流す・vflow 声と息。のど→口→外の図（PIPE）を約9倍ゆっくり動かしてから、本当の速さの音（breath.mp3 か会話の単語の時刻）。
    音声は `tools/breath.py` で作る。合成音声の測定：pie・tie 約0.04秒、buy・die・spy 約0.01秒（人はおよそ0.06〜0.08秒と0.02秒以下）。
  - 12月26日夕「喉、舌、息のところが分かりずらい…息、声の図解はほとんどわからない…それぞれの違いがほとんどわからない」を受けて作り直し：
    - 息の流れの絵は横顔。口の前のティッシュがゆれる＝息、のどに当てた手がブルブル＝声（家でそのまま試せる形）。PIPE という名前のまま。
    - 音のかたちは1つの大きな口の絵（.stage）。音のボタン（.symc）を押すと、舌が今の形からその音の形へ動き、1つ前の舌は点線で残る。
      母音は舌のいちばん高い所を点の地図で示し、二重母音は舌がすべる（ipa_chart.py の SIDE2 → sv.t2/j2）。説明は「くわしく」の中。
  - 会話の中での出し方の印（12月25日の希望：リンキング・消える音・吐き続ける息・遅らせる息）：`tools/connected.py` が lines[].cs を発音記号から作る。
    英文の上に ‿（つなぐ）・薄い字（止めるだけ）・緑の波線（軽い「ラ」）・ʰ（息が先、声はあと）・∨（息つぎ。そこまでは吐き続ける）。行の上に凡例 csNote。
- GitHub: Solty-lab/eigo-lesson（2026-12-13 作成、非公開）。公開して Pages を main / (root) にすると https://solty-lab.github.io/eigo-lesson/ になる見込み。
- レッスンを足したら、この置き場にも同じファイルを入れる（claude.ai のページとどちらも更新）。
