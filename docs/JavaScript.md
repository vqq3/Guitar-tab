# JavaScript (static/app.js)

工程3で作った画面の動きの説明。
## 全体の流れ

```

① ファイルを選ぶ(クリック or ドラッグ&ドロップ)

      ↓ choose() で形式と大きさをチェック

      ↓ OK なら、ファイル名と試聴プレーヤーを表示

② 「この曲を入れる」を押す

      ↓ /api/upload に曲を送る(工程2で作った API)

      ↓ 受付番号(file_id)が返ってくる

③ 受付番号を覚えて、工程表示を「Tab譜に変換」に進める

```
## 最初の準備

```js

const $ = (id) => document.getElementById(id);

let file = null;

```

- `$`:**id で部品を探す**ための短い名前の関数

  - `$("upload")` と書くと、HTML の `id="upload"` のボタンが手に入る

  - 毎回 `document.getElementById("upload")` と長く書かなくて済む

- `file`:選んだ曲を覚えておく入れ物。最初は空(`null`)

## メッセージを表示する:show()

```js

function show(text, isError = false) {

  $("message").textContent = text;

  $("message").className = isError ? "error" : "";

}

```

- `#message` に文字を書き込む

- エラーのときは `class="error"` を付ける → CSS が**赤い文字**にする

- `isError = false`:指定がなければ「エラーではない」

- `条件 ? A : B`:条件が正しければ A、違えば B

## ① ファイルを選んだとき:choose()

```js

function choose(f) {

  if (!/\.(mp3|wav|m4a|mp4)$/i.test(f.name)) return show("mp3、wav、m4a、mp4 のファイルを選んでください。", true);

  if (f.size > 50 * 1024 * 1024) return show("50MB以下のファイルを選んでください。", true);

  

  file = f;

  $("name").textContent = f.name;

  $("preview").src = URL.createObjectURL(f);

  $("upload").disabled = false;

  $("picked").hidden = false;

  show("");

}

```

1. **形式のチェック**

   - `/\.(mp3|wav|m4a|mp4)$/i` は「名前の最後が .mp3 か .wav か .m4a か .mp4」という条件(正規表現)

   - `i`:大文字・小文字を区別しない(`SONG.MP3` も OK)

   - `!` は「〜でない」。違ったらエラーを出して、そこで終わる(`return`)

2. **大きさのチェック**:`f.size` はバイト数。`50 * 1024 * 1024` = 50MB

3. 合格したら `file` に覚える

4. ファイル名を画面に書く

5. `URL.createObjectURL(f)`:パソコンの中のファイルを、ブラウザで再生できる仮のアドレスにする → `<audio>` に渡すと試聴できる

6. 「この曲を入れる」を押せるようにして、隠れていた `#picked` を表示する

### クリックで選んだとき

```js

$("file").addEventListener("change", (e) => e.target.files[0] && choose(e.target.files[0]));

```

- `addEventListener("change", …)`:「**ファイルが選ばれたら** … を実行する」という予約

- `e.target.files[0]`:選ばれたファイルの1つめ

- `A && B`:A があれば B を実行する(ファイルが選ばれていなければ何もしない)

### ドラッグ&ドロップ

```js

const drop = $("drop");

drop.addEventListener("dragover", (e) => { e.preventDefault(); drop.classList.add("over"); });

drop.addEventListener("dragleave", () => drop.classList.remove("over"));

drop.addEventListener("drop", (e) => {

  e.preventDefault();

  drop.classList.remove("over");

  if (e.dataTransfer.files[0]) choose(e.dataTransfer.files[0]);

});

``` 

| できごと | すること |

| `dragover`(ファイルが枠の上に来た) | `over` の印を付ける → CSS が枠を光らせる |

| `dragleave`(枠の外に出た) | `over` の印を外す |

| `drop`(枠の上で放した) | 印を外して、ファイルを `choose()` に渡す |


- `e.preventDefault()`:ブラウザのいつもの動き(ファイルを開いてしまう)を止める

- `classList.add` / `remove`:class の印を付ける / 外す
## ② サーバーに送る

```js

$("upload").addEventListener("click", async () => {

  $("upload").disabled = true;

  show("送信中…");

  

  const form = new FormData();

  form.append("file", file);

  try {

    const res = await fetch("/api/upload", { method: "POST", body: form });

    const body = await res.json().catch(() => ({}));

    if (!res.ok) throw new Error(body.detail);

  

    sessionStorage.setItem("tabapp:file_id", body.file_id);

    document.querySelector(".steps .now").className = "done";

    document.querySelector(".steps li:nth-child(2)").className = "now";

    show("曲を入れました。次はTab譜への変換です。");

  } catch (err) {

    show(err.message || "送信できませんでした。サーバーが起動しているか確認してください。", true);

    $("upload").disabled = false;

  }

});

```

1. **ボタンを押せなくする**:二重に送らないため

2. **送る準備**

   - `FormData`:ファイルを送るための入れ物

   - `"file"` という名前で曲を入れる。この名前は `app.py` の `upload(file: UploadFile)` の `file` と**同じでないといけない**

3. **送る**

   - `fetch("/api/upload", { method: "POST", body: form })`:サーバーの API を呼ぶ

   - `await`:サーバーの返事が来るまで待つ。`await` を使う関数には `async` を付ける

4. **返事を読む**

   - `res.json()`:返事を読み取る。成功なら `{"file_id": "…"}`、失敗なら `{"detail": "エラーの説明"}`

   - `res.ok`:成功したかどうか。失敗なら `throw` でエラーにして、`catch` へ飛ぶ

5. **成功したら**

   - `sessionStorage`:タブが開いている間だけ、ちょっとした情報を覚えておける場所。受付番号をここに覚えて、次の工程(変換)で使う

   - 工程表示を進める(下で説明)

   - 「曲を入れました」と表示する

6. **失敗したら**(`catch`)

   - サーバーからの説明(例:「ファイルが空です。」)を赤い文字で出す

   - 説明がない場合(サーバーが止まっているなど)は「送信できませんでした。…」を出す

   - ボタンをまた押せるように戻す

### 工程表示を進める

```js

document.querySelector(".steps .now").className = "done";

document.querySelector(".steps li:nth-child(2)").className = "now";

```

- `querySelector`:CSS と同じ書き方で部品を探す

- 今の工程(`now`)を「終わった(`done`)」にする

- 2番目の項目(`nth-child(2)`)を「今(`now`)」にする
## app.py とのつながり

```

app.js                                    app.py

form.append("file", file)  ──送る──→  upload(file: UploadFile)

                                         チェックして保存

body.file_id               ←─返す──  return {"file_id": file_id}

body.detail(エラー時)     ←─返す──  raise HTTPException(400, "…")

```