"""In-clip CTA buttons for 8bit.science (Poom 2026-12-14: one reusable format for every clip).

Drawn on the 216x384 art grid (the pipeline scales x5), palette colours only, 1-bit Kanit text
like tools/pixel_text.py, so the buttons look like part of the pixel world.
Position: centred, y ~ 206-246 art px = above the subtitle block (bottom 312), away from the
IG icon column on the right and the caption at the bottom.

    import cta
    cta.draw(img, "share", lt, dur)     # paper-plane "ส่งให้เพื่อน" (pops, gets tapped, plane flies off)
    cta.draw(img, "follow", lt, dur)    # "+ ติดตาม" -> tapped -> "ติดตามแล้ว"
    cta.draw(img, "like", lt, dur)      # heart "ถูกใจ" -> tapped -> red heart
    cta.draw(img, "trio", lt, dur)      # ถูกใจ / แชร์ / ติดตาม row, tapped one by one
lt = seconds since the button appeared, dur = how long it stays.
cta.clicks(kind, start) -> list of click times (seconds) for the SFX track.
"""
import os
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "fonts", "Kanit-SemiBold.ttf")
INK = (12, 14, 26); IV = (245, 232, 201); CREAM = (252, 248, 236)
OR = (245, 138, 36); ORD = (196, 104, 22); GOLD = (240, 186, 60)
NV = (23, 36, 66); BL = (41, 69, 117); RED = (232, 42, 42); SKIN = (247, 205, 160); SKD = (214, 160, 118)
CY = 226   # button centre y (art px)

HAND = [  # pointing mitten hand, tip at (3,0)
    "..KK......",
    ".KSSK.....",
    ".KSSK.....",
    ".KSSKKK...",
    ".KSSKSSKK.",
    "KKSSSSSSSK",
    "KSSSSSSSSK",
    "KSSSSSSSDK",
    ".KSSSSSDK.",
    ".KKKKKKKK.",
    ".KNNNNNNK.",
    ".KNNNNNNK.",
]


@lru_cache(maxsize=16)
def _font(size):
    return ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)


def _text_mask(s, size):
    f = _font(size)
    l, t, r, b = ImageDraw.Draw(Image.new("L", (4, 4))).textbbox((0, 0), s, font=f)
    m = Image.new("L", (r - l + 2, b - t + 2), 0)
    ImageDraw.Draw(m).text((1 - l, 1 - t), s, font=f, fill=255)
    return m.point(lambda v: 255 if v > 110 else 0)


def _text(img, s, cx, cy, size, col):
    m = _text_mask(s, size)
    x, y = cx - m.width // 2, cy - m.height // 2
    img.paste(Image.new("RGB", m.size, INK), (x + 1, y + 1), m)   # drop shadow
    img.paste(Image.new("RGB", m.size, col), (x, y), m)
    return m.width


def _pill(d, cx, cy, w, h, fill, edge=INK, press=False):
    x0, y0 = cx - w // 2, cy - h // 2 + (1 if press else 0)
    x1, y1 = x0 + w - 1, y0 + h - 1
    if not press:  # 2-px dark base under the button = it looks pressable
        d.rectangle((x0 + 1, y1 + 1, x1 - 1, y1 + 2), fill=INK)
    d.rectangle((x0 + 2, y0, x1 - 2, y1), fill=edge)
    d.rectangle((x0, y0 + 2, x1, y1 - 2), fill=edge)
    d.rectangle((x0 + 1, y0 + 1, x1 - 1, y1 - 1), fill=edge)
    d.rectangle((x0 + 2, y0 + 1, x1 - 2, y1 - 1), fill=fill)
    d.rectangle((x0 + 1, y0 + 2, x1 - 1, y1 - 2), fill=fill)
    d.line((x0 + 3, y0 + 2, x1 - 3, y0 + 2), fill=tuple(min(255, c + 40) for c in fill))  # top shine
    return x0, y0 + (0 if press else 0)


def _plane(d, x, y, col=CREAM):
    rows = ["K.........", "KKK.......", "KCCKK.....", "KCCCCKK...", "KCCCCCCKK.", "KCCCCKK...",
            "KCKKK.....", "KK........"]
    for j, r in enumerate(rows):
        for i, c in enumerate(r):
            if c != ".": d.point((x + i, y + j), fill=INK if c == "K" else col)


def _heart(d, x, y, col):
    rows = [".KK.KK.", "KCCKCCK", "KCCCCCK", ".KCCCK.", "..KCK..", "...K..."]
    for j, r in enumerate(rows):
        for i, c in enumerate(r):
            if c != ".": d.point((x + i, y + j), fill=INK if c == "K" else col)


def _hand(d, tipx, tipy):
    for j, r in enumerate(HAND):
        for i, c in enumerate(r):
            if c == ".": continue
            d.point((tipx - 3 + i, tipy + j),
                    fill={"K": INK, "S": SKIN, "D": SKD, "N": NV}[c])


def _pop(lt):
    """pixel pop-in: 2 frames small, then full size (no smooth tween)"""
    return 0 if lt < 0 else (1 if lt < 0.08 else 2)


def _tap(lt, at):
    """hand path: comes in from lower right, taps at time `at`, leaves"""
    a = lt - (at - 0.45)
    if a < 0 or lt > at + 0.55: return None, False
    if a < 0.35:   # approach
        k = a / 0.35; return (int(26 * (1 - k)), int(30 * (1 - k))), False
    if a < 0.6: return (0, 0), True    # pressing
    return (int((a - 0.6) * 60), int((a - 0.6) * 70)), False


def _button(img, d, lt, w, label, fill, icon, tap_at, after=None, cx=108, cy=CY, size=15):
    st = _pop(lt)
    if st == 0: return
    off, press = _tap(lt, tap_at)
    done = lt >= tap_at
    lab, f, ic = (after if (done and after) else (label, fill, icon))
    if st == 1:
        _pill(d, cx, cy, w // 2, 10, f); return
    _pill(d, cx, cy, w, 26, f, press=press)
    dy = 1 if press else 0
    tw = _text_mask(lab, size).width
    iw = 11 if ic else 0
    x = cx - (tw + iw + 3) // 2
    if ic: ic(d, x, cy - 4 + dy)
    _text(img, lab, x + iw + 3 + tw // 2, cy + dy, size, CREAM)
    if off is not None:
        _hand(d, cx + w // 2 - 8 + off[0], cy + 2 + off[1] + dy)


def draw(img, kind, lt, dur):
    if lt < 0 or lt > dur: return
    d = ImageDraw.Draw(img)
    if kind == "share":
        tap = 1.1
        fly = lt - tap
        if fly > 0.15:  # plane flies up-right off the button after the tap
            _plane(d, 100 + int(fly * 90), CY - 6 - int(fly * 120))
        _button(img, d, lt, 124, "ส่งให้เพื่อน", OR, _plane, tap,
                after=("ส่งให้เพื่อน", ORD, None) if fly > 0.15 else None)
    elif kind == "follow":
        _button(img, d, lt, 112, "+ ติดตาม", BL, None, 0.8,
                after=("ติดตามแล้ว", ORD, None))
    elif kind == "like":
        _button(img, d, lt, 96, "ถูกใจ", BL, lambda d, x, y: _heart(d, x + 2, y + 1, IV), 0.8,
                after=("ถูกใจ", RED, lambda d, x, y: _heart(d, x + 2, y + 1, CREAM)))
    elif kind == "trio":
        specs = [(38, 66, "ถูกใจ", lambda d, x, y: _heart(d, x + 2, y + 1, IV), RED, 0.7),
                 (108, 66, "แชร์", _plane, OR, 1.3),
                 (178, 66, "ติดตาม", None, ORD, 1.9)]
        for cx, w, lab, ic, col, t in specs:
            _button(img, d, lt, w, lab, BL, ic, t, after=(lab, col, ic), cx=cx, size=13)


def clicks(kind, start):
    t = {"share": [1.1], "follow": [0.8], "like": [0.8], "trio": [0.7, 1.3, 1.9]}[kind]
    return [start + x for x in t]
