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
     segs は無音検出で作れる（`ffmpeg -af silencedetect=noise=-40dB:d=0.25`、行の間の長い無音で区切る）。
   - `lines`: `{who, en, ipa, ja}` / `words`: `{w, ipa, seg}` / `points`, `notes`: `{t, d}` / `caveats`: 文字列の配列。
   - 文章項目: `title, subtitle, intro, ipaNote, wordsTitle, wordsNote, notesTitle, notesLead`。
3. `lessons/lessons.json` の `lessons` に `{id, no, title, subtitle, date, path, tags}` を1件足す。
4. 同じ artifact に publish_files で再公開（mode は patch のまま。新しいファイルと lessons.json だけ送ればよい）。

lesson-01 は `/home/user/tools/build_l1.py`（作業用、残らない）で JSON を作った。区切り秒はスクリプトで出し直せる。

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

- `segs.py` 無音検出で行・単語の区切り秒を出す / `build_l1.py` lesson-01 のJSONを作る / `icon.py` アイコン / `build_offline.py` 1ファイル版
- GitHub: Solty-lab/eigo-lesson（2026-12-13 作成、非公開）。公開して Pages を main / (root) にすると https://solty-lab.github.io/eigo-lesson/ になる見込み。
- レッスンを足したら、この置き場にも同じファイルを入れる（claude.ai のページとどちらも更新）。
