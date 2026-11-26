# CSS の解説(static/style.css)

### 部品の指定のしかた(セレクタ)


| 書き方 | 意味 | このアプリでの例 |

| `.steps` | `class="steps"` の部品 | 工程表示 |

| `#picked` | `id="picked"` の部品 | 選んだ曲の確認欄 |

| `.steps .now` | `.steps` の**中にある** `.now` | 工程表示の中の、今の工程 |

| `button:disabled` | 押せない状態のボタン | 送信中の「この曲を入れる」 |

| `.drop.over` | `drop` と `over` の**両方**の印を持つ部品 | ファイルが上に来ている枠 |

| `#message.error` | `id="message"` で `class="error"` も持つ部品 | エラーのときのメッセージ |
## 色に名前を付ける(CSS変数)

```css

:root {

  --bg: #eef1f4;        /* ページの背景 */

  --surface: #fff;      /* 箱の背景 */

  --ink: #18202b;       /* ふつうの文字 */

  --muted: #5b6675;     /* うすい文字 */

  --line: #a7b0bc;      /* 線 */

  --accent: #8a5a12;    /* ブロンズ弦の色 */

  --accent-ink: #fff;   /* ボタンの上の文字 */

  --danger: #b3261e;    /* エラーの赤 */

}

```

- `--名前: 色;` で、色に名前を付けておける

- 使うときは `var(--accent)` のように書く

- 色を変えたいときは、ここの1か所を直すだけで、アプリ全体の色が変わる

- `#8a5a12` は色の番号(赤・緑・青の強さを16進数で表したもの)

## ダークモード

```css

@media (prefers-color-scheme: dark) {

  :root {

    --bg: #12171e;

    --ink: #e8edf2;

    --accent: #d9a54a;

    …

    color-scheme: dark;

  }

}

```

- `@media (prefers-color-scheme: dark)`:パソコンやスマホが**ダークモードの設定のときだけ**使われる部分

- 色の名前の中身を、暗い背景・明るい文字に入れかえている

- 部品ごとにダークモード用の色を書かなくて済むのは、色を名前で使っているから

- `color-scheme: dark`:ファイル選択ボタンや試聴プレーヤーなど、ブラウザが用意する部品も暗くする
## ページ全体

```css

body {

  margin: 0;

  background: var(--bg);

  color: var(--ink);

  font-family: "Zen Kaku Gothic New", "Yu Gothic", "Meiryo", sans-serif;

  line-height: 1.7;

}

  

main { max-width: 720px; margin: 0 auto; padding: 48px 16px; }

```

| 書き方 | 意味 |

| `font-family` | 文字の形。左から順に試し、使えなければ次を使う | 

## 見出しと工程表示

```css

h1 { font-size: clamp(2rem, 6vw, 3rem); font-weight: 900; line-height: 1.25; margin: 0 0 16px; }

  

.steps { display: flex; flex-wrap: wrap; gap: 4px 20px; padding-left: 1.2em; color: var(--muted); }

.steps .now { color: var(--ink); font-weight: 700; }

.steps .done { color: var(--accent); }

```

- `clamp(2rem, 6vw, 3rem)`:画面の幅に合わせて文字の大きさを変える。小さくても `2rem`、大きくても `3rem`

  - `rem`:基本の文字の大きさの何倍か

  - `vw`:画面の幅の何%か

- `font-weight: 900`:いちばん太い文字

- `display: flex`:中の部品を**横に並べる**

- `flex-wrap: wrap`:入りきらなければ次の行に折り返す(スマホ対策)

- `gap`:並べた部品の間のすき間

- 工程表示はふつう**うすい文字**、**今の工程**(`now`)は濃い太字、**終わった工程**(`done`)はブロンズ色

## ファイルを入れる枠(Tab譜の6本線)

```css

.drop {

  display: block;

  padding: 32px 24px;

  border-radius: 6px;

  cursor: pointer;

  background:

    repeating-linear-gradient(transparent 0 15px, var(--line) 15px 16px) 0 16px / 100% 96px no-repeat,

    var(--surface);

}

```

- `border-radius: 6px`:角を少し丸くする

- `cursor: pointer`:マウスを乗せると指の形になる(クリックできると分かる)

- `background` の1行目が、**Tab譜の6本の弦の線**を描く部分

  - `repeating-linear-gradient(…)`:「15ピクセル透明 → 1ピクセル線の色」をくり返し描く

  - `0 16px`:上から16ピクセルの位置から描き始める

  - `100% 96px`:横幅いっぱい、高さ96ピクセル分(16ピクセル × 6本)

  - `no-repeat`:その範囲だけに描く

- 2行目の `var(--surface)` が、線の後ろの背景色

```css

.drop strong, .drop span { display: table; background: var(--surface); padding: 0 6px; }

.drop strong { font-size: 1.25rem; }

.drop span { color: var(--muted); }

.drop input { margin-top: 12px; }

.drop.over, .drop:focus-within { outline: 3px solid var(--accent); }

```

- 文字の後ろだけ背景色で塗って、**線が文字に重ならない**ようにしている

- `display: table`:文字の長さぶんの幅になる

- `,`(カンマ)でつなぐと、両方の部品に同じ見た目を付けられる

- `.drop.over`:ファイルを枠の上に持ってきたとき(JavaScript が `over` を付ける)

- `.drop:focus-within`:キーボードで枠を選んでいるとき

- どちらも、ブロンズ色の太い枠線(`outline`)で知らせる

  

## 選んだ曲の確認欄

```css

#picked { margin-top: 24px; padding: 20px; background: var(--surface); border-radius: 6px; }

#name { margin: 0 0 8px; font-weight: 700; word-break: break-all; }

audio { width: 100%; }

```

- 角の丸いカードの形にする

- `word-break: break-all`:長いファイル名でも、はみ出さずに途中で折り返す

- 試聴プレーヤーは横幅いっぱい
## ボタン
```css

button {

  font: inherit;

  font-weight: 700;

  margin-top: 12px;

  padding: 10px 24px;

  border: 0;

  border-radius: 999px;

  background: var(--accent);

  color: var(--accent-ink);

  cursor: pointer;

}

button:disabled { opacity: 0.5; cursor: default; }

```

- `font: inherit`:ボタンの文字もページと同じフォントにする(ボタンはふつう別のフォントになるため)

- `border: 0`:ブラウザが最初から付ける枠線を消す

- `border-radius: 999px`:とても大きく丸めて、**両端が丸いボタン**にする

- `:disabled`(押せないとき):半透明にして、押せないことが分かるようにする

## エラーのメッセージ

```css

#message.error { color: var(--danger); font-weight: 700; }

```

JavaScript がエラーのときに `class="error"` を付けると、メッセージが**赤い太字**になります。