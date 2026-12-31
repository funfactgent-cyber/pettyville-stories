"""Backdrops, drawn once per scene and reused. Heads sit around y 500-1000, so detail lives above that."""
import random
import skia
from .people import rgb, fill, line, oval

W, H = 1080, 1920
PAL = {
    "office": [("#BFD9E8", "#8FB6CC"), ("#D9E2C9", "#B3C49A"), ("#E3D3E8", "#C2A9CC")],
    "kitchen": [("#FFE2A8", "#F4C46F"), ("#CDEBD9", "#96CDB0"), ("#FBD3C4", "#EDA88F")],
    "living_room": [("#F6CBB2", "#E3A184"), ("#BFD5D0", "#8FB4AC"), ("#E9D3A5", "#CFB073")],
    "restaurant": [("#8E3B46", "#6B2833"), ("#2F5D62", "#214548"), ("#5B4B8A", "#433669")],
    "wedding": [("#FBE4E8", "#F2C3CC"), ("#E8EDF9", "#C4D0EC"), ("#F7EBD5", "#E6CFA5")],
    "street": [("#A9DDF0", "#7FA7B8"), ("#FAD6A5", "#C99B6B"), ("#C9D8F5", "#8C9EC9")],
    "classroom": [("#F3E3BC", "#D9BE83"), ("#CFE6D4", "#9FC7A8")],
    "store": [("#D6F0EE", "#9AD0CB"), ("#FDE3C0", "#F2BA7C")],
    "bedroom": [("#C8C3EA", "#9A92CC"), ("#F4C9D6", "#DB9AB0"), ("#BFDCE6", "#8DB9C9")],
    "backyard": [("#AEE3F5", "#86C06A"), ("#FFE0B5", "#9DBE62")],
    "archive": [("#3C4660", "#252C42")],
    "court": [("#8C5A3C", "#5C3A2E")],
    "lake": [("#2C4A6E", "#1C2F4A")],
    "clocktower": [("#7FA9C9", "#5A5866")],
    "hallway": [("#D9C9B4", "#B79F82"), ("#C3D3CB", "#94ADA0")],
}

# A clear bit of wall above everyone's heads, where something odd can sit.
SPOT = {"office": (525, 420), "kitchen": (545, 640), "living_room": (675, 330), "restaurant": (510, 560), "wedding": (540, 470), "street": (540, 560),
        "classroom": (540, 560), "store": (540, 170), "bedroom": (540, 380), "backyard": (640, 610), "hallway": (540, 330)}


def box(c, l, t, r, b, col, rad=10):
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(l, t, r, b), rad, rad), fill(rgb(col)))


def window(c, l, t, r, b, sky):
    box(c, l - 18, t - 18, r + 18, b + 18, "#FFFDF8", 12); box(c, l, t, r, b, sky, 4)
    m = (l + r) / 2
    box(c, m - 7, t, m + 7, b, "#FFFDF8", 0); box(c, l, (t + b) / 2 - 7, r, (t + b) / 2 + 7, "#FFFDF8", 0)


def plant(c, x, y, s=1.0):
    for dx, dy in [(-70, -150), (-35, -210), (10, -230), (50, -190), (80, -130)]:
        p = skia.Path(); p.moveTo(x, y); p.quadTo(x + dx * s * 1.3, y + dy * s * .5, x + dx * s, y + dy * s)
        p.quadTo(x + dx * s * .2, y + dy * s * .7, x, y); c.drawPath(p, fill(rgb("#3F8F5F")))
    p = skia.Path(); p.moveTo(x - 60 * s, y); p.lineTo(x + 60 * s, y); p.lineTo(x + 42 * s, y + 110 * s); p.lineTo(x - 42 * s, y + 110 * s); p.close()
    c.drawPath(p, fill(rgb("#D9734E")))


def frame(c, l, t, r, b, col):
    box(c, l, t, r, b, "#5C4033", 8); box(c, l + 16, t + 16, r - 16, b - 16, "#FFF6E3", 2)
    c.drawCircle((l + r) / 2, (t + b) / 2, min(r - l, b - t) * .22, fill(rgb(col)))


def lamp(c, x, y, col="#F7C843"):
    c.drawLine(x, 0, x, y, line(rgb("#3B2A3F"), 7))
    p = skia.Path(); p.moveTo(x - 40, y); p.lineTo(x + 40, y); p.lineTo(x + 85, y + 80); p.lineTo(x - 85, y + 80); p.close()
    c.drawPath(p, fill(rgb(col)))


def draw(place, time, seed):
    rnd = random.Random(f"{place}{seed}")
    wall, low = rnd.choice(PAL[place])
    sky = {"day": "#BDE8F7", "evening": "#F9A66C", "night": "#2C3566"}[time]
    pop = ["#E5484D", "#F58A3C", "#F7C843", "#3FA66B", "#3E7BDB", "#8A5BD1"]
    surf = skia.Surface(W, H); c = surf.getCanvas(); c.clear(rgb(wall))
    floor = 1180
    if place in ("street", "backyard", "lake", "clocktower"):
        c.clear(rgb(sky if time != "day" else wall))
        c.drawCircle(840, 270, 85, fill(rgb("#FFF3C9" if time != "day" else "#FFE07A")))
        if time == "night":
            for _ in range(40):
                c.drawCircle(rnd.randint(0, W), rnd.randint(40, 600), rnd.choice([3, 4, 6]), fill(rgb("#FFF9E0")))
        else:
            for x, y in [(180, 260), (600, 170)]:
                for dx, r in [(-60, 45), (0, 65), (65, 48)]:
                    c.drawCircle(x + dx, y, r, fill(rgb("#FFFFFF")))
    if place == "street":
        x = -40
        while x < W:
            w, h = rnd.randint(210, 330), rnd.randint(620, 900); col = rnd.choice(["#D98E73", "#8FA8C9", "#C9A7C7", "#E3B96B", "#86AFA0"])
            box(c, x, floor - h, x + w, floor + 20, col, 0)
            for wy in range(floor - h + 50, floor - 230, 130):
                for wx in range(int(x) + 35, int(x + w) - 60, 85):
                    box(c, wx, wy, wx + 48, wy + 75, "#FFE9A0" if time != "day" and rnd.random() < .6 else "#EAF6FB" if time == "day" else "#4A4E78", 4)
            box(c, x + w / 2 - 50, floor - 170, x + w / 2 + 50, floor, "#5C3A2E", 6); x += w + 6
        box(c, 0, floor, W, floor + 170, "#C9C3BD", 0); box(c, 0, floor + 170, W, H, "#5A5866", 0)
    elif place == "backyard":
        for x in range(-20, W, 92):
            p = skia.Path(); p.moveTo(x, 720); p.lineTo(x + 40, 670); p.lineTo(x + 80, 720); p.lineTo(x + 80, floor); p.lineTo(x, floor); p.close()
            c.drawPath(p, fill(rgb("#E9D9BE")))
        box(c, 0, 800, W, 835, "#D3BE9A", 0)
        c.drawRect(skia.Rect.MakeLTRB(110, 420, 170, floor), fill(rgb("#7A4F35")))
        for dx, dy, r in [(-90, 0, 130), (40, -70, 150), (120, 40, 120)]:
            c.drawCircle(140 + dx, 400 + dy, r, fill(rgb("#5CA35B")))
        box(c, 0, floor - 60, W, H, low, 0)
    else:
        for k in range(0, W, 120) if place in ("bedroom", "hallway", "living_room") else []:
            c.drawRect(skia.Rect.MakeLTRB(k, 0, k + 60, floor), fill(rgb(wall, 1.12)))
        box(c, 0, floor, W, H, low, 0); box(c, 0, floor - 26, W, floor + 8, "#FFFDF8", 0)
    if place == "office":
        window(c, 90, 240, 450, 640, sky); box(c, 600, 250, 980, 520, "#FFFDF8", 8)
        for i in range(5):
            h = rnd.randint(40, 180); box(c, 640 + i * 66, 490 - h, 685 + i * 66, 490, rnd.choice(pop), 4)
        box(c, 40, 880, 1040, floor + 40, "#9AA7B8", 14); box(c, 70, 910, 520, floor + 40, "#AEBAC9", 8); box(c, 560, 910, 1010, floor + 40, "#AEBAC9", 8)
        plant(c, 930, 770, 1.0)
    elif place == "kitchen":
        box(c, 0, 180, 400, 520, "#FFFDF8", 8); box(c, 690, 180, W, 520, "#FFFDF8", 8)
        for x in (195, 885):
            c.drawLine(x, 190, x, 510, line(rgb(low), 6))
        window(c, 450, 220, 640, 520, sky)
        for y in range(560, 900, 70):
            for x in range(0, W, 110):
                box(c, x + 4 + (55 if y % 140 else 0), y + 4, x + 106 + (55 if y % 140 else 0), y + 66, "#FFF6E3", 4)
        box(c, 0, 900, W, 950, "#7A4F35", 0); box(c, 0, 950, W, floor + 60, "#FFFDF8", 0)
        box(c, 90, 760, 250, 900, "#E5484D", 24); plant(c, 940, 800, .8)
    elif place == "living_room":
        frame(c, 120, 260, 380, 560, rnd.choice(pop)); frame(c, 430, 320, 620, 520, rnd.choice(pop)); window(c, 730, 240, 980, 620, sky)
        box(c, 60, 860, 1020, floor + 120, rnd.choice(["#3E7BDB", "#3FA66B", "#8A5BD1"]), 70)
        c.drawLine(990, 640, 990, floor, line(rgb("#3B2A3F"), 12)); lamp(c, 990, 640)
    elif place == "restaurant":
        for x in (200, 540, 880):
            lamp(c, x, 240)
        box(c, 80, 460, 460, 840, "#FFF6E3", 10)
        for i in range(6):
            box(c, 120, 520 + i * 50, 120 + rnd.randint(150, 290), 534 + i * 50, low, 6)
        box(c, 560, 640, 1040, 662, "#5C3A2E", 0)
        for i in range(8):
            col = rnd.choice(pop); box(c, 580 + i * 56, 530, 616 + i * 56, 640, col, 12); box(c, 591 + i * 56, 490, 605 + i * 56, 540, col, 4)
        box(c, 0, 980, W, floor + 60, "#5C3A2E", 0)
    elif place == "wedding":
        arch = skia.Path(); arch.moveTo(190, floor); arch.lineTo(190, 620); arch.cubicTo(190, 180, 890, 180, 890, 620); arch.lineTo(890, floor)
        c.drawPath(arch, line(rgb("#FFFDF8"), 46))
        for k in range(46):
            m = skia.PathMeasure(arch, False); pos, _ = m.getPosTan(m.getLength() * k / 45)
            c.drawCircle(pos.x() + rnd.randint(-28, 28), pos.y() + rnd.randint(-28, 28), rnd.randint(20, 40), fill(rgb(rnd.choice(["#EE7FA8", "#FFC9D6", "#FFFFFF", "#5CA35B", "#E5484D"]))))
        for i in range(9):
            c.drawCircle(60 + i * 120, 120 + (30 if i % 2 else 0), 15, fill(rgb("#FFE07A")))
    elif place == "classroom":
        box(c, 80, 240, 1000, 700, "#7A4F35", 10); box(c, 110, 270, 970, 670, "#2F6B57", 4)
        for i in range(5):
            c.drawLine(160, 340 + i * 62, 160 + rnd.randint(260, 720), 340 + i * 62, line(rgb("#DDEFE6"), 9))
        box(c, 60, 900, 1020, floor + 60, "#B5764A", 12)
    elif place == "store":
        for y in (300, 540, 780, 1020):
            x = 40
            while x < 1000:
                w, h = rnd.randint(45, 85), rnd.randint(90, 170); box(c, x, y + 180 - h, x + w, y + 180, rnd.choice(pop), 10); x += w + 12
            box(c, 0, y + 180, W, y + 206, "#FFFDF8", 0)
    elif place == "bedroom":
        window(c, 620, 240, 960, 640, sky); frame(c, 140, 300, 400, 560, rnd.choice(pop))
        box(c, 40, 780, 860, floor + 200, "#7A4F35", 60); box(c, 90, 920, 430, 1090, "#FFFDF8", 50); box(c, 470, 920, 810, 1090, "#FFFDF8", 50)
        plant(c, 960, 900, 1.0)
    elif place == "court":
        for x in range(0, W, 180):
            box(c, x + 8, 60, x + 172, floor, "#7A4C32", 8); box(c, x + 30, 90, x + 150, floor - 40, "#94613F", 6)
        for x in (150, 930):
            box(c, x - 46, 200, x + 46, floor, "#E9D9BE", 10); box(c, x - 70, 170, x + 70, 215, "#FFF6E3", 8)
        c.drawCircle(540, 470, 150, fill(rgb("#F7C843"))); c.drawCircle(540, 470, 122, fill(rgb("#5C3A2E")))
        c.drawLine(470, 420, 610, 420, line(rgb("#F7C843"), 12)); c.drawLine(540, 390, 540, 550, line(rgb("#F7C843"), 12))
        for x in (470, 610):
            p = skia.Path(); p.moveTo(x - 38, 480); p.lineTo(x + 38, 480); p.lineTo(x, 520); p.close(); c.drawPath(p, fill(rgb("#F7C843")))
    elif place == "lake":
        for k in range(-1, 9):
            h = rnd.randint(260, 420); x = k * 140; p = skia.Path(); p.moveTo(x - 60, 860); p.lineTo(x + 70, 860 - h); p.lineTo(x + 200, 860); p.close(); c.drawPath(p, fill(rgb("#24402F" if time == "night" else "#3F7A55")))
        box(c, 0, 840, W, H, wall, 0)
        for _ in range(34):
            x, y = rnd.randint(-40, W), rnd.randint(870, 1500); c.drawLine(x, y, x + rnd.randint(60, 200), y, line(rgb(wall, 1.25), 7))
    elif place == "clocktower":
        for x, w, h, col in ((-40, 330, 420, "#C9A7C7"), (290, 160, 330, "#8FA8C9"), (640, 170, 350, "#E3B96B"), (800, 330, 450, "#86AFA0")):
            box(c, x, floor - h, x + w, floor, col, 0)
            for wy in range(floor - h + 40, floor - 120, 120):
                for wx in range(x + 30, x + w - 50, 80):
                    box(c, wx, wy, wx + 44, wy + 66, "#FFE9A0" if time != "day" and rnd.random() < .5 else "#4A4E78" if time != "day" else "#EAF6FB", 4)
        box(c, 400, 330, 680, floor, "#A86B52", 0); box(c, 380, 640, 700, 670, "#E9D9BE", 4)
        p = skia.Path(); p.moveTo(370, 335); p.lineTo(540, 130); p.lineTo(710, 335); p.close(); c.drawPath(p, fill(rgb("#5C3A5E")))
        c.drawCircle(540, 480, 122, fill(rgb("#5C3A2E"))); c.drawCircle(540, 480, 104, fill(rgb("#FFF3C9")))
        c.drawLine(540, 480, 540, 402, line(rgb("#2B1B33"), 11)); c.drawLine(540, 480, 566, 428, line(rgb("#2B1B33"), 15))
        box(c, 0, floor, W, H, low, 0); box(c, 0, floor, W, floor + 26, "#C9C3BD", 0)
    elif place == "archive":
        for row in range(9):
            for k in range(6):
                x, y = 12 + k * 178, 30 + row * 128
                box(c, x, y, x + 166, y + 116, "#56637F", 8); box(c, x + 8, y + 8, x + 158, y + 108, "#6C7A99", 6)
                box(c, x + 46, y + 24, x + 120, y + 52, "#FFF6E3", 4); c.drawCircle(x + 83, y + 80, 9, fill(rgb("#F7C843")))
        for x in (270, 810):
            lamp(c, x, 90, "#FFE9A0")
    elif place == "hallway":
        for x, n in [(70, "4A"), (620, "4B")]:
            col = rnd.choice(["#7A4F35", "#34426F", "#3F6B57", "#8E3B46"])
            box(c, x - 22, 300, x + 412, floor, "#FFFDF8", 6); box(c, x, 322, x + 390, floor, col, 4)
            c.drawCircle(x + 340, 780, 20, fill(rgb("#F7C843")))
            box(c, x + 135, 420, x + 255, 490, "#F7C843", 8)
    if time != "day":
        p = fill(rgb("#24224F" if time == "night" else "#C2542F")); p.setAlphaf(.34 if time == "night" else .13)
        c.drawRect(skia.Rect.MakeWH(W, H), p)
    # soften so people stand out
    img = surf.makeImageSnapshot(); s2 = skia.Surface(W, H)
    s2.getCanvas().drawImage(img, 0, 0, skia.SamplingOptions(), skia.Paint(ImageFilter=skia.ImageFilters.Blur(3.2, 3.2, skia.TileMode.kClamp)))
    return s2.makeImageSnapshot()
