"""曲の音源をTab譜に変える処理

流れ(convert がこの順に呼ぶ):
  1. separate_guitar … Demucs(AI)で曲からギターの音だけを取り出す(工程5)
  2. detect_notes    … Basic Pitch(AI)で「いつ・どの高さの音が鳴ったか」を調べる(工程5)
  3. assign_frets    … 何弦の何フレットで弾くかを決める(工程4)
  4. to_text         … 文字のTab譜にする(工程4)

音の高さは MIDI ノート番号で表す(60 = 真ん中のド。1増えると半音上がる)。
弦の番号はTab譜と同じで、1弦 = いちばん細い高いE、6弦 = いちばん太い低いE。
"""

from itertools import combinations  # 「6本から何本選ぶか」の組み合わせを全部作る道具
from pathlib import Path            # ファイルやフォルダの場所を扱う道具
import subprocess                   # ほかのプログラム(Demucs)を動かす道具
import sys                          # 今動いている Python の情報を使う道具

# ---- 設定 ----
# レギュラーチューニングの開放弦の高さ(6弦 → 1弦の順)
STANDARD = [40, 45, 50, 55, 59, 64]  # E2 A2 D3 G3 B3 E4
MAX_FRET = 20     # 使うフレットの上限
MAX_SPAN = 4      # 押さえるフレットの幅の上限(人差し指〜小指)
CHORD_GAP = 0.07  # この秒数以内に鳴り始めた音は同時(和音)とみなす


# ---- 1. 同時に鳴った音を、和音としてまとめる ----
def group_chords(notes):
    """[(開始秒, 高さ), ...] を、和音ごとのまとまりにする。

    例:[(0.00, 48), (0.02, 52), (1.0, 55)]
      → [{"time": 0.00, "pitches": {48, 52}}, {"time": 1.0, "pitches": {55}}]
    """
    chords = []
    for start, pitch in sorted(notes):  # 時間の順に1つずつ見る
        # 1つ前の和音から CHORD_GAP 秒以内なら、同じ和音に入れる
        if chords and start - chords[-1]["time"] <= CHORD_GAP:
            chords[-1]["pitches"].add(pitch)
        else:
            chords.append({"time": start, "pitches": {pitch}})  # 新しい和音を始める
    return chords


# ---- 2. 1つの和音の、弾き方の候補をすべて作る ----
def fingerings(pitches, tuning=STANDARD, capo=0):
    """低い音ほど太い弦に置く、という決まりで候補を作る。

    返り値:[[(弦の位置, フレット), ...], ...]
    弦の位置は 0〜5 で、0 = 6弦(いちばん太い弦)。
    """
    pitches = sorted(pitches)  # 低い音から順に並べる
    result = []
    # 6本の弦から、音の数だけ弦を選ぶ(順番は太い弦から)
    for strings in combinations(range(len(tuning)), len(pitches)):
        # それぞれの音を、選んだ弦で出すには何フレットか
        frets = [p - (tuning[s] + capo) for p, s in zip(pitches, strings)]
        # どのフレットも 0〜20 なら、弾ける候補として残す
        if all(0 <= f <= MAX_FRET for f in frets):
            result.append(list(zip(strings, frets)))
    return result


# ---- 3. 弾きにくさを点数にする(点数が低いほど楽) ----
def _position(fingering):
    """左手の位置 = 押さえるフレットのいちばん低いところ。開放弦だけなら None。"""
    pressed = [f for _, f in fingering if f > 0]
    return min(pressed) if pressed else None


def _hand_cost(fingering):
    """その形そのものの弾きにくさ。幅が広い・フレットが高いほど高い点。"""
    pressed = [f for _, f in fingering if f > 0]  # 押さえるフレットだけ(0 = 開放弦は除く)
    if not pressed:
        return 0  # 開放弦だけなら楽
    span = max(pressed) - min(pressed)
    if span > MAX_SPAN:
        return 100  # 指が届かない形は、ほぼ選ばれないように大きな点
    return span * 0.5 + min(pressed) * 0.1


def _move_cost(a, b):
    """前の形 a から次の形 b へ、左手が何フレット動くか。"""
    pa, pb = _position(a), _position(b)
    if pa is None or pb is None:
        return 0  # 開放弦だけなら手は動かさなくていい
    return abs(pa - pb)


def _playable(pitches, tuning, capo):
    """弾ける候補が見つかるまで、出せない音や多すぎる音を減らしていく。"""
    low, high = tuning[0] + capo, tuning[-1] + capo + MAX_FRET  # ギターで出せる音の範囲
    pitches = sorted(p for p in pitches if low <= p <= high)[: len(tuning)]  # 範囲外は捨て、6音まで
    while pitches:
        options = fingerings(pitches, tuning, capo)
        if options:
            return options
        pitches = pitches[:-1]  # 見つからなければ、いちばん高い音をあきらめる
    return []


# ---- 4. 曲全体で、いちばん楽な弾き方を選ぶ ----
def assign_frets(notes, tuning=STANDARD, capo=0):
    """音符のリストに、弦とフレットを割り当てる。

    notes:[(開始秒, 高さ), ...]
    返り値:[{"time": 秒, "notes": [{"string": 1〜6, "fret": n}, ...]}, ...]

    動的計画法(Viterbi):和音を1つずつ進みながら、
    「この候補で終わるなら、ここまでの最小の点数はいくつか」を覚えていく。
    最後にいちばん点数の低い終わり方から、逆にたどって道筋を決める。
    """
    # 和音ごとに、弾き方の候補を作る
    steps = []
    for chord in group_chords(notes):
        options = _playable(chord["pitches"], tuning, capo)
        if options:
            steps.append((chord["time"], options))
    if not steps:
        return []

    # 最初の和音:形の点数だけ
    costs = [_hand_cost(f) for f in steps[0][1]]
    back = []  # 「1つ前はどの候補だったか」の記録
    for i in range(1, len(steps)):
        prev_options = steps[i - 1][1]
        new_costs, pointers = [], []
        for f in steps[i][1]:
            # 1つ前のどの候補から来ると、合計がいちばん小さいか
            best = min(range(len(prev_options)),
                       key=lambda j: costs[j] + _move_cost(prev_options[j], f))
            new_costs.append(costs[best] + _move_cost(prev_options[best], f) + _hand_cost(f))
            pointers.append(best)
        costs = new_costs
        back.append(pointers)

    # いちばん点数の低い終わり方から、さかのぼって道筋を決める
    choice = min(range(len(costs)), key=lambda j: costs[j])
    path = [choice]
    for pointers in reversed(back):
        choice = pointers[choice]
        path.append(choice)
    path.reverse()

    # 弦の位置(0〜5)を、Tab譜の弦の番号(6〜1)に直して返す
    n = len(tuning)
    return [
        {"time": time, "notes": [{"string": n - s, "fret": f} for s, f in options[k]]}
        for (time, options), k in zip(steps, path)
    ]


# ---- 5. 文字のTab譜にする ----
def to_text(events, per_line=16):
    """割り当て結果を文字のTab譜にする。1和音 = 1列で、per_line 列ごとに折り返す。"""
    names = ["e", "B", "G", "D", "A", "E"]  # 1弦〜6弦の名前
    blocks = []
    for k in range(0, len(events), per_line):
        lines = [[] for _ in range(6)]  # 6本の弦の行
        for event in events[k:k + per_line]:
            frets = {n["string"]: str(n["fret"]) for n in event["notes"]}  # {弦: "フレット"}
            width = max(len(f) for f in frets.values())  # 2けたのフレットに幅をそろえる
            for i in range(6):
                lines[i].append(frets.get(i + 1, "-").ljust(width, "-"))  # 鳴らさない弦は "-"
        blocks.append("\n".join(f"{names[i]}|-" + "-".join(lines[i]) + "-|" for i in range(6)))
    return "\n\n".join(blocks)


# ---- 6. 曲からギターの音だけを取り出す(AI:Demucs) ----
def separate_guitar(audio_path, work_dir):
    """Demucs の6パートモデルで、曲を歌・ドラム・ベース・ピアノ・ギター・その他に分け、
    ギターの音だけを wav ファイルにする。返り値はその wav ファイルの場所。

    Demucs は「コマンド」として動かす(python -m demucs …)。
    コマンドの中身:
      -n htdemucs_6s         … ギターも分けられる6パートのモデルを使う
      --two-stems guitar     … 「ギター」と「ギター以外」の2つだけ保存する
      -o 作業フォルダ         … 結果を保存する場所
    """
    audio_path, work_dir = Path(audio_path), Path(work_dir)
    subprocess.run(
        [sys.executable, "-m", "demucs", "-n", "htdemucs_6s", "--two-stems", "guitar",
         "-o", str(work_dir), str(audio_path)],
        check=True,           # 失敗したらエラーにする
        capture_output=True,  # Demucs の途中経過の表示は画面に出さない
    )
    # Demucs は「作業フォルダ/モデル名/曲の名前/guitar.wav」に保存する
    return work_dir / "htdemucs_6s" / audio_path.stem / "guitar.wav"


# ---- 7. 音を聞き取る(AI:Basic Pitch) ----
def detect_notes(wav_path):
    """Basic Pitch で音符を調べ、[(開始秒, 高さ), ...] を返す。"""
    from basic_pitch.inference import predict  # 読み込みに時間がかかるので、使うときだけ読み込む

    _, _, note_events = predict(
        str(wav_path),
        minimum_frequency=75,    # ギターでいちばん低い音(6弦開放・約82Hz)より少し下
        maximum_frequency=1400,  # 1弦20フレット付近より少し上
    )
    # note_events の1つ1つは (開始秒, 終了秒, 高さ, 強さ, …)。開始秒と高さだけ使う
    # float() と int() で普通の数に直す(AI が返す特別な数のままだと、あとで画面に送れない)
    return sorted((float(start), int(pitch)) for start, _end, pitch, *_ in note_events)


# ---- 8. 全部をつなぐ ----
def convert(audio_path, work_dir, progress=print):
    """曲の音源からTab譜を作る。

    progress:今の工程の名前を知らせる先。最初は print(画面に表示)。
              工程6では、サーバーが進み具合を覚えるための関数を渡す。
    """
    progress("ギターの音を取り出しています")
    guitar = separate_guitar(audio_path, work_dir)
    progress("音を聞き取っています")
    notes = detect_notes(guitar)
    progress("フレットを決めています")
    events = assign_frets(notes)
    return {"events": events, "text": to_text(events)}


# ---- 動作確認用 ----
# python tab.py           → C → G → Am → F のTab譜(フレット割り当てだけの確認。AI は使わない)
# python tab.py 曲.mp3    → その曲を変換してTab譜を表示(AI を使う)
if __name__ == "__main__":
    if len(sys.argv) > 1:  # コマンドに曲のファイルが書かれていたら
        import tempfile
        # 作業用の一時フォルダを作る(終わったら自動で消える)
        with tempfile.TemporaryDirectory() as work_dir:
            print(convert(sys.argv[1], work_dir)["text"])
    else:
        chords = [
            [48, 52, 55, 60, 64],      # C
            [43, 47, 50, 55, 59, 67],  # G
            [45, 52, 57, 60, 64],      # Am
            [41, 48, 53, 57, 60, 65],  # F
        ]
        notes = [(i, p) for i, chord in enumerate(chords) for p in chord]  # 1秒ごとに1つの和音
        print(to_text(assign_frets(notes)))
