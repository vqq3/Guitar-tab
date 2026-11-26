
Pythonで書いてもらった部分で分からない部分をAIに解説してもらい、それをまとめるメモ

## 曲を受け取るサーバー(app.py)

### やったこと

画面から送られた曲を受け取り、チェックして `uploads/` に保存し、受付番号を返す API を作った。

```

拡張子は OK? ──NG──→ 400 で断る

   ↓OK

中身を読む

   ↓

空っぽ? ──はい──→ 400 で断る

   ↓

50MB 超え? ──はい──→ 413 で断る

   ↓

受付番号を作って保存 → 受付番号を返す

```

  

### 出てきた Python の書き方
#### 道具を読み込む:import

```python

from pathlib import Path

import uuid

from fastapi import FastAPI, HTTPException, UploadFile

```

  

- 使いたい道具は、ファイルの最初で読み込む

- `import uuid`:道具箱ごと読み込む → `uuid.uuid4()` のように「箱の名前.道具」で使う

- `from fastapi import FastAPI`:箱の中から道具だけ取り出す → `FastAPI()` とそのまま使える

#### 文字の中に値を入れる:f文字列

  

```python

f"{file_id}{ext}"   # → "3f2a9c...e1.mp3"

```

  

- 先頭に `f` を付けると、`{ }` の中に入れ物の中身を差し込める
#### ファイルの場所:Path

```python

HERE = Path(__file__).parent      # この app.py があるフォルダ

UPLOAD_DIR = HERE / "uploads"     # その中の uploads フォルダ

UPLOAD_DIR.mkdir(exist_ok=True)   # なければ作る

Path("Song.MP3").suffix.lower()   # → ".mp3"(拡張子を小文字で)

```

- `/` でフォルダ名をつなぐと、場所を組み立てられる

- `.suffix`:拡張子、`.lower()`:小文字にする

- `.write_bytes(data)`:そのファイルに中身を書き込んで保存する

#### エラーで止める:raise


```python

raise HTTPException(400, "ファイルが空です。")

```

- `raise`:そこで処理をやめて、エラーを返す

- `HTTPException(番号, 説明)`:画面に返すエラー。番号の意味は次のとおり

  - `200`:成功(何もしなければこれ)

  - `400`:送られてきたものがおかしい

  - `413`:大きすぎる

#### 時間のかかる処理を待つ:async と await

```python

async def upload(file: UploadFile):

    data = await file.read()

```

- `await`:「終わるまで待つ」。ファイルの受け取りは時間がかかることがあるため

- `await` を使う関数には `async` を付ける
#### API にする:@app.post

```python

app = FastAPI()

  

@app.post("/api/upload")

async def upload(...):

```


- `app = FastAPI()`:サーバー本体を作る

- `@app.post("住所")`:「この住所に送られてきたら、すぐ下の関数を動かす」という印

 - `post`:送る(登録する)お願い。`get` なら「ちょうだい」のお願い

#### 受付番号:uuid

```python

file_id = uuid.uuid4().hex   # → "3f2a9c41b0e84d0f9a1c7e2b5d6f81e1"

```

- ランダムで、ほぼ絶対に重ならない番号を作る

- 元のファイル名を使わない理由:同じ名前の上書きを防ぐ、`../` などの悪い名前で別の場所に保存されるのを防ぐ
### 受付番号を使う理由


「曲を送る」と「変換する」が別々のお願いなので、変換のときに「どの曲か」を伝える目印が必要。

変換は数分かかるので、「先に受け取って番号を渡し、あとで番号で指定してもらう」形にしている(病院の受付番号と同じ)。
### 起動と確認のコマンド

```powershell

.venv\Scripts\python -m uvicorn app:app --reload

```

- ブラウザで http://localhost:8000/docs を開くと、API を試せる画面が出る

- 止めるときは `Ctrl + C`


## 画面の配信(app.py に追加した部分・工程3)

### やったこと

ブラウザで http://localhost:8000 を開いたときに、`static/` の画面(index.html など)を届けるようにした。

```python
from fastapi.staticfiles import StaticFiles   # 画面のファイルを届ける道具

# (API の下に書く)
app.mount("/", StaticFiles(directory=HERE / "static", html=True))
```

### 出てきた書き方

- `app.mount("/", …)`:「`/` から始まる住所は、この担当に任せる」という意味
- `StaticFiles(directory=…)`:フォルダの中のファイルを、そのままブラウザに届ける担当
  - `directory=HERE / "static"`:app.py の隣の static フォルダ
  - `html=True`:住所が `/` だけのときは `index.html` を届ける
- `名前=値` の書き方(キーワード引数):関数に「どの値が何なのか」を名前で伝える

### API より後に書く理由

`/` は**すべての住所**の始まりなので、先に書くと `/api/upload` まで画面の担当に取られてしまう。
FastAPI は上から順に担当を探すので、API を先、画面を最後に書く。

### 確認のコマンド

```powershell
.venv\Scripts\python -m uvicorn app:app --reload
```

- ブラウザで http://localhost:8000 を開くと、画面が出る
