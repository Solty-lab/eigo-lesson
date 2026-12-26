"""「息の流れ」デモの音声（breath.mp3）を作るスクリプト。
使い方: KOKORO_DIR=<モデルの場所> python3 tools/breath.py lessons/lesson-01
lesson.json の breath（デモのカード）の rows のうち、ipa を持つ行を順に1語ずつ読んで区切りを作る（読み方は tts.py と同じ）。
会話の中の語を使う行（line と j の範囲）は、会話の音声の単語の時刻を使うので、ここでは作らない。
音を測った結果（12月26日）：合成音声では pie・tie は、はじいてから声が出るまで約0.04秒（息だけ）、buy・die・spy は約0.01秒。
人の自然な発音では、強く読む語の頭の p・t・k はおよそ0.06〜0.08秒、b・d・g や s のあとの p・t・k は0.02秒以下とされる。
デモの絵はゆっくり見せるため、人の発音のおよその長さで描いている。"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tts
from kokoro_onnx import Kokoro

if __name__ == "__main__":
    d = sys.argv[1]; kd = os.environ.get("KOKORO_DIR", ".")
    k = Kokoro(tts.dur_model(kd), os.path.join(kd, "voices-v1.0.bin"))
    p = os.path.join(d, "lesson.json"); L = json.load(open(p, encoding="utf-8"))
    items, where = [], []
    for ci, card in enumerate(L["breath"]):
        for ri, row in enumerate(card["rows"]):
            if row.get("ipa"):
                ph = tts.ipa2kokoro(row["ipa"])
                items.append((ph if "ˈ" in ph else "ˈ" + ph, tts.VOICES["words"], 0.85)); where.append((ci, ri))
    segs, _ = tts.build(k, items, "/tmp/breath.wav", 1.0)
    tts.mp3("/tmp/breath.wav", os.path.join(d, "breath.mp3"))
    for (ci, ri), s in zip(where, segs):
        L["breath"][ci]["rows"][ri]["seg"] = len([1 for x in where[:where.index((ci, ri))]])
    L["audio"]["breath"] = {"file": "breath.mp3", "label": "息の流れ", "hidden": True, "segs": segs}
    json.dump(L, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(segs), segs[-1])
