"""「くらべっこ」（似た音の2語を聞きくらべる）の音声を作るスクリプト。
使い方: KOKORO_DIR=<モデルの場所> python3 tools/pairs.py lessons/lesson-01
lesson.json の pairs（[{s, tip, a:{w,ipa,ja,pic}, b:{...}}]）から、a, b の順に1語ずつ読んだ pairs.mp3 と区切りを作る。
読み方は tts.py と同じ（ipa 欄から直接・単語の声・速さ 0.85・頭の子音の処理も同じ）。"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tts
from kokoro_onnx import Kokoro

if __name__ == "__main__":
    d = sys.argv[1]; kd = os.environ.get("KOKORO_DIR", ".")
    k = Kokoro(tts.dur_model(kd), os.path.join(kd, "voices-v1.0.bin"))
    p = os.path.join(d, "lesson.json"); L = json.load(open(p, encoding="utf-8"))
    items = []
    for pr in L["pairs"]:
        for side in ("a", "b"):
            ph = tts.ipa2kokoro(pr[side]["ipa"])
            items.append((ph if "ˈ" in ph else "ˈ" + ph, tts.VOICES["words"], 0.85))
    segs, _ = tts.build(k, items, "/tmp/pairs.wav", 1.0)
    tts.mp3("/tmp/pairs.wav", os.path.join(d, "pairs.mp3"))
    L["audio"]["pairs"] = {"file": "pairs.mp3", "label": "くらべっこ", "hidden": True, "segs": segs}
    json.dump(L, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(segs), segs[-1])
