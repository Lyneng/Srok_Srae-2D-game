"""v1.0 art pack A for Srok Srae: ten new crops, player-planted fruit trees, cow/pig/goat,
and product icons (eggs, milk, feed, fish fry, hay, gold chi).
Imported at the very end of art.py, so every helper/palette there is already defined."""
from art import *
import art as _A
from art import _shadow, _legs4

# ================================================================== small helpers
def _sh(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c[:3])


def _ok(x0, y0, x1, y1):
    return x1 >= x0 and y1 >= y0


def _blob(d, box, base, out=OUT, hl=True, dark=None, light=None):
    """Outlined ellipse with a dark lower-right crescent and a top-left highlight (light from top-left)."""
    x0, y0, x1, y1 = box
    dark = dark or _sh(base, 0.72)
    light = light or tuple(min(255, int(v * 1.2 + 30)) for v in base[:3])
    d.ellipse(box, fill=dark, outline=out)
    if _ok(x0 + 1, y0 + 1, x1 - 2, y1 - 2) and (x1 - x0 >= 3 and y1 - y0 >= 3):
        d.ellipse([x0 + 1, y0 + 1, x1 - 2, y1 - 2], fill=base)
    elif _ok(x0 + 1, y0 + 1, x1 - 1, y1 - 1):
        d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], fill=base)
    if hl and x1 - x0 >= 3 and y1 - y0 >= 3:
        d.point((x0 + 1 + (x1 - x0) // 4, y0 + 1 + (y1 - y0) // 5), fill=light)


LEAFP = LEAF_SV                                       # outline, shadow, mid, light, highlight
LEAF_YG = [(56, 100, 36), (96, 150, 52), (132, 186, 70), (170, 214, 98), (214, 240, 150)]   # mustard / young
LEAF_BL = [(30, 80, 56), (44, 108, 66), (62, 136, 78), (98, 170, 96), (150, 206, 130)]      # taro (blue-green)


def _leaf(d, box, pal=LEAFP, vein=True):
    x0, y0, x1, y1 = box
    d.ellipse(box, fill=pal[1], outline=pal[0])
    if _ok(x0 + 1, y0 + 1, x1 - 2, y1 - 2):
        d.ellipse([x0 + 1, y0 + 1, x1 - 2, y1 - 2], fill=pal[2])
    if x1 - x0 >= 4 and y1 - y0 >= 3:
        d.point((x0 + 1, y0 + 1), fill=pal[3])
    if vein and x1 - x0 >= 5:
        d.line([x0 + 2, (y0 + y1) // 2, x1 - 2, (y0 + y1) // 2], fill=pal[3])


def _stem(d, x, y0, y1, c=(86, 140, 60)):
    d.line([x, y0, x, y1], fill=c)


def _heart(d, cx, cy, s, pal=LEAFP, flip=False, tilt=0):
    """Heart / arrow-shaped leaf (taro, sweet potato), tip pointing down-ish."""
    pts = [(cx - s, cy - s // 2 + tilt), (cx - s // 2, cy - s), (cx, cy - s // 2 - 1), (cx + s // 2, cy - s),
           (cx + s, cy - s // 2 - tilt), (cx + s // 2 + 1, cy + s // 3), (cx, cy + s)]
    if flip: pts = [(2 * cx - x, y) for x, y in pts]
    d.polygon(pts, fill=pal[2], outline=pal[0])
    d.line([cx, cy - s // 2, cx, cy + s - 1], fill=pal[1])
    d.point((cx - s // 2, cy - s + 2), fill=pal[3]); d.point((cx - s // 2 + 1, cy - s + 2), fill=pal[3])
    if s >= 4: d.point((cx - s + 2, cy - s // 2 + 1), fill=pal[4])


# ================================================================== 1) crops
NEW_CROPS = ["eggplant", "cucumber", "peanut", "ginger", "kampot_pepper", "taro", "bitter_melon",
             "sweet_potato", "tomato", "mustard_greens"]
CROP_COL_V10 = {"eggplant": (118, 56, 140), "cucumber": (66, 140, 60), "peanut": (210, 170, 110),
                "ginger": (222, 186, 120), "kampot_pepper": (200, 46, 40), "taro": (150, 120, 150),
                "bitter_melon": (136, 196, 82), "sweet_potato": (176, 74, 96), "tomato": (226, 60, 46),
                "mustard_greens": (132, 190, 70)}

PURPLE = (118, 56, 140); PURPLE_D = (72, 30, 92); PURPLE_L = (176, 116, 196)
BAMBOO = (176, 186, 96); BAMBOO_D = (120, 128, 60)
PEP_R = (210, 44, 40); PEP_G = (92, 150, 52)


def _bamboo(d, x0, y0, x1, y1):
    d.line([x0, y0, x1, y1], fill=BAMBOO_D, width=2)
    d.line([x0, y0, x1, y1], fill=BAMBOO)


def _c_eggplant(d, ripe):
    if not ripe:
        _stem(d, 8, 9, 15)
        _leaf(d, [2, 8, 8, 12]); _leaf(d, [8, 6, 14, 10]); _leaf(d, [5, 3, 11, 7])
        d.point((8, 12), fill=PURPLE_L)                                  # little purple flower
        return
    _stem(d, 8, 6, 15)
    crown(d, [(8, 5, 4), (4, 7, 3), (12, 6, 3)])
    for (x, y, h) in ((3, 8, 7), (10, 9, 6)):
        d.ellipse([x, y, x + 3, y + h], fill=PURPLE_D, outline=OUT)
        d.ellipse([x + 1, y + 1, x + 2, y + h - 2], fill=PURPLE)
        d.point((x + 1, y + 3), fill=PURPLE_L); d.point((x + 1, y + 4), fill=PURPLE_L)
        rect(d, x, y, 4, 2, (84, 140, 56)); d.point((x + 1, y - 1), fill=(84, 140, 56))   # calyx


def _c_cucumber(d, ripe):
    # bamboo A-frame trellis with a climbing vine
    top = 2 if ripe else 6
    _bamboo(d, 3, 15, 8, top); _bamboo(d, 13, 15, 8, top)
    d.line([4, 10, 12, 10], fill=BAMBOO_D)
    lv = [(2, 11), (10, 12), (5, 8), (9, 7), (4, 4), (10, 3)] if ripe else [(2, 11), (10, 12), (5, 8)]
    for (x, y) in lv: _leaf(d, [x, y, x + 4, y + 3], vein=False)
    if ripe:
        for (x, y) in ((6, 9), (11, 6)):
            d.rounded_rectangle([x, y, x + 2, y + 5], 1, fill=(44, 104, 44), outline=OUT)
            d.line([x + 1, y + 1, x + 1, y + 4], fill=(96, 164, 70)); d.point((x + 1, y + 2), fill=(170, 220, 120))
        d.point((4, 7), fill=(250, 214, 60)); d.point((12, 11), fill=(250, 214, 60))   # flowers
    else:
        d.point((7, 7), fill=(250, 214, 60))


def _c_peanut(d, ripe):
    cl = [(4, 11), (8, 9), (11, 11)] if ripe else [(6, 11), (9, 11)]
    for (x, y) in cl:
        d.line([8, 15, x + 1, y + 2], fill=(86, 140, 60))
    for (x, y) in cl:
        _leaf(d, [x - 3, y - 1, x + 1, y + 2], vein=False); _leaf(d, [x + 1, y - 2, x + 5, y + 1], vein=False)
        _leaf(d, [x - 1, y - 4, x + 3, y - 1], vein=False)
    if ripe:
        for (x, y) in ((2, 13), (10, 13)):                                    # pods at soil
            d.rounded_rectangle([x, y, x + 4, y + 2], 1, fill=(214, 176, 114), outline=OUT)
            d.point((x + 2, y + 1), fill=(176, 136, 80)); d.point((x + 1, y + 1), fill=(240, 212, 160))
        d.point((7, 7), fill=(250, 210, 60)); d.point((12, 9), fill=(250, 210, 60))   # yellow flowers


def _c_ginger(d, ripe):
    h = 13 if ripe else 8
    for i, (x, lean) in enumerate(((5, -1), (8, 0), (11, 1)) if ripe else ((7, -1), (9, 1))):
        top = 15 - h + (i % 2) * 2
        d.line([x, 15, x + lean, top], fill=(96, 150, 62))
        for k, y in enumerate(range(top + 1, 13, 3)):
            sx = -1 if k % 2 else 1
            d.line([x + lean, y, x + lean + sx * 3, y - 2], fill=LEAFP[2])
            d.point((x + lean + sx * 3, y - 2), fill=LEAFP[3])
            d.point((x + lean + sx * 2, y - 2), fill=LEAFP[0])
    if ripe:
        d.polygon([(3, 15), (4, 12), (7, 13), (9, 12), (12, 13), (13, 15)], fill=(222, 186, 120), outline=OUT)
        d.point((5, 13), fill=(246, 222, 166)); d.point((10, 13), fill=(246, 222, 166)); d.point((8, 14), fill=(176, 136, 80))
        d.point((8, 13), fill=(230, 140, 140))                                  # pink bud tip


def _c_kampot_pepper(d, ripe):
    top = 0 if ripe else 6
    rect(d, 7, top, 3, 16 - top, WOOD_D); d.line([7, top, 7, 15], fill=WOOD)   # thick post
    d.line([6, top, 10, top], fill=OUT)
    lv = ([(2, 2), (10, 4), (3, 7), (10, 9), (2, 11), (9, 12), (5, 0)] if ripe
          else [(3, 8), (9, 10), (3, 12), (9, 13)])
    for (x, y) in lv: _leaf(d, [x, y, x + 4, y + 3], vein=False)
    if ripe:
        for (x, y, c) in ((5, 5, PEP_R), (11, 7, PEP_G), (4, 10, PEP_R), (12, 12, PEP_R), (8, 3, PEP_G)):
            d.line([x, y, x, y + 3], fill=OUT)
            for k in range(3):
                d.point((x, y + k + 1), fill=c)
            d.point((x - 1, y + 1), fill=c); d.point((x + 1, y + 2), fill=c)
            d.point((x, y + 1), fill=(255, 150, 120) if c == PEP_R else (150, 200, 100))


def _c_taro(d, ripe):
    STALK = (120, 96, 120)
    if not ripe:
        d.line([8, 15, 5, 8], fill=STALK); d.line([8, 15, 11, 9], fill=STALK)
        _heart(d, 5, 8, 3, LEAF_BL); _heart(d, 11, 8, 3, LEAF_BL, flip=True)
        return
    d.line([8, 15, 4, 7], fill=STALK); d.line([8, 15, 12, 6], fill=STALK); d.line([8, 15, 8, 4], fill=STALK)
    _heart(d, 4, 8, 4, LEAF_BL); _heart(d, 12, 7, 4, LEAF_BL, flip=True); _heart(d, 8, 4, 4, LEAF_BL)
    d.ellipse([5, 13, 11, 16], fill=(120, 86, 66), outline=OUT)                # corm at soil
    d.point((7, 14), fill=(170, 130, 100)); d.line([6, 15, 10, 15], fill=(96, 66, 50))


def _c_bitter_melon(d, ripe):
    top = 2 if ripe else 7
    _bamboo(d, 2, 15, 2, top); _bamboo(d, 13, 15, 13, top)
    d.line([1, top, 14, top], fill=BAMBOO_D); d.line([2, top - 1, 13, top - 1], fill=BAMBOO)
    lv = [(2, 1), (6, 2), (10, 1), (3, 6), (9, 5)] if ripe else [(2, 6), (8, 6), (5, 10)]
    for (x, y) in lv: _leaf(d, [x, y, x + 4, y + 3], LEAF_YG if (x + y) % 3 == 0 else LEAFP, vein=False)
    if ripe:
        for (x, y, h) in ((4, 8, 6), (10, 9, 5)):
            d.polygon([(x + 1, y), (x + 3, y + 1), (x + 3, y + h - 1), (x + 1, y + h + 1), (x - 1, y + h - 1), (x - 1, y + 1)],
                      fill=(132, 196, 82), outline=OUT)
            d.line([x, y + 2, x, y + h - 1], fill=(184, 228, 130))
            for k in range(y + 2, y + h, 2): d.point((x + 2, k), fill=(84, 140, 52))   # warts
        d.point((8, 6), fill=(250, 214, 60))
    else:
        d.point((11, 8), fill=(250, 214, 60))


def _c_sweet_potato(d, ripe):
    VINE = (110, 90, 70)
    d.line([1, 13, 8, 15], fill=VINE); d.line([8, 15, 15, 12], fill=VINE)
    if ripe:
        d.polygon([(4, 14), (6, 12), (10, 12), (12, 14), (10, 16), (6, 16)], fill=(176, 74, 96), outline=OUT)
        d.line([6, 13, 9, 13], fill=(214, 120, 136))
    hs = [(3, 10, 3, False), (12, 9, 3, True), (8, 7, 4, False), (5, 4, 3, True), (11, 4, 3, False)] if ripe \
        else [(5, 11, 3, False), (11, 11, 3, True), (8, 8, 3, False)]
    pal = [(70, 70, 40), (100, 120, 50), (128, 156, 64), (166, 190, 90), (210, 226, 140)]
    for (x, y, s, f) in hs:
        _heart(d, x, y, s, pal if (x % 2) else LEAFP, flip=f)


def _c_tomato(d, ripe):
    top = 1 if ripe else 6
    rect(d, 12, top, 2, 16 - top, BAMBOO); d.line([13, top, 13, 15], fill=BAMBOO_D)
    if ripe:
        crown(d, [(7, 9, 4), (4, 6, 3), (10, 5, 3), (7, 3, 3)])
        for (x, y) in ((2, 9), (8, 10), (5, 4), (10, 7)):
            _blob(d, [x, y, x + 3, y + 3], (226, 60, 46), light=(255, 170, 150))
            d.point((x + 1, y), fill=(70, 130, 50)); d.point((x + 2, y), fill=(70, 130, 50))
        d.line([7, 13, 7, 15], fill=(86, 140, 60))
    else:
        _stem(d, 7, 9, 15)
        crown(d, [(7, 9, 3), (5, 11, 2), (9, 11, 2)])
        d.point((6, 8), fill=(250, 214, 60)); d.point((9, 9), fill=(250, 214, 60))


def _c_mustard(d, ripe):
    P = LEAF_YG
    if not ripe:
        for (box) in ([3, 9, 8, 14], [8, 9, 13, 14], [6, 6, 10, 12]):
            _leaf(d, box, P, vein=False)
        d.line([8, 8, 8, 13], fill=P[4])
        return
    crown(d, [(4, 10, 4), (12, 10, 4), (8, 7, 5), (8, 12, 3)], P)
    for (x0, y0, x1, y1) in ((4, 13, 3, 7), (12, 13, 13, 7), (8, 14, 8, 4)):
        d.line([x0, y0, x1, y1], fill=P[4])                                   # pale ribs
    d.line([7, 5, 6, 3], fill=P[0]); d.line([9, 4, 10, 2], fill=P[0])         # frilly tips
    d.point((6, 3), fill=P[3]); d.point((10, 2), fill=P[3])


_CROP_FN = {"eggplant": _c_eggplant, "cucumber": _c_cucumber, "peanut": _c_peanut, "ginger": _c_ginger,
            "kampot_pepper": _c_kampot_pepper, "taro": _c_taro, "bitter_melon": _c_bitter_melon,
            "sweet_potato": _c_sweet_potato, "tomato": _c_tomato, "mustard_greens": _c_mustard}


def crop_v10(name, ripe):
    im, d = new()
    _CROP_FN[name](d, bool(ripe))
    return im


# ------------------------------------------------------------------ crop produce icons
def _i_eggplant(d):
    d.polygon([(6, 4), (10, 4), (13, 9), (13, 12), (11, 14), (7, 14), (4, 11), (4, 7)], fill=PURPLE_D, outline=OUT)
    d.polygon([(6, 5), (9, 5), (12, 9), (11, 12), (7, 12), (5, 10), (5, 7)], fill=PURPLE)
    d.line([6, 7, 6, 9], fill=PURPLE_L); d.point((7, 6), fill=(220, 180, 230))
    d.polygon([(5, 4), (8, 2), (11, 4), (9, 6), (7, 6)], fill=(84, 140, 56), outline=OUT)
    d.line([8, 2, 9, 0], fill=(60, 110, 44))


def _i_cucumber(d):
    d.line([3, 12, 12, 3], fill=OUT, width=5)
    d.line([4, 12, 12, 4], fill=(44, 104, 44), width=3)
    d.line([4, 11, 11, 4], fill=(84, 150, 64))
    for p in ((6, 8), (9, 5), (8, 9), (11, 6)): d.point(p, fill=(170, 220, 120))
    d.point((13, 2), fill=(250, 214, 60)); d.point((2, 13), fill=(120, 170, 80))


def _i_peanut(d):
    for (x, y) in ((2, 7), (8, 4)):
        d.polygon([(x, y + 3), (x + 1, y + 1), (x + 3, y), (x + 4, y + 2), (x + 6, y + 2), (x + 7, y + 4),
                   (x + 6, y + 6), (x + 4, y + 6), (x + 3, y + 7), (x + 1, y + 6)], fill=(214, 176, 114), outline=OUT)
        d.point((x + 2, y + 2), fill=(244, 218, 166)); d.point((x + 5, y + 4), fill=(176, 136, 80))
        d.point((x + 3, y + 4), fill=(176, 136, 80))


def _i_ginger(d):
    d.polygon([(2, 10), (4, 7), (7, 8), (8, 5), (11, 4), (12, 6), (11, 8), (14, 9), (13, 12), (9, 13), (5, 13), (2, 12)],
              fill=(222, 186, 120), outline=OUT)
    d.polygon([(4, 9), (7, 9), (9, 7), (11, 6), (10, 9), (6, 11)], fill=(242, 214, 158))
    for p in ((5, 11), (9, 11), (12, 10)): d.point(p, fill=(176, 136, 80))
    d.point((11, 5), fill=(230, 140, 140)); d.point((3, 9), fill=(230, 140, 140))


def _i_kampot_pepper(d):
    d.line([7, 1, 8, 4], fill=(70, 120, 50)); d.line([8, 4, 8, 13], fill=(70, 120, 50))
    d.polygon([(8, 2), (12, 1), (13, 3), (9, 4)], fill=LEAFP[2], outline=LEAFP[0])
    for i, y in enumerate(range(5, 14, 2)):
        for dx in (-2, 2) if i < 4 else (0,):
            x = 8 + dx - (1 if i % 2 else 0)
            c = PEP_R if (i + dx) % 3 else (150, 30, 30)
            d.ellipse([x - 1, y - 1, x + 1, y + 1], fill=c, outline=OUT)
            d.point((x - 1 + 1, y - 1 + 1), fill=(255, 140, 110) if c == PEP_R else c)


def _i_taro(d):
    d.ellipse([3, 4, 13, 15], fill=(100, 70, 54), outline=OUT)
    d.ellipse([4, 5, 11, 13], fill=(140, 100, 78))
    for y in (7, 10, 13): d.line([5, y, 11, y - 1], fill=(96, 66, 50))
    d.point((6, 6), fill=(186, 150, 120))
    d.line([8, 4, 7, 1], fill=(120, 96, 120)); d.line([9, 4, 11, 1], fill=(120, 96, 120))
    d.point((7, 0), fill=LEAF_BL[2]); d.point((11, 0), fill=LEAF_BL[2])


def _i_bitter_melon(d):
    d.polygon([(10, 1), (13, 4), (12, 9), (8, 13), (4, 15), (2, 13), (4, 9), (7, 4)], fill=(132, 196, 82), outline=OUT)
    d.line([5, 11, 9, 4], fill=(184, 228, 130))
    for p in ((7, 10), (9, 8), (11, 5), (10, 9), (6, 13), (8, 6)): d.point(p, fill=(84, 140, 52))
    d.line([11, 1, 13, 0], fill=(80, 120, 50))


def _i_sweet_potato(d):
    d.polygon([(1, 10), (3, 6), (7, 4), (12, 4), (15, 6), (14, 10), (10, 12), (5, 13), (2, 12)],
              fill=(150, 58, 80), outline=OUT)
    d.polygon([(3, 9), (4, 7), (8, 5), (12, 5), (13, 7), (9, 9), (5, 10)], fill=(186, 84, 104))
    d.line([5, 6, 8, 5], fill=(226, 140, 150))
    for p in ((6, 10), (10, 9), (12, 7)): d.point(p, fill=(110, 40, 60))
    d.line([15, 6, 15, 4], fill=(110, 90, 70))


def _i_tomato(d):
    _blob(d, [2, 4, 14, 15], (226, 60, 46), light=(255, 180, 160))
    d.point((5, 7), fill=(255, 220, 210)); d.point((6, 7), fill=(255, 180, 160))
    d.polygon([(5, 4), (8, 2), (11, 4), (9, 6), (8, 5), (7, 6)], fill=(84, 150, 56), outline=OUT)
    d.line([8, 2, 9, 0], fill=(60, 110, 44))


def _i_mustard(d):
    P = LEAF_YG
    crown(d, [(8, 6, 5), (5, 9, 4), (11, 9, 4)], P)
    rect(d, 6, 11, 5, 4, (226, 236, 190)); d.rectangle([6, 11, 10, 15], outline=OUT)   # pale stalks
    d.line([8, 3, 8, 11], fill=P[4]); d.line([5, 7, 7, 11], fill=P[4]); d.line([11, 7, 9, 11], fill=P[4])
    d.line([7, 12, 7, 14], fill=(250, 250, 230))


_PROD_ICON = {"eggplant": _i_eggplant, "cucumber": _i_cucumber, "peanut": _i_peanut, "ginger": _i_ginger,
              "kampot_pepper": _i_kampot_pepper, "taro": _i_taro, "bitter_melon": _i_bitter_melon,
              "sweet_potato": _i_sweet_potato, "tomato": _i_tomato, "mustard_greens": _i_mustard}


def _seed_packet(name, col):
    """same packet as art.icon's seed icons, with a tiny picture of the produce in the window"""
    im, d = new()
    d.rectangle([3, 2, 12, 14], fill=(226, 206, 150), outline=OUT)
    d.line([4, 3, 11, 3], fill=(244, 228, 182)); d.line([3, 4, 12, 4], fill=(196, 172, 118))
    d.rectangle([4, 5, 11, 11], fill=col)
    pic = Image.new("RGBA", (16, 16)); _PROD_ICON[name](ImageDraw.Draw(pic))
    pic = pic.resize((6, 6), Image.NEAREST)
    win = Image.new("RGBA", (6, 6), (250, 240, 210, 255)); win.alpha_composite(pic)
    im.paste(win, (5, 5))
    d.point((4, 12), fill=WHITE_D); d.point((11, 13), fill=WHITE_D)
    for x in (5, 7, 9): d.point((x, 13), fill=(140, 110, 60))
    return im


# ================================================================== 2) fruit trees
FRUIT_TREES = ["mango", "coconut", "jackfruit", "papaya", "durian", "banana"]
SHADOW = (30, 70, 30, 110)
MANGO_LEAF = [(30, 78, 44), (42, 104, 52), (62, 132, 60), (96, 166, 76), (150, 206, 108)]
JACK_LEAF = [(28, 74, 40), (38, 96, 46), (54, 120, 54), (84, 150, 66), (132, 190, 92)]
DURIAN_LEAF = [(52, 74, 36), (74, 100, 46), (100, 130, 58), (140, 164, 80), (196, 200, 120)]
PALM_LEAF = [(36, 88, 40), (54, 120, 48), (82, 152, 58), (124, 190, 76), (176, 222, 112)]
BANANA_LEAF = [(40, 96, 40), (66, 136, 52), (98, 172, 66), (146, 208, 96), (200, 236, 150)]
FRUIT_COL = {"mango": (246, 188, 52), "coconut": (106, 160, 60), "jackfruit": (170, 176, 64),
             "papaya": (240, 150, 50), "durian": (150, 150, 60), "banana": (246, 216, 70)}


def _mango(d, x, y, ripe=True):
    base = (246, 188, 52) if ripe else (120, 170, 60)
    d.line([x + 1, y - 2, x + 1, y], fill=(90, 70, 40))
    d.ellipse([x, y, x + 3, y + 4], fill=_sh(base, 0.78), outline=OUT)
    d.point((x + 1, y + 1), fill=(255, 236, 150) if ripe else (170, 210, 110))
    d.point((x + 2, y + 1), fill=(232, 86, 56) if ripe else base)            # red blush
    d.point((x + 1, y + 2), fill=base); d.point((x + 2, y + 2), fill=base)


def _spiky(d, box, base, dark, light, step=2):
    x0, y0, x1, y1 = box
    d.ellipse(box, fill=dark, outline=OUT)
    if _ok(x0 + 1, y0 + 1, x1 - 2, y1 - 2): d.ellipse([x0 + 1, y0 + 1, x1 - 2, y1 - 2], fill=base)
    for yy in range(y0 + 1, y1, step):
        for xx in range(x0 + 1 + (yy // step) % 2, x1, step):
            if (xx - (x0 + x1) / 2) ** 2 / max(1, ((x1 - x0) / 2) ** 2) + (yy - (y0 + y1) / 2) ** 2 / max(1, ((y1 - y0) / 2) ** 2) < 0.75:
                d.point((xx, yy), fill=dark if (xx + yy) % 4 else light)
    d.point((x0 + 1 + (x1 - x0) // 4, y0 + 1 + (y1 - y0) // 4), fill=light)
    # spikes on the rim
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    for a in range(0, 360, 45):
        r = math.radians(a)
        d.point((round(cx + math.cos(r) * ((x1 - x0) / 2 + 1)), round(cy + math.sin(r) * ((y1 - y0) / 2 + 1))), fill=OUT)


def _jack(d, x, y, w=5, h=7):
    _spiky(d, [x, y, x + w, y + h], (176, 182, 66), (120, 130, 40), (214, 214, 110))


def _durian(d, x, y, s=5):
    d.line([x + s // 2, y - 2, x + s // 2, y], fill=BARK[3])
    _spiky(d, [x, y, x + s, y + s], (156, 152, 62), (104, 100, 40), (208, 196, 110))


def _coconut(d, x, y, ripe=True):
    _blob(d, [x, y, x + 3, y + 3], (106, 160, 60) if ripe else (90, 140, 52), light=(170, 214, 110))


def _papaya_fruit(d, x, y, ripe):
    base = (240, 150, 50) if ripe else (110, 160, 60)
    d.ellipse([x, y, x + 3, y + 5], fill=_sh(base, 0.75), outline=OUT)
    d.line([x + 1, y + 1, x + 1, y + 3], fill=base)
    d.point((x + 1, y + 1), fill=(255, 210, 120) if ripe else (160, 200, 100))
    if ripe: d.point((x + 2, y + 1), fill=(150, 170, 60))                     # green shoulder


def _sapling_generic(d, pal, leafy=(0,)):
    d.ellipse([3, 20, 13, 23], fill=SHADOW)
    d.rectangle([7, 13, 8, 21], fill=BARK[0], outline=BARK[3])
    crown(d, [(8, 10, 4), (5, 13, 3), (11, 13, 3), (8, 6, 3)], pal)


def _tree_crown_tree(d, kind, stage):
    """mango / jackfruit / durian: trunk + leafy crown. returns nothing."""
    if stage == 1:                                        # 32x40 young tree
        d.ellipse([8, 34, 24, 39], fill=SHADOW)
        trunk(d, 14, 24, 37, 5)
        if kind == "mango":
            crown(d, [(16, 22, 6), (10, 19, 5), (22, 19, 5), (13, 13, 6), (20, 13, 6), (16, 9, 5)], MANGO_LEAF)
            for p in ((12, 11), (21, 9), (17, 6)):
                d.point(p, fill=(176, 92, 70)); d.point((p[0] + 1, p[1]), fill=(206, 120, 86))   # bronze new leaves
        elif kind == "jackfruit":
            crown(d, [(16, 22, 6), (11, 18, 5), (21, 18, 5), (16, 12, 7), (16, 6, 4)], JACK_LEAF)
        else:
            crown(d, [(16, 22, 5), (12, 17, 5), (20, 17, 5), (16, 11, 6), (16, 5, 4)], DURIAN_LEAF)
        return
    d.ellipse([5, 41, 27, 47], fill=SHADOW)
    if kind == "mango":
        trunk(d, 13, 28, 44)
        d.line([16, 30, 10, 25], fill=BARK[3], width=3); d.line([16, 30, 23, 25], fill=BARK[3], width=3)
        crown(d, [(16, 22, 8), (6, 21, 6), (26, 21, 6), (10, 13, 8), (22, 13, 8), (16, 8, 7), (16, 16, 9)], MANGO_LEAF)
        for p in ((9, 9), (20, 6), (25, 15), (14, 4)):
            d.point(p, fill=(176, 92, 70)); d.point((p[0] + 1, p[1]), fill=(206, 120, 86)); d.point((p[0], p[1] + 1), fill=(150, 76, 60))
        if stage == 3:
            for (x, y) in ((6, 25), (11, 23), (19, 26), (24, 24), (15, 18), (21, 15), (8, 16)):
                _mango(d, x, y)
    elif kind == "jackfruit":
        trunk(d, 13, 24, 44, 7)
        crown(d, [(16, 20, 8), (8, 18, 6), (24, 18, 6), (11, 11, 7), (21, 11, 7), (16, 6, 6)], JACK_LEAF)
        d.line([19, 26, 25, 23], fill=BARK[3], width=3); d.line([19, 26, 24, 23], fill=BARK[0])
        if stage == 3:                                      # jackfruit grow straight off the trunk
            _jack(d, 7, 27, 6, 8); _jack(d, 19, 30, 6, 9); _jack(d, 22, 22, 5, 7); _jack(d, 10, 18, 5, 6)
    else:  # durian: taller, narrower, olive leaves with pale undersides
        trunk(d, 14, 24, 44, 5)
        d.line([16, 28, 8, 23], fill=BARK[3], width=3); d.line([16, 28, 8, 23], fill=BARK[0])
        d.line([17, 26, 25, 22], fill=BARK[3], width=3); d.line([17, 26, 25, 22], fill=BARK[0])
        crown(d, [(16, 20, 7), (9, 19, 5), (23, 19, 5), (12, 12, 6), (20, 12, 6), (16, 6, 6), (16, 2, 3)], DURIAN_LEAF)
        for p in ((10, 23), (22, 23), (14, 25), (19, 24)):
            d.point(p, fill=(214, 200, 140))
        if stage == 3:
            _durian(d, 5, 24); _durian(d, 22, 24); _durian(d, 13, 23, 4); _durian(d, 18, 16, 4)


def _frond(d, x, y, ang, length, droop, pal=PALM_LEAF, w=2.2, notch=True):
    """tapered, drooping palm frond from (x,y); ang in degrees (0 = right)."""
    a = math.radians(ang)
    dx, dy = math.cos(a), math.sin(a)
    n = max(4, int(length))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x + dx * length * t, y + dy * length * t + droop * t * t))
    up, dn = [], []
    for i, (px, py) in enumerate(pts):
        t = i / n
        ww = w * (1 - t) + 0.4
        if i < n:
            qx, qy = pts[i + 1]
        else:
            qx, qy = px + (px - pts[i - 1][0]), py + (py - pts[i - 1][1])
        tx, ty = qx - px, qy - py; L = math.hypot(tx, ty) or 1
        nx, ny = -ty / L, tx / L
        up.append((px + nx * ww, py + ny * ww)); dn.append((px - nx * ww, py - ny * ww))
    poly = up + dn[::-1]
    d.polygon(poly, fill=pal[1], outline=pal[0])
    # lit half
    top = [p for p in (up if (up[n // 2][1] < dn[n // 2][1]) else dn)]
    d.line([(round(px), round(py)) for px, py in pts[:-1]], fill=pal[3])
    for i in (range(1, n, 2) if notch else ()):
        px, py = pts[i]
        d.point((round(px), round(py) + 1), fill=pal[0])                     # leaflet notches
    d.point((round(pts[1][0]), round(pts[1][1]) - 1), fill=pal[4])


def _coconut_tree(d, stage, W, H):
    if stage == 0:
        d.ellipse([3, 20, 13, 23], fill=SHADOW)
        d.ellipse([4, 16, 11, 22], fill=(130, 96, 56), outline=OUT)             # sprouting husk
        d.point((6, 18), fill=(176, 134, 84)); d.line([8, 21, 10, 19], fill=(100, 70, 40))
        for (ang, L, dr) in ((-120, 9, 2), (-60, 8, 3), (-90, 11, 1)):
            _frond(d, 8, 17, ang, L, dr, w=1.6)
        return
    if stage == 1:
        d.ellipse([8, 34, 24, 39], fill=SHADOW)
        for y in range(22, 38):
            x = 14 + (38 - y) // 8
            d.line([x, y, x + 3, y], fill=(150, 112, 72) if y % 3 else (112, 82, 52))
            d.point((x - 1, y), fill=OUT); d.point((x + 4, y), fill=OUT)
        cx, cy = 16, 20
        for (ang, L, dr) in ((-170, 13, 7), (-10, 13, 7), (-140, 12, 3), (-40, 12, 3), (-95, 10, -1), (150, 9, 5), (30, 9, 5)):
            _frond(d, cx, cy, ang, L, dr)
        d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=PALM_LEAF[2], outline=PALM_LEAF[0])
        return
    d.ellipse([5, 41, 27, 47], fill=SHADOW)
    # leaning, slightly curved trunk: base (16,45) -> crown (22,13)
    pts = []
    for y in range(14, 46):
        t = (45 - y) / 31
        x = 14 + 7 * t * t
        pts.append((x, y))
    for (x, y) in pts:
        xi = int(round(x)); w = 4 if y > 30 else 3
        d.line([xi, y, xi + w - 1, y], fill=(150, 112, 72) if (y % 3) else (112, 82, 52))
        d.point((xi + 1, y), fill=(182, 140, 92) if y % 3 else (130, 98, 62))
        d.point((xi - 1, y), fill=OUT); d.point((xi + w, y), fill=OUT)
    d.line([12, 45, 20, 45], fill=OUT); d.point((13, 44), fill=(112, 82, 52)); d.point((19, 44), fill=(112, 82, 52))
    cx, cy = 23, 12
    for (ang, L, dr) in ((-175, 15, 9), (-5, 9, 8), (-150, 14, 4), (-30, 10, 4), (-100, 10, -1), (-65, 9, 0),
                         (160, 13, 8), (20, 9, 7)):
        _frond(d, cx, cy, ang, L, dr)
    d.ellipse([cx - 2, cy - 2, cx + 2, cy + 1], fill=PALM_LEAF[2], outline=PALM_LEAF[0])
    d.point((cx - 1, cy - 1), fill=PALM_LEAF[4])
    if stage == 3:
        for (x, y) in ((18, 13), (25, 13), (21, 14), (19, 17), (23, 17)):
            _blob(d, [x, y, x + 4, y + 4], (106, 160, 60), light=(180, 222, 120))


PAPAYA_LEAF = [(40, 96, 40), (62, 132, 50), (92, 164, 62), (136, 200, 86), (190, 230, 130)]


def _papaya_leaf(d, x, y, ang, L):
    a = math.radians(ang)
    ex, ey = x + math.cos(a) * L, y + math.sin(a) * L
    d.line([x, y, ex, ey], fill=(150, 176, 90))
    r = 3 if L > 6 else 2
    pal = PAPAYA_LEAF
    d.ellipse([ex - r - 1, ey - r, ex + r + 1, ey + r - 1], fill=pal[1], outline=pal[0])
    d.ellipse([ex - r, ey - r + 1, ex + r - 1, ey], fill=pal[2])
    for k in (-1, 0, 1):                                                      # lobes
        d.point((round(ex + k * r), round(ey - r - 1 + abs(k))), fill=pal[0])
        d.point((round(ex + k * r), round(ey - r + abs(k))), fill=pal[3])
    d.point((round(ex - 1), round(ey - 1)), fill=pal[4])


def _papaya_tree(d, stage):
    if stage == 0:
        d.ellipse([3, 20, 13, 23], fill=SHADOW)
        rect(d, 7, 12, 2, 10, (150, 170, 110)); d.line([7, 12, 7, 21], fill=(110, 130, 80))
        for (ang, L) in ((-150, 5), (-30, 5), (-90, 5)): _papaya_leaf(d, 8, 12, ang, L)
        return
    if stage == 1:
        d.ellipse([9, 34, 23, 39], fill=SHADOW)
        top = 16
        rect(d, 15, top, 3, 37 - top, (150, 158, 118)); d.line([14, top, 14, 37], fill=OUT); d.line([18, top, 18, 37], fill=OUT)
        for y in range(top + 2, 37, 3): d.point((16, y), fill=(120, 126, 100))
        for (ang, L) in ((-170, 8), (-10, 8), (-135, 8), (-45, 8), (-95, 7), (160, 7), (20, 7)):
            _papaya_leaf(d, 16, top, ang, L)
        return
    d.ellipse([8, 41, 24, 47], fill=SHADOW)
    top = 14
    rect(d, 15, top, 3, 45 - top, (150, 158, 118)); d.line([14, top, 14, 45], fill=OUT); d.line([18, top, 18, 45], fill=OUT)
    d.line([15, top, 15, 45], fill=(178, 184, 146))
    for y in range(top + 3, 44, 3): d.line([16, y, 17, y], fill=(120, 126, 100))   # leaf scars
    d.line([13, 45, 19, 45], fill=OUT)
    for (ang, L) in ((-175, 11), (-5, 11), (-145, 11), (-35, 11), (-110, 9), (-70, 9), (165, 9), (15, 9), (-90, 8)):
        _papaya_leaf(d, 16, top, ang, L)
    if stage == 3:
        for (x, y, r) in ((12, 16, True), (17, 16, True), (14, 20, True), (18, 21, False), (11, 21, True)):
            _papaya_fruit(d, x, y, r)
    d.ellipse([14, top - 2, 18, top + 1], fill=PAPAYA_LEAF[2], outline=PAPAYA_LEAF[0])


def _paddle(d, x, y, ang, L, droop=0, w=3.4, torn=False, pal=BANANA_LEAF):
    _frond(d, x, y, ang, L, droop, pal, w=w, notch=False)
    if torn:
        a = math.radians(ang)
        for t in (0.5, 0.75):
            px, py = x + math.cos(a) * L * t, y + math.sin(a) * L * t + droop * t * t
            d.point((round(px), round(py) + 2), fill=(0, 0, 0, 0))


def _banana_tree(d, stage):
    STEM = (126, 150, 70); STEM_D = (92, 104, 52); STEM_L = (160, 182, 96)
    if stage == 0:
        d.ellipse([3, 20, 13, 23], fill=SHADOW)
        rect(d, 7, 14, 3, 8, STEM); d.line([6, 14, 6, 21], fill=OUT); d.line([10, 14, 10, 21], fill=OUT)
        d.line([7, 14, 7, 21], fill=STEM_L)
        _paddle(d, 8, 14, -125, 8, 2, w=2); _paddle(d, 8, 13, -55, 8, 2, w=2)
        d.line([8, 13, 8, 5], fill=BANANA_LEAF[0], width=3); d.line([8, 13, 8, 6], fill=BANANA_LEAF[3])   # rolled new leaf
        return
    if stage == 1:
        d.ellipse([8, 34, 24, 39], fill=SHADOW)
        top = 20
        rect(d, 14, top, 5, 38 - top, STEM); d.line([13, top, 13, 37], fill=OUT); d.line([19, top, 19, 37], fill=OUT)
        d.line([15, top, 15, 37], fill=STEM_L); d.line([18, top + 4, 18, 37], fill=STEM_D)
        for (ang, L, dr, t) in ((-165, 14, 6, True), (-15, 14, 6, False), (-125, 13, 1, False), (-55, 13, 1, True), (-90, 11, -1, False)):
            _paddle(d, 16, top, ang, L, dr, torn=t)
        return
    d.ellipse([6, 41, 26, 47], fill=SHADOW)
    top = 20
    rect(d, 13, top, 6, 45 - top, STEM); d.line([12, top, 12, 45], fill=OUT); d.line([19, top, 19, 45], fill=OUT)
    d.line([14, top, 14, 44], fill=STEM_L); d.line([18, top + 3, 18, 44], fill=STEM_D)
    for y in (28, 35, 41): d.line([13, y, 15, y + 2], fill=(150, 120, 70))   # dry sheath streaks
    d.line([11, 45, 20, 45], fill=OUT)
    # sucker shoot
    rect(d, 21, 39, 2, 6, STEM); d.line([20, 39, 20, 45], fill=OUT); d.line([23, 39, 23, 45], fill=OUT)
    _paddle(d, 22, 39, -60, 6, 1, w=1.6)
    for (ang, L, dr, t) in ((-170, 16, 9, True), (-10, 15, 10, False), (-135, 15, 2, False), (-45, 15, 2, True),
                            (-100, 13, -1, False), (-75, 12, 0, False)):
        _paddle(d, 16, top, ang, L, dr, torn=t)
    if stage == 3:
        # bunch hanging from a curved stalk, purple bud at the tip
        d.line([19, 20, 23, 23], fill=STEM_D, width=2)
        for row, y in enumerate((23, 26, 29)):
            for k in range(3 - (row == 2)):
                x = 20 + k * 2 + row % 2
                d.line([x, y, x + 1, y + 3], fill=OUT, width=2)
                d.point((x, y), fill=(246, 216, 70)); d.point((x + 1, y + 1), fill=(220, 186, 50))
                d.point((x, y + 1), fill=(255, 240, 150))
        d.line([23, 31, 23, 34], fill=STEM_D)
        d.ellipse([21, 33, 25, 38], fill=(130, 40, 70), outline=OUT); d.point((22, 34), fill=(190, 90, 120))


def fruit_tree(kind, stage):
    size = {0: (16, 24), 1: (32, 40), 2: (32, 48), 3: (32, 48)}[stage]
    im, d = new(*size)
    if kind == "coconut": _coconut_tree(d, stage, *size)
    elif kind == "papaya": _papaya_tree(d, stage)
    elif kind == "banana": _banana_tree(d, stage)
    elif kind in ("mango", "jackfruit", "durian"):
        if stage == 0:
            pal = {"mango": MANGO_LEAF, "jackfruit": JACK_LEAF, "durian": DURIAN_LEAF}[kind]
            _sapling_generic(d, pal)
            if kind == "mango":
                d.point((8, 4), fill=(206, 120, 86)); d.point((9, 4), fill=(176, 92, 70)); d.point((4, 11), fill=(206, 120, 86))
            if kind == "durian":
                d.point((6, 13), fill=(214, 200, 140)); d.point((10, 14), fill=(214, 200, 140))
        else:
            _tree_crown_tree(d, kind, stage)
    else:
        raise KeyError(kind)
    return im


# ------------------------------------------------------------------ fruit + sapling icons
def _f_mango(d):
    d.polygon([(4, 5), (8, 3), (12, 5), (14, 9), (12, 13), (7, 14), (3, 12), (2, 8)], fill=(214, 140, 40), outline=OUT)
    d.polygon([(4, 6), (8, 4), (11, 6), (12, 9), (9, 12), (5, 11), (3, 8)], fill=(246, 188, 52))
    d.polygon([(8, 4), (11, 6), (12, 8), (9, 7)], fill=(232, 96, 60))           # blush
    d.point((5, 7), fill=(255, 240, 170)); d.point((6, 6), fill=(255, 226, 130))
    d.line([8, 3, 9, 1], fill=(90, 70, 40))
    d.polygon([(9, 2), (13, 0), (14, 2), (11, 3)], fill=LEAFP[2], outline=LEAFP[0])


def _f_coconut(d):
    _blob(d, [2, 3, 14, 15], (100, 156, 58), light=(170, 214, 110))
    d.polygon([(6, 3), (10, 3), (9, 5), (7, 5)], fill=(120, 92, 52), outline=OUT)   # cap
    d.point((5, 7), fill=(200, 236, 150)); d.point((5, 8), fill=(170, 214, 110))
    d.line([8, 6, 8, 13], fill=(84, 136, 48))


def _f_jackfruit(d):
    _spiky(d, [3, 2, 13, 15], (182, 186, 70), (124, 132, 40), (222, 220, 120), step=2)
    d.line([8, 2, 8, 0], fill=BARK[3]); d.line([7, 0, 9, 0], fill=BARK[0])


def _f_papaya(d):
    # half papaya: orange flesh with black seeds
    d.polygon([(3, 3), (8, 1), (13, 3), (14, 9), (12, 14), (8, 15), (4, 14), (2, 9)], fill=(110, 160, 60), outline=OUT)
    d.polygon([(4, 4), (8, 2), (12, 4), (13, 9), (11, 13), (8, 14), (5, 13), (3, 9)], fill=(244, 132, 52))
    d.line([5, 5, 4, 9], fill=(255, 190, 120))
    d.ellipse([6, 6, 10, 12], fill=(206, 96, 40))
    for p in ((7, 7), (9, 8), (7, 9), (8, 11), (9, 10)): d.point(p, fill=(40, 30, 30))
    d.point((8, 8), fill=(110, 90, 80))


def _f_durian(d):
    _spiky(d, [2, 3, 14, 15], (160, 156, 64), (104, 100, 40), (214, 204, 116), step=2)
    for a in range(0, 360, 30):
        r = math.radians(a)
        d.point((round(8 + math.cos(r) * 7), round(9 + math.sin(r) * 7)), fill=OUT)
    d.line([8, 3, 8, 0], fill=BARK[3]); d.point((9, 0), fill=BARK[0])


def _f_banana(d):
    d.rectangle([11, 1, 13, 4], fill=(110, 130, 60), outline=OUT)
    for k in range(4):
        y = 4 + k * 2
        pts = [(12, 3), (13, 5), (9, y + 6), (4, y + 6), (1, y + 4), (3, y + 3), (8, y + 3)]
        d.polygon(pts, fill=(232, 196, 54), outline=OUT)
        d.line([4, y + 4, 9, y + 4], fill=(255, 236, 140))
        d.point((1, y + 4), fill=(90, 70, 40))
    d.line([5, 15, 9, 15], fill=(196, 156, 40))


_FRUIT_ICON = {"mango": _f_mango, "coconut": _f_coconut, "jackfruit": _f_jackfruit, "papaya": _f_papaya,
               "durian": _f_durian, "banana": _f_banana}


def _sapling_icon(kind):
    im, d = new()
    # black nursery bag with folded rim
    d.polygon([(3, 9), (13, 9), (12, 15), (4, 15)], fill=(56, 52, 58), outline=OUT)
    d.line([4, 10, 12, 10], fill=(96, 92, 100)); d.line([4, 11, 4, 14], fill=(80, 76, 86))
    d.point((10, 13), fill=(36, 32, 38))
    d.line([5, 9, 11, 9], fill=(140, 100, 64))                                 # soil
    pal = {"mango": MANGO_LEAF, "jackfruit": JACK_LEAF, "durian": DURIAN_LEAF, "coconut": PALM_LEAF,
           "papaya": PAPAYA_LEAF, "banana": BANANA_LEAF}[kind]
    if kind == "coconut":
        d.ellipse([5, 6, 10, 10], fill=(130, 96, 56), outline=OUT)
        for ang in (-130, -90, -50): _frond(d, 8, 7, ang, 6, 1, pal, w=1.3)
    elif kind == "banana":
        rect(d, 7, 5, 2, 4, (126, 150, 70))
        _frond(d, 8, 5, -130, 6, 1, pal, w=1.6); _frond(d, 8, 5, -50, 6, 1, pal, w=1.6)
        d.line([8, 5, 8, 1], fill=pal[3])
    elif kind == "papaya":
        d.line([8, 9, 8, 4], fill=(150, 170, 110))
        for ang in (-150, -90, -30): _papaya_leaf(d, 8, 4, ang, 3)
    else:
        d.line([8, 9, 8, 3], fill=BARK[0])
        _leaf(d, [3, 4, 7, 7], pal, vein=False); _leaf(d, [9, 3, 13, 6], pal, vein=False)
        _leaf(d, [6, 0, 10, 3], pal, vein=False)
        if kind == "mango": d.point((7, 1), fill=(206, 120, 86)); d.point((8, 1), fill=(176, 92, 70))
        if kind == "durian": d.point((4, 6), fill=(214, 200, 140)); d.point((11, 5), fill=(214, 200, 140))
    # fruit-coloured tag on the bag
    c = FRUIT_COL[kind]
    d.rectangle([9, 11, 11, 13], fill=c, outline=OUT)
    return im


# ================================================================== 3) farm animals
COW = (238, 228, 206); COW_D = (204, 190, 164); COW_L = (252, 248, 236); COW_X = (200, 194, 184)
PIG = (240, 176, 170); PIG_D = (210, 134, 136); PIG_L = (252, 212, 204)
GOAT = (150, 100, 62); GOAT_D = (108, 70, 42); GOAT_L = (190, 138, 92)


def _walk_off(i, frame):
    if frame not in (1, 2): return 0
    return (1 if i % 2 == 0 else -1) * (1 if frame == 1 else -1)


def _cow(frame):
    """Khmer white zebu: grey-shaded hump and neck, long face, droopy ears, short horns."""
    im, d = new(24, 20)
    _shadow(d, 12, 19, 10)
    bob = 1 if frame == 1 else 0
    hop = 1 if frame == 3 else 0
    y = -bob - hop
    for i, x in enumerate((4, 7, 13, 16)):                                    # legs (far pair darker)
        off = _walk_off(i, frame)
        c = COW_D if i in (1, 3) else COW
        d.line([x + off, 12 + y, x, 18 - hop], fill=OUT, width=3)
        d.line([x + off, 12 + y, x, 17 - hop], fill=c)
        d.point((x, 18 - hop), fill=(60, 48, 44)); d.point((x, 17 - hop), fill=(90, 74, 66))   # hooves
    d.rounded_rectangle([2, 7 + y, 17, 13 + y], 2, fill=COW, outline=OUT)
    d.line([4, 12 + y, 15, 12 + y], fill=COW_D)
    d.line([4, 8 + y, 10, 8 + y], fill=COW_L)
    d.line([2, 8 + y, 1, 12 + y], fill=OUT); d.point((1, 13 + y), fill=(90, 80, 76))   # tail + tuft
    # hump + neck (greyer, like real zebu)
    d.polygon([(11, 8 + y), (12, 4 + y), (14, 3 + y), (16, 4 + y), (18, 7 + y), (18, 12 + y), (12, 9 + y)],
              fill=COW_X, outline=OUT)
    d.line([13, 4 + y, 14, 4 + y], fill=COW); d.point((12, 6 + y), fill=COW)
    d.polygon([(16, 10 + y), (18, 9 + y), (19, 14 + y), (17, 14 + y)], fill=COW_D, outline=OUT)   # dewlap
    # head, angled down-forward
    hy = 5 + y if frame != 3 else 3 + y
    d.polygon([(17, hy + 1), (20, hy), (21, hy + 2), (23, hy + 6), (22, hy + 8), (20, hy + 8), (17, hy + 5)],
              fill=COW, outline=OUT)
    d.line([18, hy + 2, 18, hy + 4], fill=COW_L)
    rect(d, 21, hy + 6, 2, 2, (226, 176, 160)); d.point((22, hy + 6), fill=OUT)            # pink muzzle
    if frame == 3: d.line([19, hy + 3, 20, hy + 3], fill=OUT)
    else: d.point((20, hy + 3), fill=OUT)
    d.polygon([(17, hy + 2), (14, hy + 4), (15, hy + 5), (17, hy + 4)], fill=COW_D, outline=OUT)   # droopy ear
    d.line([18, hy, 17, hy - 2], fill=OUT); d.point((17, hy - 1), fill=(230, 214, 180))   # short horns
    d.line([20, hy, 20, hy - 2], fill=OUT); d.point((20, hy - 1), fill=(230, 214, 180))
    if frame == 3: d.point((23, hy - 1), fill=(240, 100, 120)); d.point((22, hy - 2), fill=(240, 100, 120))
    return im


def _pig(frame):
    im, d = new(20, 16)
    _shadow(d, 10, 15, 8)
    bob = 1 if frame == 1 else 0
    hop = 1 if frame == 3 else 0
    y = -bob - hop
    for i, x in enumerate((4, 7, 12, 15)):
        off = _walk_off(i, frame)
        d.line([x + off, 11 + y, x, 13 - hop], fill=OUT, width=2)
        d.point((x + off + (0 if i < 2 else 0), 11 + y), fill=PIG_D)
        d.point((x, 13 - hop), fill=(110, 70, 70))
    d.ellipse([2, 4 + y, 17, 13 + y], fill=PIG_D, outline=OUT)
    d.ellipse([3, 5 + y, 15, 11 + y], fill=PIG)
    d.line([6, 6 + y, 11, 6 + y], fill=PIG_L); d.point((5, 7 + y), fill=PIG_L)
    # curly tail
    d.point((1, 7 + y), fill=OUT); d.point((0, 6 + y), fill=OUT); d.point((1, 5 + y), fill=OUT)
    # head
    hx, hy = 13, 4 + y
    d.ellipse([hx, hy, hx + 5, hy + 6], fill=PIG, outline=OUT)
    d.rectangle([hx + 5, hy + 2, hx + 6, hy + 5], fill=PIG_D, outline=OUT)      # snout
    d.point((hx + 6, hy + 3), fill=(150, 80, 90))
    d.polygon([(hx + 1, hy + 1), (hx + 2, hy - 2), (hx + 4, hy + 1)], fill=PIG_D, outline=OUT)   # ear
    if frame == 3: d.line([hx + 3, hy + 3, hx + 4, hy + 3], fill=OUT); d.point((hx + 2, hy + 4), fill=(240, 120, 130))
    else: d.point((hx + 4, hy + 3), fill=OUT)
    return im


def _goat(frame):
    im, d = new(18, 18)
    _shadow(d, 9, 17, 7)
    bob = 1 if frame == 1 else 0
    hop = 2 if frame == 3 else 0
    y = -bob - hop
    for i, x in enumerate((4, 6, 11, 13)):
        off = _walk_off(i, frame)
        d.line([x + off, 12 + y, x, 15 - (1 if frame == 3 else 0)], fill=OUT)
        d.point((x + off, 12 + y), fill=WHITE if i < 2 else GOAT_D)
    d.rounded_rectangle([2, 7 + y, 14, 12 + y], 2, fill=GOAT, outline=OUT)
    rect(d, 3, 8 + y, 5, 3, WHITE)                                            # white rump patch
    d.line([4, 11 + y, 13, 11 + y], fill=GOAT_D); d.line([8, 8 + y, 12, 8 + y], fill=GOAT_L)
    d.line([2, 7 + y, 1, 5 + y], fill=OUT); d.point((1, 5 + y), fill=GOAT)     # perky tail
    # neck + head
    hx, hy = 12, 2 + y
    d.polygon([(12, 8 + y), (13, 5 + y), (15, 5 + y), (15, 9 + y)], fill=GOAT, outline=OUT)
    d.rounded_rectangle([hx + 1, hy + 1, hx + 5, hy + 5], 1, fill=GOAT, outline=OUT)
    d.line([hx + 4, hy + 2, hx + 4, hy + 4], fill=WHITE)                      # white blaze
    d.point((hx + 5, hy + 4), fill=OUT)
    d.line([hx + 4, hy + 6, hx + 4, hy + 8], fill=WHITE_D); d.point((hx + 4, hy + 8), fill=OUT)   # beard
    d.line([hx + 2, hy + 1, hx, hy - 1], fill=OUT); d.point((hx + 1, hy), fill=(220, 206, 170))   # horn
    d.line([hx + 1, hy + 2, hx - 1, hy + 3], fill=GOAT_D); d.point((hx - 1, hy + 3), fill=OUT)    # ear
    if frame == 3: d.line([hx + 2, hy + 2, hx + 3, hy + 2], fill=OUT)
    else: d.point((hx + 3, hy + 2), fill=OUT)
    return im


# ================================================================== 4) product icons
def _p_egg():
    im, d = new()
    d.ellipse([4, 3, 12, 14], fill=(170, 112, 66), outline=OUT)
    d.ellipse([5, 4, 10, 12], fill=(204, 146, 92))
    d.point((6, 6), fill=(240, 200, 150)); d.point((6, 7), fill=(226, 180, 128)); d.point((7, 5), fill=(226, 180, 128))
    d.point((9, 10), fill=(184, 126, 78))
    return im


def _p_duck_egg():
    im, d = new()
    d.ellipse([3, 1, 13, 15], fill=(176, 204, 210), outline=OUT)
    d.ellipse([4, 2, 11, 13], fill=(216, 236, 236))
    d.point((6, 4), fill=WHITE); d.point((6, 5), fill=(240, 250, 248)); d.point((7, 4), fill=(240, 250, 248))
    d.point((10, 11), fill=(180, 206, 210))
    return im


def _bottle(d, x0, x1, y0, cap, label):
    neck = (x0 + x1) // 2
    d.rectangle([neck - 1, y0, neck + 1, y0 + 3], fill=(236, 240, 236), outline=OUT)
    d.rounded_rectangle([x0, y0 + 3, x1, 14], 2, fill=WHITE, outline=OUT)
    d.line([x0 + 1, y0 + 4, x0 + 1, 13], fill=(255, 255, 250))
    d.line([x1 - 1, y0 + 5, x1 - 1, 13], fill=WHITE_D)
    d.rectangle([neck - 2, y0 - 2, neck + 2, y0], fill=cap, outline=OUT)
    rect(d, x0 + 1, y0 + 7, x1 - x0 - 1, 3, label)


def _p_milk():
    im, d = new()
    _bottle(d, 3, 12, 3, (60, 120, 200), (110, 170, 230))
    d.point((5, 9), fill=WHITE)
    return im


def _p_goat_milk():
    im, d = new()
    _bottle(d, 5, 11, 5, (200, 60, 54), (232, 196, 120))
    return im


def _p_feed():
    im, d = new()
    d.polygon([(3, 5), (6, 3), (10, 3), (13, 5), (14, 14), (2, 14)], fill=(196, 160, 96), outline=OUT)
    for y in range(6, 14, 2):                                                  # weave
        for x in range(3 + (y // 2) % 2, 14, 2): d.point((x, y), fill=(170, 134, 76))
    d.line([3, 6, 3, 13], fill=(222, 190, 126))
    d.line([6, 3, 10, 3], fill=(150, 116, 64)); rect(d, 5, 1, 6, 2, (232, 210, 160))   # bran spilling
    d.point((6, 1), fill=(206, 178, 120)); d.point((9, 2), fill=(206, 178, 120))
    d.rectangle([5, 8, 11, 11], fill=KRAMA, outline=OUT); d.line([6, 9, 10, 9], fill=(240, 140, 120))
    return im


def _p_fish_fry():
    im, d = new()
    d.polygon([(4, 4), (12, 4), (14, 9), (13, 14), (3, 14), (2, 9)], fill=(150, 210, 236), outline=OUT)
    d.polygon([(3, 8), (13, 8), (13, 13), (3, 13)], fill=(86, 160, 214))
    d.line([3, 8, 13, 8], fill=(200, 236, 250))
    d.line([3, 5, 3, 7], fill=WHITE)
    rect(d, 6, 1, 4, 3, (220, 210, 190)); d.rectangle([6, 1, 9, 3], outline=OUT); d.line([5, 3, 10, 3], fill=KRAMA)   # tied neck
    for (x, y) in ((5, 10), (9, 9), (8, 12)):
        d.line([x, y, x + 1, y], fill=(250, 170, 70)); d.point((x + 2, y), fill=(200, 110, 50))
    d.point((11, 11), fill=WHITE)
    return im


def _p_hay():
    im, d = new()
    S, S_D, S_L = (226, 196, 108), (184, 150, 70), (246, 226, 150)
    for i, x in enumerate(range(2, 14)):
        d.line([x, 2 + (i * 7) % 3, x + (1 if i % 2 else -1), 14 - (i * 5) % 2], fill=S if i % 3 else S_D)
    d.line([2, 2, 2, 14], fill=OUT); d.line([14, 3, 14, 14], fill=OUT)
    for x in (4, 7, 10): d.line([x, 3, x, 6], fill=S_L)
    d.rectangle([1, 8, 14, 10], fill=(140, 98, 56), outline=OUT)              # straw tie
    d.line([2, 9, 13, 9], fill=(176, 128, 80))
    for x in range(2, 15, 2): d.point((x, 1 + x % 3), fill=S_D); d.point((x, 15), fill=S_D)
    return im


def _p_gold_chi():
    im, d = new()
    d.polygon([(1, 11), (4, 6), (15, 6), (12, 11)], fill=(236, 186, 52), outline=OUT)   # top face
    d.polygon([(1, 11), (12, 11), (12, 14), (1, 14)], fill=(196, 142, 32), outline=OUT)  # front
    d.polygon([(12, 11), (15, 6), (15, 9), (12, 14)], fill=(160, 110, 24), outline=OUT)  # side
    d.line([4, 7, 13, 7], fill=(255, 236, 140)); d.line([3, 8, 5, 8], fill=(255, 250, 210))
    d.rectangle([6, 8, 9, 9], outline=(200, 146, 30))                          # stamp
    d.line([2, 12, 10, 12], fill=(232, 182, 60))
    d.point((13, 2), fill=WHITE); d.point((12, 3), fill=(255, 240, 170)); d.point((14, 3), fill=(255, 240, 170)); d.point((13, 4), fill=(255, 240, 170))
    return im


_PRODUCTS = {"egg": _p_egg, "duck_egg": _p_duck_egg, "milk": _p_milk, "goat_milk": _p_goat_milk, "feed": _p_feed,
             "fish_fry": _p_fish_fry, "hay": _p_hay, "gold_chi": _p_gold_chi}


# ================================================================== icon dispatcher
def icon_v10(name):
    if name in _PROD_ICON:
        im, d = new(); _PROD_ICON[name](d); return im
    if name.startswith("seed_") and name[5:] in _PROD_ICON:
        return _seed_packet(name[5:], CROP_COL_V10[name[5:]])
    if name in _FRUIT_ICON:
        im, d = new(); _FRUIT_ICON[name](d); return im
    if name.startswith("sapling_") and name[8:] in FRUIT_TREES:
        return _sapling_icon(name[8:])
    if name in _PRODUCTS:
        return _PRODUCTS[name]()
    raise KeyError(name)


ICONS_V10 = (list(NEW_CROPS) + ["seed_" + c for c in NEW_CROPS] + list(FRUIT_TREES)
             + ["sapling_" + k for k in FRUIT_TREES] + list(_PRODUCTS))


# ================================================================== animal dispatcher
_old_animal = _A.animal


def animal(skin, frame):
    if skin in ("cow", "pig", "goat"): return {"cow": _cow, "pig": _pig, "goat": _goat}[skin](frame)
    return _old_animal(skin, frame)


_A.animal = animal
for _s in ("cow", "pig", "goat"):
    if _s not in _A.ANIMAL_SKINS: _A.ANIMAL_SKINS.append(_s)
