"""レッスンの音声を、ページに書いたIPAそのものから作り直すスクリプト。

使い方: python3 tools/tts.py lessons/lesson-01  (モデルの場所は環境変数 KOKORO_DIR)
- 英文をそのまま読ませると、音声合成の辞書が and→/ænd/、can→/kæn/、a/about の
  弱いə→/ɐ/ のように「強い形」で読むことがあるため、lesson.json の ipa 欄を
  Kokoro 用の発音記号に変換して読ませる（ページの表記と音が一致する）。
- 弱いə（アクセントのないə）は Kokoro の「弱いシュワ ᵊ」にする。語末のəはそのまま。
- 1行ずつ・1語ずつ合成してつなぐので、区切り(segs)は正確な時刻になる。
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

def synth(k, ph, voice, speed):
    a, sr = k.create(ph, voice=voice, speed=speed, lang="en-us", is_phonemes=True)
    a = a.astype(np.float32)
    # 前後の無音を切る
    nz = np.where(np.abs(a) > 0.01)[0]
    a = a[max(0, nz[0] - int(0.03 * sr)): nz[-1] + int(0.08 * sr)]
    return a, sr

def build(k, items, path_wav, gap):
    parts, segs, t, sr = [], [], 0.0, 24000
    for ph, voice, speed in items:
        a, sr = synth(k, ph, voice, speed)
        segs.append([round(t, 2), round(t + len(a) / sr, 2)])
        parts += [a, np.zeros(int(gap * sr), np.float32)]
        t += len(a) / sr + gap
    x = np.concatenate(parts[:-1]); x = x / np.abs(x).max() * 0.89   # 音量をそろえる
    sf.write(path_wav, x, sr)
    return segs

def mp3(wav, out):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-ac", "1", "-ar", "24000",
                    "-c:a", "libmp3lame", "-b:a", "96k", out], check=True)

if __name__ == "__main__":
    d = sys.argv[1]; kd = os.environ.get("KOKORO_DIR", ".")
    k = Kokoro(os.path.join(kd, "kokoro-v1.0.onnx"), os.path.join(kd, "voices-v1.0.bin"))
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
        segs = build(k, items, tmp, gap)
        mp3(tmp, os.path.join(d, L["audio"][kind]["file"]))
        L["audio"][kind]["segs"] = segs
        print(kind, len(segs), segs[-1][1])
    L["tts"] = {"engine": "Kokoro (kokoro-onnx)", "voices": VOICES, "from": "ipa"}
    json.dump(L, open(os.path.join(d, "lesson.json"), "w"), ensure_ascii=False, indent=1)
