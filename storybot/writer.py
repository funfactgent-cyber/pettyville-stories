"""Writes one original story as JSON: pitch ideas, write the best one, then edit it critically."""
import json, os, re, time, urllib.error, urllib.request
from difflib import SequenceMatcher
from . import options as O, town
from .cast import PEOPLE, draw_names
from .hashtags import TOPICS, topics

API = "https://generativelanguage.googleapis.com/v1beta/models/{}:generateContent"


class StoryError(Exception):
    pass


def ask(prompt, models, temperature=1.0):
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise StoryError("GEMINI_API_KEY is missing. Add it as a repository secret (see README).")
    body = json.dumps({"contents": [{"role": "user", "parts": [{"text": prompt}]}],
                       "generationConfig": {"temperature": temperature,
                                            "responseMimeType": "application/json"}}).encode()
    last = None
    for model in models:
        for attempt in range(4):
            req = urllib.request.Request(API.format(model), body,
                                         {"Content-Type": "application/json", "x-goog-api-key": key})
            try:
                with urllib.request.urlopen(req, timeout=180) as r:
                    data = json.load(r)
                parts = data["candidates"][0]["content"]["parts"]
                text = "".join(p.get("text", "") for p in parts if not p.get("thought"))
                return json.loads(re.sub(r"^```(json)?|```$", "", text.strip()))
            except urllib.error.HTTPError as e:
                last = f"{model}: HTTP {e.code} {e.read()[:200].decode(errors='replace')}"
                if e.code in (429, 500, 503):
                    time.sleep(20 * (attempt + 1))
                    continue
                break                       # retired model or bad key: try the next model
            except (KeyError, IndexError, ValueError, OSError) as e:
                last = f"{model}: {e!r}"
                time.sleep(5)
    raise StoryError(f"The story writer could not get an answer. Last problem: {last}")


def _menu():
    return f"""Allowed values:
scene: {O.SCENES}
time: {O.TIMES}
emotion: {O.EMOTIONS}
insert kind: {O.INSERTS}
mood: {O.MOODS}
topics: {list(TOPICS)}"""


SHAPE = """{
 "title": "under 45 characters, first person, the way you would tell a friend, instantly clear",
 "premise": "one sentence summary",
 "mood": "...",
 "question": "makes viewers pick a side in this exact story, under 40 characters",
 "caption": "one funny sentence for the post, no hashtags",
 "topics": ["the 1 or 2 that best describe what the story is about"],
 "petty": "a whole number 20 to 99, how petty the payback was, honest and varied",
 "hint": "only if asked for below, otherwise null",
 "case": "a funny 2 to 5 word name for this story as a court case, such as the singing fish or the birthday cones",
 "cast": [{"id":"me","name":"a name from the people list"},{"id":"boss","name":"another name from the list"}],
 "beats": [{"speaker":"narrator or a cast id","text":"...","scene":"...","time":"...",
            "on_screen":["me","boss"],"emotions":{"me":"smug","boss":"angry"},
            "impact":false,
            "insert":null}]
}
insert, when used, is {"kind":"phone","from":"Name","lines":["short text","short text"]}
or {"kind":"note","heading":"...","lines":["...","..."]}."""


def write_story(cfg, history, star=None, back=None, secret=""):
    recent = "\n".join(f"- {h['title']}: {h.get('premise', '')}" for h in history[-150:]) or "(none yet)"
    models = cfg["gemini_models"]
    star = star or back
    names = draw_names(history, star=star and star["name"])
    people = "\n".join(f"- {n}: {PEOPLE[n]['trait']}" + (" (older)" if PEOPLE[n]["age"] == "older" else "") for n in names)
    met = {n: h["title"] for h in history[-60:] for n in h.get("cast", [])}
    known = [f'{n} was in "{met[n]}"' for n in names if n in met]
    people += f"\n{town.PLACES}\nThey are neighbours in one town and know each other. Already seen by viewers: {'; '.join(known) or 'nobody yet'}."
    if star:
        people += (f"\n{star['name']} is making a comeback and must be a main character. "
                   f"Last seen in {star['last'] or 'an earlier story'}. Tell a brand new story with a different situation and "
                   "payback. At most one short nod to the past, and it must make sense to someone who never saw it.")
    ideas = ask(f"""You are head writer for a short animated comedy-drama channel.
House style: {cfg['style']}
Already used, do not repeat these premises, settings, jobs, twists or structures:
{recent}

Tonight's people, picked at random (use only these):
{people}

Pitch 6 very different story ideas, each starring 2 to 4 of those people. Let their personalities drive the plot. Each needs a concrete, unusual specific detail and a payoff
planted early that the viewer will not see coming. No real people, brands, or retold internet posts.
Everyone scrolling must get the setup in two seconds and instantly pick a side. The payoff must be
simple enough to explain in one sentence. Reject ideas that need background knowledge.
Most ideas should split the audience: the payback is clever, but the other person has a real point too,
so half the viewers say "deserved it" and half say "too far". Nobody is purely evil or purely innocent.
Judge them honestly and pick the funniest, most relatable one with a payoff people do not expect.
Return JSON: {{"ideas":[{{"premise":"...","twist":"...","side_a":"why the narrator was right","side_b":"why it went too far","score":1-10}}],"best":index}}""", models, 1.2)
    best = ideas["ideas"][int(ideas.get("best", 0)) % len(ideas["ideas"])]

    base = f"""House style: {cfg['style']}
Idea: {json.dumps(best)}
People you may cast (use these exact names, 2 to 4 of them, one of them is "me"):
{people}
Give each a clear role in the story, such as roommate, boss or neighbor. Never comment on anyone's looks or background.
Write it as a vertical video script in this JSON shape:
{SHAPE}
{_menu()}
Rules:
- {cfg['min_words']} to {cfg['max_words']} spoken words in total, 14 to 21 beats, each beat under 22 words.
- Title and hook must be about people and a grudge, not a place, object, law or date.
- The first beat is the hook, 16 words at most, and it opens on the payback, not the background. Say what the
  narrator did or how badly it went, and leave out how. Good: "My boss stole my pastries. So I hid a trap in the
  frosting." Bad: "Victor had been taking credit for my baking." Beat two then goes back to the start.
- Give the other person one honest line that makes viewers wonder if they had a point.
- "me" is the narrator and must be in the cast. Use speaker "narrator" for voice-over, "me" when
  that character talks out loud in the scene. 2 to 4 cast members.
- Tell a third to a half of it through actual dialogue. Short, natural, spoken sentences.
- Use 3 or more different scenes, and never more than 5 beats in a row in the same one.
- on_screen has 1 to 3 people. A speaking character must be on screen.
- Use 1 to 3 inserts, only where reading it is part of the joke. Lines under 40 characters, max 4.
- impact is true for only the 1 or 2 biggest shocks.
- The last line is the punchline. Never explain it, never add a moral.
- The payback never involves stealing, damaging or draining property, tampering with cars, food, drink or
  medicine, fuel, fire, chemicals, spying in private places, or getting an innocent person hurt or fired.
  The narrator wins with wit, patience, rules or the other person's own words. A script that breaks this is unsafe.
- It is fiction: never claim it really happened. No slurs, sex, self-harm, weapons, violence,
  medical claims, politics, religion jokes, real people or real companies.
{secret}"""
    draft = ask("You write sharp, funny short-form scripts.\n" + base, models, 1.0)

    problem = ""
    for _ in range(4):
        final = ask(f"""You are a ruthless script editor. Improve this script and return the full corrected
JSON in the same shape, plus "quality", "hook" (would a stranger stop scrolling
in two seconds?) and "debate" (would the comments argue?), each 1-10 and honest, and "unsafe" (true if it breaks a content rule).
Cut filler, sharpen jokes, make the setup for the twist visible early, fix logic holes.
{('Must fix: ' + problem) if problem else ''}
{base}
SCRIPT: {json.dumps(draft)}""", models, 0.7)
        strangers = [c.get("name") for c in final.get("cast", []) if c.get("name") not in names] if isinstance(final, dict) else []
        if strangers:
            problem, draft = f"{strangers} are not on the people list; use only {names}", final
            continue
        try:
            story = clean(final, cfg, history)
        except StoryError as e:
            problem, draft = str(e), final
            continue
        if final.get("unsafe") is True:
            problem, draft = "it breaks a content rule, rewrite the offending part", final
            continue
        weak = [(k, fix) for k, least, fix in (
            ("quality", 7, "make it funnier and less predictable"),
            ("hook", 7, "open on the payback in 16 words or fewer, with something concrete and surprising"),
            ("debate", 6, "give the other person a fair point so viewers disagree about who was right"))
            if float(final.get(k) or 0) < least]
        if len(story["beats"][0]["text"].split()) > 20:
            weak.append(("hook", "the first beat is too long, keep it to 16 words"))
        if star and star["name"] not in [c["name"] for c in story["cast"]]:
            weak.append(("cast", f"{star['name']} must be in the cast"))
        if not story["petty"] or not story["case"]:
            weak.append(("petty or case", "fill in both the petty number and the court case name"))
        if weak:
            problem, draft = "; ".join(f"{k} is too weak: {fix}" for k, fix in weak), final
            continue
        if star and star.get("title"):
            story["returning"] = {"name": star["name"], "title": star["title"]}
        return story
    raise StoryError(f"No story was good enough this time, so this video was skipped. Last issue: {problem}")


BLOCKED = re.compile(r"\b(siphon\w*|poison\w*|laxative\w*|arson|suicid\w*|kill(ed|ing)?|murder\w*|rape\w*|gun|shoot\w*|nazi\w*|porn\w*|true story)\b", re.I)


def pick(value, allowed, default):
    value = str(value or "").strip().lower().replace(" ", "_")
    return value if value in allowed else default


def write_chapter(cfg, n, history):
    """One full episode of the town's secret. The first is written by hand; the rest follow the outline in town.py."""
    title, outline = town.CHAPTERS[n]
    path = f"stories/chapter-{n + 1}.json"
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return {**clean(json.load(f), {**cfg, "min_words": 60, "max_words": 260}, lore=True), "chapter": n}
    who = "\n".join(f"- {x['name']}" for x in town.SPECIAL.values() if x["name"] != "Judge Crumb") + "\n" + "\n".join(f"- {x}: {p['trait']}" for x, p in PEOPLE.items())
    told = "\n".join(f"{k + 1}. {t}" for k, (t, _) in enumerate(town.CHAPTERS[:n]))
    base = f"""{town.CANON}
Chapters viewers have already seen:
{told}
Write chapter {n + 1}, "{title}": {outline}
Everything it reveals must come from that outline. Do not give away later parts of the secret.
Cast, 2 to 4 people by exact name; one has id "me" and narrates (Dottie unless the outline says otherwise):
{who}
Return one vertical video script in this JSON shape:
{SHAPE}
A beat may also have "monster": "murk", "tock", "hush" or "all" (it looms behind the people), "hint": true (only its shadow and
eyes), "empty": true (nobody on screen), "coat": true with empty (the man in the yellow raincoat).
{_menu().replace(str(O.SCENES), str(O.LORE_SCENES))}
Rules:
- 165 to 215 spoken words, 16 to 21 beats, each under 22 words. Mood is tense.
- The first beat is a hook of 16 words at most that makes sense to someone who never saw the channel.
- Spooky campfire tone with a few dry jokes. Suspense, never gore. Pip is never hurt, frightened for long, or described
  suffering; nobody dies; no weapons, no violence, no human kidnapper, nothing that resembles a real missing child case.
- At least a third is spoken dialogue. The last line is a chilling or moving turn that makes people want the next chapter.
- All names, monsters and places are original. Never mention monsters from games, films or the internet."""
    draft, problem = ask("You write eerie, warm, original short-form mysteries.\n" + base, cfg["gemini_models"], 1.0), ""
    for _ in range(4):
        final = ask(f"""You are a ruthless script editor. Return the full improved JSON in the same shape, plus "quality" 1-10, honest,
and "unsafe" (true if it breaks a rule). {('Must fix: ' + problem) if problem else ''}
{base}
SCRIPT: {json.dumps(draft)}""", cfg["gemini_models"], .7)
        draft = final
        try:
            story = clean(final, {**cfg, "min_words": 150, "max_words": 215}, history, lore=True)
        except StoryError as e:
            problem = str(e)
            continue
        if final.get("unsafe") is True or float(final.get("quality") or 0) < 7:
            problem = "it breaks a rule or is not gripping enough"
            continue
        return {**story, "title": title, "chapter": n}
    raise StoryError(f"The chapter was not good enough this time. Last issue: {problem}")


def clean(s, cfg, history=(), lore=False):
    """Check the script and force every visual choice onto the menu."""
    if not isinstance(s, dict) or not isinstance(s.get("beats"), list) or not isinstance(s.get("cast"), list):
        raise StoryError("the script is missing its cast or beats")
    out = {"title": str(s.get("title", "")).strip()[:90], "premise": str(s.get("premise", ""))[:300],
           "question": str(s.get("question") or "What would you have done?")[:60],
           "caption": str(s.get("caption", "")).strip()[:300], "mood": pick(s.get("mood"), O.MOODS, "sneaky")}
    if not out["title"]:
        raise StoryError("the title is missing")
    try:
        out["petty"] = min(99, max(15, int(float(s.get("petty")))))
    except (TypeError, ValueError):
        out["petty"] = None
    out["hint"] = str(s.get("hint") or "").strip()[:160] or None
    out["case"] = re.sub(r"[^\w' -]", "", str(s.get("case") or "")).strip()[:32]
    if isinstance(s.get("returning"), dict):
        out["returning"] = s["returning"]
    cast, voices = [], set()
    known = {n.lower(): p for n, p in {**PEOPLE, **(town.SPECIAL if lore else {})}.items()}
    scenes = O.LORE_SCENES if lore else O.SCENES
    for i, c in enumerate(s["cast"][:4]):
        p = known.get(str(c.get("name", "")).strip().lower())
        if p and p["name"] in [x["name"] for x in cast]:
            raise StoryError(f'{p["name"]} is cast twice')
        if p:
            cast.append({"id": str(c.get("id") or f"c{i}"), **{k: v for k, v in p.items() if k != "trait"}})
            voices.add(p["voice"])
            continue
        v = pick(c.get("voice"), O.VOICES, "warm_woman")
        if v in voices:
            v = next(x for x in O.VOICES if x not in voices)
        voices.add(v)
        cast.append({"id": str(c.get("id") or f"c{i}"), "name": str(c.get("name", ""))[:20], "voice": v,
                     "hair": pick(c.get("hair"), O.HAIR, "short"),
                     "hair_color": pick(c.get("hair_color"), O.HAIR_COLORS, "brown"),
                     "skin": pick(c.get("skin"), O.SKINS, "3"),
                     "outfit": pick(c.get("outfit"), O.OUTFITS, "shirt"),
                     "outfit_color": pick(c.get("outfit_color"), O.OUTFIT_COLORS, "blue"),
                     "accessory": pick(c.get("accessory"), O.ACCESSORIES, "none")})
    ids = [c["id"] for c in cast]
    if "me" not in ids:
        raise StoryError('the cast needs a character with id "me"')
    beats, scene, when = [], "living_room", "day"
    for b in s["beats"]:
        text = re.sub(r"\s+", " ", str(b.get("text", ""))).strip()
        if not text:
            continue
        sp = b.get("speaker") if b.get("speaker") in ids else "narrator"
        scene, when = pick(b.get("scene"), scenes, scene), pick(b.get("time"), O.TIMES, when)
        on = [x for x in dict.fromkeys(b.get("on_screen") or []) if x in ids][:3] or ["me"]
        extra = {}
        if lore:
            extra = {k: b[k] for k in ("monster",) if b.get(k) in ("murk", "tock", "hush", "all")} | {k: True for k in ("hint", "coat") if b.get(k) is True}
            if b.get("empty") is True and sp == "narrator":
                on = []
        if sp != "narrator" and sp not in on:
            on = (on[:2] + [sp])
        emo = b.get("emotions") if isinstance(b.get("emotions"), dict) else {}
        ins = b.get("insert")
        if isinstance(ins, dict) and ins.get("kind") in O.INSERTS and ins.get("lines"):
            ins = {"kind": ins["kind"], "from": str(ins.get("from", ""))[:20],
                   "heading": str(ins.get("heading", ""))[:40], "lines": [str(x)[:60] for x in ins["lines"][:4]]}
        else:
            ins = None
        beats.append({"speaker": sp, "text": text, "scene": scene, "time": when, "on_screen": on,
                      "emotions": {x: pick(emo.get(x), O.EMOTIONS, "neutral") for x in on},
                      "poses": {k: v for k, v in (b.get("poses") or {}).items() if k in on}, "impact": b.get("impact") is True, "insert": ins, **extra})
    words = sum(len(b["text"].split()) for b in beats)
    if not cfg["min_words"] * .96 <= words <= cfg["max_words"] * 1.15:
        raise StoryError(f"it has {words} spoken words; it needs {cfg['min_words']} to {cfg['max_words']}")
    everything = " ".join([out["title"], out["caption"], out["question"]] + [b["text"] for b in beats] +
                          [out["hint"] or "", out["case"]] + [l for b in beats if b["insert"] for l in b["insert"]["lines"] + [b["insert"]["heading"]]])
    hit = BLOCKED.search(everything)
    if hit:
        raise StoryError(f'it uses "{hit.group()}", which is not allowed')
    for h in history:
        for k in ("title", "premise"):
            if SequenceMatcher(None, out[k].lower(), h.get(k, "").lower()).ratio() > .72:
                raise StoryError(f'it is too close to an earlier story, "{h["title"]}"')
    out.update(cast=cast, beats=beats)
    wanted = s.get("topics") if isinstance(s.get("topics"), list) else []
    out["topics"] = topics(out, [str(t).strip().lower() for t in wanted])
    return out
