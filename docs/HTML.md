# HTML の解説(static/index.html)

工程3で作った画面の部品の説明。

### 工程表示

```html

<ol class="steps">

  <li class="now">曲を入れる</li>

  <li>Tab譜に変換</li>

  <li>確認・修正</li>

  <li>保存</li>

</ol>

```

- `<ol>`:番号付きのリスト。中の `<li>` が1つ1つの項目で、自動で 1. 2. 3. と番号が付く

- `class="now"`:「今の工程」という目印

  - CSS がこの目印を見て、太字にする

  - 曲を送り終わると、JavaScript がこの目印を2番目に移す

### ファイルを入れる枠

```html

<label class="drop" id="drop">

  <strong>曲のファイルをここにドロップ</strong>

  <span>またはクリックして選ぶ(mp3、wav、m4a、mp4・50MBまで)</span>

  <input type="file" id="file" accept=".mp3,.wav,.m4a,.mp4">

</label>

```

| 部品 | 意味 |

| `<input type="file">` | ファイルを選ぶ部品。`accept` で選べる種類を絞る |

| `<label>` | 中の `<input>` とつながる。**枠のどこをクリックしても**ファイル選択が開くのはこのため |

| `<strong>` | 強調する文字(太字) |

| `<span>` | 特に意味のない文字のまとまり。CSS で見た目を変えるために使う |

ドラッグ&ドロップで入れられるのは、JavaScript が担当。

### 選んだ曲の確認

```html

<section id="picked" hidden>

  <p id="name"></p>

  <audio id="preview" controls></audio>

  <button id="upload">この曲を入れる</button>

</section>

```

| 部品 | 意味 |

| `<section>` | 部品をまとめる箱 |

| `hidden` | **最初は隠す**という印。ファイルを選ぶと JavaScript が外して表示する |

| `<p id="name">` | ファイル名を入れる場所。最初は空で、JavaScript が書き込む |

| `<audio controls>` | 音声プレーヤー。`controls` で再生ボタンや音量つまみが出る |

| `<button>` | ボタン |

### メッセージ

```html

<p id="message" role="status"></p>

```

- 「送信中…」「曲を入れました」やエラーを表示する場所。最初は空
