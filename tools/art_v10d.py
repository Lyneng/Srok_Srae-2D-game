"""v0.11 art pack D: cosy tool icons (shaded, auto-outlined), accessory icons for Sreypov's accessories shop,
and the "acc" player layer (sunglasses, gold necklace, krama scarf, jasmine garland, bamboo backpack)."""
from art import *
import art as _A

# ------------------------------------------------------------------ palettes (light, mid, dark)
IRON = ((236, 240, 244), (186, 192, 204), (122, 130, 148))
COPR = ((252, 200, 146), (222, 138, 76), (156, 82, 44))
WD = ((222, 168, 104), (176, 116, 64), (118, 74, 40))
BAMB = ((206, 222, 120), (156, 186, 80), (100, 130, 50))
KR = (204, 52, 58)
CAN_BLUE = ((150, 206, 222), (88, 150, 180), (52, 98, 130))


def _outline(im):
    """Give every opaque shape a 1px dark outline (stylize later tints it to the colour it borders)."""
    px = im.load(); w, h = im.size
    add = []
    for y in range(h):
        for x in range(w):
            if px[x, y][3]: continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                xx, yy = x + dx, y + dy
                if 0 <= xx < w and 0 <= yy < h and px[xx, yy][3] > 0 and px[xx, yy][:3] != OUT:
                    add.append((x, y)); break
    for p in add: px[p] = OUT + (255,)
    return im


def _handle(d, x0, y0, n, pal=WD, band=None):
    """2px-wide diagonal handle going up-right from (x0, y0) for n steps. band = step index of a krama wrap."""
    for i in range(n):
        x, y = x0 + i, y0 - i
        c0, c1 = pal[0], pal[1]
        if band is not None and i in (band, band + 1):
            c0, c1 = (KR, WHITE) if i == band else (WHITE, KR)
        d.point((x, y), fill=c0); d.point((x + 1, y), fill=c1); d.point((x + 1, y + 1), fill=pal[2])


def _t_hoe(m):
    im, d = new()
    _handle(d, 2, 13, 8, band=5)
    d.rectangle([9, 4, 11, 6], fill=m[2])                     # collar
    d.point((9, 4), fill=m[1])
    d.polygon([(11, 2), (14, 2), (14, 9), (12, 11), (11, 10)], fill=m[1])   # blade hangs down
    d.line([11, 3, 11, 9], fill=m[0]); d.line([12, 2, 14, 2], fill=m[0])
    d.line([14, 3, 14, 8], fill=m[2]); d.line([12, 10, 14, 8], fill=m[0])   # sharp edge glints
    return _outline(im)


def _t_can(m, paint):
    im, d = new()
    for x, y in ((4, 6), (4, 5), (5, 4), (6, 3), (7, 3), (8, 3), (9, 4), (10, 5), (10, 6)):   # handle loop
        d.point((x, y), fill=paint[2]); d.point((x, y - 1), fill=paint[1])
    d.rounded_rectangle([2, 6, 11, 14], 2, fill=paint[1])
    d.line([3, 7, 3, 13], fill=paint[0]); d.line([4, 6, 9, 6], fill=paint[0])
    d.line([11, 8, 11, 13], fill=paint[2]); d.line([4, 14, 10, 14], fill=paint[2])
    d.line([2, 10, 11, 10], fill=m[1]); d.line([2, 11, 11, 11], fill=m[2])          # metal band
    d.point((6, 8), fill=(250, 250, 240)); d.point((7, 8), fill=(255, 214, 90))     # little flower decal
    d.point((6, 12), fill=paint[0])
    for i in range(4):                                                                 # spout
        d.point((12 + i // 2 + (i % 2), 11 - i), fill=m[1]); d.point((12 + i // 2 + (i % 2), 12 - i), fill=m[2])
    d.rectangle([13, 5, 15, 7], fill=m[0]); d.point((15, 7), fill=m[2])               # rose
    return _outline(im)


def _t_axe(m):
    im, d = new()
    _handle(d, 3, 14, 8, band=5)
    d.polygon([(8, 4), (11, 1), (14, 2), (15, 6), (12, 9), (10, 8)], fill=m[1])
    d.line([11, 2, 8, 5], fill=m[0]); d.line([14, 2, 15, 5], fill=m[0])
    d.line([15, 6, 12, 9], fill=m[0]); d.line([10, 7, 12, 5], fill=m[2])
    d.rectangle([9, 5, 10, 6], fill=m[2])
    return _outline(im)


def _t_pick(m):
    im, d = new()
    _handle(d, 3, 14, 7, band=4)
    pts = [(1, 3), (3, 2), (5, 2), (7, 3), (9, 4), (11, 6), (12, 8), (13, 10), (14, 12)]
    for i, (x, y) in enumerate(pts):
        d.point((x, y), fill=m[0] if i < 5 else m[1]); d.point((x, y + 1), fill=m[1] if i < 5 else m[2])
        if 2 <= i <= 6: d.point((x + 1, y + 1), fill=m[2])
    d.rectangle([8, 5, 10, 7], fill=m[2]); d.point((8, 5), fill=m[1])
    return _outline(im)


def _t_knife(m):
    im, d = new()
    _handle(d, 2, 13, 4)
    d.point((3, 12), fill=GOLD); d.point((4, 11), fill=GOLD)                          # brass rivets
    d.rectangle([6, 8, 7, 10], fill=m[2])                                             # guard
    d.polygon([(7, 8), (13, 2), (15, 1), (14, 4), (8, 10)], fill=m[1])
    d.line([8, 7, 13, 2], fill=m[0]); d.line([9, 9, 14, 4], fill=m[2])
    d.point((14, 1), fill=(255, 255, 255))
    return _outline(im)


def _t_sickle(m):
    im, d = new()
    _handle(d, 2, 14, 4, band=1)
    d.arc([4, 1, 15, 12], 175, 385, fill=m[1], width=2)          # open crescent, tip curls down on the right
    d.arc([4, 1, 15, 12], 200, 300, fill=m[0], width=1)
    d.point((14, 10), fill=m[0]); d.point((13, 11), fill=m[1])
    d.rectangle([5, 9, 6, 10], fill=m[2])
    return _outline(im)


def _t_rod(body, fit):
    im, d = new()
    for i in range(13):
        x, y = 1 + i, 14 - i
        c = body[1] if i % 4 else fit
        d.point((x, y), fill=body[0] if i % 4 else fit); d.point((x + 1, y), fill=c)
    for i in range(3): d.point((1 + i, 14 - i), fill=KR); d.point((2 + i, 14 - i), fill=(150, 30, 34))   # grip wrap
    d.ellipse([4, 9, 7, 12], fill=IRON[1]); d.point((5, 10), fill=IRON[0])            # reel
    d.rectangle([12, 11, 14, 13], fill=(240, 60, 60)); d.line([12, 11, 14, 11], fill=WHITE)   # float
    _outline(im)
    d.line([14, 2, 14, 10], fill=(232, 232, 236))                                     # line (no outline)
    return im


TOOL_ICONS = {
    "hoe": lambda: _t_hoe(IRON), "copper_hoe": lambda: _t_hoe(COPR),
    "watering_can": lambda: _t_can(IRON, CAN_BLUE), "copper_can": lambda: _t_can(COPR, COPR),
    "axe": lambda: _t_axe(IRON), "copper_axe": lambda: _t_axe(COPR),
    "pickaxe": lambda: _t_pick(IRON), "copper_pickaxe": lambda: _t_pick(COPR),
    "knife": lambda: _t_knife(IRON), "sickle": lambda: _t_sickle(IRON),
    "bamboo_rod": lambda: _t_rod(BAMB, BAMB[2]), "copper_rod": lambda: _t_rod(WD, COPR[1]),
}


# ------------------------------------------------------------------ accessories
ACC_NAMES = ["sunglasses", "necklace", "scarf", "garland", "backpack"]
SHADE = (40, 36, 48); SHADE_L = (110, 150, 190)
NECK = (246, 200, 70); NECK_L = (255, 238, 150); NECK_D = (196, 140, 40)
JAS = (252, 250, 240); JAS_D = (220, 214, 196)
BASK = (214, 176, 104); BASK_D = (164, 126, 66); BASK_L = (236, 206, 140); STRAP = (122, 82, 46)


def _a_sunglasses(d):
    for x0 in (2, 9):
        d.rounded_rectangle([x0, 6, x0 + 4, 10], 1, fill=SHADE)
        d.point((x0 + 1, 7), fill=SHADE_L); d.point((x0 + 2, 7), fill=SHADE_L)
    d.line([7, 7, 8, 7], fill=SHADE); d.line([1, 6, 1, 7], fill=SHADE); d.line([14, 6, 14, 7], fill=SHADE)


def _a_necklace(d):
    d.arc([2, 1, 13, 12], 20, 160, fill=NECK, width=2)
    d.polygon([(7, 11), (9, 11), (10, 13), (8, 15), (6, 13)], fill=NECK)
    d.point((7, 12), fill=NECK_L); d.point((8, 14), fill=NECK_D)


def _a_scarf(d):
    for y in range(4, 9):
        for x in range(2, 14): d.point((x, y), fill=KR if (x // 2 + y // 2) % 2 else WHITE)
    for y in range(9, 15):
        for x in range(9, 12): d.point((x, y), fill=KR if (x + y // 2) % 2 else WHITE)
    for x in (9, 11): d.point((x, 15), fill=KR)


def _a_garland(d):
    for i, (x, y) in enumerate(((3, 3), (3, 5), (4, 7), (5, 9), (7, 10), (9, 10), (11, 9), (12, 7), (13, 5), (13, 3))):
        d.ellipse([x - 1, y - 1, x + 1, y + 1], fill=JAS); d.point((x, y), fill=JAS_D if i % 2 else (255, 230, 120))
    d.rectangle([7, 11, 8, 12], fill=(240, 90, 110)); d.line([7, 13, 7, 15], fill=(255, 214, 90)); d.line([8, 13, 8, 15], fill=(240, 90, 110))


def _a_backpack(d):
    d.polygon([(3, 4), (12, 4), (13, 14), (2, 14)], fill=BASK)
    for y in range(6, 14, 2): d.line([3, y, 12, y], fill=BASK_D)
    for x in range(4, 12, 3): d.line([x, 5, x, 13], fill=BASK_L)
    d.rectangle([2, 2, 13, 4], fill=BASK_L); d.line([2, 4, 13, 4], fill=BASK_D)
    d.line([5, 1, 5, 2], fill=STRAP); d.line([10, 1, 10, 2], fill=STRAP)


ACC_ICON_FN = {"sunglasses": _a_sunglasses, "necklace": _a_necklace, "scarf": _a_scarf, "garland": _a_garland,
               "backpack": _a_backpack}


def _h_straw(d):
    d.polygon([(1, 11), (8, 3), (14, 11)], fill=CONE)
    d.line([3, 9, 8, 4], fill=CONE_L); d.line([9, 5, 13, 10], fill=CONE_D)
    d.line([1, 11, 14, 11], fill=CONE_D); d.line([5, 12, 10, 12], fill=(150, 116, 60))


def _h_krama(d):
    for y in range(4, 11):
        for x in range(2, 14): d.point((x, y), fill=KR if (x + y) % 2 else WHITE)
    d.line([2, 4, 13, 4], fill=(150, 30, 34)); d.line([2, 10, 13, 10], fill=(150, 30, 34))
    d.rectangle([12, 10, 13, 13], fill=KR)


def _h_flower(d):
    for dx, dy in ((0, -3), (-3, 0), (3, 0), (0, 3), (-2, -2), (2, 2)):
        d.ellipse([7 + dx - 2, 7 + dy - 2, 7 + dx + 2, 7 + dy + 2], fill=(252, 244, 228))
    d.ellipse([5, 5, 9, 9], fill=(255, 210, 80)); d.point((6, 6), fill=(255, 240, 160))
    d.line([9, 10, 12, 13], fill=(96, 160, 80))


ACC_ICON_FN.update({"hat_straw": _h_straw, "hat_krama": _h_krama, "hat_flower": _h_flower})
ACC_ICONS = list(ACC_ICON_FN)


def icon_acc(name):
    im, d = new(); ACC_ICON_FN[name](d)
    return _outline(im)


def icon_tool(name):
    return TOOL_ICONS[name]()


# ------------------------------------------------------------------ the "acc" player layer (16x24, untinted)
def acc_layer(style, direction, frame):
    im, d = new(16, 24)
    b = _A._bob(frame)
    if style == 1:      # sunglasses
        if direction == "down":
            rect(d, 4, 7 + b, 3, 2, SHADE); rect(d, 9, 7 + b, 3, 2, SHADE)
            d.point((7, 7 + b), fill=SHADE); d.point((8, 7 + b), fill=SHADE)
            d.point((4, 7 + b), fill=SHADE_L); d.point((9, 7 + b), fill=SHADE_L)
            d.point((3, 7 + b), fill=SHADE); d.point((12, 7 + b), fill=SHADE)
        elif direction == "side":
            rect(d, 10, 7 + b, 3, 2, SHADE); d.point((10, 7 + b), fill=SHADE_L)
            d.line([7, 7 + b, 9, 7 + b], fill=SHADE)
        else:
            d.point((2, 7 + b), fill=SHADE); d.point((13, 7 + b), fill=SHADE)
    elif style == 2:    # gold necklace
        if direction == "down":
            for x, y in ((5, 12), (6, 13), (7, 13), (8, 13), (9, 13), (10, 12)): d.point((x, y + b), fill=NECK)
            d.point((7, 14 + b), fill=NECK_L); d.point((8, 14 + b), fill=NECK); d.point((8, 15 + b), fill=NECK_D)
        elif direction == "side":
            d.point((9, 12 + b), fill=NECK); d.point((10, 13 + b), fill=NECK); d.point((10, 14 + b), fill=NECK_L)
        else:
            d.line([6, 12 + b, 9, 12 + b], fill=NECK_D)
    elif style == 3:    # krama scarf
        x0, x1 = (5, 10) if direction == "side" else (4, 11)
        for x in range(x0, x1 + 1):
            for y in (11, 12): d.point((x, y + b), fill=KR if (x + y) % 2 else WHITE)
        if direction == "down":
            for y in range(13, 17): d.point((9, y + b), fill=KR if y % 2 else WHITE); d.point((10, y + b), fill=WHITE if y % 2 else KR)
        elif direction == "side":
            for y in range(13, 16): d.point((5, y + b), fill=KR if y % 2 else WHITE)
        else:
            for y in range(13, 16): d.point((7, y + b), fill=KR if y % 2 else WHITE); d.point((8, y + b), fill=WHITE if y % 2 else KR)
    elif style == 4:    # jasmine garland (phka malis)
        if direction == "down":
            pts = ((4, 12), (5, 13), (6, 14), (7, 15), (8, 15), (9, 14), (10, 13), (11, 12))
        elif direction == "side":
            pts = ((6, 12), (8, 13), (9, 14), (10, 13))
        else:
            pts = ((5, 12), (7, 12), (9, 12), (11, 12))
        for i, (x, y) in enumerate(pts): d.point((x, y + b), fill=JAS if i % 2 == 0 else JAS_D)
        if direction == "down":
            d.point((7, 16 + b), fill=(240, 90, 110)); d.point((8, 16 + b), fill=(255, 214, 90))
    elif style == 5:    # bamboo backpack
        if direction == "down":
            d.line([5, 12 + b, 5, 16 + b], fill=STRAP); d.line([10, 12 + b, 10, 16 + b], fill=STRAP)
            d.point((4, 11 + b), fill=BASK); d.point((11, 11 + b), fill=BASK)
        elif direction == "side":
            d.polygon([(1, 11 + b), (5, 11 + b), (5, 18 + b), (2, 18 + b)], fill=BASK, outline=OUT)
            for y in (13, 15, 17): d.line([2, y + b, 4, y + b], fill=BASK_D)
            d.line([1, 11 + b, 5, 11 + b], fill=BASK_L); d.line([6, 12 + b, 7, 15 + b], fill=STRAP)
        else:
            d.polygon([(4, 10 + b), (11, 10 + b), (12, 19 + b), (3, 19 + b)], fill=BASK, outline=OUT)
            for y in (12, 14, 16, 18): d.line([4, y + b, 11, y + b], fill=BASK_D)
            for x in (5, 8, 10): d.line([x, 11 + b, x, 18 + b], fill=BASK_L)
            d.rectangle([4, 10 + b, 11, 11 + b], fill=BASK_L, outline=OUT)
    return im


_A.LAYER_STYLES["acc"] = 5
_player_layer_v10 = _A.player_layer


def player_layer(layer, style, direction, frame):
    if layer == "acc": return acc_layer(style, direction, frame)
    return _player_layer_v10(layer, style, direction, frame)


_A.player_layer = player_layer


# ------------------------------------------------------------------ Sreypov, keeper of the accessories shop
VILLAGER_LOOKS["sreypov"] = ((228, 180, 136), 3, (34, 30, 30), 1, (232, 120, 160), 3, (122, 82, 168), 3)
_A.NPC_LOOKS["sreypov"] = VILLAGER_LOOKS["sreypov"]
if "sreypov" not in _A.NPCS: _A.NPCS.append("sreypov")


def accessories_shop(bg, fg, x0, y0):
    """A pink shophouse with a hanging sign showing a jasmine garland and sunglasses."""
    _A.shophouse(bg, fg, x0, y0, wall=(238, 188, 196))
    d = ImageDraw.Draw(bg)
    d.rectangle([x0 + 36, y0 + 61, x0 + 60, y0 + 76], fill=(122, 76, 44), outline=OUT)
    d.rectangle([x0 + 38, y0 + 63, x0 + 58, y0 + 74], fill=(250, 236, 206))
    g = icon_acc("garland"); s = icon_acc("sunglasses")
    s = s.crop((0, 4, 16, 12))
    bg.alpha_composite(g.resize((12, 12), Image.NEAREST), (x0 + 38, y0 + 63))
    bg.alpha_composite(s.resize((10, 5), Image.NEAREST), (x0 + 48, y0 + 66))
