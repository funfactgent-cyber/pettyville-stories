"""Turns a narrated story into a 1080x1920 video."""
import math, os, random, subprocess
import skia
from . import monsters, places, town
from .people import INK, fill, line, person, rgb, shape
from .options import OUTFIT_COLORS

W, H, FPS = 1080, 1920, 30
BRIGHT = {"red": "#FF8A80", "navy": "#9DB8FF", "blue": "#8CC0FF", "purple": "#C9A6FF", "grey": "#C9D2E3",
          "green": "#8BE3A8", "teal": "#6FE3DF", "orange": "#FFB066", "yellow": "#FFE066", "pink": "#FFA9C9"}
HERE = os.path.join(os.path.dirname(__file__), "..", "fonts")
BLACK = skia.Typeface.MakeFromFile(os.path.join(HERE, "ArchivoBlack-Regular.ttf"))
COMIC = skia.Typeface.MakeFromFile(os.path.join(HERE, "ComicRelief-Bold.ttf"))


def ease(x):
    x = min(max(x, 0), 1)
    return 1 - (1 - x) ** 3


def pop(x):
    x = min(max(x, 0), 1)
    return 1 + 2.4 * (x - 1) ** 3 + 1.4 * (x - 1) ** 2


def wrap(text, font, width):
    rows, cur = [], ""
    for w in text.split():
        if cur and font.measureText(cur + " " + w) > width:
            rows.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    return rows + [cur] if cur else rows


def fit(text, face, size, width, max_rows):
    while size > 30:
        f = skia.Font(face, size); rows = wrap(text, f, width)
        if len(rows) <= max_rows and all(f.measureText(r) <= width for r in rows):
            break
        size -= 4
    return f, rows


def chunks(words):
    """Caption groups of up to 3 words, split at punctuation."""
    out, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) == 3 or w[0][-1] in ".!?,;:" or sum(len(x[0]) for x in cur) > 15:
            out.append(cur); cur = []
    return out + [cur] if cur else out


class Film:
    def __init__(self, story, beats, mouth, cfg, seed):
        self.s, self.beats, self.mouth, self.cfg, self.seed = story, beats, mouth, cfg, seed
        self.cast = {c["id"]: c for c in story["cast"]}
        self.bg = {}
        self.frames = int(beats[-1]["end"] * FPS)
        for b in beats:
            b["groups"] = chunks(b["words"])
        rnd = random.Random(seed)
        self.shots, prev = [], None
        for i, b in enumerate(beats):
            n = len(b["on_screen"])
            close = b["speaker"] != "narrator" and n > 1 and prev == (b["scene"], tuple(b["on_screen"])) and rnd.random() < .75
            self.shots.append("insert" if b["insert"] else "wide" if b.get("monster") or b.get("coat") else "close" if close or (b["impact"] and b["speaker"] != "narrator") else "wide")
            prev = (b["scene"], tuple(b["on_screen"]))
        self.finale = next((k for k, b in enumerate(beats) if b.get("court")), len(beats) - (2 if beats[-1].get("outro") else 1))
        self.accent = rnd.choice(["#F7C843", "#FF7A59", "#5FD3BC", "#FF8FB8"])
        self.told = sum(1 for b in beats if not (b.get("outro") or b.get("court") or b.get("hint")))      # beats of the story itself
        self.meter = self.climb() if story.get("petty") else None
        hide = [k for k in range(2, self.told) if self.shots[k] == "wide" and len(beats[k]["on_screen"]) < 3 and not beats[k]["impact"]]
        self.lurk = rnd.choice(hide) if hide and story.get("petty") else None
        self.seen = None                                     # a resident viewers met in an earlier video
        back = story.get("returning")
        who = back and next((c["id"] for c in story["cast"] if c["name"] == back["name"]), None)
        if who:
            k = next((k for k in range(self.told) if beats[k]["start"] > 2.6 and self.shots[k] == "wide" and who in beats[k]["on_screen"]), None)
            if k is not None:
                self.seen = (beats[k]["start"] + .15, back)

        # Something odd in the background, in a different scene from the raincoat man and clear of the cards on top.
        free = [k for k in range(1, self.told) if self.shots[k] == "wide" and k != self.lurk and beats[k]["start"] > 2.9 and beats[k]["scene"] in places.SPOT
                and beats[k]["on_screen"] and len(beats[k]["on_screen"]) < 3 and not beats[k]["impact"] and beats[k]["end"] - beats[k]["start"] > 1.3
                and not (self.seen and beats[k]["start"] < self.seen[0] + 2.6 and beats[k]["end"] > self.seen[0])]
        self.spot = rnd.choice(free) if free and story.get("small") else None

    def climb(self):
        """How full the Petty Meter is after each beat: it creeps, then jumps at the big moments."""
        n, step = self.told, []
        for k in range(n):
            step.append(.5 + k / n + (3 if self.beats[k]["impact"] and k else 0))
        total, run, out = sum(step[1:]) or 1, 0, [.1]
        for s in step[1:]:
            run += s; out.append(.1 + .9 * run / total)
        return [x * self.s["petty"] for x in out]

    def back(self, b):
        k = (b["scene"], b["time"])
        if k not in self.bg:
            self.bg[k] = places.draw(*k, self.seed)
        return self.bg[k]

    def draw(self, c, f):
        t = f / FPS
        if self.beats[-1].get("outro") and t >= self.beats[-1]["start"] - .12:
            return self.follow(c, t - self.beats[-1]["start"] + .12, f)
        i = next((k for k, b in enumerate(self.beats) if t < b["end"]), len(self.beats) - 1)
        b, shot = self.beats[i], self.shots[i]
        prev = self.beats[i - 1] if i else None
        local, moved = t - b["start"], prev is None or prev["scene"] != b["scene"]
        c.save()
        if b["impact"] and local < .5:
            k = (1 - local / .5) * 20
            c.translate(math.sin(t * 90) * k, math.cos(t * 75) * k)
        if moved and prev:                       # quick slide between places
            c.translate((1 - ease(local / .22)) * W * .5, 0)
        z = 1.08 + .02 * min(local, 4) + (.05 * (1 - ease(local / .25)) if not moved else 0) + (.22 if shot == "close" else 0)
        c.save(); c.translate(W / 2, 800); c.scale(z, z); c.translate(-W / 2, -800)
        c.drawImageRect(self.back(b), skia.Rect.MakeWH(W, H), skia.SamplingOptions(skia.FilterMode.kLinear))
        if i == self.spot:
            x, y = places.SPOT[b["scene"]]
            if self.s["small"] != "eyes" or abs(local - (b["end"] - b["start"]) / 2) < .55:
                monsters.trace(c, self.s["small"], x, y, t)
        if i == self.lurk:
            self.lurker(c, b, t)
        if b.get("monster"):
            d = fill(rgb("#0D0A1C")); d.setAlphaf(.45); c.drawRect(skia.Rect.MakeWH(W, H), d); monsters.draw(c, b["monster"], t, local, b.get("hint"))
            if b["scene"] == "lake":
                c.drawRect(skia.Rect.MakeLTRB(-100, 1290, W + 100, H + 100), fill(rgb("#1B2E4A")))
                for k in range(9):
                    x = k * 150 - 60 + 30 * math.sin(t * 1.5 + k); c.drawLine(x, 1290 + 40 * (k % 3), x + 130, 1290 + 40 * (k % 3), line(rgb("#5E86B0"), 9))
        c.restore()
        if moved and prev:
            c.drawImageRect(self.back(b), skia.Rect.MakeLTRB(-W, 0, 0, H), skia.SamplingOptions(skia.FilterMode.kLinear))
        if b["impact"] and b["on_screen"] and not b.get("monster"):
            self.rays(c, t, b)
        if shot == "insert":
            self.insert(c, b, local)
        else:
            self.people(c, b, shot, t, local, f, prev, moved)
        if b.get("coat"):
            monsters.raincoat(c, 540, 1500, 1.15, t, True)
        if b.get("soon") and local > .5:
            self.label(c, b["soon"], 1690, max(.01, pop((local - .5) / .3)), 54, "#F2C230", 1)
        if b.get("court"):
            self.bench(c, local)
        c.restore()
        if self.meter:
            self.gauge(c, t, i, local)
        if self.seen and 0 < t - self.seen[0] < 2.6:
            self.remember(c, t - self.seen[0])
        self.captions(c, b, t)
        if t < 3.0:
            self.title(c, t)
        begin = b["start"] + .35 if b.get("court") else b["speech_end"] + .25
        if i == self.finale and t > begin:
            self.outro(c, t - begin)

    def lurker(self, c, b, t):
        """The man in the yellow raincoat, once in every story. Nobody mentions him."""
        glass = {"office": (90, 240, 450, 640), "kitchen": (450, 220, 640, 520), "living_room": (730, 240, 980, 620), "bedroom": (620, 240, 960, 640)}.get(b["scene"])
        c.save()
        if glass:
            c.clipRect(skia.Rect.MakeLTRB(*glass)); s = .42 if b["scene"] != "kitchen" else .34; monsters.raincoat(c, (glass[0] + glass[2]) / 2 + 40 * s, glass[1] + 90 + 850 * s, s, t)
        else:
            monsters.raincoat(c, 540 if len(b["on_screen"]) == 2 else 880, 1185, .5, t)
        c.restore()

    def gauge(self, c, t, i, local):
        """The Petty Meter, on the left where no app puts buttons."""
        if i >= self.told and not self.beats[i].get("court"):
            return
        now = self.meter[min(i, self.told - 1)]; was = self.meter[i - 1] if 0 < i < self.told else now
        v = was + (now - was) * ease(local / .6); top, low, x = 610, 1130, 62
        heat = "#5FD3BC" if v < 25 else "#F7C843" if v < 50 else "#FF9A3C" if v < 75 else "#E5484D"
        shake = math.sin(t * 60) * 4 if now - was > 9 and local < .6 else 0
        c.save(); c.translate(shake, 0)
        p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - 25, top, x + 25, low + 20), 25, 25)); shape(c, p, rgb("#FFFDF8"))
        c.save(); c.clipPath(p, True); c.drawRect(skia.Rect.MakeLTRB(x - 25, low - (low - top - 14) * v / 100, x + 25, low + 30), fill(rgb(heat))); c.restore(); c.drawPath(p, line(INK, 9))
        for q in (25, 50, 75):
            y = low - (low - top - 14) * q / 100; c.drawLine(x - 25, y, x - 6, y, line(INK, 6))
        b = skia.Path(); b.addCircle(x, low + 34, 47); shape(c, b, rgb(heat)); f = skia.Font(BLACK, 44); n = str(round(v)); c.drawString(n, x - f.measureText(n) / 2, low + 50, f, fill(INK))
        f = skia.Font(BLACK, 27)
        for k, w in enumerate(("PETTY", "METER")):
            c.drawString(w, 16, top - 46 + k * 29, f, line(INK, 11)); c.drawString(w, 16, top - 46 + k * 29, f, fill(rgb("#FFFFFF")))
        if i < self.told and town.level(now) != town.level(was) and local < 1.7 and i:
            k = pop(local / .25) if local < 1.4 else 1 - (local - 1.4) / .3; w = town.level(now) + "!"; f = skia.Font(BLACK, 46); wide = f.measureText(w) + 50
            c.translate(18, top - 145); c.scale(max(k, .01), max(k, .01))
            p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(0, -42, wide, 42), 20, 20)); shape(c, p, rgb(heat)); c.drawString(w, 25, 17, f, fill(INK))
        c.restore()

    def remember(self, c, t):
        """A small card for someone viewers have met before."""
        back = self.seen[1]; k = pop(t / .3) if t < 2.3 else 1 - (t - 2.3) / .3
        f = skia.Font(BLACK, 46); a = f"{back['name']} is back!"; g, rows = fit(f"From: {back['title']}", COMIC, 42, 760, 2)
        wide = max([f.measureText(a)] + [g.measureText(r) for r in rows]) + 80; tall = 104 + len(rows) * 50
        c.save(); c.translate(W / 2, 300); c.rotate(1.5); c.scale(max(k, .01), max(k, .01))
        p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-wide / 2, -tall / 2, wide / 2, tall / 2), 22, 22)); shape(c, p, rgb("#FFFDF8"))
        c.drawString(a, -f.measureText(a) / 2, -tall / 2 + 62, f, fill(rgb("#C93A3F")))
        for j, r in enumerate(rows):
            c.drawString(r, -g.measureText(r) / 2, -tall / 2 + 114 + j * 50, g, fill(INK))
        c.restore()

    def bench(self, c, local):
        """The judge's bench, the gavel and tonight's score."""
        p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-60, 1215, W + 60, H + 60), 20, 20)); shape(c, p, rgb("#6B3F2A"))
        p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-60, 1190, W + 60, 1250), 14, 14)); shape(c, p, rgb("#94613F"))
        x = local + .5; a = -52 * abs(math.sin(min(x, .48) / .24 * math.pi)) if x < .48 else 0
        c.save(); c.translate(1010, 1170); c.rotate(-a)
        h = skia.Path(); h.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-190, -14, 0, 12), 10, 10)); shape(c, h, rgb("#C98A4B"))
        h = skia.Path(); h.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-250, -52, -170, 44), 14, 14)); shape(c, h, rgb("#C98A4B")); c.restore()
        s = town.level(self.s["petty"]); f, _ = fit(f"{self.s['petty']}/100  {s}", BLACK, 56, 800, 1); w = f"{self.s['petty']}/100  {s}"; wide = f.measureText(w) + 70
        k = max(.01, pop((local - .6) / .3)); c.save(); c.translate(W / 2, 1655); c.scale(k, k)
        p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-wide / 2, -52, wide / 2, 52), 22, 22)); shape(c, p, rgb("#F7C843")); c.drawString(w, -wide / 2 + 35, 20, f, fill(INK)); c.restore()

    def rays(self, c, t, b):
        who = b["speaker"] if b["speaker"] in self.cast else b["on_screen"][0]
        p = fill(rgb(OUTFIT_COLORS[self.cast[who]["outfit_color"]], 1.35)); p.setAlphaf(.8)
        c.save(); c.translate(W / 2, 760); c.rotate(t * 10)
        for k in range(14):
            c.save(); c.rotate(k * 360 / 14); r = skia.Path(); r.moveTo(0, 0); r.lineTo(1700, -150); r.lineTo(1700, 150); r.close(); c.drawPath(r, p); c.restore()
        c.restore()

    def people(self, c, b, shot, t, local, f, prev, moved):
        on = b["on_screen"]
        if not on:
            return
        if shot == "close":
            who = b["speaker"]
            spots = [(who, W / 2, 1130, 1.5)]
        else:
            n = len(on)
            xs, s, y = {1: ([540], 1.22, 1130), 2: ([292, 788], 1.02, 1060), 3: ([196, 540, 884], .8, 1040)}[n]
            if b.get("court"):
                xs, s, y = [540], 1.0, 1215
            elif b.get("monster"):                 # small in front of something big
                xs, s, y = {1: [230 if b["monster"] == "all" else 540], 2: [240, 840], 3: [200, 540, 880]}[n], .72, 1270
            spots = [(w, x, y, s) for w, x in zip(on, xs)]
        order = sorted(spots, key=lambda q: q[0] == b["speaker"])
        for who, x, y, s in order:
            talk = b["speaker"] == who
            sd = sum(map(ord, who)) % 7 + 1
            m = float(self.mouth[min(f, len(self.mouth) - 1)]) if talk else 0
            bl = (t + sd * .7) % 3.4
            blink = 1.0 if bl < .1 else 0
            look = 0.0
            if len(spots) > 1:
                target = next((q[1] for q in spots if q[0] == b["speaker"]), W / 2)
                look = 0.0 if target == x and b["speaker"] == "narrator" else max(-1, min(1, (target - x) / 300)) or (.6 if x < W / 2 else -.6)
            new = moved or prev is None or who not in prev["on_screen"]
            if self.cast[who].get("height", 1) < .8:         # keep a child's face above the captions
                y -= 300 if b.get("monster") else 230 if len(spots) == 1 else 60
            up = (1 - pop(local / .32)) * 420 if new and shot != "close" else 0
            k = s * (1.05 if talk and len(spots) > 1 else 1)
            c.save(); c.translate(x, y + up); c.scale(k, k * (1 + .015 * m))
            if self.cast[who]["name"] == "Raincoat":
                monsters.raincoat(c, 0, 420, 1.0, t, True); c.restore()
                continue
            person(c, self.cast[who], b["emotions"].get(who, "neutral"), m, blink, t, look, sd, b.get("poses", {}).get(who), local); c.restore()

    def insert(self, c, b, local):
        d = fill(rgb("#24123A")); d.setAlphaf(.45); c.drawRect(skia.Rect.MakeWH(W, H), d)
        ins, k = b["insert"], pop(local / .3)
        c.save(); c.translate(W / 2, 760 + (1 - k) * 900); c.rotate(-2.5 + 1.2 * math.sin(local * 1.6))
        if ins["kind"] == "phone":
            p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-330, -500, 330, 500), 70, 70)); shape(c, p, INK)
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-300, -470, 300, 470), 46, 46), fill(rgb("#FFF8EC")))
            fnt = skia.Font(COMIC, 46); name = ins["from"] or "Unknown"
            c.drawCircle(-228, -395, 40, fill(rgb(self.accent))); c.drawString(name[0].upper(), -228 - fnt.measureText(name[0].upper()) / 2, -379, fnt, fill(INK))
            c.drawString(name, -168, -380, fnt, fill(INK)); c.drawLine(-300, -330, 300, -330, line(rgb("#E3D7C3"), 4))
            y, fnt = -295, skia.Font(COMIC, 50)
            for j, tx in enumerate(ins["lines"]):
                show = pop((local - .15 - .45 * j) / .22)
                rows = wrap(tx, fnt, 420); h = 60 * len(rows) + 44
                if local > .15 + .45 * j:
                    w = max(fnt.measureText(r) for r in rows) + 64
                    c.save(); c.translate(-270, y); c.scale(show, show)
                    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(0, 0, w, h), 34, 34), fill(rgb("#FFD9C7")))
                    for r, row in enumerate(rows):
                        c.drawString(row, 32, 68 + 60 * r, fnt, fill(INK))
                    c.restore()
                y += h + 22
        else:
            p = skia.Path(); p.moveTo(-390, -430); p.lineTo(390, -430); p.lineTo(390, 330); p.lineTo(290, 430); p.lineTo(-390, 430); p.close(); shape(c, p, rgb("#FFF8E1"))
            fold = skia.Path(); fold.moveTo(390, 330); fold.lineTo(290, 330); fold.lineTo(290, 430); fold.close(); shape(c, fold, rgb("#E8D9AE"))
            f, rows = fit(ins["heading"] or " ", BLACK, 78, 680, 2)
            todo = [(r, f, rgb("#C93A3F"), f.getSize() * 1.12) for r in rows] + [("", f, INK, 34)]
            for tx in ins["lines"]:
                f, rows = fit(tx, COMIC, 66, 680, 1)
                if f.getSize() < 44:
                    f, rows = fit(tx, COMIC, 60, 660, 2)
                todo += [(r, f, INK, f.getSize() * 1.2) for r in rows] + [("", f, INK, 18)]
            y = -sum(q[3] for q in todo) / 2
            for tx, f, col, h in todo:
                c.drawString(tx, -f.measureText(tx) / 2, y + h * .75, f, fill(col)); y += h
        c.restore()

    def captions(self, c, b, t):
        g = next((g for g, n in zip(b["groups"], b["groups"][1:] + [None]) if n is None or t < n[0][1]), None)
        if not g or t > b["speech_end"] + .3:
            return
        size = 92; f = skia.Font(BLACK, size)
        words = [w[0] for w in g]; rows = wrap(" ".join(words), f, 900)
        while any(f.measureText(r) > 920 for r in rows):
            size -= 6; f = skia.Font(BLACK, size)
        hi = self.accent if b["speaker"] == "narrator" else None
        hi = rgb(hi) if hi else rgb(BRIGHT[self.cast[b["speaker"]]["outfit_color"]])
        k = .88 + .12 * pop((t - g[0][1]) / .12 + .3)
        c.save(); c.translate(W / 2, 1420); c.scale(k, k); n = 0
        for r, row in enumerate(rows):
            x, y = -f.measureText(row) / 2, (r - (len(rows) - 1) / 2) * size * 1.12
            for w in row.split():
                on = g[n][1] <= t and (n + 1 == len(g) or t < g[n + 1][1])
                c.drawString(w, x, y, f, line(INK, 26)); c.drawString(w, x, y, f, fill(hi if on else rgb("#FFFFFF")))
                x += f.measureText(w + " "); n += 1
        c.restore()

    def label(self, c, text, y, k, size, back, rows_max=3):
        f, rows = fit(text, BLACK, size, 800, rows_max); h = size_h = f.getSize() * 1.16
        w = max(f.measureText(r) for r in rows) + 90; tall = size_h * len(rows) + 60
        c.save(); c.translate(W / 2, y); c.rotate(-2); c.scale(k, k)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-w / 2 + 12, -tall / 2 + 14, w / 2 + 12, tall / 2 + 14), 24, 24), fill(INK))
        p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-w / 2, -tall / 2, w / 2, tall / 2), 24, 24)); shape(c, p, rgb(back))
        for i, r in enumerate(rows):
            c.drawString(r, -f.measureText(r) / 2, -tall / 2 + 30 + h * (i + .8), f, fill(INK))
        c.restore()

    def title(self, c, t):
        self.label(c, self.s["title"], 280, 1.0 if t < 2.75 else max(.01, 1 - (t - 2.75) / .25), 72, self.accent)

    def outro(self, c, t):
        self.label(c, self.s["question"], 330, max(.01, pop(t / .3)), 70, "#FFFDF8", 2)
        f = skia.Font(BLACK, 40); n = self.cfg["channel_name"]
        c.drawString(n, W / 2 - f.measureText(n) / 2, 205, f, line(INK, 14)); c.drawString(n, W / 2 - f.measureText(n) / 2, 205, f, fill(rgb("#FFFFFF")))


    def follow(self, c, t, f):
        """The ending: Follow for more, with every handle."""
        c.clear(rgb("#FF7A59")); p = fill(rgb("#FF9377"))
        c.save(); c.translate(W / 2, 860); c.rotate(t * 8)
        for k in range(16):
            c.save(); c.rotate(k * 22.5); r = skia.Path(); r.moveTo(0, 0); r.lineTo(1500, -145); r.lineTo(1500, 145); r.close(); c.drawPath(r, p); c.restore()
        c.restore()
        who = [x["id"] for x in self.s["cast"] if x["id"] not in ("judge", "dottie", "rain")][:3]; n = len(who)
        xs, s = {1: ([540], 1.1), 2: ([300, 780], 1.0), 3: ([200, 540, 880], .82)}[n]
        for j, (w, x) in enumerate(zip(who, xs)):
            up = (1 - pop((t - .08 * j) / .35)) * 700; sd = sum(map(ord, w)) % 7 + 1
            m = float(self.mouth[min(f, len(self.mouth) - 1)]) if w == "me" else 0
            c.save(); c.translate(x, 1590 + up - abs(math.sin(t * 5 + j)) * 14); c.scale(s, s)
            person(c, self.cast[w], "happy", m, 1.0 if (t + sd * .7) % 3.4 < .1 else 0, t, 0, sd); c.restore()
        fnt, rows = fit(self.cfg["outro_title"], BLACK, 150, 940, 2); k = pop(t / .3)
        c.save(); c.translate(W / 2, 330); c.scale(max(k, .01), max(k, .01)); size = fnt.getSize()
        for j, r in enumerate(rows):
            x, y = -fnt.measureText(r) / 2, (j - (len(rows) - 1) / 2) * size * 1.05 + size * .36
            c.drawString(r, x + 8, y + 9, fnt, line(INK, 34)); c.drawString(r, x, y, fnt, line(INK, 34)); c.drawString(r, x, y, fnt, fill(rgb("#FFF8EC")))
        c.restore()
        chips = ["#5FD3BC", "#F7C843", "#FF9CC2"]
        for j, (site, handle) in enumerate(self.cfg["handles"].items()):
            slide = (1 - pop((t - .2 - .14 * j) / .3)) * W * (1 if j % 2 else -1); y = 590 + j * 142
            c.save(); c.translate(slide, y)
            b = skia.Path(); b.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(70, 0, 1010, 116), 34, 34)); shape(c, b, rgb("#FFFDF8"))
            b = skia.Path(); b.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(70, 0, 312, 116), 34, 34)); shape(c, b, rgb(chips[j % 3]))
            g = skia.Font(BLACK, 38); c.drawString(site, 191 - g.measureText(site) / 2, 72, g, fill(INK))
            g, _ = fit("@" + handle, BLACK, 52, 650, 1); c.drawString("@" + handle, 338, 58 + g.getSize() * .36, g, fill(INK)); c.restore()


def still(film, seconds, path):
    s = skia.Surface(W, H); film.draw(s.getCanvas(), int(seconds * FPS)); s.makeImageSnapshot().save(path, skia.kPNG)


def render(film, wav, path):
    tmp = path[:-4] + ".tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                          "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", "48000", "-ac", "2", "-c:a", "aac", "-b:a", "160k",
                          "-shortest", "-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
    info = skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType)
    buf = bytearray(W * H * 4); s = skia.Surface.MakeRasterDirect(info, buf, W * 4)
    for f in range(film.frames):
        film.draw(s.getCanvas(), f); p.stdin.write(buf)
    p.stdin.close()
    if p.wait():
        raise RuntimeError("ffmpeg could not finish the video")
    os.replace(tmp, path)
