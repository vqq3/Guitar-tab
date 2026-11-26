
# ---- 1. 必要な道具を読み込む ----
from pathlib import Path  # ファイルやフォルダの場所を扱う道具
import uuid               # 重ならない受付番号を作る道具

from fastapi import FastAPI, HTTPException, UploadFile  # サーバーを作る道具
from fastapi.staticfiles import StaticFiles             # 画面のファイルを届ける道具

# ---- 2. 設定 ----
HERE = Path(__file__).parent         # この app.py が置いてあるフォルダ
UPLOAD_DIR = HERE / "uploads"        # 曲を保存するフォルダ(app.py の隣の uploads)
UPLOAD_DIR.mkdir(exist_ok=True)      # なければ作る(あれば何もしない)

MAX_BYTES = 50 * 1024 * 1024                 # 上限 50MB(1MB = 1024 × 1024 バイト)
ALLOWED = {".mp3", ".wav", ".m4a", ".mp4"}   # 受け付ける拡張子の一覧

app = FastAPI(title="Tab譜変換アプリ")  # サーバー本体


# ---- 3. API ----

@app.post("/api/upload")
async def upload(file: UploadFile):  
    # 拡張子のチェック:"Song.MP3" → ".mp3"
    ext = Path(file.filename or "").suffix.lower()
    if ext not in ALLOWED:
        raise HTTPException(400, "mp3、wav、m4a、mp4 のファイルを選んでください。")

    # 中身を全部読み込む(await = 読み終わるまで待つ)
    data = await file.read()

    # 空っぽのチェック
    if not data:
        raise HTTPException(400, "ファイルが空です。")

    # 大きさのチェック(len = バイト数)
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "50MB以下のファイルを選んでください。")

    # 受付番号を作って、「受付番号.拡張子」という名前で保存する
    file_id = uuid.uuid4().hex                              
    (UPLOAD_DIR / f"{file_id}{ext}").write_bytes(data)

    # 画面に受付番号を返す(次の工程で「どの曲を変換するか」の目印になる)
    return {"file_id": file_id}


# ---- 4. 画面の配信 ----
# http://localhost:8000 を開いたら、static/ の中の index.html などを届ける
app.mount("/", StaticFiles(directory=HERE / "static", html=True))
