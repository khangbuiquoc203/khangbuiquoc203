"""Tiny pixel-art engine: draw on a grid, export a compact SVG."""
from __future__ import annotations

PAL = {
    "k": "#1a1426", "o": "#f09a3e", "O": "#cf6f2a", "w": "#fff3dc", "p": "#f58a9b",
    "e": "#5fd068", "g": "#8f94b8", "G": "#6a6f96", "b": "#a8683a", "B": "#74421f",
    "y": "#ffd34d", "Y": "#d99a26", "r": "#d8394c", "R": "#96233c", "s": "#cfd8e6",
    "S": "#8b9ab4", "u": "#3f7fd6", "U": "#2a549b", "v": "#8a55c9", "V": "#5b3590",
    "c": "#6fe3f0", "n": "#5a3a22", "N": "#3b2416", "t": "#f4dfb0", "T": "#d9ba7e",
    "m": "#4b4668", "M": "#38334f", "l": "#5d577d", "d": "#221c36", "f": "#ff8b2e",
}
_F = {
    "A": "ehhvhhh", "B": "uhhuhhu", "C": "ehggghe", "D": "uhhhhhu", "E": "vgguggv",
    "F": "vgguggg", "G": "ehgnhhf", "H": "hhhvhhh", "I": "e44444e", "J": "72222ic",
    "K": "hikokih", "L": "ggggggv", "M": "hrllhhh", "N": "hhpljhh", "O": "ehhhhhe",
    "P": "uhhuggg", "Q": "ehhhlid", "R": "uhhukih", "S": "fgge11u", "T": "v444444",
    "U": "hhhhhhe", "V": "hhhhha4", "W": "hhhllla", "X": "hha4ahh", "Y": "hhha444",
    "Z": "v1248gv", "0": "ehjlphe", "1": "4c4444e", "2": "eh1248v", "3": "v2421he",
    "4": "26aiv22", "5": "vgu11he", "6": "68guhhe", "7": "v124888", "8": "ehhehhe",
    "9": "ehhf12c", ".": "00000cc", ",": "0000c48", ":": "0cc0cc0", "!": "4444404",
    "?": "eh12404", "-": "000v000", "/": "01248g0", "+": "044v440", "*": "04lel40",
    "'": "4480000", "(": "2488842", ")": "8422248", "&": "cik8lid", ">": "8421248",
    " ": "0000000",
}


def text_w(s: str, k: int = 1) -> int:
    return len(s) * 6 * k - k


class Canvas:
    def __init__(self, w: int, h: int):
        self.w, self.h, self.px = w, h, {}

    def rect(self, x, y, w, h, c):
        c = PAL.get(c, c)
        for j in range(max(0, y), min(self.h, y + h)):
            for i in range(max(0, x), min(self.w, x + w)):
                self.px[i, j] = c
        return self

    def sprite(self, rows, x, y, swap=None, flip=False):
        swap = swap or {}
        for j, row in enumerate(rows):
            for i, ch in enumerate(row[::-1] if flip else row):
                if ch != ".":
                    ch = swap.get(ch, ch)
                    self.rect(x + i, y + j, 1, 1, ch)
        return self

    def text(self, s, x, y, c="k", k=1, shadow=None):
        if shadow:
            self.text(s, x + k, y + k, shadow, k)
        for n, ch in enumerate(s.upper()):
            for j, v in enumerate(_F[ch]):
                bits = int(v, 32)
                for i in range(5):
                    if bits >> (4 - i) & 1:
                        self.rect(x + (n * 6 + i) * k, y + j * k, k, k, c)
        return self

    def ctext(self, s, cx, y, c="k", k=1, shadow=None):
        return self.text(s, cx - text_w(s, k) // 2, y, c, k, shadow)

    def svg(self) -> str:
        """Greedy-merge same-coloured pixels into rectangles, one path per colour."""
        left, out = dict(self.px), {}
        for y in range(self.h):
            for x in range(self.w):
                c = left.get((x, y))
                if c is None:
                    continue
                w = 1
                while left.get((x + w, y)) == c:
                    w += 1
                h = 1
                while all(left.get((x + i, y + h)) == c for i in range(w)):
                    h += 1
                for j in range(h):
                    for i in range(w):
                        del left[x + i, y + j]
                out.setdefault(c, []).append(f"M{x} {y}h{w}v{h}h-{w}z")
        return "".join(f'<path fill="{c}" d="{"".join(p)}"/>' for c, p in out.items())


def mirror(rows):
    return [r + r[::-1] for r in rows]


def document(w, h, body, title, css="", scale=3) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w*scale}" '
        f'height="{h*scale}" shape-rendering="crispEdges" role="img" aria-label="{title}">'
        f"<title>{title}</title><style>{css}"
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>"
        f"{body}</svg>\n"
    )
