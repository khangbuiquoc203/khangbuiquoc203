"""Shaded pixel characters and props, drawn from simple solids.

Each solid is shaded with a four-tone ramp (light to dark) lit from the top left,
then outlined, so all characters share one light source and one line weight.
"""
from math import cos, pi, sin

from pixel import Canvas

INK = "#1a1426"
ORANGE = ("#ffcb78", "#f8a145", "#dd7a2c", "#ad4f1f")
CREAM = ("#fffaf0", "#fff0d6", "#efd2a8", "#cfa678")
GREY = ("#cdd3ee", "#a1a8d0", "#7a80ad", "#565a86")
BROWN = ("#d69355", "#b06c3c", "#87492a", "#5f301f")
STEEL = ("#ffffff", "#c8d3e6", "#909fbd", "#5d6b8d")
RED = ("#ff7a72", "#dc3b4c", "#a82542", "#741a38")
PURPLE = ("#b98af5", "#8752cc", "#61389f", "#412670")
GOLD = ("#fff4ab", "#ffd34d", "#dd9a28", "#a0631b")
BLUE = ("#8cc4ff", "#3f7fd6", "#2a549b", "#1d3a70")
WOOD = ("#a8744a", "#7d5133", "#5a3a22", "#3b2416")
PINK = ("#ffc0c8", "#f58a9b", "#d9647c", "#b0465f")
PAW = [".kk.kk.", ".kk.kk.", "k.....k", "k.kkk.k", ".kkkkk.", ".kkkkk.", "..k.k.."]

CW, CH, C = 64, 70, 32  # character canvas and its vertical axis


class Art(Canvas):
    def __init__(self, w=CW, h=CH):
        super().__init__(w, h)

    def _tone(self, ramp, lum):
        return ramp if isinstance(ramp, str) else ramp[0 if lum > .5 else 1 if lum > -.2 else 2 if lum > -.68 else 3]

    def ell(self, cx, cy, rx, ry, ramp, p=2.0, ymax=999, ymin=-999):
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                nx, ny = (x + .5 - cx) / rx, (y + .5 - cy) / ry
                if abs(nx) ** p + abs(ny) ** p <= 1 and ymin <= y <= ymax:
                    self.rect(x, y, 1, 1, self._tone(ramp, -(nx * .5 + ny * .8)))
        return self

    def poly(self, pts, ramp):
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            xs = []
            for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
                if (y1 <= y + .5) != (y2 <= y + .5):
                    xs.append(x1 + (y + .5 - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for a, b in zip(xs[::2], xs[1::2]):
                a, b = round(a), round(b)
                for x in range(a, b):
                    t = (x - a) / max(1, b - a)
                    self.rect(x, y, 1, 1, self._tone(ramp, .8 if t < .2 else 0 if t < .66 else -.4 if t < .88 else -1))
        return self

    def tube(self, pts, r0, r1, ramp, tip=None):
        n = len(pts)
        for i, (x, y) in enumerate(pts):
            r = r0 + (r1 - r0) * i / (n - 1)
            self.ell(x, y, r, r, tip if tip and i > n * .72 else ramp)
        return self

    def outline(self, c=INK):
        edge = {
            (x + dx, y + dy) for x, y in self.px for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (x + dx, y + dy) not in self.px
        }
        for x, y in edge:
            self.rect(x, y, 1, 1, c)
        return self

    def paste(self, other, dx=0, dy=0):
        for (x, y), c in other.px.items():
            self.rect(x + dx, y + dy, 1, 1, c)
        return self

    def at(self, dx, dy, w, h):
        return Art(w, h).paste(self, dx, dy)


def two(f, c=C):
    """Call f(sign, axis) for the left and the right half."""
    f(-1, c), f(1, c)


# ------------------------------------------------------------------ heads
def cat_head(ramp, y, stripes=True):
    a, line = Art(), "#4a1c16" if ramp is ORANGE else "#26264a"
    ears = Art()
    for s in (-1, 1):
        ears.poly([(C + s * 18, y - 3), (C + s * 17, y - 21), (C + s * 4, y - 11)], ramp)
    ears.outline(line)
    for s in (-1, 1):
        ears.poly([(C + s * 15.5, y - 9), (C + s * 15, y - 17), (C + s * 8, y - 11)], PINK[1])
    head = Art().ell(C, y, 19, 14, ramp, 2.5).outline(line)
    if stripes:
        for x, h in ((C - 1, 6), (C - 6, 4), (C + 4, 4)):
            head.rect(x, y - 13, 2, h, ramp[2])
        for s in (-1, 1):
            for j, w in ((1, 4), (4, 5)):
                head.rect(C - 18 if s < 0 else C + 18 - w, y + j, w, 1, ramp[3])
    head.ell(C, y + 7.5, 8.5, 5, CREAM)
    head.rect(C - 2, y + 3, 4, 2, PINK[1]).rect(C - 2, y + 3, 2, 1, PINK[0]).rect(C - 1, y + 5, 2, 2, line)
    head.rect(C - 4, y + 7, 3, 1, line).rect(C + 1, y + 7, 3, 1, line).rect(C - 5, y + 6, 1, 1, line).rect(C + 4, y + 6, 1, 1, line)
    for x in (C - 16, C + 12):
        head.rect(x, y + 5, 4, 2, "#ff9c8f" if ramp is ORANGE else "#d9a0d0")
    return a.paste(ears).paste(head)


def eyes(y, iris, look=0, line=INK):
    a = Art()
    for x in (C - 12 + look, C + 7 + look):
        a.rect(x, y - 3, 5, 6, line).rect(x + 1, y - 4, 3, 8, line)
        a.rect(x + 1, y + 1, 3, 2, iris)
        a.rect(x + 1 + (look > 0), y - 3, 2, 2, "#ffffff").rect(x + 3, y + 1, 1, 1, "#ffffff")
    return a


def eyes_shut(y, line=INK):
    a = Art()
    for x in (C - 13, C + 6):
        a.rect(x + 1, y - 1, 5, 1, line).rect(x, y, 2, 1, line).rect(x + 5, y, 2, 1, line)
    return a


def mouth_open(y, line=INK):
    return Art().rect(C - 2, y + 7, 4, 4, line).rect(C - 1, y + 9, 2, 1, PINK[1])


# ------------------------------------------------------------------- king
def king_body():
    a = Art()
    cape = Art().poly([(C - 11, 45), (C + 11, 45), (C + 21, 67), (C - 21, 67)], RED)
    for x in range(C - 22, C + 22):
        if (x, 65) in cape.px or (x, 64) in cape.px:
            cape.rect(x, 64, 1, 3, CREAM[1] if x % 7 else INK)
    a.paste(cape.outline())
    a.paste(Art().ell(C, 57, 11, 11, ORANGE).ell(C, 59, 6.5, 8.5, CREAM).outline("#4a1c16"))
    a.paste(Art().ell(C - 6, 64.5, 5, 3, CREAM).outline("#4a1c16")).paste(Art().ell(C + 6, 64.5, 5, 3, CREAM).outline("#4a1c16"))
    collar = Art().ell(C, 50, 15, 4.5, CREAM).outline()
    for x in (C - 11, C - 6, C + 5, C + 10):
        collar.rect(x, 51, 1, 2, INK)
    a.paste(collar)
    return a.paste(Art().ell(C, 55, 3.2, 3.2, GOLD).outline()).rect(C - 1, 54, 2, 2, RED[1])


def crown(y=36):
    a, t = Art(), y - 13
    a.poly([(C - 12, t + 1), (C - 14, t - 9), (C - 7, t - 4), (C, t - 12), (C + 7, t - 4), (C + 14, t - 9), (C + 12, t + 1)], GOLD)
    a.rect(C - 12, t, 24, 3, GOLD[1]).rect(C - 12, t + 2, 24, 1, GOLD[2])
    for x, dy in ((C - 14, -11), (C, -14), (C + 13, -11)):
        a.ell(x + (x < C) * .5, t + dy + 1, 1.6, 1.6, GOLD)
    a.outline()
    for x, c in ((C - 8, BLUE[1]), (C - 1, RED[1]), (C + 6, "#5fd068")):
        a.rect(x, t, 2, 2, c).rect(x, t, 1, 1, "#ffffff")
    return a


def scepter():
    a = Art().rect(C - 25, 38, 2, 28, GOLD[1]).rect(C - 24, 38, 1, 28, GOLD[2]).ell(C - 24, 33, 5, 5, RED).outline()
    a.rect(C - 28, 38, 8, 2, GOLD[1]).rect(C - 28, 38, 8, 1, GOLD[0]).rect(C - 27, 30, 2, 1, "#ffffff")
    return a.paste(Art().ell(C - 20, 57, 6, 3.6, ORANGE).outline("#4a1c16"))


def king_tail(ph):
    pts = [(C + 14 + 13 * t + sin(ph + t * 2.6) * 4.5 * t, 63 - 25 * t) for t in [i / 16 for i in range(17)]]
    return Art().tube(pts, 3.2, 2.6, ORANGE, tip=CREAM).outline("#4a1c16")


# ----------------------------------------------------------------- knight
def dog_head(y=38):
    a = Art()
    head = Art().ell(C, y, 17.5, 14, BROWN, 2.5)
    head.poly([(C - 3, y - 13), (C + 3, y - 13), (C + 8, y + 9), (C - 8, y + 9)], CREAM[1]).outline("#33160f")
    head.ell(C, y + 7.5, 10, 6, CREAM).ell(C, y + 4, 4, 2.7, INK).rect(C - 2, y + 2, 2, 1, "#8d88a8")
    head.rect(C - 1, y + 6, 2, 3, INK).rect(C - 5, y + 9, 4, 1, INK).rect(C + 1, y + 9, 4, 1, INK)
    a.paste(head)
    helm = Art().ell(C, y - 4, 19, 13.5, STEEL, 2.3, ymax=y - 7).outline()
    helm.rect(C - 19, y - 8, 38, 3, GOLD[1]).rect(C - 19, y - 6, 38, 1, GOLD[2]).rect(C - 1, y - 17, 2, 9, GOLD[1])
    for x in (C - 14, C - 8, C + 7, C + 13):
        helm.rect(x, y - 8, 1, 1, "#ffffff")
    a.paste(helm)
    for s in (-1, 1):
        a.paste(Art().ell(C + s * 18, y + 5, 5.5, 11, BROWN[1:] + BROWN[3:], 2.3).outline("#33160f"))
    return a


def plume(ph, y=38):
    pts = [(C + 14 * t + sin(ph + 3 * t) * 1.4, y - 18 - 9 * sin(pi * min(1, t * .8 + .1)) + sin(ph + 4 * t) * 1.6 * t) for t in [i / 12 for i in range(13)]]
    return Art().tube(pts, 2.4, 3.4, RED).outline()


def knight_body():
    a = Art()
    for s in (-1, 1):
        a.paste(Art().ell(C + s * 6.5, 64, 5.5, 3.5, STEEL).outline())
    a.paste(Art().ell(C, 56, 13, 9.5, STEEL).outline())
    tab = Art().poly([(C - 7, 50), (C + 7, 50), (C + 8, 65), (C, 67), (C - 8, 65)], BLUE).outline()
    a.paste(tab.sprite(PAW, C - 4, 54, {"k": GOLD[1]}))
    for s in (-1, 1):
        a.paste(Art().ell(C + s * 13, 52, 6, 5, STEEL).outline())
    return a


def shield():
    pts = lambda k: [(C - 26 + k, 48 + k), (C - 8 - k, 48 + k), (C - 8 - k, 58), (C - 17, 68 - k * 1.3), (C - 26 + k, 58)]
    a = Art().poly(pts(0), GOLD).outline().poly(pts(2), BLUE)
    return a.sprite(PAW, C - 20, 53, {"k": "#ffffff"})


def sword():
    a = Art().poly([(C + 18, 28), (C + 20, 24), (C + 22, 28), (C + 22, 51), (C + 18, 51)], STEEL)
    a.rect(C + 15, 51, 10, 2, GOLD[1]).rect(C + 19, 53, 2, 6, WOOD[1]).rect(C + 18, 59, 4, 3, GOLD[2]).outline()
    return a.paste(Art().ell(C + 20, 56, 4.3, 3.6, STEEL).outline())


def dog_tail(k):
    pts = [(C + 12 + (7 + k) * t, 61 - (9 - abs(k)) * t) for t in [i / 8 for i in range(9)]]
    return Art().tube(pts, 2.6, 2, BROWN, tip=CREAM).outline("#33160f")


def tongue(k, y=38):
    return Art().rect(C - 2, y + 10, 4, 3 + k, PINK[1]).rect(C - 1, y + 10, 1, 2 + k, PINK[2]).rect(C - 1, y + 13 + k, 2, 1, PINK[2])


# ------------------------------------------------------------------- mage
def mage_body():
    robe = Art().poly([(C - 10, 49), (C + 10, 49), (C + 19, 67), (C - 19, 67)], PURPLE)
    for x in range(C - 21, C + 21):
        if (x, 65) in robe.px:
            robe.rect(x, 64, 1, 2, GOLD[1 + x % 2])
    robe.outline().poly([(C - 3, 50), (C + 3, 50), (C + 5, 64), (C - 5, 64)], PURPLE[0])
    for x, y in ((C - 11, 59), (C + 9, 57), (C + 12, 62), (C - 8, 54)):
        robe.rect(x, y, 1, 1, GOLD[0])
    a = Art().paste(robe).paste(Art().ell(C, 51, 13, 4, PURPLE).outline())
    a.paste(Art().ell(C + 13, 58, 5, 4.5, PURPLE).outline()).paste(Art().ell(C + 15, 61, 3, 2.5, GREY).outline("#26264a"))
    return a.rect(C - 2, 51, 4, 3, GOLD[1]).rect(C - 1, 52, 2, 1, "#6fe3f0")


def hat(ph, y=38):
    bend = round(sin(ph) * 1.6)
    cone = Art().poly([(C - 13, y - 9), (C + 13, y - 9), (C + 7, y - 21), (C + 12 + bend, y - 32), (C - 1 + bend, y - 28), (C - 7, y - 19)], PURPLE)
    cone.rect(C - 13, y - 13, 26, 3, GOLD[1]).rect(C - 13, y - 11, 26, 1, GOLD[2])
    for x, yy in ((C - 3, y - 20), (C + 5, y - 24), (C - 6, y - 16)):
        cone.rect(x, yy, 1, 3, GOLD[0]).rect(x - 1, yy + 1, 3, 1, GOLD[0])
    a = Art().paste(cone.outline()).paste(Art().ell(C, y - 8.5, 22, 3.6, PURPLE).outline())
    return a.paste(Art().ell(C + 12.5 + bend, y - 32, 2.2, 2.2, GOLD).outline())


def staff():
    a = Art().rect(C - 24, 24, 2, 43, WOOD[1]).rect(C - 23, 24, 1, 43, WOOD[2]).outline()
    ring = Art().ell(C - 23, 17, 7, 7, GOLD).outline()
    for (x, y) in list(ring.px):
        if (x + .5 - C + 23) ** 2 + (y + .5 - 15) ** 2 <= 30:
            del ring.px[x, y]
    a.paste(ring)
    return a.paste(Art().ell(C - 15, 58, 6, 4.5, PURPLE).outline()).paste(Art().ell(C - 22, 57, 3.6, 3, GREY).outline("#26264a"))


def orb(k):
    a = Art()
    a.ell(C - 23, 16, 6.5 + k, 6.5 + k, "rgba(111,227,240,.22)")
    return a.ell(C - 23, 16, 4, 4, ("#ffffff", "#a5f4fb", "#4fc6e0", "#2b87b5")).rect(C - 25 + k, 14, 1, 1, "#ffffff")


def mage_tail(ph):
    pts = [(C + 15 + 12 * t + sin(ph + t * 3) * 3.5 * t, 64 - 22 * t) for t in [i / 14 for i in range(15)]]
    return Art().tube(pts, 2.8, 2.2, GREY, tip=GREY[2:] + GREY[2:]).outline("#26264a")


# ------------------------------------------------------------------ props
def flame(i, n=6, w=11, h=16):
    a, ph = Art(w + 6, h + 2), 2 * pi * i / n
    for k, c in ((1, "#d8394c"), (.8, "#ff7a2b"), (.56, "#ffc23d"), (.3, "#fff6c8")):
        for y in range(h):
            t = y / (h - 1)  # 0 at the tip
            if t < 1 - k:
                continue
            u = (t - 1 + k) / k
            half = w / 2 * k * (sin(pi * min(1, u * .82 + .02)) ** .8) * (1 + .12 * sin(ph * 2 + y))
            cx = w / 2 + 3 + sin(ph + y * .45) * 2.2 * (1 - t)
            for x in range(round(cx - half), round(cx + half)):
                a.rect(x, y, 1, 1, c)
    return a


def sparkle(k, c="#ffffff"):
    a = Art(11, 11).rect(5 - k, 5, 2 * k + 1, 1, c).rect(5, 5 - k, 1, 2 * k + 1, c)
    return a.rect(4, 4, 3, 3, c) if k > 2 else a


def pennant(i, n, ramp, w=18, h=34):
    """Cloth banner: each row slides sideways on a travelling wave."""
    a = Art(w + 8, h + 14)
    for y in range(h + 9):
        t = y / h
        off = round(sin(2 * pi * i / n - y * .22) * 1.7 * min(1, t * 1.3))
        for x in range(w):
            if y > h and y - h > 9 - (w / 2 - abs(x - w / 2 + .5)):  # swallow-tail
                continue
            wave = sin(2 * pi * i / n - y * .22 + x * .2)
            a.rect(4 + x + off, y + 2, 1, 1, GOLD[2] if x in (0, w - 1) else ramp[1 if wave < .55 else 0] if wave > -.6 else ramp[2])
        if 9 <= y < 9 + 7:
            for x, ch in enumerate(PAW[y - 9]):
                if ch == "k":
                    a.rect(4 + x + 5 + off, y + 2, 1, 1, GOLD[1])
    return a.rect(1, 0, w + 6, 2, GOLD[2]).rect(1, 0, w + 6, 1, GOLD[0])


def king_parts():
    y = 36
    return dict(body=king_body(), head=cat_head(ORANGE, y).paste(crown(y)), open=eyes(y, "#5fd068"), left=eyes(y, "#5fd068", -1),
                right=eyes(y, "#5fd068", 1), shut=eyes_shut(y), talk=mouth_open(y), tails=[king_tail(2 * pi * i / 8) for i in range(8)])


def loop(f, n):
    return [f(2 * pi * i / n) for i in range(n)]
