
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


## フレット割り当て(tab.py)

「いつ・どの高さの音が鳴ったか」から、「何弦の何フレットで弾くか」を決めて、文字のTab譜にした。

AI は使わない、普通の計算だけの部分。

```

音符のリスト [(0.00秒, 48), (0.02秒, 52), …]

   ↓ group_chords  … 0.07秒以内に鳴った音を和音にまとめる

和音のリスト

   ↓ fingerings    … 和音ごとに弾き方の候補を全部作る

   ↓ assign_frets  … 曲全体で、いちばん楽な組み合わせを選ぶ

[{"time": 0, "notes": [{"string": 5, "fret": 3}, …]}, …]

   ↓ to_text

e|-0-3-0-1-|  …

```
### 音の高さの表し方

- MIDI ノート番号:60 = 真ん中のド。1増えると半音上がる

- ギターの開放弦(6弦→1弦):40・45・50・55・59・64

- フレット = 出したい音 − 開放弦の音(例:5弦で48の音 → 48 − 45 = 3フレット)

- カポを付けると、開放弦の音がカポの数だけ上がる
### いちばん楽な弾き方の選び方

1. **候補を作る**:低い音ほど太い弦に置くと決めると、候補は「6本の弦から何本選ぶか」だけになる(多くても20通り)

2. **点数を付ける**(低いほど楽)

   - 形の点数:押さえる幅が広いほど、フレットが高いほど高い。4フレットより広い形は100点(ほぼ選ばない)

   - 移動の点数:前の形から左手が何フレット動くか。開放弦だけなら0

3. **曲全体で合計がいちばん低い道筋を選ぶ**(動的計画法):

   1つずつ進みながら「この候補で終わるなら、ここまでの最小の合計はいくつか」と「その1つ前はどれだったか」を覚える。

   最後に、合計がいちばん低い終わり方から逆にたどる。

   - 1つずつその場でいちばん楽なものを選ぶ方法だと、あとで大きく手が飛ぶことがある。全体で見るのでそれを防げる
### 出てきた Python の書き方

#### リストと組(タプル)

  
```python

chords = []                          # 空のリスト

chords.append({"time": 0, …})        # 最後に1つ足す

chords[-1]                           # 最後の1つ(-1 は後ろから1番目)

pitches[:-1]                         # 最後の1つを除いた残り

(0.02, 52)                           # 組(タプル):変えない値のまとまり

```

#### リストを一気に作る:リスト内包表記

```python

pressed = [f for _, f in fingering if f > 0]

```

- 「fingering から1つずつ取り出し、f が0より大きいものだけ集めたリスト」

- `for` と `if` を1行で書ける形。`_` は「使わない値」という意味の名前

#### 辞書

```python

{"time": 0.0, "pitches": {48, 52}}

chord["pitches"]                      # 名前で中身を取り出す

frets.get(i + 1, "-")                 # なければ "-" を使う

```
#### 2つのリストを組にする:zip

```python

zip([48, 52], [1, 2])   # → (48, 1), (52, 2)

```

#### いちばん小さいものを選ぶ:min と key

```python

best = min(range(len(prev_options)), key=lambda j: costs[j] + …)

```

- `min(候補, key=比べ方)`:比べ方で計算した値がいちばん小さい候補を返す

- `lambda j: …`:その場で使う短い関数(JavaScript の `(j) => …` と同じ)
#### 何もない:None

```python

return min(pressed) if pressed else None

```

- `None`:「値がない」という意味(JavaScript の `null` と同じ)

- `A if 条件 else B`:条件が正しければ A、違えば B(JavaScript の `条件 ? A : B`)

#### 組み合わせを全部作る:combinations

```python

from itertools import combinations

combinations(range(6), 2)   # → (0,1), (0,2), …, (4,5) の15通り

```
#### 直接動かしたときだけ実行する:if __name__ == "__main__"

```python

if __name__ == "__main__":

    print(to_text(assign_frets(notes)))

```

- `python tab.py` で直接動かしたときだけ、中身が動く

- 工程6で app.py から `import tab` で読み込んだときは動かない
### 確認のコマンド

```powershell

.venv\Scripts\python tab.py

```

C → G → Am → F のTab譜が出れば成功。


```

e|-0-3-0-1-|

B|-1-0-1-1-|

G|-0-0-2-2-|

D|-2-0-2-3-|

A|-3-2-0-3-|

E|---3---1-|

```


## AI で音を聞き取る(tab.py)


普通の曲(歌・ドラムなどが入った音源)から、ギターの音符を取り出せるようにした。


```

曲のファイル

   ↓ separate_guitar  … Demucs(AI)でギターの音だけを取り出す

ギターだけの音(guitar.wav)

   ↓ detect_notes     … Basic Pitch(AI)で「いつ・どの高さ」を聞き取る

音符のリスト [(0.03秒, 48), …]

   ↓ assign_frets → to_text(工程4で作ったもの)

文字のTab譜

```

convert() がこの順番に呼ぶ。
### 使った AI  

| AI | 何をする | 作った会社・人 |

| Demucs(htdemucs_6s) | 曲を 歌・ドラム・ベース・ピアノ・ギター・その他 に分ける | Meta |

| Basic Pitch | 音声から、音の高さと鳴り始めの時刻を聞き取る。和音も取れる | Spotify |

### 出てきた Python の書き方

#### ほかのプログラムを動かす:subprocess

```python

subprocess.run([sys.executable, "-m", "demucs", "-n", "htdemucs_6s", …], check=True, capture_output=True)

```

- コマンドの1つ1つの言葉をリストにして渡すと、そのコマンドを動かしてくれる

- `sys.executable`:今動いている Python(.venv の Python)の場所。同じ環境の Demucs を使うため

- `check=True`:失敗したらエラーにする

- `capture_output=True`:途中経過の表示を画面に出さない  

#### 使うときだけ読み込む import

```python

def detect_notes(wav_path):

    from basic_pitch.inference import predict

```

- import はふつうファイルの最初に書くが、Basic Pitch は読み込みに数秒かかる

- 関数の中に書くと、その関数を使うときにだけ読み込まれる(`python tab.py` だけのときは速いまま)

#### 受け取らない値を捨てる:_ と *_

```python

for start, _end, pitch, *_ in note_events

```

- note_events の1つ1つは (開始秒, 終了秒, 高さ, 強さ, …) の組

- `_end`:受け取るけど使わない

- `*_`:残りを全部まとめて受け取って捨てる

#### 数の種類を直す:float() と int()

- `float(…)`:小数に、`int(…)`:整数に直す

- AI(numpy)が返す数は特別な形なので、普通の数に直しておく。直さないと工程6で画面に送るときにエラーになる

#### 関数を値として渡す:progress=print

```python

def convert(audio_path, work_dir, progress=print):

    progress("ギターの音を取り出しています")

```

- 関数そのもの(`print`)を入れ物に入れて渡せる

- 何も指定しなければ print で画面に出る。工程6ではサーバーが別の関数を渡して、進み具合を覚えるのに使う

#### コマンドに書いたファイル名を受け取る:sys.argv

```python

if len(sys.argv) > 1:

    convert(sys.argv[1], …)

```

- `python tab.py 曲.mp3` と打つと、`sys.argv` は `["tab.py", "曲.mp3"]` になる

- `sys.argv[1]` が曲のファイル名

#### 使い終わったら自動で消える一時フォルダ:with

```python

with tempfile.TemporaryDirectory() as work_dir:

    …

```

- `with` の中で作業フォルダを使い、`with` を抜けると自動でフォルダごと消える

- Demucs が作る wav ファイル(数十MB)が残らないようにするため

### 確認のコマンド

```powershell

.venv\Scripts\python tab.py 曲のファイル.mp3

```

- 「ギターの音を取り出しています → 音を聞き取っています → フレットを決めています」と出て、最後にTab譜が出れば成功

- 初回は AI のモデルのダウンロードがあるので、少し長くかかる

- CPU で動かすので、3〜4分の曲だと5〜10分ほどかかる。最初は30秒〜1分くらいの短い曲がおすすめ