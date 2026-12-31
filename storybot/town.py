"""Everything that ties Pettyville together: returning residents, the Petty Meter, the court, Dottie's clues and the lore.

The town's big secret is told slowly. The rhythm is two videos with a subtle hint (something odd in the
background that nobody mentions), then a slightly bigger one the next morning, said by Dottie, the town gossip.
Sunday evening's video is a full chapter. The place we have reached is kept in state/town.json."""
import json, random
from datetime import datetime
from difflib import SequenceMatcher

STATE = "state/town.json"
EXAMPLE = "Forty guests at that party. I counted forty-one. He was wearing a yellow raincoat."
LEVELS = [(25, "Mildly Petty"), (50, "Certified Petty"), (75, "Seriously Petty"), (92, "Dangerously Petty"), (101, "Mayor of Pettyville")]
CHAPTER_DAY, MORNING, EVENING = 6, "09:15", "19:15"
SMALL = ["boot", "drawing", "steps", "clock", "eyes"]        # the subtle ones, in turn


def _p(name, voice, pitch, hair, hc, skin, outfit, oc, acc, build, height, age):
    return {"name": name, "voice": voice, "pitch": pitch, "hair": hair, "hair_color": hc, "skin": skin, "outfit": outfit,
            "outfit_color": oc, "accessory": acc, "build": build, "height": height, "age": age}


# People who only appear in the court and the lore, never drawn at random for a normal story.
SPECIAL = {p["name"]: p for p in [
    _p("Dottie", "bf_alice", .97, "curly", "auburn", "2", "dress", "yellow", "glasses", "average", .95, "older"),
    _p("Judge Crumb", "bm_lewis", .92, "wavy", "white", "4", "suit", "purple", "none", "broad", 1.0, "older"),
    _p("Pip", "af_sky", 1.13, "curly", "brown", "3", "sweater", "red", "freckles", "slim", .72, "child"),
    _p("Mara", "af_heart", 1.0, "bob", "auburn", "3", "hoodie", "green", "none", "average", 1.0, "adult"),
    _p("Officer", "bm_george", .96, "short", "grey", "2", "suit", "navy", "officer", "average", 1.03, "older"),
    _p("Raincoat", "am_puck", .97, "short", "brown", "3", "hoodie", "yellow", "none", "average", 1.0, "adult"),      # hood up
    _p("Grown Pip", "am_puck", .97, "curly", "brown", "3", "hoodie", "yellow", "freckles", "slim", 1.0, "adult")]}

PLACES = """Everyone lives in Pettyville, one small town where everybody knows everybody. Shared landmarks you may use:
Rosa's diner, Ruby's bakery, Hector's apartment building, Lake Pettyville, the town clock that is always wrong."""

# THE SECRET OF PETTYVILLE (fiction; the truth, revealed only a little at a time)
# - Ten years ago, on the night of the flood, three monsters took Pip, a kind nine-year-old who made people say sorry.
# - Old Murk is the giant under Lake Pettyville: a hill of mud and weeds with too many eyes. It keeps what sinks.
# - Mr. Tock is the wind-up thing inside the town clock. It steals time. Where it keeps Pip, ten years pass strangely.
# - The Hush makes no sound. It drifts like a torn curtain and takes memories. That is why nobody remembers Pip.
# - All three feed on grudges. The pettier the town gets, the stronger they are. The Petty Meter is their dinner bell.
# - Mara made the rule that everybody salutes the officers. Each salute gives The Hush a memory. It was a bargain to keep
#   the monsters away, and she erased her own memory of making it.
# - Dottie, the town gossip, is the only one who remembers. She also told one lie that night: that Pip got home safe.
# - The man in the yellow raincoat, seen in the background of every story, is Pip, grown up inside the clock and trying
#   to find one person who remembers his name.
# - What can beat the monsters is a real apology, meant out loud.
# The scripts themselves are in stories/chapter-1.json to chapter-10.json.
CHAPTERS = [
    ("Three monsters took Pip", "The night of the flood. Only Dottie remembers."),
    ("What lives under our lake", "Dottie goes to the lake with Walter, who has watched it from his window for years. Things people lost in fights keep washing up. Old Murk rises, and among the lost things is Pip's little red boot. It gives it back, which is worse."),
    ("Our clock strikes thirteen", "Gus the handyman is hired to fix the town clock and finds it has no engine inside, only small footprints going up. He meets Mr. Tock. He is in there four minutes; outside, a whole day has passed."),
    ("The monster nobody remembers", "Dottie keeps finding notes in her own handwriting warning her about The Hush. She has met it many times. Every time, it took the memory. This time she hides one word where it will not look."),
    ("Everybody salutes. I hide.", "Mara is the only one who hides from the officers, because each salute costs a memory. In the station she finds drawers of stolen memories, and one with her own name. She made the rule."),
    ("The Petty Meter is a dinner bell", "Raj builds a gadget and discovers the Petty Meter was never a joke: each time it rises, something under the town moves closer. All those funny stories were feeding them."),
    ("I lied about Pip", "Dottie confesses. That night she told everyone she saw Pip get home, because she was scared. That lie is what let the town forget. She says his name in the square, and the clock stops."),
    ("The man in the yellow raincoat", "Dottie finally corners the man who has been standing in the background of everyone's stories. He knows her voice. He asks if they are still mad at each other. He is Pip."),
    ("Inside the clock", "Pip leads Dottie, Mara and Gus inside the clock. The three monsters offer a deal: keep Pip and forget again, or give up every grudge in town."),
    ("One real sorry", "The whole town gathers and has to mean it. The hardest apology is the smallest one. The monsters shrink, Pip steps out, and in the last line the Petty Meter ticks up by one."),
]

# What Dottie knows before each chapter. The writer builds its hints from these, and they are the spares if one is unusable.
CLUES = [
    ["Sweet story. Nobody tells the other one. Ten years ago, three things came out of the dark and took little Pip.",
     "You laughed. Pip used to laugh like that, right up until the lake went quiet.",
     "Did you see him, back there in the yellow raincoat? No? Look again. He sees you."],
    ["Something under our lake keeps what sinks. Last night it gave back a little red boot.",
     "Never throw a wedding ring in Lake Pettyville. Old Murk counts them.",
     "The lake is higher than yesterday. It has not rained in weeks."],
    ["Our town clock struck thirteen again. Only one child ever asked me why.",
     "Put your ear to the clock tower. That is not ticking. That is somebody tapping.",
     "Gus went up to fix the clock. He says ten minutes. His beard says otherwise."],
    ["I found a note in my own handwriting. It says, do not look behind the curtain.",
     "There is a third one. I had its name a moment ago.",
     "Count the people in this town. Now count the beds. Somebody made us forget."],
    ["Have you noticed we all salute? Ask yourself who taught you.",
     "Mara hides when the officers pass. She is the only one with all her memories. Almost all.",
     "Badge Number One is missing from the station. It has been missing for ten years."],
    ["Every time that meter goes up, my teacups shake.",
     "Funny thing about grudges. Something out there finds them delicious.",
     "Pip's town had no Petty Meter. Pip's town did not need one."],
    ["I told a lie once. Just one. It was about a little boy getting home safe.",
     "I know everybody's secrets. You should ask me about mine.",
     "If I say his name in the square, the clock will hear me. I am going to say it."],
    ["The man in the raincoat left footprints on my porch. They started out small.",
     "He knows my name. He knows the song I used to hum. I never taught it to a grown man.",
     "That raincoat was made for a child. So why does it still fit?"],
    ["There is a door in the clock. It only opens when two people are fighting.",
     "Three monsters, one deal. I do not like the price.",
     "Pack light, they told me. Leave your grudges at the door."],
    ["Everybody to the square tonight. Bring the person you are mad at.",
     "The meter has never read zero. The three of them are very nervous.",
     "I owe one apology. It is ten years late."],
]


def load():
    try:
        with open(STATE, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {"chapter": 0, "clue": 0, "last_case": None}


def plan(slot, state):
    """Sunday evening is a full chapter. Mornings get the bigger hint, the other videos a subtle one."""
    n = state["chapter"]
    if n >= len(CHAPTERS):
        return {}
    try:
        when = datetime.strptime(slot or "", "%Y-%m-%d %H:%M")
    except ValueError:
        return {"hint": n}
    sunday = when.weekday() == CHAPTER_DAY
    sign = f"Chapter {n + 1}: {'tonight' if sunday else 'Sunday night'}"
    if sunday and when.strftime("%H:%M") == EVENING:
        return {"chapter": n}
    if when.strftime("%H:%M") != MORNING:
        return {"small": SMALL[state.get("small", 0) % len(SMALL)], "soon": sign}
    return {"hint": n, "soon": sign}


def hint_rules(n, state):
    """What the writer may use for tonight's hint. Later parts of the secret are left out on purpose."""
    facts = "\n".join(f"- {x}" for part in CLUES[:n + 1] for x in part)
    used = "\n".join(f"- {x}" for x in state.get("hints", [])[-30:]) or "- (none yet)"
    return f"""After the story, Dottie, the old town gossip, leans in and drops ONE small spooky hint about the town's secret.
It leads viewers to the next big episode, "{CHAPTERS[n][0]}".
- 8 to 18 words, one or two short sentences, in Dottie's voice, first person.
- Start from something that really was in tonight's story, then turn it strange. Good, for a party story:
  "{EXAMPLE}"
- Use only these facts in your own fresh words, never explain them, never add new ones:
{facts}
- Hints already used, do not repeat or reword them:
{used}
- Eerie, never gory. Pip is never described hurt. Never say anyone died or drowned."""


def fresh_hint(text, state):
    """Right length, and not a copy of an example or of an earlier hint."""
    t = " ".join(str(text or "").split()).strip('"').lower()
    known = [x.lower() for x in state.get("hints", [])] + [x.lower() for part in CLUES for x in part] + [EXAMPLE.lower()]
    return 5 <= len(t.split()) <= 24 and all(SequenceMatcher(None, t, x).ratio() < .7 for x in known)


def spare_hint(state, n):
    old = state.get("hints", [])
    return next((x for x in CLUES[n] if x not in old), CLUES[n][state["clue"] % len(CLUES[n])])


def advance(state, story):
    """Remembers how far the secret has been told, what was asked, and tonight's case if viewers were the jury."""
    from . import play
    state = play.remember(state, story)
    if story.get("chapter") is not None:
        return {**state, "chapter": story["chapter"] + 1, "clue": 0}
    said, p = [story["clue"]] if story.get("clue") else [], story.get("play") or {"talk": "jury"}
    case, votes = state.get("last_case"), dict(state.get("votes", {}))
    if p.get("told_case"):
        case = None; votes.pop("jury", None)
    if p["talk"] == "jury" and story.get("case"):
        case = {"name": story["case"], "guilty": story["petty"] >= 60}
    return {**state, "small": state.get("small", 0) + bool(story.get("small")), "clue": state["clue"] + len(said),
            "hints": (state.get("hints", []) + said)[-60:], "last_case": case, "votes": votes}


def returning(history, people, rng=None):
    """Someone viewers met a few stories ago, so the town feels like one place."""
    rng = rng or random.SystemRandom()
    fresh = {n for h in history[-3:] for n in h.get("cast", [])}
    seen = {n: h for h in history[-40:-3] for n in h.get("cast", []) if n in people and n not in fresh}
    if not seen:
        return None
    name = rng.choice(sorted(seen))
    return {"name": name, "title": seen[name]["title"], "last": f'"{seen[name]["title"]}": {seen[name].get("premise", "")}'}


def level(score):
    return next(name for top, name in LEVELS if score < top)


def beat(speaker, text, scene, **more):
    return {"speaker": speaker, "text": text, "scene": scene, "time": "night", "on_screen": [speaker], "emotions": {speaker: "neutral"},
            "impact": False, "insert": None, **more}


def court(story, state):
    """Judge Crumb: news about earlier cases, then tonight's. Only on jury nights does he ask viewers for a verdict."""
    p, wait, votes = story.get("play") or {"talk": "jury", "watch": None}, state.get("waiting", {}), state.get("votes", {})
    say, last = "Order! ", state.get("last_case")
    if wait.get("liar"):
        p["told_liar"] = True
        say += f"The liar in {wait['liar']['case']} was {wait['liar']['name']}! {wait['liar']['giveaway'].rstrip('.')}. "
    elif last:
        real = votes.get("jury")
        verdict = real if real in ("guilty", "not guilty") else "guilty" if last["guilty"] else "not guilty"
        p["told_case"] = True
        say += f"{last['name'][:1].upper() + last['name'][1:]}: {'you voted ' if real else ''}{verdict}! "
    case = story.get("case") or "this one"
    if p["talk"] == "jury":
        return say + f"Now, {case}. Guilty, or not guilty? You be the judge."
    if p["watch"] == "meter":
        return say + f"And the final petty score is {story['petty']}. Did you get it?"
    return say + f"And {case} scores {story['petty']}. {'Guilty' if story['petty'] >= 60 else 'Not guilty'}!"


def ending(story, cfg, state, clue=None, soon=None, videos=None):
    """Adds the court, the games, the clue and the follow screen after the story."""
    from . import play
    beats, p = story["beats"], story.get("play")
    if p:
        play.during(story)
    if story.get("petty") and cfg.get("court", True) and not (p and p["talk"] in ("decide", "liar")):
        story["cast"].append({"id": "judge", **SPECIAL["Judge Crumb"]})
        beats.append(beat("judge", court(story, state), "court", court=True, time="day", jury=not p or p["talk"] == "jury",
                          hold=1.2 if not p or p["talk"] == "jury" else .5))
    if p:
        beats += play.closing(story, state)
    if clue:
        story["clue"] = clue
        story["cast"].append({"id": "dottie", **SPECIAL["Dottie"]})
        beats.append(beat("dottie", clue, "clocktower", hint=True, hold=.5,
                          monster="all" if "tonight" in (soon or "") else ("murk", "tock", "hush")[state["clue"] % 3], soon=soon, emotions={"dottie": "nervous"}))
    if p:
        beats += play.save_pip(state, soon)
    if story.get("chapter") == 0:
        beats += play.thanks(videos or {})
    line = "Follow, before this town forgets again." if story.get("chapter") is not None else cfg.get("outro_line")
    if line:
        beats.append({**beat("narrator", line, "outro"), "on_screen": [], "emotions": {}, "outro": True})
    return story
