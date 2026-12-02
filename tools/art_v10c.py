"""v0.10 art pack C: street food and drink icons, the clothes-shop shirt icon, and the new people of Srok Srae
(Village Chief, Achar Sok, wandering villagers with walk frames, children)."""
from art import *
import art as _A


def _sh(c, f): return tuple(max(0, min(255, int(v * f))) for v in c[:3])


# ================================================================== food + drink icons (16x16)
def _bowl(d, col=(236, 232, 220), y=8):
    d.chord([1, y - 4, 14, y + 7], 0, 180, fill=col, outline=OUT)
    d.line([3, y + 2, 12, y + 2], fill=_sh(col, 0.85))
    rect(d, 5, y + 7, 6, 2, _sh(col, 0.8)); d.line([5, y + 9, 10, y + 9], fill=OUT)


def _cup(d, drink, ice=True, straw=(230, 70, 80), lid=False):
    d.polygon([(3, 3), (12, 3), (11, 15), (4, 15)], fill=(220, 236, 244), outline=OUT)
    d.polygon([(4, 5), (11, 5), (10, 14), (5, 14)], fill=drink)
    d.line([5, 6, 5, 13], fill=_sh(drink, 1.25))
    if ice:
        for (x, y) in ((6, 6), (8, 8), (6, 10)): rect(d, x, y, 2, 2, (236, 246, 250))
    if straw: d.line([9, 0, 8, 6], fill=straw, width=2)
    if lid: d.line([2, 3, 13, 3], fill=OUT)


def _f_bai_sach_chrouk(d):     # pork and broken rice, with pickles
    d.ellipse([0, 4, 15, 14], fill=(236, 232, 220), outline=OUT)
    d.ellipse([2, 6, 9, 12], fill=(250, 250, 244))
    for (x, y) in ((3, 7), (5, 9), (7, 7), (4, 11)): d.point((x, y), fill=(220, 214, 196))
    d.polygon([(8, 6), (13, 7), (12, 11), (8, 10)], fill=(184, 96, 52), outline=(120, 58, 30))
    d.line([9, 8, 12, 8], fill=(220, 140, 80))
    d.point((11, 12), fill=(110, 170, 70)); d.point((12, 12), fill=(230, 150, 70))


def _f_kuy_teav(d):           # noodle soup
    _bowl(d, (240, 236, 226), 7)
    d.chord([2, 3, 13, 11], 180, 360, fill=(214, 168, 96))
    for x in (4, 7, 10): d.arc([x - 2, 4, x + 2, 9], 0, 180, fill=(250, 244, 220))
    d.point((5, 5), fill=(90, 170, 70)); d.point((10, 6), fill=(90, 170, 70)); d.point((8, 5), fill=(200, 80, 70))
    d.line([11, 0, 14, 6], fill=WOOD_D); d.line([13, 0, 15, 5], fill=WOOD_D)


def _f_num_banh_chok(d):      # rice noodles with green fish curry
    _bowl(d, (236, 232, 220), 7)
    d.chord([2, 3, 13, 11], 180, 360, fill=(170, 196, 90))
    for x in range(3, 13, 2): d.line([x, 4, x + 1, 7], fill=(250, 248, 232))
    d.point((6, 4), fill=(230, 210, 80)); d.point((10, 5), fill=(200, 70, 70))


def _f_lok_lak(d):            # beef lok lak: beef cubes, egg, tomato on a plate
    d.ellipse([0, 4, 15, 14], fill=(240, 240, 234), outline=OUT)
    for (x, y) in ((3, 7), (6, 6), (5, 9), (8, 8)): rect(d, x, y, 3, 2, (126, 56, 36)); d.point((x, y), fill=(170, 90, 60))
    d.ellipse([9, 5, 14, 10], fill=(252, 252, 246), outline=(200, 196, 180)); d.ellipse([10, 6, 12, 8], fill=GOLD)
    d.ellipse([9, 10, 12, 13], fill=(220, 60, 50)); d.point((4, 11), fill=(110, 180, 70)); d.point((6, 12), fill=(110, 180, 70))


def _f_nom_pang(d):           # Khmer baguette sandwich
    d.polygon([(1, 10), (4, 5), (14, 3), (15, 6), (12, 11), (2, 13)], fill=(226, 166, 80), outline=OUT)
    d.line([3, 9, 13, 5], fill=(110, 170, 70)); d.line([3, 10, 13, 6], fill=(200, 80, 60))
    for x in (5, 8, 11): d.line([x, 6 - (x - 5) // 4, x + 1, 5 - (x - 5) // 4], fill=(246, 206, 130))


def _f_water(d):              # bottle of water
    d.rectangle([5, 1, 9, 2], fill=(60, 110, 200), outline=OUT)
    d.polygon([(5, 3), (9, 3), (11, 6), (11, 15), (3, 15), (3, 6)], fill=(196, 228, 248), outline=OUT)
    rect(d, 4, 8, 7, 4, (80, 150, 220)); d.line([5, 4, 4, 14], fill=(240, 250, 255))


def _f_iced_coffee(d):        # kafe toek doh koh toek kork
    _cup(d, (150, 96, 56))
    d.line([4, 13, 10, 13], fill=(230, 210, 170)); d.line([5, 12, 10, 12], fill=(200, 160, 110))


def _f_sugarcane_juice(d):    # tuk ampov
    _cup(d, (210, 214, 120), straw=(90, 160, 70))
    d.point((10, 6), fill=(240, 220, 90))


def _f_iced_tea(d):
    _cup(d, (196, 110, 50), straw=None)
    d.point((10, 4), fill=(120, 200, 80)); d.line([10, 4, 12, 2], fill=(90, 160, 60))


def _f_num_krok(d):           # coconut rice cakes, in pairs
    for i, (x, y) in enumerate(((1, 6), (8, 6), (4, 10))):
        d.ellipse([x, y, x + 6, y + 4], fill=(250, 236, 200), outline=OUT)
        d.ellipse([x + 1, y + 1, x + 5, y + 2], fill=(246, 214, 130))
        d.point((x + 3, y + 1), fill=(110, 170, 70))


def _f_fruit_shake(d):        # tuk krolok
    _cup(d, (240, 150, 170), straw=(80, 160, 210))
    d.ellipse([9, 1, 13, 5], fill=(246, 188, 52), outline=OUT)


def _f_kdam_chha(d):          # Kep crab fried with Kampot pepper
    d.ellipse([0, 5, 15, 15], fill=(240, 240, 234), outline=OUT)
    d.ellipse([3, 6, 12, 12], fill=(220, 80, 50), outline=(140, 40, 24))
    for (x, y) in ((2, 8), (13, 8), (2, 11), (13, 11)): d.point((x, y), fill=(200, 60, 40))
    d.point((6, 8), fill=(250, 170, 130))
    for (x, y) in ((5, 11), (8, 10), (10, 11), (7, 12)): d.point((x, y), fill=(90, 150, 52))


def _f_grilled_squid(d):
    d.line([1, 15, 14, 2], fill=WOOD_L)
    d.polygon([(4, 9), (9, 3), (12, 5), (7, 11)], fill=(230, 170, 120), outline=OUT)
    for i in range(3): d.line([4 - i, 10 + i, 2 - i, 13], fill=(210, 140, 96))
    d.line([6, 8, 10, 4], fill=(170, 100, 60))


def _f_shirt(d):              # a white shirt, tinted per outfit at runtime
    d.polygon([(4, 2), (6, 1), (10, 1), (12, 2), (15, 5), (13, 8), (12, 7), (12, 15), (4, 15), (4, 7), (3, 8), (1, 5)],
              fill=(250, 250, 250), outline=OUT)
    d.line([8, 2, 8, 14], fill=(210, 210, 210)); d.line([6, 1, 8, 4], fill=OUT); d.line([10, 1, 8, 4], fill=OUT)
    for y in (6, 9, 12): d.point((9, y), fill=(190, 190, 190))


def _f_chi_bundle(d):         # a stack of gold chi leaves (for the goldsmith menu)
    for i, y in enumerate((10, 7, 4)):
        d.polygon([(2, y + 2), (6, y), (14, y), (10, y + 2)], fill=GOLD, outline=GOLD_D)
        d.line([4, y + 1, 12, y + 1], fill=(252, 232, 140))


FOODS_V10 = {"bai_sach_chrouk": _f_bai_sach_chrouk, "kuy_teav": _f_kuy_teav, "num_banh_chok": _f_num_banh_chok,
             "lok_lak": _f_lok_lak, "nom_pang": _f_nom_pang, "water": _f_water, "iced_coffee": _f_iced_coffee,
             "sugarcane_juice": _f_sugarcane_juice, "iced_tea": _f_iced_tea, "num_krok": _f_num_krok,
             "fruit_shake": _f_fruit_shake, "kdam_chha": _f_kdam_chha, "grilled_squid": _f_grilled_squid,
             "shirt": _f_shirt, "chi_bundle": _f_chi_bundle}


def icon_food(name):
    im, d = new(); FOODS_V10[name](d); return im


# ================================================================== people
# look: skin, hair style (0 = none), hair col, shirt style, shirt col, pants style, pants col, hat (0 = none)
SK = [(232, 190, 150), (206, 150, 104), (176, 120, 84), (150, 98, 66), (124, 80, 56)]
BLK, GRY = (34, 30, 30), (176, 176, 180)
VILLAGER_LOOKS = {
    "chief":     (SK[2], 1, GRY, 2, (236, 232, 220), 1, (60, 60, 76), 0),
    "achar":     (SK[1], 1, (210, 210, 214), 4, (250, 250, 246), 1, (250, 250, 246), 0),
    "man1":      (SK[3], 2, BLK, 1, (70, 130, 180), 1, (70, 62, 52), 1),
    "man2":      (SK[2], 1, BLK, 3, (200, 60, 60), 2, (60, 70, 100), 0),
    "man3":      (SK[4], 1, (60, 44, 36), 2, (96, 160, 80), 1, (90, 80, 70), 2),
    "woman1":    (SK[1], 3, BLK, 4, (232, 120, 160), 3, (122, 82, 168), 0),
    "woman2":    (SK[2], 4, BLK, 1, (56, 150, 146), 3, (140, 60, 50), 1),
    "woman3":    (SK[0], 5, (84, 52, 36), 2, (240, 160, 50), 1, (56, 56, 66), 3),
    "grandma":   (SK[2], 4, GRY, 4, (128, 70, 150), 3, (60, 50, 80), 0),
    "kid_boy":   (SK[3], 2, BLK, 1, (240, 200, 60), 2, (64, 118, 182), 0),
    "kid_girl":  (SK[1], 5, BLK, 1, (232, 120, 160), 2, (200, 52, 56), 0),
    "kid_small": (SK[2], 1, (60, 44, 36), 1, (96, 160, 80), 2, (140, 100, 64), 0),
    "vendor_f":  (SK[1], 4, BLK, 1, (240, 240, 236), 3, (60, 100, 150), 0),
    "vendor_m":  (SK[2], 1, BLK, 2, (240, 240, 236), 1, (56, 56, 66), 0),
    # shopkeepers (v0.10)
    "srey":      (SK[1], 4, BLK, 1, (240, 240, 236), 3, (60, 100, 150), 0),
    "vuth":      (SK[2], 2, BLK, 3, (60, 60, 70), 1, (90, 70, 50), 0),
    "chantrea":  (SK[0], 3, (60, 40, 30), 4, (214, 42, 110), 3, (240, 186, 46), 3),
    "meas":      (SK[3], 1, GRY, 2, (240, 200, 90), 1, (60, 60, 76), 0),
    "chea":      (SK[4], 1, BLK, 1, (140, 100, 64), 2, (64, 118, 182), 1),
    "nimol":     (SK[2], 5, BLK, 3, (56, 150, 146), 2, (240, 240, 236), 1),
}
KIDS = ("kid_boy", "kid_girl", "kid_small")
WANDERERS = ["man1", "man2", "man3", "woman1", "woman2", "woman3", "grandma", "kid_boy", "kid_girl", "kid_small"]
_A.NPC_LOOKS.update(VILLAGER_LOOKS)
for _n in ("chief", "achar", "vendor_f", "vendor_m", "srey", "vuth", "chantrea", "meas", "chea", "nimol"):
    if _n not in _A.NPCS: _A.NPCS.append(_n)

_old_npc_sprite = _A.npc_sprite


def villager_frame(nid, direction, frame=0):
    """16x24 villager sprite; frames 0..3 walk. Children are drawn smaller."""
    skin, hs, hairc, ss, shirtc, ps, pantc, hat = _A.NPC_LOOKS[nid]
    im = Image.new("RGBA", (16, 24), (0, 0, 0, 0))
    im.alpha_composite(player_layer("shadow", 1, direction, frame))
    body = Image.new("RGBA", (16, 24), (0, 0, 0, 0))
    body.alpha_composite(_A._tint(player_layer("skin", 1, direction, frame), skin))
    body.alpha_composite(_A._tint(player_layer("pants", ps, direction, frame), pantc))
    body.alpha_composite(_A._tint(player_layer("shirt", ss, direction, frame), shirtc))
    body.alpha_composite(player_layer("face", 1, direction, frame))
    if hs: body.alpha_composite(_A._tint(player_layer("hair", hs, direction, frame), hairc))
    if hat: body.alpha_composite(player_layer("hat", hat, direction, frame))
    d = ImageDraw.Draw(body)
    if nid == "chief":
        for x in range(4, 12): d.point((x, 12), fill=KRAMA if x % 2 else WHITE)   # krama sash
        if direction == "down": d.line([6, 9, 9, 9], fill=GRY)
    elif nid == "achar":
        d.line([4, 12, 11, 17], fill=(220, 220, 214))                          # white shawl of the lay leader
        if direction != "up": d.point((5, 7), fill=(90, 90, 90)); d.point((10, 7), fill=(90, 90, 90))
    elif nid == "grandma":
        for x in range(4, 12): d.point((x, 12), fill=KRAMA if x % 2 else WHITE)
    elif nid in ("vendor_f", "vendor_m", "srey", "vuth"):
        rect(d, 5, 13, 6, 5, (250, 250, 246))                                  # apron
    elif nid == "meas" and direction != "up":
        d.point((5, 13), fill=GOLD); d.point((10, 13), fill=GOLD)
    if nid in KIDS:
        body = body.resize((13, 19), Image.NEAREST)
        im.alpha_composite(body, (2 if nid != "kid_small" else 2, 5))
    else:
        im.alpha_composite(body)
    return im


def npc_sprite(nid, direction):
    if nid in VILLAGER_LOOKS: return villager_frame(nid, direction, 0)
    return _old_npc_sprite(nid, direction)


_A.npc_sprite = npc_sprite

_old_portrait = _A.portrait


def portrait(nid, mood="neutral"):
    im = _old_portrait(nid, mood)
    if nid not in VILLAGER_LOOKS: return im
    d = ImageDraw.Draw(im)
    skin = VILLAGER_LOOKS[nid][0]
    if nid == "chief":     # grey hair, moustache, krama
        d.chord([11, 3, 37, 18], 180, 360, fill=GRY, outline=OUT)
        d.line([19, 27, 29, 27], fill=GRY, width=2)
        for x in range(12, 37):
            for y in (34, 35, 36): d.point((x, y), fill=KRAMA if (x // 2 + y) % 2 else WHITE)
    elif nid == "achar":   # short white hair, glasses, white shawl
        d.chord([11, 3, 37, 16], 180, 360, fill=(226, 226, 230), outline=OUT)
        d.ellipse([15, 16, 22, 23], outline=(70, 70, 76)); d.ellipse([26, 16, 33, 23], outline=(70, 70, 76))
        d.line([22, 19, 26, 19], fill=(70, 70, 76))
        d.polygon([(4, 47), (14, 35), (24, 47)], fill=(246, 246, 240), outline=OUT)
    elif nid in ("vendor_f", "srey", "chantrea", "nimol"):
        d.chord([10, 2, 38, 24], 180, 360, fill=BLK, outline=OUT)
        d.ellipse([16, -1, 32, 9], fill=BLK, outline=OUT)
    elif nid in ("vendor_m", "vuth", "meas", "chea"):
        d.chord([11, 3, 37, 17], 180, 360, fill=BLK, outline=OUT)
    return im


_A.portrait = portrait
