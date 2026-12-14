"""under30-rich: AI-drawn stills (ai/grid), soft 0.35 s dissolves between scenes (romantic tone),
no code symbol overlays; only key text pop: frame-0 hook line + the number 17."""
import os, sys
from PIL import Image, ImageDraw
from pix import *
from detail import *
sys.path.insert(0, '/mnt/project-files/tools')
import pixel_text as PT

HERE = os.path.dirname(os.path.abspath(__file__))
_IMG = {}
KEYS = ("hook ai ways tools hands cross roof feed shop viral sleep easy start boxes mom edit views shortcut "
        "million late path ceiling scroll friends knees fail summit window recipes boats map horizon journey "
        "meal car talk balcony rocket stars orbit").split()
TXT = {"hook": [("อายุไม่ถึง [[30]] อยากรวย?", 0.0, 34, 19)],
       "views": [("[[17]]", 0.3, 40, 56)]}
DISSOLVE = 0.25


def g(key):
    if key not in _IMG:
        _IMG[key] = Image.open(f"{HERE}/ai/grid/{key}.png").convert("RGB")
    return _IMG[key]


def _sc(i, key):
    prev = KEYS[i - 1] if i else None
    def f(img, d, lt, dur):
        cur = g(key)
        if prev and lt < DISSOLVE:
            img.paste(Image.blend(g(prev), cur, max(0.0, lt / DISSOLVE)))
        else:
            img.paste(cur)
        for (label, t0, y, size) in TXT.get(key, ()):
            if lt >= t0:
                PT.draw(img, label, 108, y, size=size, lt=lt - t0, band=(key == "hook"))
        if key == "orbit":   # slow fade to black at the very end
            k = clamp01((lt - (dur - 2.0)) / 2.0)
            if k > 0:
                img.paste(Image.blend(img, Image.new('RGB', img.size, INK), k))
    return f


for _i, _k in enumerate(KEYS):
    globals()["u3_" + _k] = _sc(_i, _k)


def cover_art(img, d):
    img.paste(g('hook'))


def cover_prop(d, ox, oy):
    """cover: a small golden full moon held up in the raised right hand (the moon of the ending)."""
    K = (12, 14, 26); G1 = (240, 186, 60); G2 = (245, 138, 36); IV = (245, 232, 201)
    hx, hy = ox + 14, oy + 17
    cx, cy, r = hx + 4, hy - 4, 4
    craters = {(cx + 1, cy - 1), (cx - 1, cy + 2), (cx + 2, cy + 1)}
    for y in range(cy - r - 1, cy + r + 2):
        for x in range(cx - r - 1, cx + r + 2):
            q = (x - cx) ** 2 + (y - cy) ** 2
            if q <= r * r:
                c = G1
                if (x - cx) + (y - cy) <= -3: c = IV
                if (x, y) in craters: c = G2
                d.point((x, y), fill=c)
            elif q <= (r + 1.2) ** 2:
                d.point((x, y), fill=K)
