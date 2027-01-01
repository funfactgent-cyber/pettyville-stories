import json, tomllib
from storybot import writer
cfg = tomllib.load(open("settings.toml", "rb")); history = json.load(open("state/history.json"))
for score in (11, 96):
    print("=====", score, flush=True)
    try:
        s = writer.write_story(cfg, history, score=score)
        print(s["petty"], s["title"], "|", s["premise"], "|", s["question"], "|", s["case"])
        for b in s["beats"]: print(f"  {b['speaker']}: {b['text']}", b["insert"]["lines"] if b["insert"] else "")
    except Exception as e: print("FAILED", repr(e))
