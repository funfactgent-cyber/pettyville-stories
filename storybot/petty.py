"""Rolls tonight's Petty Meter score before the story is written, so the story can be built to deserve it.

How often each kind comes up is set under [petty] in settings.toml."""
import random

BANDS = {"low": (4, 28), "middle": (38, 66), "high": (88, 99)}
WEIGHTS = {"low": 35, "middle": 25, "high": 40}
DEBATE = {"low": 4, "middle": 6, "high": 4}          # how split the audience must be; the extremes lean one way on purpose

GUIDE = {
    "low": """The narrator is barely petty at all and comes off well. The other person is clearly the one behaving badly.
The payback is tiny, gentle and fair, almost polite, and the joke is how small it is next to what the other person did.
Viewers should think "honestly, good for you".""",
    "middle": """The payback is clever and roughly matches what was done. Both people have a real point,
so half the viewers say "deserved it" and half say "too far".""",
    "high": """The narrator is the one who looks bad. The other person did something tiny, or meant well, and the narrator
launches a wildly over-planned, out of proportion payback. The narrator stays completely sure of being right while every scene
shows viewers otherwise, and another character says out loud that this is too much. It ends with the narrator
embarrassed by their own scheme, and still not sorry. Viewers should think "wait, YOU are the problem".
Show it only through silly effort and stubbornness: nothing cruel, nobody hurt, and every safety rule still applies.""",
}


def band(score):
    """Which kind of score this is. Older scores between two bands go to the nearer one."""
    return min(BANDS, key=lambda b: max(BANDS[b][0] - score, score - BANDS[b][1], 0))


def roll(recent, weights=None, rng=None, ask=None):
    """A random score, never the same kind three videos in a row. `recent` is the earlier scores, oldest first.
    `ask` picks the kind for one video only: put "next_petty": "middle" in state/town.json."""
    rng = rng or random.SystemRandom()
    if ask in BANDS:
        return rng.randint(*BANDS[ask])
    odds = {b: max(0, (weights or {}).get(b, WEIGHTS[b])) for b in BANDS}
    last = [band(x) for x in recent if x][-2:]
    if len(last) == 2 and last[0] == last[1] and sum(odds.values()) > odds[last[0]]:
        odds[last[0]] = 0
    if not sum(odds.values()):
        odds = WEIGHTS
    return rng.randint(*BANDS[rng.choices(list(odds), list(odds.values()))[0]])


def brief(score):
    return f"""Tonight's Petty Meter score is already decided: {score} out of 100. The story must deserve exactly that score.
{GUIDE[band(score)]}
Where this differs from the house style on who is in the right or how big the payback is, this wins."""
