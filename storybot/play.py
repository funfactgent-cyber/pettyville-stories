"""What viewers can do in each video. Every video gets one thing to play while watching and one at the end, at random.

Comments cannot be read by the bot. It never claims viewers voted unless real results were typed into "votes" in
state/town.json, for example {"decide": "b", "target": "Hank", "jury": "not guilty"}. Otherwise it picks for itself."""
import random
from . import town
from .cast import PEOPLE

WATCH = ["guess", "find", "meter", "fate"]
TALK = ["decide", "jury", "target", "viewer", "tag", "quiz", "liar"]
NEXT_DAY = 3                                     # videos to wait before an ending or a chosen star is shown

QUIZ = [
    ("Somebody takes your parking spot. What do you do?", [("Leave a very polite note", "Olive"), ("Put out cones", "Hank"), ("Throw them a party", "Nia"), ("Tell the whole town", "Dottie")]),
    ("Your roommate eats your leftovers. What do you do?", [("Send an invoice", "Olive"), ("Label everything forever", "Gloria"), ("Cook something very spicy", "Hank"), ("Bring it up in ten years", "Dottie")]),
    ("Your neighbor is loud at midnight. What do you do?", [("Knock, very softly", "Walter"), ("Be louder at six a.m.", "Hank"), ("Join the party", "Ruby"), ("Take notes", "Dottie")]),
    ("Somebody cuts the line. What do you do?", [("Cough", "Walter"), ("Explain how lines work", "Barry"), ("Say it to their face", "Gloria"), ("Tell everybody behind you", "Dottie")]),
    ("The group chat forgot your birthday. What do you do?", [("Say it's fine. It's not", "Olive"), ("Throw your own party", "Nia"), ("Leave the chat", "Hank"), ("Send a calendar invite", "Barry")]),
    ("A friend never gives back your things. What do you do?", [("Ask nicely, forever", "Walter"), ("Keep a list", "Olive"), ("Borrow something bigger", "Barry"), ("Go get it", "Gloria")]),
]
SORRY = ["Comment sorry to help save Pip. It's the one word those monsters can't stand.",
         "Want to help Pip? Comment sorry. Those three hate that word.",
         "Three monsters. One missing boy. Comment sorry, and make them weaker."]

DECIDE = """SPECIAL FORMAT. This replaces every rule about the payback and the punchline:
Tonight's story STOPS right before the payback, so viewers can choose what happens. The hook opens on the outrageous thing
that was done to the narrator. Build it up, give the other person a fair point, and end on the exact moment the narrator
has to choose. Do not show, plan or hint at what they choose. Set "petty" to 50.
Also return "choice_a" and "choice_b": two very different things the narrator could do next, both harmless and funny, one
kind and one petty, 3 to 7 words each, starting with a verb, such as "throw him a birthday party"."""
LIAR = """SPECIAL FORMAT. This replaces every rule about the payback and the punchline:
Tonight is a small, silly whodunit, such as who sang karaoke at 3 a.m. or who put a hat on the statue. Nothing was stolen or
broken. The hook says what happened. The narrator questions exactly three neighbours, and each gives an alibi out loud. One is
lying, and a careful viewer can catch it because of a detail that was said or shown earlier. Cast exactly 4 people. End with
the narrator looking at all three. Never reveal who lied. Set "petty" to 50.
Also return "liar": the exact name of the one who lied, and "giveaway": 14 words at most, saying what gave them away."""


def choose(state, rng=None):
    """Tonight's games, never the ones viewers just had."""
    rng = rng or random.Random(f"play{state.get('n', 0)}{state.get('played', [])[-3:]}")
    old, wait = state.get("played", []), state.get("waiting", {})
    sequel = due(state, "decide")
    talk = rng.choice([x for x in TALK if x not in old[-10:][1::2] and not (x == "decide" and "decide" in wait) and not (x == "liar" and "liar" in wait)
                       and not (x == "target" and "target" in wait) and not (sequel and x in ("decide", "liar"))] or ["viewer"])
    watch = rng.choice([x for x in WATCH if x not in old[-4:][::2] and (talk not in ("decide", "liar") or x in ("find", "fate"))] or ["find"])
    return {"watch": watch, "talk": talk}


def due(state, kind):
    w = state.get("waiting", {}).get(kind)
    return w if w and state.get("n", 0) - w["n"] >= NEXT_DAY else None


def part_two(state):
    """Yesterday's choice, once it is time to show what happened."""
    w = due(state, "decide")
    if not w:
        return None
    vote = str(state.get("votes", {}).get("decide", "")).lower()
    letter = vote if vote in ("a", "b") else random.Random(w["title"]).choice("ab")
    return {**w, "letter": letter, "voted": vote == letter}


def star(state):
    """The neighbour whose turn it is, after "who gets it next?"."""
    w = due(state, "target")
    if not w:
        return None
    vote = state.get("votes", {}).get("target")
    return vote if vote in w["names"] else random.Random(str(w)).choice(w["names"])


def other(story):
    """The person the narrator is up against."""
    return next((c["name"] for c in story["cast"] if c["id"] != "me" and c["name"] in PEOPLE), "Hank")


def card(text, kind, **more):
    last = more.pop("like")
    return {"speaker": "narrator", "text": text, "scene": last["scene"], "time": last["time"], "on_screen": [], "emotions": {},
            "impact": False, "insert": None, "play": kind, "hold": more.pop("hold", 1.3), **more}


def during(story):
    """The game while watching."""
    p, beats, rng = story["play"], story["beats"], random.Random(story["title"])
    if p["watch"] == "guess":
        n = len(beats)
        k = next((k for k in range(int(n * .45), n) if beats[k]["impact"]), int(n * .62))
        beats.insert(k, {**card("What would you do? Three. Two. One.", "guess", like=beats[k - 1], hold=.25), "on_screen": ["me"], "emotions": {"me": "suspicious"}})


def closing(story, state):
    """The game at the end."""
    p, like, rng = story["play"], story["beats"][-1], random.Random(story["title"] + "end")
    like = next(b for b in reversed(story["beats"]) if not b.get("court"))
    foe, out = other(story), []
    if p["watch"] == "fate":
        out.append(card("Pause now! That's you in Pettyville.", "fate", like=like, hold=1.9, faces=rng.sample([[n, rng.randint(12, 99)] for n in PEOPLE], 24)))
    t = p["talk"]
    if t == "decide":
        out.append(card(f"So, do I {p['a']}? Or {p['b']}? You decide.", t, like=like, hold=1.8, options=[p["a"], p["b"]]))
    elif t == "liar":
        names = [c["name"] for c in story["cast"] if c["id"] != "me" and c["name"] in PEOPLE][:3]
        out.append(card("One of them is lying. Who is it?", t, like=like, hold=1.8, names=names))
    elif t == "target":
        p.setdefault("names", [foe, rng.choice([n for n in ("Hank", "Barry", "Gloria", "Walter", "Olive", "Ruby") if n != foe])])
        out.append(card(f"So, who gets it next? {p['names'][0]}, or {p['names'][1]}?", t, like=like, names=p["names"]))
    elif t == "viewer":
        out.append(card("What's the pettiest thing you have ever done? It might end up in Pettyville.", t, like=like, names=[next(c["name"] for c in story["cast"] if c["id"] == "me")]))
    elif t == "tag":
        out.append(card(f"Everybody knows a {foe}. Send this to yours.", t, like=like, names=[foe]))
    elif t == "quiz":
        q, answers = QUIZ[state.get("n", 0) // 2 % len(QUIZ)]
        out.append(card(q, t, like=like, hold=4.6, answers=[list(x) for x in answers]))
    return out


def save_pip(state, soon):
    """Until the first chapter is out, every video asks viewers to help Pip."""
    if state["chapter"] > 0:
        return []
    return [town.beat("narrator", SORRY[state.get("n", 0) % len(SORRY)], "clocktower", on_screen=[], emotions={}, monster="all", hint=True,
                      hold=.9, play="save", soon=soon)] 


def thanks(videos):
    """On chapter night: how many comments there really were. Says nothing when there were only a few."""
    total = sum((rows[-1].get("comments") or 0) for v in videos.values() if v.get("play") for rows in v.get("numbers", {}).values() if rows)
    return [] if total < 10 else [{**town.beat("narrator", f"You left {int(total)} comments for Pip. The monsters felt every one.", "clocktower",
                                               monster="all", hint=True, hold=.6), "on_screen": [], "emotions": {}}]


def remember(state, story):
    """Keeps what was asked, so a later video can answer it."""
    s, p = {**state, "n": state.get("n", 0) + 1}, story.get("play")
    if not p:
        return s
    wait, votes = dict(s.get("waiting", {})), dict(s.get("votes", {}))
    if p.get("part_two"):
        wait.pop("decide", None); votes.pop("decide", None)
    if p.get("star"):
        wait.pop("target", None); votes.pop("target", None)
    if p.get("told_liar"):
        wait.pop("liar", None)
    if p["talk"] == "decide":
        wait["decide"] = {"n": s["n"], "title": story["title"], "a": p["a"], "b": p["b"], "cast": [c["name"] for c in story["cast"] if c["name"] in PEOPLE],
                          "script": [f"{b['speaker']}: {b['text']}" for b in story["beats"] if not (b.get("play") or b.get("outro") or b.get("hint"))]}
    if p["talk"] == "liar":
        wait["liar"] = {"n": s["n"], "case": story.get("case") or story["title"], "name": p["liar"], "giveaway": p["giveaway"]}
    if p["talk"] == "target":
        wait["target"] = {"n": s["n"], "names": p["names"]}
    return {**s, "waiting": wait, "votes": votes, "played": (s.get("played", []) + [p["watch"], p["talk"]])[-20:]}
