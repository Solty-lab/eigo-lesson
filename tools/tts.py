"""レッスンの音声を、ページに書いたIPAそのものから作り直すスクリプト。

使い方: python3 tools/tts.py lessons/lesson-01  (モデルの場所は環境変数 KOKORO_DIR)
- 英文をそのまま読ませると、音声合成の辞書が and→/ænd/、can→/kæn/、a/about の
  弱いə→/ɐ/ のように「強い形」で読むことがあるため、lesson.json の ipa 欄を
  Kokoro 用の発音記号に変換して読ませる（ページの表記と音が一致する）。
- 弱いə（アクセントのないə）は Kokoro の「弱いシュワ ᵊ」にする。語末のəはそのまま。
- 1行ずつ・1語ずつ合成してつなぐので、区切り(segs)は正確な時刻になる。
- 会話の各単語の読み始めの時刻（audio.normal/slow の words）も出す。モデルが内部で決める
  「各発音記号を何フレーム読むか」を取り出して計算する（ページで今読んでいる単語を光らせる用）。
  元のモデルはこの値を外に出さないので、同じモデルに出口を1つ足した kokoro-dur.onnx を作って使う
  （音声そのものは元のモデルと1サンプルも違わないことを確かめてある）。作るには pip の onnx が要る。
"""
import json, os, re, sys, subprocess, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

VOWELS = "aeiouæɑɒɔəɚɛɜɪʊʌᵊɐᵻ"
VOICES = {"ren": "af_bella", "robo": "am_michael", "mochi": "af_heart", "words": "af_bella"}

def ipa2kokoro(ipa):
    s = ipa.strip().strip("/").replace("…", "...")
    s = re.sub(r"\(zzz\.*\)", "zzzz", s)
    s = s.replace("ɜːr", "ɜː").replace("aʊər", "aʊɚ").replace("ər", "ɚ")
    s = s.replace("r", "ɹ").replace("g", "ɡ")
    s = re.sub(r"e(?![ɪ])", "ɛ", s)              # e → ɛ（eɪ はそのまま）
    # 強勢記号を母音の直前へ移す（Kokoro の学習データの書き方）
    out, pend = [], ""
    for ch in s:
        if ch in "ˈˌ":
            pend = ch; continue
        if pend and ch in VOWELS:
            out.append(pend); pend = ""
        if pend and not ch.isalpha() and ch not in "ʃʒθðŋɹɡʧʤ":
            out.append(pend); pend = ""
        out.append(ch)
    s = "".join(out)
    # アクセントのない ə → ᵊ（語末は除く）
    def weak(m):
        w = m.group(0)
        head, tail = (w[:-1], w[-1]) if w.endswith("ə") else (w, "")
        head = head.replace("ə", "ᵊ")
        if tail and not ("ˈ" in w or "ˌ" in w):   # ə / ðə のような弱い1音節語も ᵊ
            tail = "ᵊ"
        return head + tail
    s = re.sub(r"[^\s,.!?:;\"]+", weak, s)
    return s

def dur_model(kd):
    """元のモデルに「各トークンの長さ」の出口を足したコピーを作る（なければ）。"""
    out = os.path.join(kd, "kokoro-dur.onnx")
    if not os.path.exists(out):
        import onnx
        m = onnx.load(os.path.join(kd, "kokoro-v1.0.onnx"))
        m.graph.output.append(onnx.helper.make_tensor_value_info("/encoder/Clip_output_0", onnx.TensorProto.FLOAT, None))
        onnx.save(m, out)
    return out


PUNCT = set(",.!?;:…\"")

def timed(k, ph, voice, speed):
    """音声と、空白で区切った語ごとの [始め, 終わり]（秒）を返す。音声は k.create と同じもの。"""
    k.has_timings = True
    v, phs, batches = k._prepare(ph, voice, speed, "en-us", True, 0.25, 0.1)
    a, sp = k._create_batches(batches, v, speed, True)
    if len(batches) != 1 or "".join(t.phoneme for t in sp) != ph:
        return a, None
    # ライブラリの時刻は1つ後ろにずれている（無音のあとの声の出だしと比べると、
    # 語の始まりは「その前の空白」の時刻と合う）ので、1つ前の記号の時刻を使う
    words, cur = [], None
    for j, t in enumerate(sp):
        if t.phoneme == " ":
            if cur: words.append(cur)
            cur = None
        elif t.phoneme not in PUNCT:
            st = sp[j - 1].start if j else 0.0
            cur = [st, t.end] if cur is None else [cur[0], t.end]
    if cur: words.append(cur)
    return a, words


CARRIER = "sˈeɪ "   # 前に付けて後で切り取る言葉（say）


def _frames(a, sr, W=120):
    n = len(a) // W
    x = a[:n * W].reshape(n, W)
    db = 20 * np.log10(np.sqrt((x ** 2).mean(1)) + 1e-7)
    sp = np.abs(np.fft.rfft(x * np.hanning(W), axis=1)) ** 2
    fq = np.fft.rfftfreq(W, 1 / sr)
    hf = 10 * np.log10(sp[:, fq >= 3000].sum(1) + 1e-12) - 10 * np.log10(sp[:, (fq > 0) & (fq < 1000)].sum(1) + 1e-12)
    return db, hf


_SAY = {}
def _say_len(k, voice, speed, W):
    key = (voice, speed)
    if key not in _SAY:
        a, sr = k.create(CARRIER.strip(), voice=voice, speed=speed, lang="en-us", is_phonemes=True)
        db, _ = _frames(a.astype(np.float32), sr, W)
        act = np.where(db > -30)[0]
        _SAY[key] = act[-1] - act[0] + 1
    return _SAY[key]


def synth(k, ph, voice, speed):
    """1つの発話を作る。
    Kokoro は発話の最初が子音のとき、その前に「ア」のような短い声を勝手に付けたり、
    子音そのもの（fish の f など）を弱くしたりする。そこで子音で始まるときは、
    わざと前に say を付けて作り（文の途中の子音はきちんと出るため）、その後で声が 15dB 以上下がる所
    （k・t・b・d・tʃ の口を閉じる所や、f・s の始まり）より前を切り捨てる。"""
    W = 120
    body = ph.lstrip("ˈˌ")
    lead = body[:1] in "pbtdkɡfvθðszʃʒh"   # 口を閉じる音・こすれる音で始まるときだけ（tʃ dʒ も含む）
    sr = 24000
    a, wt = timed(k, (CARRIER + ph) if lead else ph, voice, speed)
    if lead and wt: wt = wt[1:]                    # say の分を除く
    a = a.astype(np.float32)
    if lead:
        db, hf = _frames(a, sr, W)
        L = _say_len(k, voice, speed, W)           # 「say」だけの長さ（フレーム数）
        on = int(np.argmax(db > -30))
        lo, hi = on + int(0.5 * L), min(len(db), on + int(1.4 * L))
        cut = None
        for i in range(lo, hi):
            pk = db[on + int(0.3 * L): i].max()
            if db[i] < pk - 15:
                cut = i; break
        if cut is None:                             # 見つからなければ say なしで作る
            a, wt = timed(k, ph, voice, speed)
            a = a.astype(np.float32); cut = 0
        else:
            cut = cut - 2                           # 子音の直前 10ms から
        synth.last_cut = cut * W / sr
        a = a[cut * W:]
        f = int(0.008 * sr); a[:f] *= np.linspace(0, 1, f)
        shift = cut * W / sr
        start = 0
    else:
        nz = np.where(np.abs(a) > 0.002)[0]
        start = max(0, nz[0] - int(0.03 * sr))
        shift = start / sr
    nz = np.where(np.abs(a) > 0.002)[0]
    out = a[start: nz[-1] + int(0.12 * sr)]
    if wt:
        dur = len(out) / sr
        wt = [[min(dur, max(0.0, x - shift)), min(dur, max(0.0, y - shift))] for x, y in wt]
        wt[0][0] = 0.0                              # 最初の語は声の出だしから
    synth.last_words = wt
    return out, sr


def build(k, items, path_wav, gap):
    # 区切りの開始は声の 0.3 秒前（無音の中）にする。iPad などで途中から再生すると
    # 出だしが少し遅れて頭が欠けることがあるため。ファイルの最初にも 0.4 秒の無音を置く。
    sr = 24000
    parts, segs, words, t = [np.zeros(int(0.4 * sr), np.float32)], [], [], 0.4
    for ph, voice, speed in items:
        synth.last_cut = None
        a, sr = synth(k, ph, voice, speed)
        wt = synth.last_words
        n = len(ph.split())
        if not wt or len(wt) != n:
            print("  !! 単語の時刻が取れない", ph[:30]); words.append(None)
        else:
            words.append([round(t + x, 2) for x, _ in wt])
        if synth.last_cut is not None:
            print("  cut %4.0fms  say=%3.0fms  %s" % (synth.last_cut * 1000, _SAY[(voice, speed)] * 5, ph[:30]))
        segs.append([round(max(0.0, t - 0.3), 2), round(t + len(a) / sr, 2)])
        parts += [a, np.zeros(int(gap * sr), np.float32)]
        t += len(a) / sr + gap
    x = np.concatenate(parts[:-1]); x = x / np.abs(x).max() * 0.89   # 音量をそろえる
    sf.write(path_wav, x, sr)
    return segs, words

def mp3(wav, out):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-ac", "1", "-ar", "24000",
                    "-c:a", "libmp3lame", "-b:a", "96k", out], check=True)

if __name__ == "__main__":
    d = sys.argv[1]; kd = os.environ.get("KOKORO_DIR", ".")
    k = Kokoro(dur_model(kd), os.path.join(kd, "voices-v1.0.bin"))
    L = json.load(open(os.path.join(d, "lesson.json")))
    lines = [(ipa2kokoro(l["ipa"]), VOICES[l["who"]]) for l in L["lines"]]
    words = [ipa2kokoro(w["ipa"]) for w in L["words"]]
    words = [w if ("ˈ" in w) else "ˈ" + w for w in words]   # 単語だけで読むときは強勢をつける
    for x in lines: print(x)
    print(words)
    tmp = "/tmp/tts.wav"
    plan = {"normal": ([(p, v, 0.95) for p, v in lines], 0.6),
            "slow":   ([(p, v, 0.72) for p, v in lines], 1.4),
            "words":  ([(p, VOICES["words"], 0.85) for p in words], 1.3)}
    for kind, (items, gap) in plan.items():
        segs, words = build(k, items, tmp, gap)
        mp3(tmp, os.path.join(d, L["audio"][kind]["file"]))
        L["audio"][kind]["segs"] = segs
        if kind == "words":
            L["audio"][kind].pop("words", None)
        else:   # 各行の、空白で区切った語ごとの読み始め（秒）。英文・IPAの語の数と同じ
            L["audio"][kind]["words"] = words
        print(kind, len(segs), segs[-1][1])
    L["tts"] = {"engine": "Kokoro (kokoro-onnx)", "voices": VOICES, "from": "ipa"}
    json.dump(L, open(os.path.join(d, "lesson.json"), "w"), ensure_ascii=False, indent=1)
