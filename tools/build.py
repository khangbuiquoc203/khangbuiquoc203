"""Build every SVG in assets/. Edit the CONFIG block, then: python tools/build.py

Add --stars to refresh the star counts in tools/stars.json first (needs the gh CLI).
"""
import json
import math
import subprocess
import sys
from pathlib import Path
from random import Random

import art as A
import sprites as S
from pixel import Canvas, Sheet, text_w

# ---------------------------------------------------------------- CONFIG
USER = "khangbuiquoc203"
NAME = "KHANG Q. BUI"
ROLE = "AI ENGINEER"
DIALOG = [
    ("KING MEOW", "WELCOME! KHANG IS AN AI", "ENGINEER IN HO CHI MINH CITY."),
    ("SIR WOOF", "BY DAY: AI AUTOMATION AT", "BOSCH. BY NIGHT: OPEN SOURCE."),
    ("MAGE WHISKERS", "HIS MAGIC: COMPUTER VISION,", "LLM, RAG, FAST INFERENCE."),
]
INFO = [("NAME", "KHANG BUI"), ("CLASS", "AI ENGINEER"), ("GUILD", "BOSCH VIETNAM"), ("REALM", "HCM CITY")]
BARS = [("HP", "COFFEE", 85, "r"), ("MP", "CURIOSITY", 95, "u"), ("XP", "QUESTS", 70, "y")]
BUFFS = ["TOP 5 GPA", "IELTS 6.5", "NIGHT OWL"]
GEAR = [
    ("WEAPONS", "LANGUAGES", "SWORD", ["PYTHON", "C/C++", "TYPESCRIPT", "SQL"]),
    ("ARMOR", "VISION AI", "SHIELD", ["PYTORCH", "DEEPSTREAM", "TENSORRT", "CUDA"]),
    ("POTIONS", "LLM APPS", "POTION", ["LLM + RAG", "GRAPHRAG", "REACT", "DOCKER"]),
]
# slug, repo, tag, tag colour, name, description, icon, extra chips (featured card)
QUESTS = [
    ("vicecut", "vicecut", "MAIN QUEST", "r", "VICECUT",
     ["AI FINDS THE BEST GTA VI STREAM", "MOMENTS AND CUTS 9:16 CLIPS."], "PALM", ["OPEN SOURCE", "ON PYPI"]),
    ("mc-server-hub", "mc-server-hub", "SIDE QUEST", "u", "MC SERVER HUB",
     ["RUN MANY MINECRAFT SERVERS", "FROM ONE WINDOWS APP."], "SERVER", []),
    ("informed-rrt", "informed-rrtstar-asignment", "PARTY QUEST", "v", "INFORMED RRT*",
     ["PATH PLANNING FROM SCRATCH,", "TESTED AGAINST OMPL."], "TREE", []),
]
CAREER = [  # years, title, place, colour
    ("2026-NOW", "AI AUTOMATION ENGINEER", "BOSCH GLOBAL SOFTWARE TECH", "r"),
    ("2025-26", "AI ENGINEER", "GTEL OTS: VIDEO AI, GRAPHRAG", "r"),
    ("2024-25", "EMBEDDED TEST INTERN", "BOSCH GLOBAL SOFTWARE TECH", "r"),
    ("2024", "SOFTWARE INTERN", "FPT SOFTWARE: REACT WEB APP", "r"),
    ("2026-28", "MSC COMPUTER SCIENCE", "HCMUT, VNU-HCM (IN PROGRESS)", "u"),
    ("2021-25", "BACHELOR OF IT, AI MAJOR", "HCMUTE, GPA 3.5/4.0", "u"),
]
TROPHIES = [  # cup colour, dark colour, title, detail
    ("y", "Y", "TOP 3 GLOBAL IN SPEED", "NIST FACE RECOGNITION TEST, GTEL OTS"),
    ("y", "Y", "TOP 8 VIETNAM IN ACCURACY", "NIST FACE RECOGNITION TEST, GTEL OTS"),
    ("y", "Y", "TOP 3, CTF HCMUTE", "SECURITY COMPETITION, 2023"),
    ("s", "S", "TOP 27, ASCIS 2023", "ASEAN STUDENT SECURITY CONTEST"),
    ("c", "u", "DEEP LEARNING SPECIALIZATION", "DEEPLEARNING.AI, 5 COURSES, 2026"),
]
# -----------------------------------------------------------------------
OUT = Path(__file__).resolve().parent.parent / "assets"
W, PAGE = 280, 5.0  # drawing width; seconds per dialog page
CYCLE = PAGE * len(DIALOG)
WALL = ["#17132a", "#211c39", "#2d2747", "#3b3259", "#4f4168", "#6c546f", "#8f6d70", "#b98b70"]
FLOOR = ["#141128", "#1c1834", "#262143", "#322b55", "#43396a", "#5a4d80", "#7a6892"]


def parchment(c, x, y, w, h):
    c.rect(x + 1, y, w - 2, h, "k").rect(x, y + 1, w, h - 2, "k")
    c.rect(x + 1, y + 1, w - 2, h - 2, "Y").rect(x + 2, y + 2, w - 4, h - 4, "N")
    c.rect(x + 3, y + 3, w - 6, h - 6, "t").rect(x + 3, y + h - 5, w - 6, 2, "T")
    for px, py in ((x + 1, y + 1), (x + w - 4, y + 1), (x + 1, y + h - 4), (x + w - 4, y + h - 4)):
        c.rect(px, py, 3, 3, "y").rect(px + 1, py + 1, 1, 1, "r")


def tag(c, s, x, y, col):
    w = text_w(s) + 8
    c.rect(x + 1, y, w - 2, 11, "k").rect(x, y + 1, w, 9, "k").rect(x + 1, y + 1, w - 2, 9, col)
    c.text(s, x + 4, y + 2, "w")
    return w


def cv(draw, w=W, h=176):
    c = Canvas(w, h)
    draw(c)
    return c


def disc(c, cx, cy, r, col, ry=None):
    ry = ry or r
    for y in range(int(cy - ry), int(cy + ry) + 1):
        half = r * max(0, 1 - ((y + .5 - cy) / ry) ** 2) ** .5
        c.rect(round(cx - half), y, round(2 * half), 1, col)
    return c


def bricks(c, y0, y1, light, seed=3, bw=16, bh=8):
    """Stone wall where every brick gets one tone from the light that reaches it."""
    rng = Random(seed)
    for row, y in enumerate(range(y0, y1, bh)):
        for x in range(-bw // 2 if row % 2 else 0, c.w, bw):
            v = light(x + bw / 2, y + bh / 2) + rng.uniform(-.35, .45)
            n = max(1, min(len(WALL) - 2, int(v)))
            h = min(bh, y1 - y)
            c.rect(x, y, bw, h, WALL[n - 1]).rect(x, y, bw - 1, h - 1, WALL[n]).rect(x, y, bw - 1, 1, WALL[n + 1])
            if rng.random() < .18:
                k = rng.randrange(2, 10)
                c.rect(x + k, y + 3, 3, 1, WALL[n - 1])


def glow(cx, cy, radii, rgb):
    return cv(lambda c: None).svg() + "".join(
        disc(Canvas(W, 176), cx, cy, r, f"rgba({rgb},{o})").svg() for r, o in radii)


def torch(sh, x, y, seed):
    """Wall torch: bracket, flickering light, eight-frame flame and rising embers."""
    rng = Random(seed)
    sh.put(sh.pulse(glow(x, y, ((34, .05), (24, .07), (14, .10)), "255,150,60"), 1.3, [1, .75, .95, .65, 1, .85], -seed))
    sh.put(cv(lambda c: c.rect(x - 2, y + 7, 5, 11, "k").rect(x - 1, y + 7, 3, 10, "n").rect(x - 4, y + 5, 9, 3, "k").rect(x - 3, y + 5, 7, 2, "Y")))
    sh.put(sh.frames([cv(lambda c: A.Art.paste(c, A.flame(i, 8), x - 8, y - 10)) for i in range(8)], .8, seed * .1))
    for i in range(5):
        e = cv(lambda c: c.rect(x + rng.randrange(-3, 4), y - 8, 1, 1, rng.choice(["#ffd34d", "#ff9d3b", "#ff6b3b"])))
        dx = rng.randrange(-7, 8)
        sh.put(sh.move(e, 2.6, [(0, 0, 0, 1), (1.3, dx // 2, -13, .9), (2.6, dx, -28, 0)], -i * .52, "steps(8)"))


def window(c, cx, y0, y1, sky):
    """Arched window; the opening is 26 wide."""
    for y in range(y0 - 3, y1 + 1):
        t = min(1, (y - y0 + 3) / 13)
        half = round(16 * (1 - (1 - t) ** 2) ** .5)
        c.rect(cx - half, y, half * 2, 1, "k").rect(cx - half + 1, y, half * 2 - 2, 1, "#6d6690")
        if y >= y0:
            half = round(13 * (1 - (1 - min(1, (y - y0 + 1) / 11)) ** 2) ** .5)
            c.rect(cx - half - 1, y, half * 2 + 2, 1, "k").rect(cx - half, y, half * 2, 1, sky[min(len(sky) - 1, (y - y0) * len(sky) // (y1 - y0))])
    c.rect(cx - 19, y1, 38, 5, "k").rect(cx - 18, y1 + 1, 36, 3, "#7f78a3").rect(cx - 18, y1 + 1, 36, 1, "#a8a2c8")


def typed(sh, x, y):
    """Typewriter pages, cycling forever; page 1 is readable if nothing animates."""
    n, total, k = len(DIALOG), CYCLE, 0
    for p, (who, *lines) in enumerate(DIALOG):
        st, t, body = p / n, 0.0, cv(lambda c: tag(c, who, x - 2, y - 14, "R")).svg()
        for j, line in enumerate(lines):
            ks, ws = [0.0], ["0"]
            for i in range(1, len(line) + 1):
                ks.append(st + (t + i * .045) / total), ws.append(str(i * 6))
            t += len(line) * .045 + .1
            k += 1
            body += (
                f'<clipPath id="t{k}"><rect x="{x}" y="{y+j*11}" height="9" width="{text_w(line)+1}">'
                f'<animate attributeName="width" calcMode="discrete" dur="{total}s" repeatCount="indefinite" '
                f'keyTimes="{";".join(f"{v:.4f}" for v in ks)}" values="{";".join(ws)}"/></rect></clipPath>'
                f'<g clip-path="url(#t{k})">{cv(lambda c: c.text(line, x, y + j * 11, "N")).svg()}</g>'
            )
        keys = [(0.0, int(p == 0))] + ([(st, 1)] if p else []) + ([((p + 1) / n, 0)] if p < n - 1 else [])
        sh.put(
            f'<g opacity="{int(p == 0)}"><animate attributeName="opacity" calcMode="discrete" dur="{total}s" repeatCount="indefinite" '
            f'keyTimes="{";".join(f"{a:.4f}" for a, _ in keys)}" values="{";".join(str(b) for _, b in keys)}"/>{body}</g>')


def actor(sh, page, ox, oy, back, body, head, eye, shut, talk, front="", looks=(), seed=0):
    """Assemble one character: breathing head, blinking eyes, moving mouth, hop when speaking."""
    at = lambda a: a.at(ox, oy, W, 176)
    blinks = [(1.1 + seed, 1.25 + seed), (3.6, 3.75), (3.9, 4.05), (6.2 + seed, 6.35 + seed)]
    gaze = [(2.0, 3.0), (5.0, 5.9)] if looks else []
    busy = sorted(blinks + gaze)
    free, t = [], 0.0
    for a, b in busy:
        free.append((t, a))
        t = b
    free.append((t, 8.0))
    face = sh.win(at(eye), 8.0, free, base=True) + sh.win(at(shut), 8.0, blinks)
    for g, lk in zip(gaze, looks):
        face += sh.win(at(lk), 8.0, [g])
    t0 = page * PAGE
    face += sh.win(at(talk), CYCLE, [(t0 + .2 * i, t0 + .2 * i + .1) for i in range(13)])
    top = sh.move(at(head).svg() + face, 1.8, [(0, 0, 0), (.9, 0, 1)], -seed)
    hop = [(0, 0, 0)] if t0 else []
    for i in range(3):
        hop += [(t0 + i * .3, 0, -2), (t0 + i * .3 + .08, 0, -4), (t0 + i * .3 + .18, 0, -2), (t0 + i * .3 + .24, 0, 0)]
    sh.put(sh.move(back + at(body).svg() + top + front, CYCLE, hop))


def banner():
    H, F = 176, 104
    sh, at = Sheet(W, H), lambda a, x, y: a.at(x, y, W, H)
    lamps = ((43, 52, 82, 5.2), (237, 52, 82, 5.2), (112, 100, 36, 2.2), (168, 100, 36, 2.2))
    light = lambda x, y: 1.5 + sum(max(0, 1 - math.hypot(x - a, (y - b) * 1.1) / r) * k for a, b, r, k in lamps)
    c = Canvas(W, H)
    bricks(c, 0, F, light)
    sky = ["#0b1033", "#111845", "#1a2459", "#263470", "#374a8c", "#5068a8"]
    for wx in (78, 202):
        window(c, wx, 42, 92, sky)
        for i in range(26):  # hills
            top = 82 + round(3 * math.sin(i * .35 + wx) + 2 * math.sin(i * .9))
            c.rect(wx - 13 + i, top, 1, 92 - top, "#1b1d4a")
    for y in range(F, H):  # perspective floor
        z = 60 / (y - F + 26)
        for x in range(W):
            odd = (math.floor((x - 140) * z / 17) + math.floor(z * 9)) % 2
            v = light(x, F - (y - F) * .3) * (.62 if odd else .9) * (1.15 - (y - F) / 130)
            c.rect(x, y, 1, 1, FLOOR[max(0, min(len(FLOOR) - 1, int(v)))])
    c.rect(0, F - 3, W, 3, WALL[1]).rect(0, F - 3, W, 1, WALL[4])
    for x in (36, 230):  # pillars
        for y in range(0, F + 6):
            n = light(x + 7, y)
            for i, d in enumerate((-1.2, .3, 1.2, 1.4, 1.1, .7, .4, .2, 0, -.2, -.5, -.8, -1.1, -1.5)):
                c.rect(x + i, y, 1, 1, WALL[max(0, min(7, int(n + d)))])
            c.rect(x - 1, y, 1, 1, "k").rect(x + 14, y, 1, 1, "k")
        for y, h in ((0, 7), (F - 2, 9)):
            c.rect(x - 5, y, 24, h, "k").rect(x - 4, y + 1, 22, h - 2, "#7d77a1").rect(x - 4, y + 1, 22, 2, "#b5add0")
    sh.put(c)
    # window life: moon, twinkling and shooting stars, drifting cloud, lattice
    sh.put(cv(lambda c: disc(disc(disc(c, 207, 57, 11, "rgba(255,243,220,.10)"), 207, 57, 8.5, "rgba(255,243,220,.16)"), 207, 57, 6, "#fff3dc")
              .rect(204, 55, 2, 2, "#e0c99a").rect(208, 58, 3, 2, "#e0c99a").rect(207, 53, 1, 1, "#e0c99a")))
    rng = Random(4)
    for wx in (78, 202):
        for i in range(8):
            s = cv(lambda c: c.rect(wx - 10 + rng.randrange(21), 47 + rng.randrange(28), 1, 1, "#ffffff"))
            sh.put(sh.pulse(s, 3, [1, .3, 1, .7], -i * .4))
    clip = '<clipPath id="{0}"><rect x="{1}" y="46" width="26" height="46"/></clipPath><g clip-path="url(#{0})">{2}</g>'
    cloud = cv(lambda c: disc(disc(disc(c, 176, 63, 6, "#8791c4", 3), 182, 61, 5, "#a6aed9", 4), 188, 63, 6, "#8791c4", 3))
    sh.put(clip.format("w1", 189, sh.move(cloud, 18, [(0, -8, 0), (18, 52, 0)], -6, "steps(60)")))
    meteor = cv(lambda c: [c.rect(68 + i, 48 + i // 2, 1, 1, f"rgba(255,255,255,{.15 + i * .12:.2f})") for i in range(8)])
    sh.put(clip.format("w0", 65, sh.move(meteor, 7, [(0, -14, -7, 0), (2, -14, -7, 1), (2.7, 26, 13, 1), (2.71, 26, 13, 0), (7, 26, 13, 0)], 0, "linear")))
    sh.put(cv(lambda c: [c.rect(wx - 1, 42, 2, 50, "k").rect(wx - 13, 64, 26, 2, "k").rect(wx - 13, 78, 26, 1, "k") for wx in (78, 202)]))
    # moonbeams with drifting dust
    beam = A.Art(W, H).poly([(65, 50), (91, 46), (146, 150), (92, 150)], "rgba(160,190,255,.07)")
    beam2 = A.Art(W, H).poly([(189, 46), (215, 50), (188, 150), (134, 150)], "rgba(160,190,255,.07)")
    sh.put(sh.pulse(beam.svg() + beam2.svg(), 5, [1, .8, .6, .8]))
    for i in range(16):
        x, y = rng.choice([80, 170]) + rng.randrange(32), 70 + rng.randrange(60)
        sh.put(sh.move(cv(lambda c: c.rect(x, y, 1, 1, "#cfdcff")), 7, [(0, 0, 0, 0), (2, 3, -4, .8), (5, -2, -10, .6), (7, 2, -15, 0)], -i * .45, "steps(6)"))
    for x, ramp in ((3, A.RED), (251, A.BLUE)):
        sh.put(sh.frames([cv(lambda c: A.Art.paste(c, A.pennant(i, 8, ramp), x, 40)) for i in range(8)], 1.6, x * .01))
    torch(sh, 43, 52, 1), torch(sh, 237, 52, 4)
    # throne, dais and carpet
    t = A.Art(W, H).poly([(112, 118), (112, 52), (120, 44), (160, 44), (168, 52), (168, 118)], A.GOLD).outline()
    t.poly([(117, 118), (117, 55), (123, 49), (157, 49), (163, 55), (163, 118)], A.RED[3])
    for y in range(54, 116, 8):
        for x in range(122 + (y // 8 % 2) * 4, 162, 8):
            t.rect(x, y, 2, 2, A.GOLD[2]).rect(x, y, 1, 1, A.GOLD[0])
    for x in (112, 168):
        t.paste(A.Art(W, H).ell(x, 47, 4.5, 4.5, A.GOLD).outline())
    t.paste(A.Art(W, H).ell(140, 43, 8, 6, A.GOLD).outline())
    for k, (w, y) in enumerate(((78, 114), (94, 120))):
        t.rect(140 - w // 2 - 1, y - 1, w + 2, 8, "k").rect(140 - w // 2, y, w, 6, "#6d6690").rect(140 - w // 2, y, w, 2, "#b5add0")
    for y in range(114, H):
        half = 20 if y < 126 else 20 + (y - 126) * .5
        a, b = round(140 - half), round(140 + half)
        shade = A.RED[0] if y in (114, 115, 120, 121) else A.RED[1] if y > 125 else A.RED[2]
        t.rect(a, y, b - a, 1, "Y").rect(a + 2, y, b - a - 4, 1, A.RED[2]).rect(a + 5, y, b - a - 10, 1, shade)
    sh.put(t)
    for x, d in ((103, 0), (177, .3)):  # standing candles
        sh.put(cv(lambda c: c.rect(x - 1, 101, 3, 28, "k").rect(x, 101, 1, 27, "Y").rect(x - 4, 127, 9, 3, "k").rect(x - 3, 127, 7, 1, "Y").rect(x - 2, 95, 5, 7, "k").rect(x - 1, 95, 3, 6, "w")))
        sh.put(sh.pulse(glow(x, 91, ((13, .08), (8, .12)), "255,180,80"), 1.1, [1, .7, .9, .6], -d))
        sh.put(sh.frames([cv(lambda c: A.Art.paste(c, A.flame(i, 6, 6, 9), x - 6, 86)) for i in range(6)], .7, d))
    # plaque
    w = text_w(NAME, 2) + 18
    x0 = 140 - w // 2
    p = Canvas(W, H)
    p.rect(x0 + 1, 2, w - 2, 32, "k").rect(x0, 3, w, 30, "k").rect(x0 + 1, 3, w - 2, 30, A.GOLD[2]).rect(x0 + 1, 3, w - 2, 1, A.GOLD[0])
    p.rect(x0 + 3, 5, w - 6, 26, A.PURPLE[3]).rect(x0 + 4, 6, w - 8, 24, A.PURPLE[2]).rect(x0 + 4, 6, w - 8, 1, A.PURPLE[1])
    p.ctext(NAME, 140, 7, "y", 2, shadow="k").ctext(ROLE, 140, 23, "w", shadow="k")
    rw = text_w(ROLE) // 2 + 6
    p.rect(140 - rw - 30, 26, 30, 1, "Y").rect(140 + rw, 26, 30, 1, "Y")
    for x in (x0 + 2, x0 + w - 5):
        for y in (4, 29):
            p.rect(x, y, 3, 3, A.GOLD[0]).rect(x + 1, y + 1, 1, 1, "r")
    sh.put(p, shine(sh, x0 + 4, 6, w - 8, 24, 6.5, "pl"))
    # spotlight on whoever is speaking
    for page, (cx, top, by) in enumerate(((140, 36, 126), (74, 36, 138), (206, 36, 138))):
        cone = A.Art(W, H).poly([(cx - 9, top), (cx + 9, top), (cx + 31, by), (cx - 31, by)], "rgba(255,240,190,.10)")
        disc(cone, cx, by, 31, "rgba(255,240,190,.14)", 5)
        sh.put(sh.win(cone, CYCLE, [(page * PAGE, (page + 1) * PAGE)]))
    # magic circle under the mage: faint and slow, bright while casting
    def ring(i, col, n=20):
        c = Canvas(W, H)
        for k in range(n):
            a = 2 * math.pi * (k + i / 6) / n
            for rx, ry in ((29, 6.5), (22, 4.5)):
                if k % 2 or rx == 29:
                    c.rect(round(206 + rx * math.cos(a)), round(135 + ry * math.sin(a)), 2, 1, col)
        return c
    sh.put(sh.g(sh.frames([ring(i, "#5a8fd0") for i in range(6)], 1.8)))
    sh.put(sh.win(disc(Canvas(W, H), 206, 135, 27, "rgba(111,227,240,.22)", 6).svg() + sh.frames([ring(i, "#b8fbff", 28) for i in range(6)], .5), CYCLE, [(10, 14.8)]))
    # characters
    K, kx, ky = A.king_parts(), 108, 48
    sway = lambda parts, x, y, dur, d=0: sh.frames([at(q, x, y) for q in parts], dur, d)
    lift = lambda a, x, y, t0, dy: sh.move(at(a, x, y), CYCLE, ([(0, 0, 0)] if t0 else []) + [(t0 + .5, 0, -dy), (t0 + 3.4, 0, 0)])
    actor(sh, 1, 42, 67, sway([A.dog_tail(k) for k in (-3, 0, 3, 0)], 42, 67, .36), A.knight_body(), A.dog_head(), A.eyes(38, "#8a5a34"), A.eyes_shut(38),
          A.mouth_open(41), sway([A.tongue(0), A.tongue(1)], 42, 67, .5) + sway(A.loop(A.plume, 6), 42, 67, 1.2) + at(A.shield(), 42, 67).svg() + lift(A.sword(), 42, 67, 5, 7),
          (A.eyes(38, "#8a5a34", 1), A.eyes(38, "#8a5a34", -1)), .5)
    actor(sh, 0, kx, ky, sway(K["tails"], kx, ky, 2.4), K["body"], K["head"], K["open"], K["shut"], K["talk"], lift(A.scepter(), kx, ky, 0, 4), (K["left"], K["right"]))
    actor(sh, 2, 174, 67, sway(A.loop(A.mage_tail, 8), 174, 67, 2.0), A.mage_body(), A.cat_head(A.GREY, 38), A.eyes(38, "#ffd34d"), A.eyes_shut(38), A.mouth_open(38),
          sway(A.loop(A.hat, 6), 174, 67, 2.4) + lift(A.staff().svg() and A.staff(), 174, 67, 10, 4)
          + sh.move(sway([A.orb(0), A.orb(1), A.orb(2), A.orb(1)], 174, 67, 1.2), CYCLE, [(0, 0, 0), (10.5, 0, -4), (13.4, 0, 0)]),
          (A.eyes(38, "#ffd34d", -1), A.eyes(38, "#ffd34d", -1)), .9)
    # signature moves
    def twinkle(x, y, t, col="#ffffff", dur=CYCLE):
        return "".join(sh.win(at(A.sparkle(k, col), x - 5, y - 5), dur, [(t + i * .1, t + i * .1 + .1)]) for i, k in enumerate((1, 2, 4, 3, 1)))
    for i, (x, y) in enumerate(((140, 57), (126, 60), (154, 61), (84, 82), (112, 47), (168, 47), (140, 43), (124, 74), (160, 78))):
        sh.put(twinkle(x, y, .3 + i * .33, "#fff4ab"))
    sh.put(twinkle(94, 85, 5.6), twinkle(94, 95, 6.6), twinkle(60, 122, 7.4, "#fff4ab"))
    slash = A.Art(W, H)
    for i in range(26):
        a = math.radians(-112 + i * 3.4)
        slash.rect(round(88 + 28 * math.cos(a)), round(112 + 32 * math.sin(a)), 2, 1 + (6 < i < 20), "#ffffff" if i > 9 else "#8cc4ff")
    sh.put(sh.win(slash, CYCLE, [(5.95, 6.1), (6.2, 6.28)]))
    glyphs = [(S.PAW, "#6fe3f0"), (S.HEART, None), (S.STAR, None), (S.PAW, "#ff9fd0"), (S.PAW, "#fff4ab"), (S.HEART, None), (S.PAW, "#6fe3f0")]
    for i, (g, col) in enumerate(glyphs):
        c = cv(lambda c: c.sprite(g, 180, 74, {"k": col} if col else None))
        t0, dx = 10.6 + i * .42, (-26, 6, -12, 16, -34, -4, 24)[i]
        sh.put(sh.move(c, CYCLE, [(0, 0, 0, 0), (t0, 0, 0, 0), (t0 + .05, 0, -2, 1), (t0 + 1.2, dx, -26, 1), (t0 + 1.9, dx, -36, 0), (CYCLE, dx, -36, 0)], 0, "steps(10)"))
    burst = [cv(lambda c: [c.rect(round(183 + r * math.cos(k * .785)), round(79 + r * math.sin(k * .785)), 2, 2, "#d9fdff") for k in range(8)]) for r in (6, 10, 14, 17)]
    sh.put(*[sh.win(b, CYCLE, [(10.4 + i * .09, 10.49 + i * .09), (12.4 + i * .09, 12.49 + i * .09)]) for i, b in enumerate(burst)])
    # a kitten chases a mouse across the hall
    run = sh.frames([cv(lambda c: c.sprite(f, 0, 126, {"o": "w", "O": "T"}), 30) for f in S.CAT_WALK], .22)
    mouse = sh.frames([cv(lambda c: c.sprite(f, 44, 133), 60) for f in S.MOUSE], .16)
    sh.put(sh.move(run + mouse, CYCLE, [(0, -60, 0), (7.6, -60, 0), (10.4, 285, 0), (CYCLE, 285, 0)], 0, "linear"))
    # dialog
    sh.put(cv(lambda c: parchment(c, 40, 142, 200, 33)))
    typed(sh, 49, 150)
    arrow = cv(lambda c: c.rect(229, 166, 5, 1, "r").rect(230, 167, 3, 1, "r").rect(231, 168, 1, 1, "r"))
    sh.put(sh.move(arrow, .8, [(0, 0, 0), (.4, 0, 1)]))
    return sh.render("Khang Q. Bui, AI Engineer: a cat king, a dog knight and a cat mage in a pixel castle")


def shine(sh, x, y, w, h, dur, cid, d=0.0):
    """Diagonal glint sweeping across a rectangle."""
    bar = A.Art(sh.w + 60, sh.h).poly([(x - 14, y), (x - 6, y), (x - 6 - h // 2, y + h), (x - 14 - h // 2, y + h)], "rgba(255,255,255,.30)")
    bar.poly([(x - 3, y), (x - 1, y), (x - 1 - h // 2, y + h), (x - 3 - h // 2, y + h)], "rgba(255,255,255,.22)")
    go = w + 20 + h // 2
    m = sh.move(bar, dur, [(0, 0, 0), (dur * .18, go, 0), (dur, go, 0)], d, f"linear")
    return f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath><g clip-path="url(#{cid})">{m}</g>'


def sign(label):
    H = 20
    sh, c = Sheet(W, H), Canvas(W, H)
    c.rect(1, 1, W - 2, 18, "k").rect(0, 2, W, 16, "k").rect(1, 2, W - 2, 16, "n").rect(1, 2, W - 2, 1, "#a8744a").rect(1, 3, W - 2, 1, "#7d5133")
    rng = Random(label)
    for y in (6, 9, 13):
        x = rng.randrange(10)
        while x < W:
            n = rng.randrange(12, 50)
            c.rect(x, y, min(n, W - 2 - x), 1, "N")
            x += n + rng.randrange(6, 26)
    c.rect(1, 17, W - 2, 1, "N")
    for x in (5, W - 8):
        c.rect(x, 8, 3, 3, "s").rect(x + 1, 9, 1, 1, "k")
    w = text_w(label)
    c.rect(140 - w // 2 - 4, 5, w + 8, 11, "n")
    c.ctext(label, 140, 7, "w", shadow="k")
    sh.put(c)
    for s in (-1, 1):  # paw prints walk towards the title
        for i in range(4):
            x = 140 + s * (w // 2 + 58 - i * 15) - 3
            up = 5 if i % 2 else 9
            sh.put(cv(lambda c: c.sprite(S.PAW, x, up, {"k": "N"}), h=H))
            sh.put(sh.win(cv(lambda c: c.sprite(S.PAW, x, up, {"k": "y"}), h=H), 4, [(.3 + i * .35, 3.2 + i * .1)], base=True))
    sh.put(shine(sh, 1, 2, W - 2, 16, 7, "s"))
    return sh.render(label.title())


def status():
    H = 92
    sh, c = Sheet(W, H), Canvas(W, H)
    parchment(c, 0, 0, W, H)
    c.rect(9, 9, 48, 52, "k").rect(10, 10, 46, 50, "Y").rect(10, 10, 46, 1, A.GOLD[0]).rect(12, 12, 42, 46, A.PURPLE[3])
    for i, (k, v) in enumerate(INFO):
        c.text(k, 66, 12 + i * 13, "r").text(v, 102, 12 + i * 13, "N").rect(66, 21 + i * 13, 118, 1, "T")
    c.rect(192, 9, 1, 72, "T").text("BUFFS", 200, 12, "r").text("DEBUFF", 200, 64, "V").text("CAT ON KEYS", 200, 74, "N")
    for i, b in enumerate(BUFFS):
        c.text(b, 211, 24 + i * 13, "N")
    for i, (k, label, val, col) in enumerate(BARS):
        x = 9 + i * 61
        c.text(k, x, 66, "N").rect(x + 14, 65, 42, 9, "k").rect(x + 15, 66, 40, 7, "T").text(label, x, 77, "n")
    sh.put(c)
    for i in range(len(BUFFS)):
        sh.put(sh.move(cv(lambda c: c.sprite(S.HEART, 200, 24 + i * 13), h=H), 1.2, [(0, 0, 0), (.15, 0, -1), (.3, 0, 0), (.45, 0, -1), (.6, 0, 0)], i * .2))
    # portrait: turning sun rays, waving tail, living eyes
    def rays(k):
        a = A.Art(W, H)
        for y in range(12, 58):
            for x in range(12, 54):
                if int((math.atan2(y - 38, x - 33) / (2 * math.pi) + 1 + k / 48) * 12 * 2) % 2:
                    a.rect(x, y, 1, 1, A.PURPLE[2])
        return a
    K, at = A.king_parts(), lambda a: a.at(1, 5, W, H)
    pic = sh.frames([rays(k) for k in range(4)], 1.2) + sh.frames([at(t) for t in K["tails"]], 2.4) + at(K["body"]).svg()
    face = sh.win(at(K["open"]), 7, [(0, 2), (2.15, 3), (4, 5), (5.15, 5.3), (5.45, 7)], base=True) + sh.win(at(K["shut"]), 7, [(2, 2.15), (5, 5.15), (5.3, 5.45)])
    face += sh.win(at(K["right"]), 7, [(3, 4)])
    pic += sh.move(at(K["head"]).svg() + face, 1.8, [(0, 0, 0), (.9, 0, 1)])
    sh.put(f'<clipPath id="p"><rect x="12" y="12" width="42" height="46"/></clipPath><g clip-path="url(#p)">{pic}</g>')
    ramps = {"r": A.RED, "u": A.BLUE, "y": A.GOLD}
    for i, (_, _, val, col) in enumerate(BARS):
        x, n, r = 24 + i * 61, round(val / 100 * 40), ramps[col]
        fill = cv(lambda c: c.rect(x, 66, n, 7, r[1]).rect(x, 66, n, 2, r[0]).rect(x, 71, n, 2, r[2]), h=H).svg()
        fill += cv(lambda c: [c.rect(x + j, 66, 1, 7, r[3]) for j in range(4, n, 5)], h=H).svg()
        grow = sh._cls(f"0%{{width:0}}12%,to{{width:{n}px}}", 9, "steps(12)")
        sh.put(f'<clipPath id="h{i}"><rect x="{x}" y="66" height="7" width="{n}" class="{grow}" style="--d:{i*.25}s"/></clipPath><g clip-path="url(#h{i})">{fill}</g>')
        sh.put(shine(sh, x, 66, n, 7, 4.5, f"g{i}", 1.6 + i * .3))
    return sh.render("Character status")


def inventory():
    H = 95
    sh, top = Sheet(W, H), Canvas(W, H)
    for i, (head, sub, icon, items) in enumerate(GEAR):
        x = i * 95
        sh.put(cv(lambda c: parchment(c, x, 0, 90, H), h=H))
        bar = cv(lambda c: c.rect(x + 6, 32, 78, 11, "#eac57c"), h=H).svg()
        n = len(items)
        sh.put(sh.move(bar, 2 * n, [(2 * j, 0, 13 * j) for j in range(n)], -i))
        top.text(head, x + 26, 8, "r").text(sub, x + 26, 18, "n").rect(x + 8, 28, 74, 1, "T")
        for j, it in enumerate(items):
            y, col = 34 + j * 13, "uevyrc"[(i * 4 + j) % 6]
            top.rect(x + 8, y - 1, 9, 9, "k").rect(x + 9, y, 7, 7, col).rect(x + 9, y, 7, 2, "w").text(it, x + 21, y, "N")
        sh.put(sh.move(cv(lambda c: c.sprite(getattr(S, icon), x + 8, 9), h=H), 1.6, [(0, 0, 0), (.4, 0, -1), (.8, 0, -2), (1.2, 0, -1)], -i * .5))
        for k, (dx, dy) in enumerate(((19, 9), (11, 19), (18, 14))):
            for q, size in enumerate((1, 2, 1)):
                sh.put(sh.win(A.sparkle(size).at(x + dx - 5, dy - 5, W, H), 4.5, [(k * 1.5 + q * .12, k * 1.5 + q * .12 + .12)], -i * .7))
    for k in range(4):  # potion bubbles
        b = cv(lambda c: c.rect(190 + 11 + k * 2, 8, 1 + k % 2, 1 + k % 2, "#d9a8ff"), h=H)
        sh.put(sh.move(b, 2, [(0, 0, 2, 0), (.4, 0, 0, 1), (2, (-2, 1, -1, 2)[k], -6, 0)], -k * .5, "steps(4)"))
    sh.put(top)
    return sh.render("Inventory: languages and tools")


# --------------------------------------------------------- animated quest icons (32x32)
def icon_palm(sh, x, y, H):
    sky = ["#3d2470", "#5b3590", "#8a4aa8", "#c95f9e", "#f07f8d", "#ff9d6b", "#ffbf5e"]
    def base(c):
        for j in range(20):
            c.rect(x, y + j, 32, 1, sky[j * len(sky) // 20])
        disc(c, x + 19, y + 16, 7, "#ffe27a")
        c.rect(x, y + 20, 32, 12, "#2a549b").rect(x, y + 27, 32, 5, "#e9c98c").rect(x, y + 26, 32, 1, "#9fe0ea")
    sh.put(cv(base, h=H))
    sh.put(sh.frames([cv(lambda c: [c.rect(x + 12 + (j * 5 + k * 3) % 9, y + 21 + j, 8 - j, 1, "#ffd98a") for j in range(5)], h=H) for k in range(4)], 1.2))
    def palm(k):
        a = A.Art(W, H)
        for j in range(17):
            a.rect(x + 9 + round(j * j / 60) - (k if j > 10 else 0), y + 28 - j, 2, 1, "#3b2416")
        tx, ty = x + 14 - k, y + 11
        for ang, ln in ((-160, 10), (-125, 8), (-75, 8), (-35, 11), (5, 10), (175, 9)):
            for i in range(ln):
                r = math.radians(ang)
                a.rect(round(tx + i * math.cos(r)), round(ty + i * math.sin(r) + i * i * .05 + (k if i > 5 else 0)), 2, 2, "#1f5c46" if i % 3 else "#2f8a5b")
        return a
    sh.put(sh.frames([palm(0), palm(1)], 1.6))
    sh.put(cv(lambda c: [c.rect(x + 7, y + 2, 5, 1, "w").rect(x + 7, y + 2, 1, 5, "w").rect(x + 20, y + 2, 5, 1, "w").rect(x + 24, y + 2, 1, 5, "w")
                         .rect(x + 7, y + 29, 5, 1, "w").rect(x + 7, y + 25, 1, 5, "w").rect(x + 20, y + 29, 5, 1, "w").rect(x + 24, y + 25, 1, 5, "w")], h=H))
    sh.put(sh.pulse(cv(lambda c: c.rect(x + 27, y + 2, 3, 3, "#ff3b4c"), h=H), 1, [1, 0]))


def icon_server(sh, x, y, H):
    sh.put(cv(lambda c: [c.rect(x + i * 2, y + j * 2, 2, 2, ch) for j, r in enumerate(S.SERVER) for i, ch in enumerate(r)], h=H))
    rng = Random(2)
    for j, row in enumerate((6, 9, 12)):
        for i, col in ((11, "#a8ffb0"), (13, "#fff0a0")):
            led = cv(lambda c: c.rect(x + i * 2, y + row * 2, 2, 2, col), h=H)
            sh.put(sh.pulse(led, 1.2, [rng.randrange(2) for _ in range(7)] + [1], -j * .2))
        bar = cv(lambda c: c.rect(x + 4, y + row * 2 + 2, 3, 1, "c"), h=H)
        sh.put(sh.move(bar, 1.4, [(k * .2, (0, 2, 4, 6, 8, 5, 2)[k], 0) for k in range(7)], -j * .5))


def icon_tree(sh, x, y, H):
    """A real RRT: grown once from a fixed seed, drawn edge by edge, then the path lights up."""
    rng, start, goal, box = Random(11), (3, 28), (28, 3), (12, 9, 20, 21)
    free = lambda p: not (box[0] - 1 <= p[0] <= box[2] + 1 and box[1] - 1 <= p[1] <= box[3] + 1)
    line = lambda a, b: [(round(a[0] + (b[0] - a[0]) * t / 12), round(a[1] + (b[1] - a[1]) * t / 12)) for t in range(13)]
    parent, order = {start: None}, []
    while goal not in parent:
        s = goal if rng.random() < .08 else (rng.uniform(1, 30), rng.uniform(1, 30))
        n = min(parent, key=lambda q: math.dist(q, s))
        d = math.dist(n, s)
        q = goal if math.dist(n, goal) <= 5 else (n[0] + (s[0] - n[0]) * min(1, 5 / d), n[1] + (s[1] - n[1]) * min(1, 5 / d)) if d else None
        if q and q not in parent and all(free(p) for p in line(n, q)):
            parent[q] = n
            order.append((n, q))
    sh.put(cv(lambda c: c.rect(x, y, 32, 32, "t").rect(x + 12, y + 9, 9, 13, "k").rect(x + 13, y + 10, 7, 11, "m").rect(x + 13, y + 10, 7, 1, "l"), h=H))
    n, k = len(order), 14
    for i in range(k):
        part = order[i * n // k:(i + 1) * n // k]
        sh.put(sh.win(cv(lambda c: [c.rect(x + a, y + b, 1, 1, "u") for e in part for a, b in line(*e)], h=H), 7, [(.2 + i * .22, 6.7)], base=True))
    path, q = [], goal
    while parent[q]:
        path += line(parent[q], q)
        q = parent[q]
    sh.put(sh.win(cv(lambda c: [c.rect(x + a, y + b, 2, 2, "r") for a, b in path], h=H), 7, [(3.5, 3.7), (3.9, 6.7)], base=True))
    sh.put(cv(lambda c: c.rect(x + 1, y + 26, 5, 5, "k").rect(x + 2, y + 27, 3, 3, "e").rect(x + 26, y + 1, 5, 5, "k").rect(x + 27, y + 2, 3, 3, "y"), h=H))


def quest(kind, col, name, lines, icon, chips, stars):
    H = 64 if chips else 50
    sh, c = Sheet(W, H), Canvas(W, H)
    parchment(c, 0, 0, W, H)
    c.rect(8, 8, 34, 34, "k").rect(9, 9, 32, 32, "Y")
    w = tag(c, kind, 49, 7, col)
    c.text(name, 49 + w + 6, 9, "N")
    for j, s in enumerate(lines):
        c.text(s, 49, 23 + j * 10, "n")
    x, late = 49, []
    if chips:  # featured card: big star chip under the description
        label = f"{stars} STARS"
        w = text_w(label) + 19
        c.rect(49, 44, w, 13, "k").rect(50, 45, w - 2, 11, "y").rect(50, 45, w - 2, 1, "w").rect(50, 54, w - 2, 2, "Y")
        c.sprite(S.STAR, 53, 47).text(label, 63, 47, "N")
        late.append(shine(sh, 50, 45, w - 2, 11, 3.6, "chip"))
        for i, (sx, sy) in enumerate(((50, 45), (49 + w, 47), (53 + w // 2, 57), (56, 47))):
            for q, size in enumerate((1, 2, 3, 2, 1)):
                late.append(sh.win(A.sparkle(size, "#ffffff" if i % 2 else "#fff4ab").at(sx - 5, sy - 5, W, H), 3.6, [(i * .9 + q * .1, i * .9 + q * .1 + .1)]))
        x += w + 6
        for chip in chips:
            x += tag(c, chip, x, 45, "V") + 5
    elif stars:
        c.sprite(S.STAR, 247, 8).text(str(stars), 257, 8, "N")
        late += [sh.win(A.sparkle(s).at(248, 4, W, H), 3, [(q * .1, q * .1 + .1)]) for q, s in enumerate((1, 2, 1))]
    sh.put(c)
    {"PALM": icon_palm, "SERVER": icon_server, "TREE": icon_tree}[icon](sh, 9, 9, H)
    btn = cv(lambda c: c.rect(242, 19, 28, 13, "k").rect(243, 20, 26, 11, "r").rect(243, 20, 26, 1, "p").rect(243, 29, 26, 2, "R").text("GO", 246, 22, "w"), h=H)
    sh.put(btn, sh.move(cv(lambda c: c.text(">", 261, 22, "y"), h=H), .9, [(0, 0, 0), (.3, 1, 0), (.6, 2, 0)]), *late)
    return sh.render(f"{kind.title()}: {name.title()}")


def career():
    H = 14 + 24 * len(CAREER)
    sh, c = Sheet(W, H), Canvas(W, H)
    parchment(c, 0, 0, W, H)
    n = len(CAREER)
    c.rect(71, 14, 4, 24 * (n - 1), "N").rect(72, 14, 2, 24 * (n - 1), "b")
    for i, (years, title, place, col) in enumerate(CAREER):
        y = 10 + i * 24
        c.text(years, 10, y, "n").rect(69, y, 8, 8, "k").rect(70, y + 1, 6, 6, col).rect(70, y + 1, 2, 2, "w")
        c.text(title, 86, y, "N").text(place, 86, y + 10, "b")
        if i:
            c.rect(86, y - 4, 182, 1, "T")
    sh.put(c)
    dur = n * 1.0  # a spark climbs from the oldest entry to today and lights each node
    spark = cv(lambda c: c.rect(72, 12 + 24 * (n - 1), 2, 5, "y").rect(72, 12 + 24 * (n - 1), 2, 2, "w"), h=H)
    sh.put(sh.move(spark, dur + 1, [(0, 0, 0, 1), (dur - .6, 0, -24 * (n - 1), 1), (dur - .5, 0, -24 * (n - 1), 0), (dur + 1, 0, -24 * (n - 1), 0)], 0, "steps(24)"))
    for i in range(n):
        t = (n - 1 - i) * (dur - .6) / (n - 1)
        lit = cv(lambda c: c.rect(68, 9 + i * 24, 10, 1, "y").rect(68, 18 + i * 24, 10, 1, "y").rect(67, 10 + i * 24, 1, 8, "y").rect(78, 10 + i * 24, 1, 8, "y").rect(70, 11 + i * 24, 6, 6, A.GOLD[0]), h=H)
        sh.put(sh.win(lit, dur + 1, [(t, t + (1.6 if i == 0 else .5))]))
    cat = sh.frames([cv(lambda c: c.sprite(f, 246, 6), h=H) for f in S.CAT_WALK], .5)
    sh.put(sh.move(cat, 1, [(0, 0, 0), (.25, 0, -1), (.5, 0, 0), (.75, 0, -1)]))
    return sh.render("Career and education timeline")


def trophies():
    n, H = len(TROPHIES), 14 + 23 * len(TROPHIES)
    sh, c = Sheet(W, H), Canvas(W, H)
    parchment(c, 0, 0, W, H)
    for i, (col, dark, title, detail) in enumerate(TROPHIES):
        y = 10 + i * 23
        c.text(title, 36, y, "r").text(detail, 36, y + 10, "n")
        if i:
            c.rect(36, y - 4, 232, 1, "T")
    sh.put(c)
    dur = n * 1.1
    for i, (col, dark, *_) in enumerate(TROPHIES):
        y, t = 9 + i * 23, i * 1.1
        def rays(k):
            a = A.Art(W, H)
            for q in range(8):
                ang = (q + k / 2) * math.pi / 4
                for r in range(9, 13):
                    a.rect(round(20.5 + r * math.cos(ang)), round(y + 7 + r * .85 * math.sin(ang)), 1, 1, A.GOLD[2])
            return a
        sh.put(sh.win(sh.frames([rays(0), rays(1)], .4), dur, [(t, t + 1.0)]))
        cup = cv(lambda c: c.sprite(S.CUP, 11, y, {"y": col, "Y": dark}), h=H)
        sh.put(sh.move(cup, dur, ([(0, 0, 0)] if t else []) + [(t, 0, -1), (t + .1, 0, -2), (t + .25, 0, -1), (t + .35, 0, 0)]))
        for q, size in enumerate((1, 2, 4, 3, 1)):
            sh.put(sh.win(A.sparkle(size).at(21, y - 3, W, H), dur, [(t + .1 + q * .1, t + .2 + q * .1)]))
    return sh.render("Trophies and certificates")


def footer():
    H, G = 100, 84
    sh, c = Sheet(W, H), Canvas(W, H)
    for y in range(H):
        c.rect(0, y, W, 1, ["#0b0f2e", "#10163c", "#161e4c", "#1f2a60", "#2b3a78", "#3c5092", "#5268a8"][min(6, y * 7 // G)])
    rng = Random(9)
    sh.put(c)
    for i in range(46):
        s = cv(lambda c: c.rect(rng.randrange(W), rng.randrange(48), 1, 1, rng.choice(["#ffffff", "#cfdcff", "#fff3dc"])), h=H)
        sh.put(sh.pulse(s, 3.2, [1, .8, .2, .8], -rng.random() * 3) if i % 2 else s)
    sh.put(cv(lambda c: disc(disc(disc(c, 250, 18, 19, "rgba(255,243,220,.07)"), 250, 18, 14, "rgba(255,243,220,.10)"), 250, 18, 9, "#fff3dc")
              .rect(245, 14, 3, 3, "#e0c99a").rect(251, 19, 4, 3, "#e0c99a").rect(250, 11, 2, 2, "#e0c99a").rect(246, 22, 2, 1, "#e0c99a"), h=H))
    meteor = cv(lambda c: [c.rect(i, i // 2, 1, 1, f"rgba(255,255,255,{.1 + i * .06:.2f})") for i in range(15)], h=H)
    sh.put(sh.move(meteor, 9, [(0, 110, 0, 0), (3, 110, 0, 1), (3.8, 190, 40, 0), (9, 190, 40, 0)], 0, "linear"))
    # fireworks, one of them shaped like a paw
    pad = [(math.cos(a / 10 * 2 * math.pi) * .5, .35 + math.sin(a / 10 * 2 * math.pi) * .4) for a in range(10)] + [(0, .35), (-.22, .4), (.22, .4), (0, .1)]
    toes = [(tx + math.cos(a * 1.57) * .17, ty + math.sin(a * 1.57) * .22) for tx, ty in ((-.8, -.2), (-.3, -.72), (.3, -.72), (.8, -.2)) for a in range(5)]
    ball = [(math.cos(a * math.pi / 8) * r, math.sin(a * math.pi / 8) * r) for a in range(16) for r in ((1, .82) if a % 2 else (1, .6, .3))]
    for cx, cy, r, t, shape, cols in ((150, 25, 20, .6, pad + toes, ("#ffd9ec", "#ff9fd0")), (200, 33, 17, 2.6, ball, ("#c9f8ff", "#6fe3f0")), (22, 26, 16, 4.0, ball, ("#fff4ab", "#ffb347")),
                                      (120, 26, 15, 5.4, ball, ("#d9ffd9", "#7fe08a"))):
        rise = cv(lambda c: c.rect(cx, 74, 1, 4, "#fff4ab"), h=H)
        sh.put(sh.move(rise, 7, [(0, 0, 0, 0), (max(.01, t - .5), 0, 0, 1), (t, 0, cy - 74, 1), (t + .01, 0, cy - 74, 0), (7, 0, 0, 0)], 0, "steps(8)"))
        for i, k in enumerate((.25, .55, .8, .95, 1, 1)):
            f = cv(lambda c: [c.rect(round(cx + a * r * k), round(cy + b * r * k + max(0, i - 3)), 2 - (i > 4), 2 - (i > 4), cols[(q + i) % 2]) for q, (a, b) in enumerate(shape) if i < 5 or q % 2], h=H)
            sh.put(sh.win(f, 7, [(t + i * .13, t + i * .13 + (.13 if i < 4 else .28 if i == 5 else .5 if cols[0] == "#ffd9ec" else .2))]))
    # clouds, far hills, castle
    for y, dur, col, d in ((30, 60, "rgba(140,155,215,.35)", 0), (44, 42, "rgba(120,135,200,.40)", 9)):
        cl = cv(lambda c: [disc(disc(disc(c, x, y, 16, col, 3), x + 10, y - 3, 10, col, 3), x + 24, y, 12, col, 2.5) for x in (30, 170)], h=H)
        sh.put(sh.move(cl, dur, [(0, -240, 0), (dur, 290, 0)], -d - dur * .45, "linear"))
    far = Canvas(W, H)
    for x in range(W):
        t = round(66 + 6 * math.sin(x * .035 + 1) + 3 * math.sin(x * .11))
        far.rect(x, t, 1, H - t, "#1d2454")
        t = round(74 + 4 * math.sin(x * .05 + 4) + 2 * math.sin(x * .17))
        far.rect(x, t, 1, H - t, "#171b44")
    dark, edge = "#120f2c", "#3a3f7a"
    towers = ((30, 14, 36), (44, 26, 22), (70, 12, 46), (82, 26, 24), (108, 14, 38))
    for x, w, h in towers:
        far.rect(x, G - h, w, h, dark).rect(x + w - 1, G - h, 1, h, edge)
        for i in range(x, x + w, 4):
            far.rect(i, G - h - 2, 2, 2, dark)
        if w < 20:  # pointed roof
            for i in range(w // 2 + 2):
                far.rect(x + w // 2 - i, G - h - 2 - (w // 2 + 2) + i - 1, i * 2, 1, "#2a1d52")
    sh.put(far)
    for i, (x, w, h) in enumerate(towers):
        for wx, wy in (((x + w // 2 - 1, G - h + 6),) if w < 20 else ((x + 5, G - h + 7), (x + 13, G - h + 7), (x + 20, G - h + 7))):
            sh.put(sh.pulse(cv(lambda c: c.rect(wx, wy, 2, 3, "#ffc95e").rect(wx, wy, 2, 1, "#fff0a8"), h=H), 4, [1, .8, 1, rng.choice([.2, 1]), 1], -i * .7 - wx * .1))
        if w < 20:
            top = G - h - 2 - (w // 2 + 2) - 7
            flag = [cv(lambda c: [c.rect(x + w // 2, top, 1, 8, "#8791c4")] + [c.rect(x + w // 2 + 1 + j, top + round(math.sin(k * 1.57 - j * .9) * .8) + 1, 1, 3, "r") for j in range(6)], h=H) for k in range(4)]
            sh.put(sh.frames(flag, .8, i * .1))
    wall = Canvas(W, H)
    lit = lambda x, y: 2.2 + max(0, 1 - abs(x - 200) / 150) * 1.2
    for x in range(0, W, 14):
        wall.rect(x, G - 5, 8, 6, "k").rect(x, G - 5, 7, 6, WALL[3]).rect(x, G - 5, 7, 1, WALL[5])
    bricks(wall, G, H, lit, 5)
    wall.rect(0, G, W, 1, WALL[5])
    sh.put(wall)
    word = "THANKS FOR VISITING!"
    x0 = 200 - text_w(word) // 2
    for i, ch in enumerate(word):  # letters ripple
        if ch != " ":
            sh.put(sh.move(cv(lambda c: c.text(ch, x0 + i * 6, 56, "y", shadow="k"), h=H), 3, [(0, 0, 0), (.1, 0, -1), (.2, 0, -2), (.3, 0, -1), (.4, 0, 0)], i * .08))
    # parade
    zoo = ((S.DOG_WALK, 0, None), (S.CAT_WALK, 34, None), (S.CAT_WALK, 60, {"o": "g", "O": "G"}), (S.DOG_WALK, 90, {"o": "b", "O": "B"}), (S.CAT_WALK, 122, {"o": "w", "O": "T"}))
    crew = ""
    for i, (walk, x, swap) in enumerate(zoo):
        two = sh.frames([cv(lambda c: c.sprite(f, x, G - 13, swap), h=H) for f in walk], .44, i * .1)
        crew += sh.move(two, .44, [(0, 0, 0), (.22, 0, -1)], i * .1)
    fly = sh.frames([cv(lambda c: c.sprite(f, 152, G - 15), h=H) for f in S.BUTTERFLY], .3)
    crew += sh.move(fly, 2.4, [(k * .3, (0, 2, 4, 5, 4, 2, 0, -1)[k], (0, -2, -3, -1, 1, 3, 2, 1)[k]) for k in range(8)])
    sh.put(sh.move(crew, 24, [(0, -165, 0), (24, 285, 0)], -12, "linear", "transform:translateX(66px);"))
    return sh.render("Cats and dogs patrol the castle wall at night while fireworks go off")


def star_counts():
    cache = Path(__file__).with_name("stars.json")
    if "--stars" in sys.argv:
        counts = {}
        for q in QUESTS:
            cmd = ["gh", "api", f"repos/{USER}/{q[1]}", "--jq", ".stargazers_count"]
            counts[q[1]] = int(subprocess.run(cmd, check=True, capture_output=True, text=True).stdout)
        cache.write_text(json.dumps(counts, indent=2) + "\n", encoding="utf-8", newline="\n")
    return json.loads(cache.read_text(encoding="utf-8"))


def main():
    OUT.mkdir(exist_ok=True)
    files = {"banner": banner(), "status": status(), "inventory": inventory(), "footer": footer(),
             "career": career(), "trophies": trophies()}
    for key, label in (("status", "CHARACTER STATUS"), ("inventory", "INVENTORY"), ("quests", "QUEST LOG"),
                       ("career", "ADVENTURE LOG"), ("trophies", "TROPHY ROOM")):
        files[f"sign-{key}"] = sign(label)
    stars = star_counts()
    for slug, repo, *q in QUESTS:
        files[f"quest-{slug}"] = quest(*q, stars[repo])
    for name, svg in files.items():
        (OUT / f"{name}.svg").write_text(svg, encoding="utf-8", newline="\n")
        print(f"{name:22} {len(svg)/1024:6.1f} KB")


def preview():
    """Local preview page (git-ignored) that keeps moving even when the OS asks for reduced motion."""
    here = Path(__file__).with_name("preview")
    here.mkdir(exist_ok=True)
    for f in OUT.glob("*.svg"):
        svg = f.read_text(encoding="utf-8").replace("(prefers-reduced-motion:reduce)", "not all")
        (here / f.name).write_text(svg, encoding="utf-8", newline="\n")
    page = (OUT.parent / "README.md").read_text(encoding="utf-8").replace('src="assets/', 'src="')
    (here / "index.html").write_text(
        '<!doctype html><meta charset="utf-8"><title>Preview</title><style>img{max-width:100%}</style>'
        '<body style="background:#0d1117;margin:20px auto;width:846px;font-size:16px;line-height:1.5">' + page, encoding="utf-8")


if __name__ == "__main__":
    main()
    preview()
