"""The three original monsters of Pettyville, and the man in the yellow raincoat."""
import math, os
import skia
from .people import INK, fill, line, oval, rgb, shape

FONT = os.path.join(os.path.dirname(__file__), "..", "fonts", "ArchivoBlack-Regular.ttf")


def glow(c, x, y, r, col, a=.55):
    p = fill(rgb(col)); p.setAlphaf(a); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, r * .8)); c.drawCircle(x, y, r * 1.5, p)


def eye(c, x, y, r, col, t, k):
    shut = 1 if (t + k * .77) % 4.1 < .14 else 0
    glow(c, x, y, r, col); c.drawPath(oval(x, y, r, r * (.12 if shut else .8)), fill(rgb(col)))
    if not shut:
        c.drawPath(oval(x + math.sin(t * .9 + k) * r * .25, y, r * .2, r * .62), fill(INK))


def murk(c, t, hint=False):
    """The giant under the lake: a hill of mud and weeds with too many eyes."""
    body, weed = (rgb("#10201F"), rgb("#0B1716")) if hint else (rgb("#3B5A48"), rgb("#24402F"))
    b = math.sin(t * 1.1) * 14
    p = skia.Path(); p.moveTo(-620, 960); p.cubicTo(-560, 260, -430, 60 + b, -270, -40 + b); p.cubicTo(-200, -230 + b, 90, -300 + b, 210, -120 + b)
    p.cubicTo(420, -40 + b, 540, 280, 620, 960); p.close(); shape(c, p, body)
    for k in range(15):
        x = -430 + k * 62; y = -20 + abs(k - 7) ** 1.7 * 11 + b; s = math.sin(t * 1.6 + k) * 16
        w = skia.Path(); w.moveTo(x, y); w.quadTo(x + s, y + 90, x + s * 1.5, y + 150 + 40 * (k % 3)); c.drawPath(w, line(weed, 20))
    for k, (x, y, r) in enumerate([(-190, 60, 44), (-60, -60, 58), (90, -10, 40), (190, 80, 52), (-300, 190, 30), (20, 110, 34), (300, 210, 28)]):
        eye(c, x, y + b, r, "#C8FF7A", t, k)
    if not hint:
        m = skia.Path(); m.moveTo(-250, 250 + b); m.quadTo(0, 330 + b, 250, 240 + b); m.quadTo(0, 470 + b * 2, -250, 250 + b); m.close(); shape(c, m, rgb("#0E1A17"))
        c.save(); c.clipPath(m, True)
        for k in range(9):
            shape(c, oval(-220 + k * 55, 268 + b + 24 * math.sin(k * .4 + .2), 22, 30), rgb("#B9B49A"))
        c.restore()


def tock(c, t, hint=False):
    """The wind-up thing inside the town clock."""
    brass, dark = (rgb("#1B1622"), rgb("#120E18")) if hint else (rgb("#B98534"), rgb("#6E4A22"))
    tick = math.floor(t * 2) * 6 % 360; j = 5 * math.exp(-((t * 2) % 1) * 7)
    for s in (-1, 1):                                    # long jointed arms ending in clock hands
        a = skia.Path(); a.moveTo(s * 130, 200); a.lineTo(s * 330, 330 + s * j * 2); a.lineTo(s * 300, 600); c.drawPath(a, line(INK, 52)); c.drawPath(a, line(brass, 34)); c.drawCircle(s * 330, 330 + s * j * 2, 36, fill(dark))
        for k in (-1, 0, 1):
            h = skia.Path(); h.moveTo(s * 300 - 12, 600); h.lineTo(s * 300 + k * 55, 760 - abs(k) * 25); h.lineTo(s * 300 + 12, 600); h.close(); shape(c, h, dark)
    b = skia.Path(); b.moveTo(-130, 140); b.lineTo(130, 140); b.lineTo(200, 820); b.lineTo(-200, 820); b.close(); shape(c, b, brass)
    d = skia.Path(); d.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-80, 240, 80, 640), 70, 70)); shape(c, d, dark)
    c.save(); c.translate(0, 250); c.rotate(18 * math.sin(t * math.pi)); c.drawLine(0, 0, 0, 260, line(brass, 12)); c.drawCircle(0, 280, 42, fill(brass)); c.restore()
    for k in range(4):                                   # spring neck
        c.drawPath(oval(j, 130 - k * 24, 60, 15), line(dark, 13))
    c.save(); c.translate(j, -110); c.rotate(j)
    for k in range(12):
        c.save(); c.rotate(k * 30); g = skia.Path().addRect(skia.Rect.MakeLTRB(-24, -212, 24, -170)); shape(c, g, brass); c.restore()
    shape(c, oval(0, 0, 184, 184), brass); shape(c, oval(0, 0, 150, 150), rgb("#1E1826" if hint else "#F3E6C4"))
    for k in range(12):
        a = k * math.pi / 6; c.drawLine(math.sin(a) * 122, -math.cos(a) * 122, math.sin(a) * 140, -math.cos(a) * 140, line(dark, 9))
    for s in (-1, 1):
        glow(c, s * 58, -20, 26, "#FF5B3A", .8); c.drawCircle(s * 58, -20, 26, fill(rgb("#FF5B3A"))); c.drawCircle(s * 58, -20, 9, fill(INK))
    if not hint:
        for a, n, w in ((tick, 118, 12), (tick / 12 + 200, 78, 18)):
            c.drawLine(0, 0, math.sin(math.radians(a)) * n, -math.cos(math.radians(a)) * n, line(INK, w))
        z = skia.Path(); z.moveTo(-80, 66)
        for k in range(1, 9):
            z.lineTo(-80 + k * 20, 66 + (20 if k % 2 else 0))
        c.drawPath(z, line(INK, 10))
    c.restore()


def hush(c, t, hint=False):
    """A torn curtain that drifts, never makes a sound, and takes memories."""
    cloth, fold = (rgb("#0C0A14"), rgb("#17132A")) if hint else (rgb("#2A2440"), rgb("#443A66"))
    y0 = math.sin(t * .8) * 26
    p = skia.Path(); p.moveTo(-60, -330 + y0); p.cubicTo(-300, -300 + y0, -330, 100, -390, 620)
    for k in range(9):
        x = -390 + (k + .5) * 87; p.quadTo(x - 22, 720 + 60 * math.sin(t * 1.4 + k) + (90 if k % 2 else 0), x + 43, 610 + 26 * math.sin(t + k))
    p.cubicTo(330, 100, 300, -300 + y0, 60, -330 + y0); p.quadTo(0, -372 + y0, -60, -330 + y0); p.close(); shape(c, p, cloth)
    c.save(); c.clipPath(p, True)
    for k in range(-3, 4):
        w = skia.Path(); w.moveTo(k * 30, -300 + y0); w.quadTo(k * 96 + 22 * math.sin(t + k), 200, k * 112, 760); c.drawPath(w, line(fold, 15))
    c.restore()
    for k, x in enumerate((-250, -120, 20, 150, 262)):    # small pale hands under the hem
        y = 560 + 24 * math.sin(t * 1.3 + k * 1.7); col = rgb("#3B3654" if hint else "#CFC8E8")
        for f in range(-1, 3):
            c.drawLine(x, y, x + f * 17 - 8, y + 66, line(col, 13))
        c.drawPath(oval(x, y, 28, 26), fill(col))
    for k in range(5):                                    # closed, glowing, all in a row
        x = -128 + k * 64; y = -150 + y0 + abs(k - 2) * 16; glow(c, x, y, 17, "#B9A2FF", .5)
        a = skia.Path(); a.moveTo(x - 23, y); a.quadTo(x, y + 20, x + 23, y); c.drawPath(a, line(rgb("#D9CCFF"), 9))
    if not hint:                                          # buttoned shut
        c.drawLine(0, -70 + y0, 0, 150 + y0, line(INK, 12))
        for k in range(4):
            shape(c, oval(0, -50 + y0 + k * 60, 21, 21), rgb("#8E7BC9"))


KIND = {"murk": murk, "tock": tock, "hush": hush}


def draw(c, kind, t, local, hint=False):
    if kind == "all":
        for k, x, y, s in (("murk", 540, 640, .62), ("tock", 215, 600, .55), ("hush", 880, 560, .55)):
            c.save(); c.translate(x, y); c.scale(s, s); KIND[k](c, t, hint); c.restore()
        return
    up = (1 - (1 - min(1, local / 1.4)) ** 3)
    c.save(); c.translate(540, 640 + (1 - up) * (900 if kind == "murk" else 0)); s = .92 + .12 * up; c.scale(s, s); KIND[kind](c, t, hint); c.restore()


def raincoat(c, x, y, s, t, near=False):
    """Hood up, face in shadow, always just standing there. (x, y) is between his boots."""
    c.save(); c.translate(x, y); c.scale(s, s); c.rotate(math.sin(t * .8) * .8)
    coat, dark = rgb("#F2C230"), rgb("#C9971B")
    for k in (-1, 1):
        b = skia.Path(); b.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(k * 48 - 36, -130, k * 48 + 36, 0), 20, 20)); shape(c, b, rgb("#3A3550"))
    p = skia.Path(); p.moveTo(-90, -590); p.cubicTo(-150, -560, -165, -400, -185, -110); p.quadTo(0, -70, 185, -110); p.cubicTo(165, -400, 150, -560, 90, -590); p.close(); shape(c, p, coat)
    for k in (-1, 1):
        a = skia.Path(); a.moveTo(k * 128, -530); a.quadTo(k * 200, -400, k * 176, -250); c.drawPath(a, line(INK, 74)); c.drawPath(a, line(coat, 56)); shape(c, oval(k * 176, -222, 26, 26), rgb("#D99A6C"))
    c.drawLine(0, -560, 0, -92, line(dark, 9))
    for k in range(4):
        c.drawCircle(18, -500 + k * 105, 10, fill(rgb("#FFF6E3")))
    h = skia.Path(); h.moveTo(0, -850); h.cubicTo(150, -840, 150, -640, 104, -570); h.quadTo(0, -530, -104, -570); h.cubicTo(-150, -640, -150, -840, 0, -850); h.close(); shape(c, h, coat)
    f = oval(0, -680, 82, 98); shape(c, f, rgb("#241B2E"))
    for k in (-1, 1):
        c.drawPath(oval(k * 32, -690, 11, 13 if t % 3.7 > .13 else 2), fill(rgb("#FFF6E3")))
    if near:
        m = skia.Path(); m.moveTo(-26, -640); m.quadTo(0, -626, 26, -640); c.drawPath(m, line(rgb("#FFF6E3"), 6))
    c.restore()


def trace(c, kind, x, y, t):
    """A subtle hint: one odd little thing in the background. Nobody mentions it."""
    c.save(); c.translate(x, y)
    if kind == "boot":                                    # Pip's other red boot, on a ledge
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-78, 42, 78, 58), 5, 5), fill(rgb("#7A4F35")))
        p = skia.Path(); p.moveTo(-34, -52); p.lineTo(14, -52); p.lineTo(16, 0); p.cubicTo(60, 0, 62, 40, 58, 42); p.lineTo(-36, 42); p.close(); shape(c, p, rgb("#E5484D"))
        c.drawLine(-34, -36, 13, -36, line(rgb("#FFF6E3"), 7))
        for k in range(2):
            d = (t * .7 + k * .5) % 1; c.drawCircle(-20 + k * 55, 60 + d * 70, 5 * (1 - d) + 2, fill(rgb("#6FA8D6")))
    elif kind == "drawing":                               # a child's crayon drawing of three shapes and a small one
        c.rotate(-5); c.drawRect(skia.Rect.MakeLTRB(-82, -62, 82, 62), fill(rgb("#FFFDF3"))); c.drawRect(skia.Rect.MakeLTRB(-22, -74, 22, -52), fill(rgb("#F2D98A")))
        m = skia.Path(); m.moveTo(-70, 44); m.quadTo(-44, -34, -14, 44); c.drawPath(m, line(rgb("#3FA66B"), 7))
        for k in (-52, -42, -32):
            c.drawCircle(k, 16, 4, fill(rgb("#3FA66B")))
        c.drawCircle(12, -20, 15, line(rgb("#C98A2B"), 6)); c.drawLine(12, -4, 12, 44, line(rgb("#C98A2B"), 7)); c.drawLine(12, -20, 19, -28, line(rgb("#C98A2B"), 4))
        h = skia.Path(); h.moveTo(38, 44); h.lineTo(44, -34); h.lineTo(62, -34); h.lineTo(70, 44); h.lineTo(60, 32); h.lineTo(53, 44); h.lineTo(46, 32); h.close(); c.drawPath(h, line(rgb("#7A5BC9"), 6))
        c.drawCircle(-6, 22, 6, line(rgb("#E5484D"), 4)); c.drawLine(-6, 28, -6, 44, line(rgb("#E5484D"), 5))
    elif kind == "clock":                                 # a wall clock with one hour too many
        shape(c, oval(0, 0, 76, 76), rgb("#5C3A2E")); c.drawPath(oval(0, 0, 63, 63), fill(rgb("#FFF6E3")))
        f = skia.Font(skia.Typeface.MakeFromFile(FONT), 19)
        for k in range(1, 14):
            a = k * 2 * math.pi / 13; w = f.measureText(str(k)); c.drawString(str(k), math.sin(a) * 49 - w / 2, -math.cos(a) * 49 + 7, f, fill(rgb("#C93A3F") if k == 13 else INK))
        c.drawLine(0, 0, 0, -34, line(INK, 5)); c.drawLine(0, 0, -3, -24, line(INK, 8)); c.drawCircle(0, 0, 6, fill(INK))
    elif kind == "steps":                                 # small wet footprints walking up the wall
        wet = fill(rgb("#4F7FA8")); wet.setAlphaf(.62)
        for k in range(5):
            c.save(); c.translate((-24 if k % 2 else 24) + k * 7, 72 - k * 40); c.rotate(6)
            c.drawPath(oval(0, 0, 11, 17), wet)
            for j in range(4):
                c.drawCircle(-10 + j * 7, -23 - (2 if j in (1, 2) else 0), 3.6, wet)
            c.restore()
    elif kind == "eyes":                                  # there and gone
        d = fill(rgb("#0D0A1C")); d.setAlphaf(.55); d.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 16)); c.drawPath(oval(0, 0, 86, 46), d)
        for k in (-1, 0, 1):
            eye(c, k * 42, -12 if k == 0 else 6, 15, "#C8FF7A", 1.0, 0)
    c.restore()
