"""Draws the cast. Coordinates: (0,0) is the base of the neck, y grows downward."""
import math
import skia
from .options import SKINS, HAIR_COLORS, OUTFIT_COLORS

INK = 0xFF2B1B33


def rgb(h, k=1.0):
    h = h.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    if k <= 1:
        r, g, b = (int(v * k) for v in (r, g, b))
    else:
        r, g, b = (int(v + (255 - v) * (k - 1)) for v in (r, g, b))
    return skia.Color(r, g, b)


def fill(color):
    return skia.Paint(Color=color, AntiAlias=True)


def line(color, width):
    return skia.Paint(Color=color, AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=width,
                      StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)


OUT = 9


def shape(c, path, color):
    c.drawPath(path, fill(color))
    c.drawPath(path, line(INK, OUT))


def oval(cx, cy, rx, ry):
    return skia.Path().addOval(skia.Rect.MakeLTRB(cx - rx, cy - ry, cx + rx, cy + ry))


# brow tilt (+ = angry), brow lift, lid cover, mouth curve, eye size, default pose
FACE = {
    "neutral":    (0, 0, .12, .25, 1.0, "idle"),
    "happy":      (-4, 8, .05, .95, 1.0, "hips"),
    "smug":       (6, 4, .42, .75, 1.0, "cross"),
    "angry":      (24, -12, .22, -.75, 1.0, "hips"),
    "shocked":    (-8, 34, 0, -.2, 1.22, "cheeks"),
    "sad":        (-22, 6, .28, -.8, 1.0, "idle"),
    "nervous":    (-18, 14, 0, -.35, 1.06, "clasp"),
    "laughing":   (-6, 18, 1.0, 1.0, 1.0, "shrug"),
    "suspicious": (14, -4, .5, -.25, 1.0, "think"),
}
# per side: (elbow, hand); the left side is mirrored
ARMS = {
    "idle":   (((238, 330), (200, 560)),) * 2,
    "hips":   (((345, 320), (205, 470)),) * 2,
    "shrug":  (((290, 330), (375, 150)),) * 2,
    "cross":  (((245, 350), (-70, 350)), ((245, 370), (-60, 290))),
    "cheeks": (((290, 250), (165, -70)),) * 2,
    "clasp":  (((250, 330), (28, 330)),) * 2,
    "think":  (((250, 350), (-60, 370)), ((235, 310), (75, 5))),
}


def head_path(grow=0):
    p, g = skia.Path(), grow
    p.moveTo(0, -385 - g)
    p.cubicTo(110 + g, -385 - g, 152 + g, -300, 148 + g, -205)
    p.cubicTo(145 + g, -95 + g, 80 + g, -30 + g, 0, -30 + g)
    p.cubicTo(-80 - g, -30 + g, -145 - g, -95 + g, -148 - g, -205)
    p.cubicTo(-152 - g, -300, -110 - g, -385 - g, 0, -385 - g)
    p.close()
    return p


def hair_cap(style):
    """Front hair: the head outline grown a little, cut by a hairline."""
    cut = skia.Path()
    cut.moveTo(-260, -520); cut.lineTo(260, -520)
    if style == "bob":
        cut.lineTo(260, -190); cut.lineTo(142, -190); cut.quadTo(132, -268, 118, -272)
        cut.quadTo(0, -292, -118, -272); cut.quadTo(-132, -268, -142, -190); cut.lineTo(-260, -190)
    elif style in ("long", "ponytail"):
        cut.lineTo(260, -200); cut.lineTo(138, -200); cut.quadTo(128, -300, 40, -342)
        cut.quadTo(-50, -262, -140, -210); cut.lineTo(-260, -210)
    elif style == "slick":
        cut.lineTo(260, -240); cut.lineTo(140, -240); cut.quadTo(110, -345, 0, -332)
        cut.quadTo(-110, -345, -140, -240); cut.lineTo(-260, -240)
    else:
        cut.lineTo(260, -225); cut.lineTo(140, -225); cut.quadTo(128, -300, 60, -305)
        cut.quadTo(-20, -285, -90, -310); cut.quadTo(-132, -290, -140, -225); cut.lineTo(-260, -225)
    cut.close()
    return skia.Op(head_path(14), cut, skia.PathOp.kIntersect_PathOp)


def capsule(c, x, y1, y2, w, col, n=0):
    p = skia.Path(); p.moveTo(x, y1); p.lineTo(x, y2)
    c.drawPath(p, line(INK, w + OUT)); c.drawPath(p, line(col, w - OUT))
    for k in range(1, n):
        y = y1 + (y2 - y1) * k / n; c.drawLine(x - w * .3, y - 8, x + w * .3, y + 8, line(INK, 6))


def hair_back(c, style, col, sway):
    if style == "afro":
        shape(c, oval(sway * .3, -300, 218, 196), col)
    elif style == "braids":
        for s in (-1, 1):
            capsule(c, s * 158 + sway, -230, 150, 54, col, 7)
            shape(c, oval(s * 158 + sway, 172, 17, 20), 0xFFF7C843)
    elif style == "locs":
        for k in range(-4, 5):
            capsule(c, k * 42 + sway * .6, -330 + abs(k) * 16, 40 - abs(k) * 8, 36, col)
    elif style == "pigtails":
        for s in (-1, 1):
            shape(c, oval(s * 208 + sway * s, -270, 62, 88), col)
    elif style == "flat_top":
        p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-146, -436, 146, -250), 40, 40)); shape(c, p, col)
    elif style == "mohawk":
        p = skia.Path(); p.moveTo(-58, -330)
        for x, y in [(-74, -440), (-38, -430), (-30, -520), (6, -470), (34, -526), (44, -440), (80, -448), (58, -330)]:
            p.lineTo(x, y)
        p.close(); shape(c, p, col)
    elif style == "wavy":
        p = oval(0, -270, 180, 145)
        for k in range(5):
            for s in (-1, 1):
                p = skia.Op(p, oval(s * (166 + (12 if k % 2 else 0)) + sway * k / 4, -250 + k * 66, 56, 52), skia.PathOp.kUnion_PathOp)
        shape(c, p, col)
    elif style == "headscarf":
        p = skia.Path(); p.moveTo(0, -416)
        p.cubicTo(210, -416, 190, -190, 176, -40); p.cubicTo(190, 40, 150, 110, 40, 132); p.lineTo(-60, 120)
        p.cubicTo(-160, 90, -190, 30, -176, -40); p.cubicTo(-190, -190, -210, -416, 0, -416); p.close(); shape(c, p, col)
    if style == "long":
        p = skia.Path(); p.moveTo(0, -410)
        p.cubicTo(200, -410, 190, -200, 205 + sway, 60); p.quadTo(120, 110, 60, 60); p.lineTo(-60, 60)
        p.quadTo(-120, 110, -205 + sway, 60); p.cubicTo(-190, -200, -200, -410, 0, -410); p.close()
        shape(c, p, col)
    elif style == "bob":
        p = skia.Path(); p.moveTo(0, -412)
        p.cubicTo(205, -412, 190, -230, 196 + sway, -62); p.quadTo(130, -30, 90, -60); p.lineTo(-90, -60)
        p.quadTo(-130, -30, -196 + sway, -62); p.cubicTo(-190, -230, -205, -412, 0, -412); p.close()
        shape(c, p, col)
    elif style == "bun":
        shape(c, oval(sway * .5, -440, 74, 66), col)
    elif style == "ponytail":
        p = skia.Path(); p.moveTo(70, -380)
        p.cubicTo(230, -450, 300 + sway, -250, 225 + sway * 2, -70); p.cubicTo(200, -180, 180, -260, 90, -300); p.close()
        shape(c, p, col)
    elif style == "curly":
        p = skia.Path()
        for k in range(11):
            a = math.pi + math.pi * k / 10
            q = oval(math.cos(a) * 150, -262 + math.sin(a) * 135, 66, 62)
            p = skia.Op(p, q, skia.PathOp.kUnion_PathOp)
        p = skia.Op(p, oval(0, -280, 150, 120), skia.PathOp.kUnion_PathOp)
        shape(c, p, col)
    elif style == "spiky":
        p = skia.Path(); p.moveTo(-160, -230)
        for x, y in [(-205, -330), (-140, -335), (-150, -440), (-70, -400), (-25, -490), (30, -405),
                     (110, -460), (120, -365), (200, -360), (160, -230)]:
            p.lineTo(x, y)
        p.close(); shape(c, p, col)
    elif style == "balding":
        for s in (-1, 1):
            shape(c, oval(s * 146, -228, 34, 58), col)


def arm(c, side, elbow, hand, sleeve, skin, wob):
    s = side
    p = skia.Path(); p.moveTo(s * 172, 120)
    ex, ey = elbow; hx, hy = hand
    p.quadTo(s * (ex + 25), ey + wob, s * hx, hy + wob)
    c.drawPath(p, line(INK, 96)); c.drawPath(p, line(sleeve, 78))
    shape(c, oval(s * hx, hy + wob, 45, 43), skin)


def person(c, who, emotion, mouth, blink, t, look=0.0, seed=0, act=None, since=9.0):
    tilt, lift, lid, curve, big, pose = FACE[emotion]
    skin, hair = rgb(SKINS[who["skin"]]), rgb(HAIR_COLORS[who["hair_color"]])
    cloth, dark = rgb(OUTFIT_COLORS[who["outfit_color"]]), rgb(OUTFIT_COLORS[who["outfit_color"]], .72)
    style, out, acc = who["hair"], who["outfit"], who["accessory"]
    breathe = math.sin(t * 2.4 + seed)
    nod = math.sin(t * 7 + seed) * 5 * mouth + (math.sin(t * 22) * 6 if emotion == "laughing" else 0)
    shiver = math.sin(t * 40) * 2.5 if emotion in ("nervous", "angry") else 0
    tall, wide = who.get("height", 1.0), {"slim": .9, "broad": 1.13}.get(who.get("build"), 1.0)
    c.save(); c.translate(shiver, breathe * 4 + (1 - tall) * 900); c.scale(tall, tall)

    def head_space():
        c.save(); c.translate(0, nod)
        c.rotate(math.sin(t * 1.3 + seed) * 1.6 + look * 2.5, 0, -40)

    head_space(); hair_back(c, style, hair, math.sin(t * 2 + seed) * 6); c.restore()

    # body
    c.save(); c.scale(wide, 1)
    neck = skia.Path(); neck.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-48, -70, 48, 70), 30, 30))
    shape(c, neck, rgb(SKINS[who["skin"]], .88))
    b = skia.Path(); b.moveTo(-62, 18)
    b.cubicTo(-150, 34, -215, 60, -222, 170); b.lineTo(-205, 1100 if tall > .8 else 2000); b.lineTo(205, 1100 if tall > .8 else 2000); b.lineTo(222, 170)
    b.cubicTo(215, 60, 150, 34, 62, 18); b.quadTo(0, 86, -62, 18); b.close()
    shape(c, b, cloth)
    c.save(); c.clipPath(b, True)
    if out == "suit":
        v = skia.Path(); v.moveTo(-66, 10); v.lineTo(0, 330); v.lineTo(66, 10); v.close()
        shape(c, v, rgb("#FFFDF8"))
        if acc != "bowtie":
            tie = skia.Path(); tie.moveTo(-20, 62); tie.lineTo(20, 62); tie.lineTo(13, 96); tie.lineTo(27, 230)
            tie.lineTo(0, 275); tie.lineTo(-27, 230); tie.lineTo(-13, 96); tie.close(); shape(c, tie, rgb("#E5484D"))
        for s in (-1, 1):
            l = skia.Path(); l.moveTo(s * 66, 10); l.lineTo(s * 132, 150); l.lineTo(s * 88, 170); l.lineTo(0, 335); l.close()
            shape(c, l, dark)
    elif out == "hoodie":
        for s in (-1, 1):
            c.drawLine(s * 34, 80, s * 40, 200, line(rgb("#FFFDF8"), 9))
        pk = skia.Path(); pk.moveTo(-120, 560); pk.lineTo(-80, 420); pk.lineTo(80, 420); pk.lineTo(120, 560); pk.close()
        shape(c, pk, dark)
    elif out == "apron":
        a = skia.Path(); a.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-120, 170, 120, 1200), 30, 30))
        shape(c, a, rgb("#FFF6E3"))
        for s in (-1, 1):
            c.drawLine(s * 105, 180, s * 62, 20, line(INK, 26)); c.drawLine(s * 105, 180, s * 62, 20, line(rgb("#FFF6E3"), 12))
    elif out == "sweater":
        for y in range(190, 1100 if tall > .8 else 2000, 120):
            z = skia.Path(); z.moveTo(-240, y)
            for k in range(1, 13):
                z.lineTo(-240 + k * 40, y + (26 if k % 2 else 0))
            c.drawPath(z, line(rgb("#FFFDF8"), 12))
    elif out == "dress":
        for y in range(150, 1100, 90):
            for x in range(-200, 201, 90):
                c.drawCircle(x + (45 if (y // 90) % 2 else 0), y, 13, fill(rgb("#FFFDF8")))
    else:
        c.drawLine(0, 80, 0, 1100, line(dark, 8))
        for y in range(140, 1100, 95):
            c.drawCircle(0, y, 9, fill(rgb("#FFFDF8")))
        for s in (-1, 1):
            k = skia.Path(); k.moveTo(s * 64, 8); k.lineTo(s * 88, 92); k.lineTo(0, 78); k.close(); shape(c, k, dark)
    c.restore()
    if acc == "pearls":
        for k in range(-4, 5):
            shape(c, oval(k * 17, 52 - k * k * 2.6 + 28, 11, 11), rgb("#FFF9EC"))

    if acc == "officer":
        shape(c, oval(108, 190, 32, 36), rgb("#F7C843")); c.drawCircle(108, 190, 12, fill(INK))
    if acc == "bowtie":
        for s in (-1, 1):
            t2 = skia.Path(); t2.moveTo(0, 66); t2.lineTo(s * 62, 34); t2.lineTo(s * 62, 100); t2.close(); shape(c, t2, rgb("#F7C843"))
        shape(c, oval(0, 67, 14, 16), rgb("#F7C843"))
    c.restore()

    # head
    head_space()
    for s in (-1, 1) if style != "headscarf" else ():
        shape(c, oval(s * 148, -195, 26, 34), skin)
        if acc in ("earrings", "pearls"):
            shape(c, oval(s * 154, -146, 12, 12), rgb("#F7C843"))
    shape(c, head_path(), skin)
    c.save(); c.clipPath(head_path(), True)
    blush = fill(rgb("#E5484D")); blush.setAlphaf(.34 if emotion in ("angry", "laughing", "nervous") else .16)
    for s in (-1, 1):
        c.drawPath(oval(s * 92, -128, 34, 22), blush)
    if acc == "freckles":
        for s in (-1, 1):
            for x, y in ((70, -150), (92, -160), (112, -146), (84, -134), (104, -128)):
                c.drawCircle(s * x, y, 5, fill(rgb(SKINS[who["skin"]], .7)))
    if who.get("age") == "older":
        for s in (-1, 1):
            w = skia.Path(); w.moveTo(s * 30, -158); w.quadTo(s * 58, -146, s * 88, -160); c.drawPath(w, line(rgb(SKINS[who["skin"]], .72), 6))
            w = skia.Path(); w.moveTo(s * 74, -118); w.quadTo(s * 86, -96, s * 76, -72); c.drawPath(w, line(rgb(SKINS[who["skin"]], .72), 6))
    if acc == "goatee":
        shape(c, oval(0, -48, 34, 30), hair)
    if acc == "beard":
        bd = skia.Path(); bd.moveTo(-170, -190); bd.quadTo(-110, -128, -62, -140); bd.quadTo(0, -160, 62, -140)
        bd.quadTo(110, -128, 170, -190); bd.lineTo(170, 20); bd.lineTo(-170, 20); bd.close(); shape(c, bd, hair)
    c.restore()

    # eyes
    for s in (-1, 1):
        ex, ey, rx, ry = s * 56, -212, 35 * big, 41 * big
        e = oval(ex, ey, rx, ry)
        c.drawPath(e, fill(rgb("#FFFFFF")))
        c.save(); c.clipPath(e, True)
        px, r = ex + look * 15, 17 if emotion != "shocked" else 11
        c.drawCircle(px, ey + 3, r, fill(INK)); c.drawCircle(px + 5, ey - 4, r * .33, fill(rgb("#FFFFFF")))
        cover = max(lid, blink)
        if 0 < cover < 1:
            c.save(); c.rotate(-s * tilt * .5, ex, ey)
            y = ey - ry + 2 * ry * cover
            c.drawRect(skia.Rect.MakeLTRB(ex - 70, ey - 90, ex + 70, y), fill(rgb(SKINS[who["skin"]], .9)))
            c.drawLine(ex - 70, y, ex + 70, y, line(INK, 8)); c.restore()
        c.restore()
        if cover >= 1:
            c.drawPath(oval(ex, ey, rx + 4, ry + 4), fill(skin))
            a = skia.Path(); up = -1 if emotion == "laughing" else .5
            a.moveTo(ex - 32, ey + 6); a.quadTo(ex, ey + 6 + 40 * up, ex + 32, ey + 6); c.drawPath(a, line(INK, 10))
        else:
            c.drawPath(e, line(INK, 8))
        c.save(); c.translate(ex, ey - 66 - lift); c.rotate(-s * tilt)
        c.drawLine(-32, 0, 32, 0, line(rgb(HAIR_COLORS["darkbrown" if style == "headscarf" else who["hair_color"]], .72), 17)); c.restore()

    n = skia.Path(); n.moveTo(-4, -178); n.quadTo(24, -150, -6, -146); c.drawPath(n, line(rgb(SKINS[who["skin"]], .62), 9))

    # mouth
    my = -96
    if mouth > .12 or emotion in ("shocked", "laughing"):
        o = max(mouth, .55 if emotion == "shocked" else .5 if emotion == "laughing" else 0)
        w = 30 if emotion == "shocked" else 46 + 8 * curve
        m = skia.Path()
        if emotion == "shocked":
            m = oval(0, my + 4, w, 14 + 34 * o)
        else:
            up = 14 * curve
            m.moveTo(-w, my - up); m.quadTo(0, my - up + 12 * max(curve, 0) - 14 * max(-curve, 0), w, my - up)
            m.cubicTo(w - 2, my + 14 + 52 * o, -w + 2, my + 14 + 52 * o, -w, my - up); m.close()
        c.drawPath(m, fill(rgb("#6E1F36")))
        c.save(); c.clipPath(m, True)
        c.drawPath(oval(0, my + 26 + 38 * o, 32, 22), fill(rgb("#F0687A")))
        if emotion != "shocked":
            c.drawRect(skia.Rect.MakeLTRB(-70, my - 40, 70, my + 1), fill(rgb("#FFFFFF")))
        c.restore(); c.drawPath(m, line(INK, 8))
    else:
        m = skia.Path(); m.moveTo(-40, my - 12 * curve)
        m.quadTo(12 if emotion == "smug" else 0, my + 34 * curve, 40, my - (24 if emotion == "smug" else 12) * curve)
        c.drawPath(m, line(rgb("#F3C9B5") if acc == "beard" else INK, 10))
    if acc == "mustache":
        q = skia.Path(); q.moveTo(0, -136); q.cubicTo(30, -160, 74, -140, 86, -112); q.cubicTo(50, -112, 24, -108, 0, -122)
        q.cubicTo(-24, -108, -50, -112, -86, -112); q.cubicTo(-74, -140, -30, -160, 0, -136); q.close(); shape(c, q, hair)

    if style == "headscarf":
        shape(c, skia.Op(head_path(16), oval(0, -188, 124, 146), skia.PathOp.kDifference_PathOp), hair)
    elif style == "mohawk":
        cut = skia.Path().addRect(skia.Rect.MakeLTRB(-52, -520, 52, -322))
        shape(c, skia.Op(head_path(6), cut, skia.PathOp.kIntersect_PathOp), hair)
    elif style not in ("bald", "balding"):
        shape(c, hair_cap({"pigtails": "long", "wavy": "long", "braids": "slick", "locs": "slick"}.get(style, style)), hair)
    if acc == "sunglasses":
        for s in (-1, 1):
            g = skia.Path(); g.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(s * 60 - 52, -372, s * 60 + 52, -302), 30, 30)); shape(c, g, rgb("#3A3550"))
            c.drawLine(s * 60 - 22, -352, s * 60 - 4, -330, line(rgb("#8E88B0"), 8))
        c.drawLine(-10, -342, 10, -342, line(INK, 11))
    if acc == "headphones":
        a = skia.Path(); a.moveTo(-160, -205); a.cubicTo(-165, -470, 165, -470, 160, -205)
        c.drawPath(a, line(INK, 34)); c.drawPath(a, line(rgb("#F7C843"), 18))
        for s in (-1, 1):
            shape(c, oval(s * 162, -196, 34, 50), rgb("#F7C843"))
    if acc == "beanie":
        cut = skia.Path().addRect(skia.Rect.MakeLTRB(-260, -560, 260, -300))
        shape(c, skia.Op(head_path(26), cut, skia.PathOp.kIntersect_PathOp), rgb("#F58A3C"))
        br = skia.Path(); br.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-168, -330, 168, -276), 24, 24)); shape(c, br, rgb("#D96F22"))
    if acc == "officer":
        cut = skia.Path().addRect(skia.Rect.MakeLTRB(-260, -560, 260, -318))
        crown = skia.Path(); crown.moveTo(-158, -318); crown.cubicTo(-215, -400, -190, -470, 0, -476); crown.cubicTo(190, -470, 215, -400, 158, -318); crown.close(); shape(c, crown, rgb("#4A5578"))
        band = skia.Path(); band.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-160, -340, 160, -292), 14, 14)); shape(c, band, rgb("#262D47"))
        brim = skia.Path(); brim.moveTo(-150, -294); brim.quadTo(0, -330, 150, -294); brim.quadTo(120, -252, 0, -258); brim.quadTo(-120, -252, -150, -294); brim.close(); shape(c, brim, rgb("#1B2036"))
        eye = skia.Path(); eye.moveTo(-34, -388); eye.quadTo(0, -418, 34, -388); eye.quadTo(0, -358, -34, -388); eye.close(); shape(c, eye, rgb("#F7C843")); c.drawCircle(0, -388, 10, fill(INK))
    if acc == "hearing_aid":
        h = skia.Path(); h.moveTo(158, -228); h.quadTo(186, -205, 164, -168); c.drawPath(h, line(INK, 18)); c.drawPath(h, line(rgb("#F0687A"), 9))
    if acc == "glasses":
        for s in (-1, 1):
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(s * 56 - 50, -262, s * 56 + 50, -164), 28, 28), line(INK, 11))
        c.drawLine(-8, -216, 8, -216, line(INK, 11))
    if acc == "cap":
        cut = skia.Path().addRect(skia.Rect.MakeLTRB(-260, -520, 260, -296))
        shape(c, skia.Op(head_path(22), cut, skia.PathOp.kIntersect_PathOp), rgb("#E5484D"))
        br = skia.Path(); br.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-60, -312, 230, -280), 16, 16)); shape(c, br, rgb("#B9363B"))

    # little reaction marks
    if emotion == "nervous":
        d = (t * .8 + seed) % 1
        s = skia.Path(); s.moveTo(172, -330 + d * 120); s.cubicTo(200, -285 + d * 120, 150, -275 + d * 120, 172, -330 + d * 120)
        shape(c, s, rgb("#8FD3F4"))
    elif emotion == "angry":
        c.save(); c.translate(178, -372); k = 1 + .12 * math.sin(t * 12); c.scale(k, k)
        for a in range(4):
            c.save(); c.rotate(a * 90 + 20); z = skia.Path(); z.moveTo(9, 32); z.quadTo(9, 9, 32, 9); c.drawPath(z, line(rgb("#E5484D"), 11)); c.restore()
        c.restore()
    elif emotion == "laughing":
        for s in (-1, 1):
            shape(c, oval(s * 112, -196 + 8 * math.sin(t * 14 + s), 13, 17), rgb("#8FD3F4"))
    c.restore()

    c.scale(wide, 1)
    sides = ARMS[pose]
    if act == "salute":                     # the hand snaps up to the brow
        k = min(1, max(0, (since - .15) / .22)); k = 1 - (1 - k) ** 3; (e0, h0) = ARMS["idle"][1]
        e1, h1 = (380, 60), (132, -262)
        sides = (ARMS["idle"][0], (tuple(a + (b - a) * k for a, b in zip(e0, e1)), tuple(a + (b - a) * k for a, b in zip(h0, h1))))
    for s, (elbow, hand), ph in ((-1, sides[0], 0), (1, sides[1], 1.4)):
        arm(c, s, elbow, hand, cloth, skin, math.sin(t * (6 if mouth > .1 else 2.2) + ph + seed) * (9 if mouth > .1 else 4))
    c.restore()
