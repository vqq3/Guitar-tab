
// id で部品を探す短い名前。$("upload") → id="upload" のボタン
const $ = (id) => document.getElementById(id);

// 選んだ曲を覚えておく入れ物(最初は空)
let file = null;

// メッセージを表示する。エラーのときは赤い文字にする
function show(text, isError = false) {
  $("message").textContent = text;
  $("message").className = isError ? "error" : "";
}

// ファイルを選んだとき:形式と大きさを確かめて、試聴できるようにする
function choose(f) {
  if (!/\.(mp3|wav|m4a|mp4)$/i.test(f.name)) return show("mp3、wav、m4a、mp4 のファイルを選んでください。", true);
  if (f.size > 50 * 1024 * 1024) return show("50MB以下のファイルを選んでください。", true);

  file = f;
  $("name").textContent = f.name;                 // ファイル名を表示
  $("preview").src = URL.createObjectURL(f);      // 試聴できるようにする
  $("upload").disabled = false;                   // 「この曲を入れる」を押せるようにする
  $("picked").hidden = false;                     // 確認欄を表示する
  show("");
}

// クリックでファイルが選ばれたとき
$("file").addEventListener("change", (e) => e.target.files[0] && choose(e.target.files[0]));

// ドラッグ&ドロップ
const drop = $("drop");
drop.addEventListener("dragover", (e) => { e.preventDefault(); drop.classList.add("over"); });  // 枠の上に来た
drop.addEventListener("dragleave", () => drop.classList.remove("over"));                        // 枠の外に出た
drop.addEventListener("drop", (e) => {                                                          // 枠の上で放した
  e.preventDefault();
  drop.classList.remove("over");
  if (e.dataTransfer.files[0]) choose(e.dataTransfer.files[0]);
});

// 「この曲を入れる」:サーバーの /api/upload に送る
$("upload").addEventListener("click", async () => {
  $("upload").disabled = true;   // 二重に送らないように、押せなくする
  show("送信中…");

  const form = new FormData();
  form.append("file", file);     // "file" という名前で曲を入れる(app.py の file と同じ名前)
  try {
    const res = await fetch("/api/upload", { method: "POST", body: form });
    const body = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(body.detail);    // 失敗したら、サーバーの説明をエラーにする

    sessionStorage.setItem("tabapp:file_id", body.file_id);  // 受付番号を覚える(次の工程で使う)
    document.querySelector(".steps .now").className = "done";          // 工程表示を進める
    document.querySelector(".steps li:nth-child(2)").className = "now";
    show("曲を入れました。次はTab譜への変換です。");
  } catch (err) {
    show(err.message || "送信できませんでした。サーバーが起動しているか確認してください。", true);
    $("upload").disabled = false;
  }
});
