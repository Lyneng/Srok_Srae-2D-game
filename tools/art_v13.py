"""v0.13 NATIVE 32px art: the modular player parts (32x48), villagers and NPCs, tool and accessory icons (32x32)
and terrain tiles (32x32), all drawn at 32px instead of upscaled from 16px.
Parts are grey and get tinted at runtime like before. blob() gives every shape a lit top-left rim, a dark
bottom-right rim and an outline, so parts look shaded and hand-made."""
import math, random
from PIL import Image, ImageDraw, ImageChops, ImageFilter
import art as _A

W32, H32 = 32, 48
CB, CS, CD, CO, HI = (250, 250, 250), (212, 212, 212), (170, 170, 170), (78, 78, 78), (255, 255, 255)
EYE = (40, 28, 30); BLUSH = (238, 150, 140); MOUTH = (150, 80, 70)
SHOE = (96, 62, 44); SHOE_L = (140, 96, 66); SHOE_D = (60, 38, 28)
KRAMA = (204, 52, 58); WHITE = (250, 250, 246)
CONE = (230, 202, 128); CONE_D = (190, 156, 88); CONE_L = (248, 228, 168)
GOLD = (246, 200, 70); GOLD_L = (255, 238, 150); GOLD_D = (190, 136, 40)
OUTC = (62, 44, 38)


def _canvas(w=W32, h=H32):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def blob(im, fn, main=CB, dark=CS, deep=CD, light=HI, outline=CO, rim=2):
    """Paint the shape fn(draw) draws (fill=255) onto im with cel shading and an outline."""
    m = Image.new("L", im.size, 0)
    fn(ImageDraw.Draw(m))
    m = m.point(lambda v: 255 if v > 127 else 0)
    shift = lambda dx, dy: ImageChops.offset(m, dx, dy)
    dil = m.filter(ImageFilter.MaxFilter(3))
    edge = ImageChops.subtract(dil, m)
    d_ = ImageChops.subtract(m, shift(-rim, -rim))
    dd = ImageChops.subtract(m, shift(-1, -1))
    lt = ImageChops.subtract(m, shift(rim, rim))
    for mask, col in ((m, main), (d_, dark), (dd, deep), (lt, light), (edge, outline)):
        if col is None: continue
        im.paste(Image.new("RGBA", im.size, col + (255,)), (0, 0), mask)
    return im


def flat(im, fn, col, outline=None):
    """a flat-coloured shape (optional outline)"""
    m = Image.new("L", im.size, 0); fn(ImageDraw.Draw(m)); m = m.point(lambda v: 255 if v > 127 else 0)
    if outline:
        edge = ImageChops.subtract(m.filter(ImageFilter.MaxFilter(3)), m)
        im.paste(Image.new("RGBA", im.size, outline + (255,)), (0, 0), edge)
    im.paste(Image.new("RGBA", im.size, col + (255,)), (0, 0), m)
    return im


def _geo(direction, frame):
    step = (0, 1, 0, -1)[frame]
    b = 2 if frame in (1, 3) else 0
    return step, b


def _leg_boxes(direction, step):
    """[(x, lift)] for the two legs."""
    if direction == "side":
        return [(11 + 3 * step, 2 if step == 1 else 0), (17 - 3 * step, 2 if step == -1 else 0)]
    return [(10, 2 if step == 1 else 0), (17, 2 if step == -1 else 0)]


def _arm_boxes(direction, step, b):
    """[(x, y, w, h)]"""
    if direction == "side":
        return [(14 - 4 * step, 24 + b, 4, 11)]
    return [(4, 24 + b + 2 * max(0, step), 4, 11), (24, 24 + b + 2 * max(0, -step), 4, 11)]


# ------------------------------------------------------------------ the parts
def part(layer, style, direction, frame):
    im = _canvas()
    step, b = _geo(direction, frame)
    d = ImageDraw.Draw(im)
    if layer == "shadow":
        d.ellipse([6, 43, 25, 47], fill=(0, 0, 0, 72)); d.ellipse([10, 44, 21, 47], fill=(0, 0, 0, 40))
    elif layer == "legs":
        for (x, lift) in _leg_boxes(direction, step):
            blob(im, lambda m, x=x, lift=lift: m.rounded_rectangle([x, 33, x + 4, 42 - lift], 2, fill=255))
    elif layer == "pants":
        y0 = 32 + b
        if style == 3:   # sampot wrap skirt
            def sk(m):
                if direction == "side": m.polygon([(10, y0), (21, y0), (24, 42), (8, 42)], fill=255)
                else: m.polygon([(8, y0), (23, y0), (26, 42), (5, 42)], fill=255)
            blob(im, sk)
            d.line([8, y0 + 1, 23, y0 + 1], fill=CD)
            if direction != "side":
                d.line([15, y0 + 3, 17, 41], fill=CD); d.line([20, y0 + 3, 23, 41], fill=CS)
        else:
            def waist(m):
                if direction == "side": m.rounded_rectangle([10, y0, 21, y0 + 5], 2, fill=255)
                else: m.rounded_rectangle([8, y0, 23, y0 + 5], 2, fill=255)
            blob(im, waist)
            for (x, lift) in _leg_boxes(direction, step):
                bot = (42 - lift) if style == 1 else 38
                blob(im, lambda m, x=x, bot=bot: m.rounded_rectangle([x - 1, y0 + 3, x + 5, bot], 2, fill=255))
                if style == 2: d.line([x, bot - 1, x + 4, bot - 1], fill=CD)
            d.line([9, y0 + 1, 22, y0 + 1], fill=CD)
    elif layer == "boots":
        for (x, lift) in _leg_boxes(direction, step):
            yb = 42 - lift
            fx = 2 if direction == "side" else 0
            if style == 1:
                blob(im, lambda m, x=x, yb=yb, fx=fx: m.rounded_rectangle([x - 1, yb - 4, x + 5 + fx, yb + 2], 2, fill=255),
                     main=SHOE, dark=SHOE_D, deep=SHOE_D, light=SHOE_L, outline=OUTC)
            else:
                blob(im, lambda m, x=x, yb=yb, fx=fx: m.rounded_rectangle([x - 1, yb, x + 5 + fx, yb + 2], 1, fill=255),
                     main=SHOE_L, dark=SHOE, deep=SHOE_D, light=SHOE_L, outline=OUTC)
                d.line([x + 1, yb - 1, x + 3, yb], fill=SHOE)
    elif layer == "torso":
        def body(m):
            if direction == "side": m.rounded_rectangle([10, 22 + b, 21, 36 + b], 3, fill=255)
            else: m.rounded_rectangle([8, 22 + b, 23, 36 + b], 3, fill=255)
        blob(im, body)
        x0, x1 = (11, 20) if direction == "side" else (9, 22)
        d.line([x0, 35 + b, x1, 35 + b], fill=CD)
        if direction == "down": d.line([11, 25 + b, 13, 25 + b], fill=HI)
        if style == 2 and direction == "down":      # collar shirt
            d.polygon([(12, 22 + b), (16, 27 + b), (20, 22 + b)], fill=CS, outline=CD)
            d.line([16, 28 + b, 16, 35 + b], fill=CD)
            for y in (30, 33): d.point((17, y + b), fill=CD); d.point((18, y + b), fill=CD)
        elif style == 2:
            d.line([x0, 23 + b, x1, 23 + b], fill=HI)
        if style == 3:
            for y in (27, 31): d.line([x0, y + b, x1, y + b], fill=CD)
    elif layer == "arms":
        for (x, y, w, h) in _arm_boxes(direction, step, b):
            blob(im, lambda m, x=x, y=y, w=w, h=h: m.rounded_rectangle([x, y, x + w, y + h], 2, fill=255))
            d.ellipse([x, y + h - 3, x + w, y + h + 1], fill=CB)   # hand
    elif layer == "sleeves":
        rows = 9 if style == 4 else 4
        for (x, y, w, h) in _arm_boxes(direction, step, b):
            blob(im, lambda m, x=x, y=y, w=w, rows=rows: m.rounded_rectangle([x - 1, y - 1, x + w + 1, y + rows], 2, fill=255))
            d.line([x - 1, y + rows - 1, x + w + 1, y + rows - 1], fill=CD)
    elif layer == "head":
        shape = style
        x0, x1, r = {1: (7, 24, 8), 2: (8, 23, 8), 3: (7, 24, 5)}[shape]
        def head(m):
            m.rounded_rectangle([x0, 4 + b, x1, 21 + b], r, fill=255)
            m.rectangle([13, 19 + b, 18, 24 + b], fill=255)                     # neck
            if direction == "side": m.ellipse([x1 - 1, 13 + b, x1 + 2, 17 + b], fill=255)   # nose
            if direction != "side":
                m.ellipse([x0 - 3, 11 + b, x0 + 1, 16 + b], fill=255); m.ellipse([x1 - 1, 11 + b, x1 + 3, 16 + b], fill=255)   # ears
            else:
                m.ellipse([10, 11 + b, 14, 16 + b], fill=255)
        blob(im, head)
        if direction == "side": d.line([12, 12 + b, 12, 14 + b], fill=CD)
    elif layer == "eyes":
        if direction == "down":
            for ex in (11, 19):
                if style == 1: d.ellipse([ex, 12 + b, ex + 2, 16 + b], fill=EYE)
                elif style == 2:
                    d.ellipse([ex - 1, 11 + b, ex + 3, 16 + b], fill=EYE); d.rectangle([ex, 12 + b, ex + 1, 13 + b], fill=HI)
                else:
                    d.line([ex - 1, 15 + b, ex + 1, 12 + b], fill=EYE, width=1); d.line([ex + 1, 12 + b, ex + 3, 15 + b], fill=EYE)
            d.ellipse([8, 16 + b, 11, 18 + b], fill=BLUSH + (200,)); d.ellipse([20, 16 + b, 23, 18 + b], fill=BLUSH + (200,))
            d.line([14, 18 + b, 17, 18 + b], fill=MOUTH)
        elif direction == "side":
            ex = 19
            if style == 1: d.ellipse([ex, 12 + b, ex + 2, 16 + b], fill=EYE)
            elif style == 2: d.ellipse([ex - 1, 11 + b, ex + 3, 16 + b], fill=EYE); d.rectangle([ex, 12 + b, ex + 1, 13 + b], fill=HI)
            else: d.line([ex - 1, 15 + b, ex + 1, 12 + b], fill=EYE); d.line([ex + 1, 12 + b, ex + 3, 15 + b], fill=EYE)
            d.ellipse([18, 16 + b, 21, 18 + b], fill=BLUSH + (200,)); d.line([21, 18 + b, 23, 18 + b], fill=MOUTH)
    elif layer == "hair": _hair(im, style, direction, b)
    elif layer == "acc": _acc(im, style, direction, b)
    elif layer == "hat": _hat(im, style, direction, b)
    return im


def _hair(im, style, direction, b):
    d = ImageDraw.Draw(im)
    if direction == "down":
        def cap(m):
            m.rounded_rectangle([5, 1 + b, 26, 8 + b], 6, fill=255)
            m.rectangle([5, 6 + b, 8, 14 + b], fill=255); m.rectangle([23, 6 + b, 26, 14 + b], fill=255)
            for x in (9, 14, 17, 21): m.rectangle([x, 7 + b, x + 2, 9 + b], fill=255)     # fringe
            if style == 2:
                for x in (6, 12, 18): m.polygon([(x, 4 + b), (x + 3, -1 + b), (x + 7, 4 + b)], fill=255)
            if style == 3:
                m.rectangle([4, 8 + b, 8, 30 + b], fill=255); m.rectangle([23, 8 + b, 27, 30 + b], fill=255)
            if style == 4: m.ellipse([11, -3 + b, 20, 5 + b], fill=255)
            if style == 5: m.rectangle([26, 10 + b, 29, 22 + b], fill=255)
        blob(im, cap)
        d.rectangle([9, 3 + b, 14, 4 + b], fill=HI)
        d.line([17, 6 + b, 17, 10 + b], fill=CS)
    elif direction == "side":
        def cap(m):
            m.rounded_rectangle([5, 1 + b, 24, 8 + b], 6, fill=255)
            m.rectangle([5, 6 + b, 13, 19 + b], fill=255)
            m.rectangle([20, 7 + b, 24, 9 + b], fill=255)
            if style == 2:
                for x in (6, 12, 18): m.polygon([(x, 4 + b), (x + 3, -1 + b), (x + 7, 4 + b)], fill=255)
            if style == 3: m.rectangle([3, 8 + b, 13, 30 + b], fill=255)
            if style == 4: m.ellipse([3, -2 + b, 12, 7 + b], fill=255)
            if style == 5: m.rectangle([0, 10 + b, 5, 22 + b], fill=255)
        blob(im, cap)
        d.rectangle([11, 3 + b, 16, 4 + b], fill=HI)
    else:
        def cap(m):
            m.rounded_rectangle([5, 1 + b, 26, 21 + b], 8, fill=255)
            if style == 2:
                for x in (6, 12, 18): m.polygon([(x, 4 + b), (x + 3, -1 + b), (x + 7, 4 + b)], fill=255)
            if style == 3: m.rounded_rectangle([4, 8 + b, 27, 31 + b], 4, fill=255)
            if style == 4: m.ellipse([11, -3 + b, 20, 5 + b], fill=255)
            if style == 5: m.rectangle([14, 20 + b, 17, 32 + b], fill=255)
        blob(im, cap)
        d.rectangle([9, 3 + b, 15, 4 + b], fill=HI)
        for x in (12, 19): d.line([x, 7 + b, x, 18 + b], fill=CS)


def _hat(im, style, direction, b):
    d = ImageDraw.Draw(im)
    if style == 1:   # conical straw hat (doun)
        def cone(m):
            m.polygon([(16, 0 + b), (1, 11 + b), (31, 11 + b)], fill=255); m.ellipse([0, 8 + b, 31, 14 + b], fill=255)
        blob(im, cone, main=CONE, dark=CONE_D, deep=CONE_D, light=CONE_L, outline=(120, 90, 50))
        for i in range(5): d.line([16, 1 + b, 4 + i * 6, 12 + b], fill=CONE_D)
        d.line([2, 11 + b, 29, 11 + b], fill=CONE_D)
    elif style == 2:   # krama head wrap
        def band(m): m.rounded_rectangle([5, 2 + b, 26, 10 + b], 4, fill=255)
        blob(im, band, main=KRAMA, dark=(160, 34, 40), deep=(130, 24, 30), light=KRAMA, outline=(90, 20, 24))
        for yy in range(3, 10, 2):
            for xx in range(6 + (yy // 2) % 2 * 2, 26, 4): d.rectangle([xx, yy + b, xx + 1, yy + b + 1], fill=WHITE)
        if direction == "down": d.polygon([(23, 9 + b), (28, 14 + b), (25, 16 + b), (22, 11 + b)], fill=KRAMA, outline=(90, 20, 24))
        elif direction == "side": d.polygon([(6, 9 + b), (1, 14 + b), (4, 16 + b), (7, 11 + b)], fill=KRAMA, outline=(90, 20, 24))
        else: d.rectangle([14, 10 + b, 17, 16 + b], fill=KRAMA, outline=(90, 20, 24))
    else:   # frangipani flower
        fx = 23 if direction != "up" else 8
        if direction == "side": fx = 14
        for ang in range(5):
            a = ang * math.tau / 5 - 1.2
            cx, cy = fx + math.cos(a) * 3, 6 + b + math.sin(a) * 3
            d.ellipse([cx - 2.2, cy - 2.2, cx + 2.2, cy + 2.2], fill=(252, 246, 232), outline=(214, 190, 190))
        d.ellipse([fx - 1.5, 4.5 + b, fx + 1.5, 7.5 + b], fill=(255, 208, 80))
        d.polygon([(fx + 3, 8 + b), (fx + 8, 9 + b), (fx + 4, 11 + b)], fill=(96, 164, 84))


def _acc(im, style, direction, b):
    d = ImageDraw.Draw(im)
    SH, SHL = (40, 36, 48), (120, 160, 200)
    BASK, BASK_D, BASK_L, STRAP = (214, 176, 104), (164, 126, 66), (236, 206, 140), (122, 82, 46)
    JAS, JAS_D = (252, 250, 240), (222, 214, 196)
    if style == 1:       # sunglasses
        if direction == "down":
            for x0 in (8, 17):
                d.rounded_rectangle([x0, 11 + b, x0 + 6, 16 + b], 2, fill=SH); d.line([x0 + 1, 12 + b, x0 + 3, 12 + b], fill=SHL)
            d.line([14, 12 + b, 17, 12 + b], fill=SH); d.line([5, 12 + b, 8, 12 + b], fill=SH); d.line([24, 12 + b, 27, 12 + b], fill=SH)
        elif direction == "side":
            d.rounded_rectangle([17, 11 + b, 24, 16 + b], 2, fill=SH); d.line([18, 12 + b, 20, 12 + b], fill=SHL)
            d.line([10, 12 + b, 17, 12 + b], fill=SH)
        else:
            d.line([5, 12 + b, 8, 12 + b], fill=SH); d.line([24, 12 + b, 27, 12 + b], fill=SH)
    elif style == 2:     # gold necklace
        if direction == "down":
            d.arc([9, 17 + b, 22, 30 + b], 20, 160, fill=GOLD_D, width=2); d.arc([9, 16 + b, 22, 29 + b], 20, 160, fill=GOLD, width=1)
            d.polygon([(14, 27 + b), (18, 27 + b), (19, 30 + b), (16, 33 + b), (13, 30 + b)], fill=GOLD, outline=GOLD_D)
            d.point((15, 29 + b), fill=GOLD_L)
        elif direction == "side":
            d.arc([14, 18 + b, 24, 30 + b], 280, 100, fill=GOLD_D, width=2); d.ellipse([21, 28 + b, 24, 32 + b], fill=GOLD, outline=GOLD_D)
        else: d.line([11, 22 + b, 20, 22 + b], fill=GOLD_D, width=2)
    elif style == 3:     # krama scarf
        x0, x1 = (11, 20) if direction == "side" else (8, 23)
        blob(im, lambda m: m.rounded_rectangle([x0, 20 + b, x1, 25 + b], 2, fill=255), main=KRAMA, dark=(160, 34, 40), deep=(130, 24, 30), light=KRAMA, outline=(90, 20, 24))
        for xx in range(x0 + 1, x1, 4): d.rectangle([xx, 21 + b, xx + 1, 22 + b], fill=WHITE); d.rectangle([xx + 2, 23 + b, xx + 3, 24 + b], fill=WHITE)
        tx = {"down": 19, "side": 11, "up": 14}[direction]
        for k, yy in enumerate(range(26 + b, 33 + b, 2)):
            d.rectangle([tx, yy, tx + 3, yy + 1], fill=KRAMA if k % 2 else WHITE)
        d.rectangle([tx, 33 + b, tx + 3, 34 + b], fill=(90, 20, 24))
    elif style == 4:     # jasmine garland
        pts = {"down": [(8, 19), (9, 23), (11, 26), (14, 28), (18, 28), (21, 26), (23, 23), (24, 19)],
               "side": [(12, 20), (14, 24), (17, 27), (20, 25), (21, 21)],
               "up": [(9, 21), (12, 22), (15, 22), (19, 22), (22, 21)]}[direction]
        for i, (x, y) in enumerate(pts):
            d.ellipse([x - 2, y + b - 2, x + 2, y + b + 2], fill=JAS if i % 2 == 0 else JAS_D, outline=(200, 190, 170))
            d.point((x, y + b), fill=(255, 214, 90))
        if direction == "down": d.ellipse([14, 29 + b, 18, 33 + b], fill=(240, 90, 110), outline=(170, 50, 70))
    elif style == 5:     # bamboo backpack
        if direction == "down":
            for x in (7, 23): d.line([x, 22 + b, x, 33 + b], fill=STRAP, width=2)
        elif direction == "side":
            blob(im, lambda m: m.polygon([(2, 21 + b), (11, 21 + b), (11, 36 + b), (4, 36 + b)], fill=255), main=BASK, dark=BASK_D, deep=BASK_D, light=BASK_L, outline=(110, 80, 40))
            for y in (25, 29, 33): d.line([3, y + b, 10, y + b], fill=BASK_D)
            d.line([12, 23 + b, 13, 31 + b], fill=STRAP, width=2)
        else:
            blob(im, lambda m: m.polygon([(6, 19 + b), (25, 19 + b), (27, 39 + b), (4, 39 + b)], fill=255), main=BASK, dark=BASK_D, deep=BASK_D, light=BASK_L, outline=(110, 80, 40))
            for y in range(24, 38, 4): d.line([6, y + b, 25, y + b], fill=BASK_D)
            for x in (10, 16, 21): d.line([x, 20 + b, x, 38 + b], fill=BASK_L)
            d.rounded_rectangle([5, 18 + b, 26, 22 + b], 1, fill=BASK_L, outline=(110, 80, 40))
    return im


PARTS = ["shadow", "legs", "pants", "boots", "torso", "arms", "sleeves", "head", "eyes", "hair", "acc", "hat"]
NATIVE_LAYERS = set(PARTS)

_prev_player_layer = _A.player_layer


def player_layer32(layer, style, direction, frame):
    return part(layer, style, direction, frame)


# ------------------------------------------------------------------ NPCs and villagers (composed from the parts)
class _D2:
    """Draw proxy that doubles 16px-art coordinates, so the old per-NPC decorations can be reused at 32px."""
    def __init__(self, im): self.d = ImageDraw.Draw(im)
    def _p(self, c):
        flat = list(c) if not isinstance(c[0], (tuple, list)) else [v for p in c for v in p]
        return [v * 2 for v in flat]
    def point(self, xy, fill=None): x, y = xy; self.d.rectangle([x * 2, y * 2, x * 2 + 1, y * 2 + 1], fill=fill)
    def line(self, xy, fill=None, width=1):
        c = self._p(xy)
        self.d.line([c[0], c[1], c[2], c[3]], fill=fill, width=2)
        self.d.line([c[0] + 1, c[1] + 1, c[2] + 1, c[3] + 1], fill=fill, width=1)
    def rectangle(self, box, fill=None, outline=None):
        x0, y0, x1, y1 = box; self.d.rectangle([x0 * 2, y0 * 2, x1 * 2 + 1, y1 * 2 + 1], fill=fill, outline=outline)
    def polygon(self, pts, fill=None, outline=None): self.d.polygon([tuple(p) for p in zip(*[iter(self._p(pts))] * 2)], fill=fill, outline=outline)


def _r(d, x, y, w, h, c): d.rectangle([x, y, x + w - 1, y + h - 1], fill=c)


def _decorate(nid, direction, im, skin):
    d = _D2(im)
    GRY = (150, 150, 150); GOLDC = (246, 200, 70)
    if nid == "chief":
        for x in range(4, 12): d.point((x, 12 if True else 12), fill=KRAMA if x % 2 else WHITE)
        if direction == "down": d.line([6, 9, 9, 9], fill=GRY)
    elif nid == "achar":
        d.line([4, 12, 11, 17], fill=(220, 220, 214))
        if direction != "up": d.point((5, 7), fill=(90, 90, 90)); d.point((10, 7), fill=(90, 90, 90))
    elif nid == "grandma":
        for x in range(4, 12): d.point((x, 12), fill=KRAMA if x % 2 else WHITE)
    elif nid in ("vendor_f", "vendor_m", "srey", "vuth"):
        d.rectangle([5, 13, 10, 17], fill=(250, 250, 246))
    elif nid == "meas" and direction != "up":
        d.point((5, 13), fill=GOLDC); d.point((10, 13), fill=GOLDC)
    elif nid == "grandpa":
        if direction == "down":
            d.line([6, 9, 9, 9], fill=WHITE); d.point((5, 10), fill=(226, 222, 214)); d.point((10, 10), fill=(226, 222, 214))
            d.rectangle([4, 7, 6, 7], fill=(70, 70, 70)); d.rectangle([9, 7, 11, 7], fill=(70, 70, 70))
            d.point((5, 7), fill=(170, 200, 220)); d.point((10, 7), fill=(170, 200, 220))
        if direction == "side": d.line([10, 7, 12, 7], fill=(70, 70, 70)); d.point((12, 9), fill=WHITE)
        d.line([14, 13, 14, 22], fill=(120, 84, 52)); d.line([13, 13, 14, 13], fill=(166, 120, 72))
        for x in range(4, 12): d.point((x, 12), fill=KRAMA if x % 2 else WHITE)
    elif nid == "monk":
        if direction != "up": d.line([5, 3, 10, 3], fill=tuple(int(c * 0.86) for c in skin))
        d.polygon([(4, 12), (11, 17), (11, 12)], fill=(204, 102, 30)); d.line([4, 12, 11, 17], fill=(160, 74, 20))
    elif nid == "yeay_sok":
        if direction != "up": d.point((3, 9), fill=GOLDC); d.point((12, 9), fill=GOLDC)
        for x in range(4, 12): d.point((x, 12), fill=KRAMA if x % 2 else WHITE)
    elif nid == "pou_rith" and direction == "down":
        for x in (5, 7, 8, 10): d.point((x, 10), fill=tuple(int(c * 0.78) for c in skin))
    return im


def npc_frame32(nid, direction, frame=0):
    skin, hs, hairc, ss, shirtc, ps, pantc, hat = _A.NPC_LOOKS[nid]
    kids = nid in ("kid_boy", "kid_girl", "kid_small")
    body = _canvas()
    t = _A._tint
    def L(layer, st): return part(layer, st, direction, frame)
    body.alpha_composite(t(L("legs", 1), skin))
    body.alpha_composite(t(L("pants", ps), pantc))
    body.alpha_composite(L("boots", 1))
    body.alpha_composite(t(L("torso", ss), shirtc))
    body.alpha_composite(t(L("arms", 1), skin))
    body.alpha_composite(t(L("sleeves", ss), shirtc))
    body.alpha_composite(t(L("head", 1), skin))
    body.alpha_composite(L("eyes", 1))
    if hs: body.alpha_composite(t(L("hair", hs), hairc))
    if hat: body.alpha_composite(L("hat", hat))
    _decorate(nid, direction, body, skin)
    im = _canvas()
    im.alpha_composite(L("shadow", 1))
    if kids:
        sm = body.resize((26, 38), Image.NEAREST)
        im.alpha_composite(sm, (3, 10))
    else:
        im.alpha_composite(body)
    return im


# ------------------------------------------------------------------ 32x32 icons
IRON = ((240, 244, 248), (190, 196, 208), (126, 134, 152))
COPR = ((254, 206, 154), (226, 142, 80), (160, 86, 46))
WD = ((226, 172, 108), (178, 118, 66), (120, 76, 42))
BAMB = ((210, 226, 126), (158, 188, 84), (102, 132, 52))
CAN_BLUE = ((156, 210, 226), (90, 152, 182), (52, 100, 132))
OUT32 = (62, 44, 38)


def _sh(im, fn, pal):
    """3-tone shaded shape with an outline: pal = (light, mid, dark)"""
    return blob(im, fn, main=pal[1], dark=pal[2], deep=pal[2], light=pal[0], outline=OUT32, rim=2)


def _handle32(im, x0, y0, n, band=None, pal=WD):
    """diagonal handle from (x0,y0) going up-right, 4px wide"""
    def h(m): m.line([x0, y0, x0 + n * 2, y0 - n * 2], fill=255, width=4)
    _sh(im, h, pal)
    d = ImageDraw.Draw(im)
    if band is not None:
        for k in range(3):
            bx, by = x0 + (band + k) * 2, y0 - (band + k) * 2
            d.line([bx - 2, by + 2, bx + 2, by - 2], fill=KRAMA if k != 1 else WHITE, width=3)


def tool32(name):
    im = _canvas(32, 32); d = ImageDraw.Draw(im)
    copper = name.startswith("copper_")
    base = name.replace("copper_", "")
    m = COPR if copper else IRON
    if base == "hoe":
        _handle32(im, 5, 27, 12, band=7)
        _sh(im, lambda s: s.rectangle([19, 5, 24, 11], fill=255), m)
        _sh(im, lambda s: s.polygon([(22, 4), (29, 4), (29, 19), (25, 23), (22, 21)], fill=255), m)
        d.line([24, 6, 24, 18], fill=m[0], width=1)
    elif base in ("watering_can", "can"):
        paint = COPR if copper else CAN_BLUE
        _sh(im, lambda s: [s.arc([5, 6, 19, 22], 180, 360, fill=255, width=3), s.line([6, 14, 6, 17], fill=255, width=3), s.line([18, 14, 18, 17], fill=255, width=3)], paint)
        _sh(im, lambda s: s.rounded_rectangle([3, 13, 21, 28], 4, fill=255), paint)
        d.line([4, 19, 20, 19], fill=m[1], width=2); d.line([4, 22, 20, 22], fill=m[2])
        d.ellipse([10, 15, 13, 18], fill=WHITE); d.point((11, 16), fill=(255, 214, 90))
        _sh(im, lambda s: s.line([21, 24, 29, 12], fill=255, width=3), m)
        _sh(im, lambda s: s.polygon([(26, 6), (31, 8), (30, 14), (25, 12)], fill=255), m)
    elif base == "axe":
        _handle32(im, 5, 28, 12, band=6)
        _sh(im, lambda s: s.polygon([(15, 9), (21, 2), (28, 3), (30, 11), (24, 18), (19, 16)], fill=255), m)
        d.line([21, 4, 16, 10], fill=m[0], width=2); d.line([28, 5, 29, 10], fill=m[0], width=1)
        _sh(im, lambda s: s.rectangle([17, 9, 21, 13], fill=255), IRON if not copper else COPR)
    elif base == "pickaxe":
        _handle32(im, 5, 28, 10, band=5)
        def head(s):
            s.polygon([(2, 8), (7, 4), (14, 3), (20, 7), (26, 14), (29, 22), (25, 21), (20, 14), (14, 10), (8, 10)], fill=255)
        _sh(im, head, m)
        d.line([8, 6, 15, 5], fill=m[0], width=1)
        _sh(im, lambda s: s.rectangle([16, 9, 21, 14], fill=255), m)
    elif base == "knife":
        _handle32(im, 4, 27, 6, pal=WD)
        d.ellipse([7, 21, 9, 23], fill=GOLD); d.ellipse([10, 18, 12, 20], fill=GOLD)
        _sh(im, lambda s: s.rectangle([12, 14, 15, 20], fill=255), (IRON[2], IRON[2], IRON[2]))
        _sh(im, lambda s: s.polygon([(14, 16), (26, 4), (30, 2), (29, 9), (17, 21)], fill=255), IRON)
        d.line([17, 15, 26, 6], fill=(255, 255, 255), width=1)
    elif base == "sickle":
        _handle32(im, 4, 28, 7, band=2)
        def blade(s): s.arc([8, 2, 30, 24], 160, 385, fill=255, width=5)
        _sh(im, blade, IRON)
        d.arc([9, 3, 29, 23], 200, 290, fill=(255, 255, 255), width=1)
        _sh(im, lambda s: s.rectangle([10, 17, 14, 21], fill=255), IRON)
    elif base in ("bamboo_rod", "rod"):
        body = BAMB if name == "bamboo_rod" else WD
        _sh(im, lambda s: s.line([3, 28, 27, 4], fill=255, width=3), body)
        for k in range(4):
            x = 8 + k * 5; d.line([x - 1, 28 - (x - 3) - 1, x + 1, 28 - (x - 3) + 1], fill=body[2], width=1)
        for k in range(3):
            d.line([4 + k * 2, 27 - k * 2, 6 + k * 2, 25 - k * 2], fill=KRAMA, width=2)
        _sh(im, lambda s: s.ellipse([8, 17, 15, 24], fill=255), IRON)
        d.ellipse([10, 19, 13, 22], fill=IRON[2])
        d.line([27, 4, 27, 20], fill=(238, 238, 242))
        _sh(im, lambda s: s.ellipse([24, 20, 30, 27], fill=255), ((255, 255, 255), (240, 60, 60), (170, 30, 30)))
        d.rectangle([25, 22, 29, 23], fill=WHITE)
    return im


ACC32 = {}


def acc_icon32(name):
    im = _canvas(32, 32); d = ImageDraw.Draw(im)
    SH, SHL = (40, 36, 48), (120, 160, 200)
    if name == "sunglasses":
        for x0 in (3, 17):
            _sh(im, lambda s, x0=x0: s.rounded_rectangle([x0, 10, x0 + 11, 21], 4, fill=255), ((90, 96, 116), SH, (20, 18, 26)))
            d.line([x0 + 2, 12, x0 + 6, 12], fill=SHL, width=2)
        d.line([14, 12, 17, 12], fill=OUT32, width=2)
    elif name == "necklace":
        d.arc([4, 2, 27, 25], 20, 160, fill=OUT32, width=5); d.arc([5, 3, 26, 24], 20, 160, fill=GOLD, width=3)
        _sh(im, lambda s: s.polygon([(16, 20), (21, 20), (23, 24), (16, 30), (9, 24), (11, 20)], fill=255), (GOLD_L, GOLD, GOLD_D))
        d.rectangle([14, 22, 17, 24], fill=GOLD_L)
    elif name == "scarf":
        _sh(im, lambda s: s.rounded_rectangle([3, 7, 28, 15], 3, fill=255), ((230, 90, 96), KRAMA, (150, 30, 36)))
        _sh(im, lambda s: s.rectangle([19, 14, 25, 29], fill=255), ((230, 90, 96), KRAMA, (150, 30, 36)))
        for xx in range(5, 28, 5): d.rectangle([xx, 9, xx + 2, 11], fill=WHITE)
        for yy in range(17, 28, 4): d.rectangle([20, yy, 24, yy + 1], fill=WHITE)
    elif name == "garland":
        pts = [(5, 6), (4, 12), (7, 18), (12, 22), (18, 22), (23, 18), (26, 12), (27, 6)]
        for i, (x, y) in enumerate(pts):
            d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(252, 250, 240) if i % 2 == 0 else (230, 224, 206), outline=(190, 178, 150))
            d.ellipse([x - 1, y - 1, x + 1, y + 1], fill=(255, 214, 90))
        d.ellipse([13, 24, 19, 30], fill=(240, 90, 110), outline=(170, 50, 70))
    elif name == "backpack":
        BASK = ((236, 206, 140), (214, 176, 104), (164, 126, 66))
        _sh(im, lambda s: s.polygon([(6, 8), (26, 8), (28, 28), (4, 28)], fill=255), BASK)
        for y in range(12, 27, 4): d.line([6, y, 26, y], fill=BASK[2], width=1)
        for x in (10, 16, 22): d.line([x, 9, x, 27], fill=BASK[0], width=1)
        _sh(im, lambda s: s.rounded_rectangle([5, 5, 27, 10], 2, fill=255), BASK)
        d.line([10, 2, 10, 6], fill=(122, 82, 46), width=2); d.line([22, 2, 22, 6], fill=(122, 82, 46), width=2)
    elif name == "hat_straw":
        _sh(im, lambda s: [s.polygon([(16, 3), (3, 20), (29, 20)], fill=255), s.ellipse([2, 17, 29, 25], fill=255)], (CONE_L, CONE, CONE_D))
        for i in range(4): d.line([16, 5, 6 + i * 6, 21], fill=CONE_D)
    elif name == "hat_krama":
        _sh(im, lambda s: s.rounded_rectangle([3, 8, 28, 22], 7, fill=255), ((230, 90, 96), KRAMA, (150, 30, 36)))
        for yy in range(10, 21, 4):
            for xx in range(5 + (yy // 4) % 2 * 3, 28, 6): d.rectangle([xx, yy, xx + 2, yy + 2], fill=WHITE)
        _sh(im, lambda s: s.polygon([(22, 20), (30, 29), (24, 30), (19, 22)], fill=255), ((230, 90, 96), KRAMA, (150, 30, 36)))
    elif name == "hat_flower":
        for ang in range(5):
            a = ang * math.tau / 5 - 1.2
            cx, cy = 16 + math.cos(a) * 7, 15 + math.sin(a) * 7
            d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(252, 246, 232), outline=(214, 190, 190))
        d.ellipse([12, 11, 20, 19], fill=(255, 208, 80), outline=(214, 150, 50))
        d.polygon([(22, 22), (30, 24), (24, 29)], fill=(96, 164, 84), outline=(60, 110, 56))
    return im


# ------------------------------------------------------------------ 32x32 terrain
_cache32 = {}
G32 = [(86, 156, 62), (74, 140, 54), (102, 172, 72), (122, 190, 84), (156, 214, 110), (58, 116, 46)]
FIELD32 = [(112, 150, 66), (98, 136, 58), (126, 162, 76), (140, 176, 84), (160, 192, 100), (80, 112, 48)]
FOREST32 = [(62, 124, 52), (52, 108, 46), (74, 138, 58), (90, 154, 66), (116, 176, 84), (42, 90, 40)]
DIRT32 = [(196, 148, 92), (176, 128, 76), (214, 168, 110), (150, 106, 62)]
SAND32 = [(238, 214, 150), (224, 196, 130), (248, 228, 172), (206, 176, 112)]
STONE32 = [(176, 168, 156), (196, 188, 174), (150, 142, 132), (110, 104, 98)]
WATER32 = [(64, 140, 206), (52, 120, 190), (120, 186, 236), (38, 90, 150), (196, 230, 250), (28, 70, 120)]
BANK32 = [(120, 86, 52), (96, 66, 40), (70, 48, 30)]
WOOD32 = [(176, 126, 74), (152, 106, 60), (204, 154, 96), (100, 68, 40)]


def _h(*a):
    return random.Random(hash(a) & 0xffffffff).randrange(1 << 30)


def _vh(*a):
    import zlib
    return zlib.crc32(repr(a).encode())


def _noise(x, y, s, seed):
    """smooth value noise 0..1 that repeats every 32px, so neighbouring tiles join without seams"""
    per = 32 // s
    xi, yi = x // s, y // s
    fx, fy = (x % s) / s, (y % s) / s
    def v(a, b): return (_vh(seed, a % per, b % per) % 1000) / 1000.0
    fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy)
    return (v(xi, yi) * (1 - fx) + v(xi + 1, yi) * fx) * (1 - fy) + (v(xi, yi + 1) * (1 - fx) + v(xi + 1, yi + 1) * fx) * fy


def _grass32(px, v, pal, tufts=6, flowers=True):
    for y in range(32):
        for x in range(32):
            n = _noise(x, y, 8, ("g", v % 4)) * 0.6 + _noise(x, y, 4, ("g2", v % 3)) * 0.4
            m = _vh("gm", x, y, v) % 31
            c = pal[1] if n < 0.34 else (pal[2] if n > 0.68 else pal[0])
            if m == 0: c = pal[2]
            px[x, y] = c
    r = random.Random(_vh("tuft", v, pal[0]))
    spots = []
    for _ in range(tufts + (1 if v % 3 == 0 else 0)):
        x, y = r.randrange(2, 24), r.randrange(6, 29)
        if any(abs(x - a) < 6 and abs(y - b) < 5 for a, b in spots): continue
        spots.append((x, y))
        for k, (dx, dy) in enumerate(((0, 0), (2, -1), (4, 0), (6, -1))):
            px[x + dx, y + dy] = pal[3]; px[x + dx + 1, y + dy] = pal[3]; px[x + dx, y + dy - 1] = pal[4]; px[x + dx, y + dy + 1] = pal[5]
    if flowers and v in (5, 6):
        spots2 = ((8, 10, (255, 236, 110)), (24, 22, (255, 255, 250))) if v == 5 else ((12, 18, (240, 120, 176)), (26, 8, (240, 120, 176)))
        for (fx, fy, c) in spots2:
            for dx, dy in ((0, -2), (-2, 0), (2, 0), (0, 2), (1, -1), (-1, 1)):
                px[fx + dx, fy + dy] = c; px[fx + dx + 1, fy + dy] = c
            px[fx, fy] = (246, 160, 60); px[fx + 1, fy] = (246, 160, 60); px[fx, fy + 1] = (246, 160, 60)
    if v == 7:
        for (dx, dy, c) in ((0, 0, (196, 192, 186)), (1, 0, (196, 192, 186)), (2, 0, (176, 172, 168)), (0, 1, (176, 172, 168)), (1, 1, (150, 146, 144)), (2, 1, (130, 126, 124))):
            px[20 + dx, 13 + dy] = c


_WAVE32 = [0, 1, 1, 2, 2, 2, 1, 1, 0, 0, -1, -1, -1, 0, 0, 1] * 2


def _ground_mask32(mask, x, y):
    n, e, s, w = mask
    bn = 6 + _WAVE32[x] if not n else -9
    bs = 6 + _WAVE32[(x + 10) % 32] if not s else -9
    bw = 6 + _WAVE32[y] if not w else -9
    be = 6 + _WAVE32[(y + 18) % 32] if not e else -9
    if y < bn or 31 - y < bs or x < bw or 31 - x < be: return False
    for (cx, cy, ok) in ((bw, bn, not n and not w), (31 - be, bn, not n and not e), (bw, 31 - bs, not s and not w), (31 - be, 31 - bs, not s and not e)):
        if ok and abs(x - cx) + abs(y - cy) < 4: return False
    return True


def _shade32(c, f): return tuple(max(0, min(255, int(ch * f))) for ch in c[:3])


def _ground32(px, mask, v, inner, grass=G32):
    _grass32(px, v % 3, grass, tufts=3, flowers=False)
    ins = [[_ground_mask32(mask, x, y) for x in range(32)] for y in range(32)]
    for y in range(32):
        for x in range(32):
            if ins[y][x]: px[x, y] = inner(x, y)
    for y in range(32):
        for x in range(32):
            if ins[y][x]:
                if y > 1 and not ins[y - 1][x]: px[x, y] = _shade32(px[x, y], 0.78)
                elif y > 2 and not ins[y - 2][x]: px[x, y] = _shade32(px[x, y], 0.9)
            else:
                near = any(0 <= x + dx < 32 and 0 <= y + dy < 32 and ins[y + dy][x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                if near: px[x, y] = grass[5] if (y < 31 and ins[y + 1][x]) else grass[3]


def _dirt32(pal, v, kind):
    def f(x, y):
        n = _noise(x, y, 4, (kind, v % 3))
        k = _vh(kind, x, y, v) % 41
        if k == 0: return pal[3]
        if k == 1: return pal[2]
        if n < 0.33: return pal[1]
        if n > 0.72: return pal[2] if k % 3 == 0 else pal[0]
        return pal[0]
    return f


def _stone32(v):
    def f(x, y):
        row = y // 16
        off = 6 if (v + row) % 2 else 22
        bx = (x - off) % 32
        if y % 16 == 15 or bx == 0 or bx == 31: return STONE32[3]
        if y % 16 == 0 or bx == 1: return STONE32[1]
        if y % 16 == 14 or bx == 30: return STONE32[2]
        k = _vh("st", x, y, v) % 17
        return STONE32[2] if k == 0 else (STONE32[1] if k == 1 else STONE32[0])
    return f


def _water32(px, v, mask):
    n, e, s, w = mask
    for y in range(32):
        for x in range(32):
            k = _noise(x, y, 8, ("w", v % 4))
            px[x, y] = WATER32[1] if k < 0.4 else WATER32[0]
    r = random.Random(_vh("glint", v))
    for _ in range(2 if v % 3 != 2 else 1):
        gx, gy = r.randrange(3, 20), r.randrange(8, 26)
        for i in range(7): px[gx + i, gy] = WATER32[2]
        for i in range(2, 5): px[gx + i, gy] = WATER32[4]
        px[gx + 8, gy - 3] = WATER32[2]; px[gx + 9, gy - 3] = WATER32[2]
    G = G32
    if not n:
        for x in range(32):
            g = 4 + (_WAVE32[x] > 0)
            for y in range(0, g): px[x, y] = G[0] if y < g - 2 else G[5]
            px[x, g] = BANK32[0]; px[x, g + 1] = BANK32[0]; px[x, g + 2] = BANK32[1]; px[x, g + 3] = BANK32[2]
            for k in range(4, 8): px[x, g + k] = WATER32[3] if k < 7 else (WATER32[3] if x % 3 else WATER32[1])
    if not w:
        for y in range(32):
            if not n and y < 10: continue
            for x in range(0, 3): px[x, y] = G[0]
            px[3, y] = G[5]; px[4, y] = BANK32[1]; px[5, y] = BANK32[2]; px[6, y] = WATER32[3]; px[7, y] = WATER32[3]
    if not e:
        for y in range(32):
            if not n and y < 10: continue
            for x in range(29, 32): px[x, y] = G[0]
            px[28, y] = G[5]; px[27, y] = BANK32[1]; px[26, y] = BANK32[2]; px[25, y] = WATER32[3]; px[24, y] = WATER32[3]
    if not s:
        for x in range(32):
            if (not w and x < 4) or (not e and x > 27): continue
            for yy in range(23, 26): px[x, yy] = WATER32[5] if (x + v) % 4 else WATER32[4]
            px[x, 26] = WATER32[4]; px[x, 27] = WATER32[4]
            for yy in range(28, 30): px[x, yy] = G[5]
            for yy in range(30, 32): px[x, yy] = G[0]


def _dock32(px, v, mask):
    for y in range(32):
        plank = y // 8
        for x in range(32):
            c = WOOD32[0] if plank % 2 else WOOD32[1]
            if y % 8 == 0: c = WOOD32[2]
            if y % 8 == 7: c = WOOD32[3]
            k = _vh("dk", x // 3, plank, v) % 13
            if k == 0 and y % 8 in (2, 3, 4, 5): c = WOOD32[3] if x % 3 == 1 else c
            px[x, y] = c
    for y in (1, 9, 17, 25):
        for dx in (0, 1): px[3 + dx, y + 3] = (90, 80, 76); px[27 + dx, y + 3] = (90, 80, 76)
    if not mask[1]:
        for y in range(32): px[31, y] = WOOD32[3]; px[30, y] = WOOD32[1]
    if not mask[3]:
        for y in range(32): px[0, y] = WOOD32[3]; px[1, y] = WOOD32[2]


def tile32(kind, variant, mask):
    key = (kind, variant, mask)
    if key in _cache32: return _cache32[key]
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 255)); px = im.load()
    if kind == "grass": _grass32(px, variant, G32)
    elif kind == "field": _grass32(px, variant, FIELD32, tufts=4, flowers=False)
    elif kind == "forest": _grass32(px, variant, FOREST32, tufts=8)
    elif kind == "path": _ground32(px, mask, variant, _dirt32(DIRT32, variant, "dirt"))
    elif kind == "sand_path": _ground32(px, mask, variant, _dirt32(SAND32, variant, "sand"))
    elif kind == "sand":
        f = _dirt32(SAND32, variant, "sand")
        for y in range(32):
            for x in range(32): px[x, y] = f(x, y)
        if variant == 3:
            for (dx, dy, c) in ((0, 0, (250, 222, 222)), (1, 0, (250, 222, 222)), (2, 0, (236, 186, 186)), (0, 1, (236, 186, 186)), (1, 1, (236, 186, 186)), (0, 2, (210, 160, 160))):
                px[10 + dx, 18 + dy] = c
    elif kind == "stone": _ground32(px, mask, variant, _stone32(variant))
    elif kind == "water": _water32(px, variant, mask)
    elif kind == "dock": _dock32(px, variant, mask)
    else: _grass32(px, variant, G32)
    _cache32[key] = im
    return im
