"""Finds the characters people respond to, using each post's comments, shares and views from Buffer."""
import json, random
from datetime import date, datetime, timedelta, timezone
from .cast import PEOPLE

WEIGHT = {"comments": 6, "shares": 5, "saves": 3, "likes": 1, "reactions": 1, "views": .01}
ENOUGH = {"views": 300, "comments": 5}       # a story needs this many of either before it counts
CHANCE = .4                                  # how often a story brings a favourite back


def refresh(stats, history, posted, call, today=None, log=None):
    """Updates the numbers for stories from the last 10 days, ten posts per request."""
    today = today or date.today()
    recent = {h["title"] for h in history if h.get("date", "") >= str(today - timedelta(days=10))}
    todo = [(t, i, s) for t in recent for s, i in posted.get(t, {}).items() if s != "youtube"]
    fresh = {}
    for n in range(0, len(todo), 10):
        part = todo[n:n + 10]
        q = " ".join(f"p{k}: post(input: {{id: {json.dumps(i)}}}) {{ metrics {{ type value }} }}" for k, (_, i, _s) in enumerate(part))
        data = call("query { " + q + " }")
        for k, (title, _, app) in enumerate(part):
            got = (data.get(f"p{k}") or {}).get("metrics") or []
            if log is not None and got:                 # each app on its own, with the time, so growth can be compared fairly
                log.setdefault(title, {}).setdefault("numbers", {}).setdefault(app, []).append(
                    {"at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), **{m["type"]: m["value"] for m in got}})
            for m in got:
                if m["type"] in WEIGHT:
                    row = fresh.setdefault(title, {})
                    row[m["type"]] = row.get(m["type"], 0) + m["value"]
    stats.update(fresh)
    return stats


def ranking(stats, history):
    """Characters whose stories beat the channel's own average, best first."""
    score = {t: sum(WEIGHT[k] * v for k, v in row.items() if k in WEIGHT) for t, row in stats.items()
             if any(row.get(k, 0) >= least for k, least in ENOUGH.items())}
    if len(score) < 3:
        return []
    mean, seen = sum(score.values()) / len(score), {}
    for h in history:
        if h["title"] in score:
            for name in h.get("cast", []):
                seen.setdefault(name, []).append(score[h["title"]])
    rated = {n: (sum(v) + mean) / (len(v) + 1) for n, v in seen.items() if n in PEOPLE}   # one hit is not proof
    return [n for n in sorted(rated, key=rated.get, reverse=True) if rated[n] > mean * 1.15][:8]


def comeback(cfg, stats, history, rng=None):
    """Sometimes picks a favourite to bring back, with a reminder of when viewers last saw them."""
    rng = rng or random.SystemRandom()
    chosen = [n for n in cfg.get("favorites", []) if n in PEOPLE]
    pool = chosen + [n for n in ranking(stats, history) if n not in chosen]
    just_seen = {n for h in history[-3:] for n in h.get("cast", [])}
    pool = [n for n in pool if n not in just_seen]
    if not pool or rng.random() > CHANCE:
        return None
    name = rng.choice(pool[:4])
    last = next((h for h in reversed(history) if name in h.get("cast", [])), None)
    return {"name": name, "last": f'"{last["title"]}": {last.get("premise", "")}' if last else ""}
