# Studio Chronos 公式サイト（試作）

静的なサイト。組み立てに必要なのはNode.jsだけで、追加のパッケージは使わない。

```
studio/
├─ content.mjs        文章と作品のデータ。ふだん直すのはここだけ
├─ build.mjs          content.mjs から全ページを書き出す
├─ src/site.css       見た目と動き
├─ src/site.js        背景動画の切り替え、見えない時の停止
├─ media/             絵・動画・ロゴ
├─ next/              次のトップの試作: 指で回せる3Dの時計（今の版はそのまま残してある）
├─ blender/           Blenderの場面（Pythonで書いてあり、画面なしで書き出せる）
├─ index.html  games/  play/  about/    書き出されたページ（手で直さない）
└─ docs/              設計と、評価を頼む時の説明文
```

## 作品を増やす
1. `content.mjs` の `games` に1つ書き足す（遊べるなら `status:'live'`、構想だけなら `status:'idea'`）
2. 絵を `media/` に置く（横 `名前.webp`、縦 `名前-tall.webp`）
3. `node build.mjs`

一覧、詳細ページ、「あそぶ」、フッターに出る。トップに大きく出るのは、最初の `live` と最初の `idea`。`idea` には「あそぶ」ボタンが付かない。

## 絵を作り直す
```
pip install bpy==5.2.6        # Python 3.13
python blender/chronos.py out wide 1920 1080 72 0 0    # 静止画
python blender/chronos.py out wide 1152 648 20 0 23    # つなぎ目のない動画の24枚
python blender/corridor.py out 1600 900 48             # 廊下
```

## 俺格との関係
`studio/` の外には何も書かない。俺格へは `../`（リポジトリの一番上）へのリンクだけでつながっている。記録や設定には触らない。

## 指で回せる時計（`next/`）
追加の部品なしのWebGL2。`clock.js` が時計そのもの（形、光、霧、水、触り心地、音）、`page.js` がページの操作と測定、`index.html` が見比べるページ。
大きい輪の角度ひとつで全部が動く。一周で一日。赤い針だけは動かない。遅いスマホでは、なめらかさを優先して細かさを自動で下げる。
なめらかさは実機でしか分からない。ページの「12秒で測る」で測って、結果を残す。
