"""python bot.py make              write a new story and make the video
   python bot.py make --story F    make a video from a story file, no AI key needed
   python bot.py channels          list the accounts connected in Buffer
   python bot.py post --url URL    post the latest video"""
import argparse, json, os, shutil, sys, time, tomllib, zlib
from datetime import datetime, timezone

HISTORY, POSTED, LATEST, STATS = "state/history.json", "state/posted.json", "out/latest.json", "state/stats.json"
VIDEOS = "state/videos.json"          # what each video was made of and how it did over time


def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def save(p, x):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(x, f, indent=1, ensure_ascii=False)


def comeback(cfg, history):
    """Looks up how recent stories did, then maybe brings a favourite back. Never stops a video being made."""
    from storybot import favorites, poster
    stats, videos = load(STATS), load(VIDEOS)
    try:
        save(STATS, favorites.refresh(stats, history, load(POSTED), poster.call, log=videos))
        save(VIDEOS, videos)
    except Exception as e:
        print("Could not read the latest numbers, carrying on without them:", str(e)[:200])
    print("Viewer favourites so far:", ", ".join(favorites.ranking(stats, history)) or "not enough views yet")
    star = favorites.comeback(cfg, stats, history)
    if star:
        print("Bringing back:", star["name"])
    return star


def recipe(story, seconds=None):
    """The ingredients of a story, for working out later what the popular ones have in common."""
    from storybot.cast import PEOPLE
    told = [b for b in story["beats"] if not (b.get("outro") or b.get("court") or b.get("hint") or b.get("play"))]
    return {"hook": told[0]["text"], "premise": story["premise"], "question": story["question"], "topics": story.get("topics", []),
            "mood": story["mood"], "petty": story.get("petty"), "case": story.get("case"), "chapter": story.get("chapter"),
            "hint": story.get("clue") or story.get("small"), "returning": (story.get("returning") or {}).get("name"),
            "voices": {c["name"]: c["voice"] for c in story["cast"] if c["name"] in PEOPLE},
            "play": [story["play"]["watch"], story["play"]["talk"]] if story.get("play") else None,
            "places": sorted({b["scene"] for b in told}), "beats": len(told), "words": sum(len(b["text"].split()) for b in told),
            "dialogue": round(sum(b["speaker"] != "narrator" for b in told) / len(told), 2), "last_line": told[-1]["text"], "seconds": seconds}


def make(cfg, story_file, stills):
    from storybot import cast, hashtags, play, sound, town, video, voices, writer
    os.makedirs("out", exist_ok=True)
    history = load(HISTORY)
    place = town.load()
    if story_file:
        raw = load(story_file); tonight = {"clue": raw.get("clue"), "soon": raw.get("soon"), "small": raw.get("small"), "play": raw.get("play")}
        story = writer.clean(raw, {**cfg, "min_words": 60, "max_words": 400}, lore=raw.get("chapter") is not None)
        if raw.get("chapter") is not None:
            story["chapter"] = raw["chapter"]
    else:
        tonight, story = town.plan(os.environ.get("SLOT"), place), None
        if "chapter" in tonight:
            try:
                story = writer.chapter(cfg, tonight["chapter"])
            except (writer.StoryError, OSError) as e:
                print("Telling an ordinary story tonight instead:", str(e)[:200])
        if not story:
            star, back = comeback(cfg, history), town.returning(history, cast.PEOPLE)
            game, part, turn = play.choose(place), play.part_two(place), play.star(place)
            if turn:                                     # the answer to "who gets it next?"
                star = {"name": turn, "last": ""}; game["star"] = turn
            for mode, two in dict.fromkeys([(game["talk"], bool(part)), ("viewer" if game["talk"] in ("decide", "liar") else game["talk"], False)]):
                try:
                    story = writer.write_story(cfg, history, star, back, mode=mode, part=part if two else None)
                    break
                except writer.StoryError as e:
                    if (mode, two) == (game["talk"], False) and mode not in ("decide", "liar"):
                        raise
                    print("That format did not work out, trying a plain story:", str(e)[:200])
            if not story:
                raise writer.StoryError("no story was good enough this time")
            game["talk"] = mode
            if two:
                game.pop("star", None)
                game["part_two"] = f"Part 2: {'you chose' if part['voted'] else 'I chose'} {part['letter'].upper()}"
            tonight["play"] = {**game, **story.pop("extra", {})}
            print("Games:", game)
        if "hint" in tonight:
            tonight["clue"] = writer.write_hint(cfg, story, tonight["hint"], place)
            print("Tonight's hint:", tonight["clue"])
    print("Story:", story["title"])
    if not story_file:
        save("state/last_story.json", {**story, "clue": tonight.get("clue"), "soon": tonight.get("soon"),
                                       "small": tonight.get("small"), "play": tonight.get("play")})          # kept so any video can be rebuilt
    now = datetime.now(timezone.utc)
    sid = now.strftime("%Y%m%d-%H%M%S")
    seed = zlib.crc32(story["title"].encode())
    if tonight.get("small") and story.get("chapter") is None:
        story["small"] = tonight["small"]
        print("Hidden in the background:", story["small"])
    if tonight.get("play") and story.get("chapter") is None:
        story["play"] = dict(tonight["play"])
    town.ending(story, cfg, place, tonight.get("clue"), tonight.get("soon"), load(VIDEOS))
    tired = [n for t, v in list(load(VIDEOS).items())[-3:] if t != story["title"] for n in v.get("voices", {}).values()]
    voices.draw(story["cast"], seed, tired)
    print("Voices:", ", ".join(f"{c['name']}: {c['voice']}" for c in story["cast"]))
    speech, beats = sound.narrate(story, cfg)
    want = cfg.get("min_seconds", 0)
    if beats[-1]["end"] < want and not (story_file and stills):   # a touch slower rather than a few seconds short
        pace = max(.88, cfg["voice_speed"] * (beats[-1]["end"] - 6) / (want - 6) * .97)
        speech, beats = sound.narrate(story, {**cfg, "voice_speed": pace})
    sound.mix(speech, beats, story["mood"], cfg["music_volume"], seed, "out/audio.wav")
    frames = int(beats[-1]["end"] * video.FPS)
    film = video.Film(story, beats, sound.loudness(speech, video.FPS, frames), cfg, seed)
    print(f"Length: {beats[-1]['end']:.0f} seconds")
    if stills:
        for i, b in enumerate(beats):
            video.still(film, (b["start"] + b["speech_end"]) / 2 if i else 1.0, f"out/still-{i:02}.png")
        video.still(film, beats[-1]["end"] - .3, "out/still-99.png")
        return
    path = f"out/{sid}.mp4"
    t = time.time()
    video.render(film, "out/audio.wav", path)
    print(f"Rendered in {time.time() - t:.0f} seconds: {path}")
    save(LATEST, {"id": sid, "file": path, "title": story["title"], "seconds": beats[-1]["end"], "caption":
                  "\n\n".join(x for x in [story["caption"], story["question"], cfg["disclosure"]] if x),
                  "tags": {app: hashtags.tags(story, app, seed) for app in cfg["platforms"]}})
    if story_file in (None, "state/last_story.json") and story["title"] not in [h["title"] for h in history]:
        history.append({"date": now.strftime("%Y-%m-%d"), "title": story["title"], "premise": story["premise"],
                        "cast": [c["name"] for c in story["cast"] if c["name"] not in town.SPECIAL]})
        save(HISTORY, history)
        videos = load(VIDEOS)
        videos.setdefault(story["title"], {}).update(slot=os.environ.get("SLOT", ""), **recipe(story, round(beats[-1]["end"])))
        save(VIDEOS, videos)
        save(town.STATE, town.advance(place, story))
    shutil.rmtree("site", ignore_errors=True); shutil.copytree("web", "site")
    shutil.copy(path, f"site/{sid}.mp4")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["make", "channels", "post"])
    ap.add_argument("--story"); ap.add_argument("--stills", action="store_true"); ap.add_argument("--url")
    a = ap.parse_args()
    with open("settings.toml", "rb") as f:
        cfg = tomllib.load(f)
    if a.command == "make":
        return make(cfg, a.story, a.stills)
    from storybot import poster
    if a.command == "channels":
        found = {ch["service"].lower() for ch in poster.channels()}
        for p in cfg["platforms"]:
            if p == "youtube":
                from storybot import youtube
                print("youtube:", youtube.check() if youtube.ready() else "keys not set up yet")
                continue
            print(f"{p}: {'connected' if p in found else 'NOT CONNECTED in Buffer'}")
        return
    if not a.url:
        sys.exit("post needs --url, the public address of the site folder")
    latest, posted = load(LATEST), load(POSTED)
    try:
        failed = poster.post_all(cfg, latest, a.url.rstrip("/") + f"/{latest['id']}.mp4", posted)
    finally:
        save(POSTED, dict(list(posted.items())[-200:]))
        if posted.get(latest["title"]):
            from storybot import clock
            clock.mark(os.environ.get("SLOT", ""))       # this posting time is taken care of
    if failed:
        sys.exit("Some posts failed:\n" + "\n".join(failed))


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        if type(e).__name__ in ("StoryError", "PostError"):
            sys.exit(str(e))
        raise
