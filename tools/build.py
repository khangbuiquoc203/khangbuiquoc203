"""Build every SVG in assets/. Edit the CONFIG block, then: python tools/build.py

Add --stars to refresh the star counts in tools/stars.json first (needs the gh CLI).
"""
import json
import subprocess
import sys
from pathlib import Path
from random import Random

import sprites as S
from pixel import Canvas, document, text_w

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
W = 280
GREY = {"o": "g", "O": "G", "e": "y"}

FLIP = (
    ".a{animation:a .5s steps(1) infinite}.b{animation:b .5s steps(1) infinite}"
    "@keyframes a{50%{opacity:0}}@keyframes b{0%{opacity:0}50%{opacity:1}}"
    ".b{opacity:0}"
)


def layer(draw, w=W, h=140, attrs=""):
    c = Canvas(w, h)
    draw(c)
    return f"<g {attrs}>{c.svg()}</g>"


def bricks(c, y0, y1, seed=3):
    rng = Random(seed)
    c.rect(0, y0, c.w, y1 - y0, "M")
    for row, y in enumerate(range(y0, y1, 7)):
        for x in range(-8 if row % 2 else 0, c.w, 16):
            c.rect(x, y, 15, min(6, y1 - y), rng.choice(["m", "m", "m", "#454061", "#514b70"]))
            c.rect(x, y, 15, 1, "l")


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


def window(c, cx, y, h):
    for i, half in enumerate([4, 7, 9, 10, 11]):
        c.rect(cx - half - 2, y + i - 2, half * 2 + 4, 3, "d")
    c.rect(cx - 14, y + 3, 28, h, "d")
    for i, half in enumerate([4, 7, 9, 10, 11]):
        c.rect(cx - half, y + i, half * 2, 1, "#1d2a5e")
    c.rect(cx - 12, y + 5, 24, h - 4, "#1d2a5e")
    c.rect(cx - 12, y + h // 2 + 4, 24, h - h // 2 - 3, "#2f3f85")
    c.rect(cx - 16, y + h + 2, 32, 3, "l").rect(cx - 16, y + h + 5, 32, 1, "d")


def window_bars(c, cx, y, h):
    c.rect(cx - 1, y, 2, h + 1, "d").rect(cx - 12, y + h // 2, 24, 2, "d")


def pillar(c, x, y0, y1):
    c.rect(x - 1, y0, 16, y1 - y0, "d").rect(x, y0, 14, y1 - y0, "#6b6590")
    c.rect(x + 2, y0, 3, y1 - y0, "#8a84ad").rect(x + 10, y0, 4, y1 - y0, "#4d4870")
    for y, h in ((y0, 6), (y1 - 7, 7)):
        c.rect(x - 4, y, 22, h, "d").rect(x - 3, y + 1, 20, h - 2, "#7d77a1")


def pennant(c, x, y, h, col, dark):
    c.rect(x - 2, y - 2, 22, 2, "Y").rect(x, y, 18, h, dark).rect(x + 1, y, 16, h, col)
    for i in range(9):
        c.rect(x + i, y + h, 1, max(0, 8 - i), dark).rect(x + 17 - i, y + h, 1, max(0, 8 - i), dark)
    c.sprite(S.PAW, x + 6 - 1, y + 9, {"k": "y"})


def torch(x, y, delay):
    base = layer(lambda c: c.rect(x + 2, y + 8, 3, 9, "n").rect(x + 1, y + 7, 5, 2, "Y"))
    glow = "".join(
        f'<circle cx="{x+3.5}" cy="{y+4}" r="{r}" fill="#ff9d3b" opacity="{o}"/>' for r, o in ((22, .07), (15, .1), (9, .14))
    )
    fl = "".join(
        layer(lambda c: c.sprite(S.FLAME[i], x, y), attrs=f'class="{k}" style="animation-delay:-{delay}s"')
        for i, k in enumerate("ab")
    )
    return f'<g shape-rendering="auto">{glow}</g>{base}{fl}'


def stars(cx, y, seed):
    rng, out = Random(seed), ""
    for i in range(7):
        px, py = cx - 10 + rng.randrange(20), y + 5 + rng.randrange(16)
        out += f'<path class="s" style="animation-delay:-{i*.7:.1f}s" fill="#fff3dc" d="M{px} {py}h1v1h-1z"/>'
    return out


def typed(lines_by_page, x, y, dur=5.0):
    """Typewriter pages, cycling forever; page 1 is readable if nothing animates."""
    n, total, out = len(lines_by_page), dur * len(lines_by_page), ""
    for p, (who, *lines) in enumerate(lines_by_page):
        st = p / n
        keys, vis = [0.0], ["1" if p == 0 else "0"]
        if p:
            keys.append(st), vis.append("1")
        if p < n - 1:
            keys.append((p + 1) / n), vis.append("0")
        kt = ";".join(f"{k:.4f}" for k in keys)
        body = layer(lambda c: tag(c, who, x - 2, y - 14, "R"))
        t = 0.0
        for j, line in enumerate(lines):
            w = text_w(line) + 1
            ks, ws = [0.0], ["0"]
            for i in range(1, len(line) + 1):
                ks.append(st + (t + i * .045) / total), ws.append(str(i * 6))
            t += len(line) * .045 + .1
            cid = f"t{p}{j}"
            out += (
                f'<clipPath id="{cid}"><rect x="{x}" y="{y+j*11}" height="9" width="{w}">'
                f'<animate attributeName="width" calcMode="discrete" dur="{total}s" repeatCount="indefinite" '
                f'keyTimes="{";".join(f"{k:.4f}" for k in ks)}" values="{";".join(ws)}"/></rect></clipPath>'
            )
            body += f'<g clip-path="url(#{cid})">{layer(lambda c: c.text(line, x, y + j * 11, "N"))}</g>'
        out += (
            f'<g opacity="{vis[0]}"><animate attributeName="opacity" calcMode="discrete" dur="{total}s" '
            f'repeatCount="indefinite" keyTimes="{kt}" values="{";".join(vis)}"/>{body}</g>'
        )
    return out


def blink(x, y, col, delay, w=3, h=3, gap=11):
    """Eyelids for a front-facing sprite whose left eye starts at (x, y)."""
    d = "".join(f"M{x+dx} {y}h{w}v{h}h-{w}z" for dx in (0, gap))
    lid = "".join(f"M{x+dx} {y+2}h{w}v1h-{w}z" for dx in (0, gap))
    return f'<g class="e" style="animation-delay:-{delay}s"><path fill="{col}" d="{d}"/><path fill="#1a1426" d="{lid}"/></g>'


def banner():
    H, floor = 144, 88
    c = Canvas(W, H)
    bricks(c, 0, floor)
    for wx in (78, 202):
        window(c, wx, 34, 34)
    c.rect(0, floor, W, H - floor, "#2c2742")
    for j, y in enumerate(range(floor, H, 8)):
        for x in range(-10 + (j % 2) * 12, W, 24):
            c.rect(x, y, 12, 8, "#383254")
    c.rect(0, floor, W, 1, "d")
    for i in range(H - floor):  # carpet in perspective
        half = 26 + i // 2
        c.rect(140 - half, floor + i, half * 2, 1, "Y").rect(140 - half + 2, floor + i, half * 2 - 4, 1, "R")
        c.rect(140 - half + 5, floor + i, half * 2 - 10, 1, "r")
    for x in (36, 230):
        pillar(c, x, 0, floor + 4)
    pennant(c, 8, 30, 30, "r", "R")
    pennant(c, 254, 30, 30, "u", "U")
    # throne
    c.rect(119, 40, 42, 52, "k").rect(120, 41, 40, 50, "Y").rect(123, 44, 34, 47, "R")
    for x in (117, 157):
        c.rect(x, 36, 6, 8, "k").rect(x + 1, 37, 4, 6, "y").rect(x + 2, 38, 2, 2, "w")
    for x in range(126, 156, 7):
        for y in range(47, 88, 7):
            c.rect(x, y, 1, 1, "Y")
    c.rect(111, 88, 58, 6, "k").rect(112, 89, 56, 2, "#8a84ad").rect(112, 91, 56, 2, "#5d577d")
    # name plaque
    w = text_w(NAME, 2) + 18
    x0 = 140 - w // 2
    c.rect(x0 + 8, 0, 2, 6, "Y").rect(x0 + w - 10, 0, 2, 6, "Y")
    c.rect(x0 + 1, 2, w - 2, 32, "k").rect(x0, 3, w, 30, "k").rect(x0 + 1, 3, w - 2, 30, "Y")
    c.rect(x0 + 3, 5, w - 6, 26, "V").rect(x0 + 3, 5, w - 6, 1, "v")
    c.ctext(NAME, 140, 7, "y", 2, shadow="k").ctext(ROLE, 140, 23, "w", shadow="k")
    rw = text_w(ROLE) // 2 + 6
    c.rect(140 - rw - 30, 26, 30, 1, "Y").rect(140 + rw, 26, 30, 1, "Y")

    moon = layer(lambda c: c.rect(205, 40, 5, 7, "w").rect(204, 41, 7, 5, "w").rect(206, 43, 2, 2, "T"))
    bars = layer(lambda c: [window_bars(c, wx, 34, 34) for wx in (78, 202)])
    king = layer(lambda c: c.sprite(S.CAT, 128, 64).sprite(S.CROWN, 128, 62), h=H)
    knight = Canvas(W, H)
    knight.rect(66, 58, 2, 46, "k").rect(65, 58, 1, 46, "n").rect(64, 52, 4, 6, "k").rect(65, 50, 2, 8, "s")
    knight.sprite(S.DOG, 68, 79)
    mage = Canvas(W, H)
    robe = ["".join({"O": "V", "o": "v", "w": "v"}.get(ch, ch) for ch in r) for r in S.CAT[17:]]
    mage.rect(213, 62, 2, 42, "n").rect(215, 62, 1, 42, "k")
    mage.sprite(S.CAT[:17], 188, 79, GREY).sprite(robe, 188, 96).sprite(S.HAT, 188, 73)
    orb = layer(lambda c: c.rect(211, 56, 6, 6, "k").rect(212, 57, 4, 4, "c").rect(212, 57, 2, 2, "w"), attrs='class="f"')
    sparks = "".join(
        f'<path class="s" style="animation-delay:-{i*.5}s" fill="#6fe3f0" d="M{x} {y}h1v1h-1z"/>'
        for i, (x, y) in enumerate(((208, 55), (219, 53), (221, 61), (209, 64), (214, 51)))
    )
    box = Canvas(W, H)
    parchment(box, 40, 109, 200, 33)
    arrow = layer(lambda c: c.rect(229, 133, 5, 1, "r").rect(230, 134, 3, 1, "r").rect(231, 135, 1, 1, "r"), attrs='class="a"')
    body = (
        c.svg() + stars(78, 34, 1) + stars(202, 34, 5) + moon + bars + torch(39, 34, 0) + torch(233, 34, .2)
        + f'<g class="i">{king}{blink(133, 73, "#f09a3e", 0)}</g>'
        + f'<g class="i" style="animation-delay:-.6s">{knight.svg()}{blink(74, 85, "#a8683a", 1.3, 2, 3, 10)}</g>'
        + f'<g class="i" style="animation-delay:-1.1s">{mage.svg()}{blink(193, 88, "#8f94b8", 2.6)}</g>'
        + orb + sparks + box.svg() + typed(DIALOG, 49, 117) + arrow
    )
    css = FLIP + (
        ".s{animation:s 3s steps(2) infinite}@keyframes s{50%{opacity:.1}}"
        ".e{opacity:0;animation:e 4s steps(1) infinite}@keyframes e{0%{opacity:0}94%{opacity:1}}"
        ".i{animation:i 1.8s steps(1) infinite}@keyframes i{50%{transform:translateY(1px)}}"
        ".f{animation:f 2.4s steps(4) infinite}@keyframes f{50%{transform:translateY(-3px)}}"
    )
    return document(W, H, body, "Khang Q. Bui: a cat king, a dog knight and a cat mage in a pixel castle", css)


def sign(label):
    H = 20
    c = Canvas(W, H)
    c.rect(1, 1, W - 2, 18, "k").rect(0, 2, W, 16, "k").rect(1, 2, W - 2, 16, "n")
    c.rect(1, 2, W - 2, 1, "b").rect(1, 9, W - 2, 1, "N").rect(1, 17, W - 2, 1, "N")
    for x in (5, W - 8):
        c.rect(x, 8, 3, 3, "s").rect(x + 1, 9, 1, 1, "k")
    w = text_w(label)
    c.ctext(label, 140, 7, "w", shadow="k")
    for x in (140 - w // 2 - 16, 140 + w // 2 + 10):
        c.sprite(S.PAW, x, 7, {"k": "y"})
    return document(W, H, c.svg(), label.title())


def status():
    H = 92
    c = Canvas(W, H)
    parchment(c, 0, 0, W, H)
    c.rect(9, 9, 48, 52, "k").rect(10, 10, 46, 50, "Y").rect(12, 12, 42, 46, "V")
    for i in range(12, 54, 6):
        c.rect(i, 12, 1, 46, "#6b43a5")
    c.sprite(S.CAT, 21, 30).sprite(S.CROWN, 21, 28).rect(12, 55, 42, 3, "R")
    for i, (k, v) in enumerate(INFO):
        c.text(k, 66, 12 + i * 13, "r").text(v, 102, 12 + i * 13, "N")
        c.rect(66, 21 + i * 13, 118, 1, "T")
    c.rect(192, 9, 1, 72, "T")
    c.text("BUFFS", 200, 12, "r")
    for i, s in enumerate(BUFFS):
        c.sprite(S.HEART, 200, 24 + i * 13).text(s, 211, 24 + i * 13, "N")
    c.text("DEBUFF", 200, 64, "V").text("CAT ON KEYS", 200, 74, "N")
    out = ""
    for i, (k, label, val, col) in enumerate(BARS):
        x = 9 + i * 61
        c.text(k, x, 66, "N")
        c.rect(x + 14, 65, 42, 9, "k").rect(x + 15, 66, 40, 7, "T")
        n = round(val / 10)
        out += "".join(
            layer(lambda c: c.rect(x + 15 + 4 * j, 66, 3, 7, col).rect(x + 15 + 4 * j, 66, 3, 2, "w"),
                  h=H, attrs=f'class="g" style="animation-delay:{.3*i+.1*j:.1f}s"')
            for j in range(n)
        )
        c.text(label, x, 77, "n")
    css = (
        ".g{animation:g .1s both}@keyframes g{0%{opacity:0}}"
        ".e{opacity:0;animation:e 4s steps(1) infinite}@keyframes e{0%{opacity:0}94%{opacity:1}}"
    )
    return document(W, H, c.svg() + out + blink(26, 39, "#f09a3e", 0), "Character status", css)


def inventory():
    H = 95
    back, c, extra = Canvas(W, H), Canvas(W, H), ""
    for i, (head, sub, icon, items) in enumerate(GEAR):
        x = i * 95
        parchment(back, x, 0, 90, H)
        c.sprite(getattr(S, icon), x + 8, 8).text(head, x + 26, 8, "r").text(sub, x + 26, 18, "n")
        c.rect(x + 8, 28, 74, 1, "T")
        for j, it in enumerate(items):
            y = 34 + j * 13
            c.rect(x + 8, y - 1, 9, 9, "k").rect(x + 9, y, 7, 7, "uevyrc"[(i * 4 + j) % 6]).rect(x + 9, y, 7, 2, "w")
            c.text(it, x + 21, y, "N")
        extra += f'<g class="c" style="animation-delay:-{i}s"><path fill="#d99a26" opacity=".35" d="M{x+6} 32h78v11h-78z"/></g>'
    css = ".c{animation:c 8s steps(1) infinite}@keyframes c{25%{transform:translateY(13px)}50%{transform:translateY(26px)}75%{transform:translateY(39px)}}"
    return document(W, H, back.svg() + extra + c.svg(), "Inventory: languages and tools", css)


def quest(kind, col, name, lines, icon, chips, stars):
    H = 64 if chips else 50
    c = Canvas(W, H)
    parchment(c, 0, 0, W, H)
    c.rect(8, 8, 34, 34, "k").rect(9, 9, 32, 32, "Y")
    big = getattr(S, icon)
    for j, row in enumerate(big):
        for i, ch in enumerate(row):
            c.rect(9 + i * 2, 9 + j * 2, 2, 2, ch)
    w = tag(c, kind, 49, 7, col)
    c.text(name, 49 + w + 6, 9, "N")
    for j, s in enumerate(lines):
        c.text(s, 49, 23 + j * 10, "n")
    if chips:  # featured card: big star chip under the description
        label = f"{stars} STARS"
        w = text_w(label) + 19
        c.rect(49, 44, w, 13, "k").rect(50, 45, w - 2, 11, "y").rect(50, 45, w - 2, 1, "w")
        c.sprite(S.STAR, 53, 47).text(label, 63, 47, "N")
        x = 49 + w + 6
        for chip in chips:
            x += tag(c, chip, x, 45, "V") + 5
    elif stars:
        c.sprite(S.STAR, 247, 8).text(str(stars), 257, 8, "N")
    btn = layer(lambda c: c.rect(242, 19, 28, 13, "k").rect(243, 20, 26, 11, "r").rect(243, 20, 26, 1, "p").text("GO", 246, 22, "w").text(">", 261, 22, "y"), h=H, attrs='class="i"')
    css = ".i{animation:i 1.2s steps(1) infinite}@keyframes i{50%{transform:translateX(1px)}}"
    return document(W, H, c.svg() + btn, f"{kind.title()}: {name.title()}", css)


def career():
    H = 14 + 24 * len(CAREER)
    c = Canvas(W, H)
    parchment(c, 0, 0, W, H)
    c.rect(72, 14, 2, 24 * (len(CAREER) - 1), "n")
    for i, (years, title, place, col) in enumerate(CAREER):
        y = 10 + i * 24
        c.text(years, 10, y, "n").rect(69, y, 8, 8, "k").rect(70, y + 1, 6, 6, col).rect(70, y + 1, 2, 2, "w")
        c.text(title, 86, y, "N").text(place, 86, y + 10, "b")
        if i:
            c.rect(86, y - 4, 182, 1, "T")
    cat = "".join(layer(lambda c: c.sprite(f, 246, 6), h=H, attrs=f'class="{k}"') for f, k in zip(S.CAT_WALK, "ab"))
    here = layer(lambda c: c.rect(71, 12, 4, 4, "y"), h=H, attrs='class="a"')
    return document(W, H, c.svg() + here + cat, "Career and education timeline", FLIP)


def trophies():
    H = 14 + 23 * len(TROPHIES)
    c, shine = Canvas(W, H), ""
    parchment(c, 0, 0, W, H)
    for i, (col, dark, title, detail) in enumerate(TROPHIES):
        y = 10 + i * 23
        c.sprite(S.CUP, 11, y - 1, {"y": col, "Y": dark}).text(title, 36, y, "r").text(detail, 36, y + 10, "n")
        if i:
            c.rect(36, y - 4, 232, 1, "T")
        shine += f'<path class="s" style="animation-delay:-{i*.8:.1f}s" fill="#fff" d="M26 {y-2}h1v1h1v1h-1v1h-1v-1h-1v-1h1z"/>'
    css = ".s{animation:s 3.2s steps(1) infinite}@keyframes s{0%{opacity:0}75%{opacity:1}}"
    return document(W, H, c.svg() + shine, "Trophies and certificates", css)


def star_counts():
    cache = Path(__file__).with_name("stars.json")
    if "--stars" in sys.argv:
        counts = {}
        for q in QUESTS:
            cmd = ["gh", "api", f"repos/{USER}/{q[1]}", "--jq", ".stargazers_count"]
            counts[q[1]] = int(subprocess.run(cmd, check=True, capture_output=True, text=True).stdout)
        cache.write_text(json.dumps(counts, indent=2) + "\n", encoding="utf-8", newline="\n")
    return json.loads(cache.read_text(encoding="utf-8"))


def footer():
    H = 74
    c = Canvas(W, H)
    c.rect(0, 0, W, H, "#141a3d").rect(0, 24, W, 50, "#1d2a5e").rect(0, 42, W, 32, "#2f3f85")
    c.rect(238, 7, 10, 14, "w").rect(236, 9, 14, 10, "w").rect(240, 10, 3, 3, "T").rect(245, 14, 2, 2, "T")
    rng = Random(9)  # far castle silhouette
    for x, w, h in ((16, 16, 30), (32, 30, 18), (62, 12, 38), (74, 34, 20), (108, 14, 30)):
        c.rect(x, 60 - h, w, h, "#232050")
        for i in range(x, x + w, 4):
            c.rect(i, 58 - h, 2, 2, "#232050")
        c.rect(x + w // 2 - 1, 66 - h, 2, 3, "y")
    c.rect(0, 58, W, 16, "M")  # battlement walkway
    for x in range(0, W, 14):
        c.rect(x, 54, 8, 5, "m").rect(x, 54, 8, 1, "l")
    for r, y in enumerate((60, 67)):
        for x in range(-8 * r, W, 16):
            c.rect(x, y, 15, 6, "m").rect(x, y, 15, 1, "l")
    st = "".join(
        f'<path class="s" style="animation-delay:-{i*.4:.1f}s" fill="#fff3dc" d="M{rng.randrange(120, W)} {rng.randrange(2, 24)}h1v1h-1z"/>'
        for i in range(22)
    )
    c.ctext("THANKS FOR VISITING!", 192, 30, "y", shadow="k")

    def walker(frames, y, off, swap=None):
        f = "".join(layer(lambda c: c.sprite(fr, 0, y, swap), w=30, h=H, attrs=f'class="{k}"') for fr, k in zip(frames, "ab"))
        return f'<g transform="translate({off} 0)">{f}</g>'

    parade = walker(S.DOG_WALK, 47, 0) + walker(S.CAT_WALK, 47, 36) + walker(S.CAT_WALK, 47, 64, GREY) + walker(
        S.DOG_WALK, 47, 94, {"o": "b", "O": "B"}) + walker(S.CAT_WALK, 47, 126, {"o": "w", "O": "T"})
    css = FLIP + (
        ".s{animation:s 3s steps(2) infinite}@keyframes s{50%{opacity:.1}}"
        ".w{transform:translateX(66px);animation:w 22s linear -11s infinite}@keyframes w{0%{transform:translateX(-155px)}100%{transform:translateX(285px)}}"
    )
    return document(W, H, c.svg() + st + f'<g class="w">{parade}</g>', "Cats and dogs patrol the castle wall at night", css)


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


if __name__ == "__main__":
    main()
