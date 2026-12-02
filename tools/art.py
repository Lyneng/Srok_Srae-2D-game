"""Pixel-art painting library for Srok Srae (used by build_world.py).
Everything is drawn with Pillow at 1x (16 px tiles)."""
import math, random, zlib
from PIL import Image, ImageDraw

T = 16

# ------------------------------------------------------------------ palette
OUT = (52, 36, 32)
GR = [(112, 176, 84), (102, 166, 76), (124, 186, 92), (94, 154, 70)]
GR_D = (76, 132, 60)
GR_L = (150, 204, 104)
FG = [(98, 150, 70), (92, 142, 66), (106, 158, 76)]   # field grass
FOREST = [(84, 140, 66), (78, 132, 62), (92, 148, 72)]
PATH = (206, 170, 116); PATH_D = (182, 146, 96); PATH_L = (222, 190, 138)
SAND = (230, 210, 158); SAND_D = (212, 188, 136)
WAT = (60, 132, 190); WAT_D = (46, 108, 166); WAT_L = (128, 194, 228); FOAM = (214, 238, 246)
BANK = (140, 104, 66)
STONE = (196, 188, 172); STONE_D = (164, 154, 138); STONE_L = (216, 210, 196)
WOOD = (146, 96, 56); WOOD_D = (98, 62, 36); WOOD_L = (184, 130, 80)
ROOF_R = ((182, 64, 46), (128, 42, 32), (216, 100, 66))
ROOF_B = ((150, 90, 60), (104, 60, 40), (186, 122, 82))
ROOF_T = ((70, 120, 140), (46, 84, 104), (100, 156, 176))
GOLD = (236, 190, 60); GOLD_D = (180, 132, 34)
WHITE = (244, 238, 224); WHITE_D = (206, 196, 176)
LEAF = (62, 132, 56); LEAF_D = (40, 96, 44); LEAF_L = (104, 172, 76)
SKIN = (198, 142, 98); SKIN_D = (164, 110, 72)
KRAMA = (200, 50, 54)
SAFFRON = (232, 128, 40)


def rect(d, x, y, w, h, c):
    if w > 0 and h > 0:
        d.rectangle([x, y, x + w - 1, y + h - 1], fill=c)


def rng(*k):
    return random.Random(zlib.crc32(repr(k).encode()))


def new(w=T, h=T):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


# ================================================================== terrain tiles
_cache = {}

def tile(kind, variant, mask):
    """mask: 4-tuple of booleans (N,E,S,W) = neighbour is the SAME kind."""
    key = (kind, variant, mask)
    if key in _cache:
        return _cache[key]
    im, d = new()
    if kind in ("grass", "field", "forest"):
        _grass(d, variant, {"grass": GR, "field": FG, "forest": FOREST}[kind])
    elif kind == "path":
        _grass(d, variant % 3, GR)
        _inset_fill(d, mask, PATH, PATH_D, variant)
    elif kind == "sand":
        rect(d, 0, 0, T, T, SAND)
        r = rng("sand", variant)
        for _ in range(7):
            d.point((r.randrange(T), r.randrange(T)), fill=SAND_D)
    elif kind == "stone":
        rect(d, 0, 0, T, T, STONE)
        d.line([0, 0, 15, 0], fill=STONE_L); d.line([0, 0, 0, 15], fill=STONE_L)
        d.line([0, 15, 15, 15], fill=STONE_D); d.line([15, 0, 15, 15], fill=STONE_D)
        d.line([0, 7, 15, 7], fill=STONE_D)
        off = 4 if variant % 2 else 10
        d.line([off, 0, off, 7], fill=STONE_D); d.line([(off + 8) % 16, 8, (off + 8) % 16, 15], fill=STONE_D)
    elif kind == "water":
        _water(d, variant, mask)
    elif kind == "dock":
        rect(d, 0, 0, T, T, WOOD)
        for y in (0, 5, 10, 15):
            d.line([0, y, 15, y], fill=WOOD_D)
        r = rng("dock", variant)
        for _ in range(3):
            d.point((r.randrange(T), r.randrange(T)), fill=WOOD_L)
        if not mask[1]: d.line([15, 0, 15, 15], fill=WOOD_D)
        if not mask[3]: d.line([0, 0, 0, 15], fill=WOOD_D)
    _cache[key] = im
    return im


def _grass(d, v, pal):
    r = rng("grass", v, pal[0])
    rect(d, 0, 0, T, T, pal[0])
    for _ in range(9):
        d.point((r.randrange(T), r.randrange(T)), fill=r.choice(pal[1:]))
    for _ in range(2 if v % 3 else 3):
        x, y = r.randrange(1, 14), r.randrange(3, 15)
        d.point((x, y), fill=GR_D); d.point((x + 1, y - 1), fill=GR_D); d.point((x + 2, y), fill=GR_D)
        d.point((x + 1, y - 2), fill=GR_L)
    if v == 5:   # flowers
        for (fx, fy, c) in ((4, 5, (246, 226, 96)), (11, 10, (240, 240, 240))):
            for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
                d.point((fx + dx, fy + dy), fill=c)
            d.point((fx, fy), fill=(246, 168, 60))
    if v == 6:
        for (fx, fy) in ((6, 9), (12, 4)):
            for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
                d.point((fx + dx, fy + dy), fill=(236, 120, 170))
            d.point((fx, fy), fill=(250, 220, 120))


def _inset_fill(d, mask, c, cd, v):
    n, e, s, w = mask
    x0 = 0 if w else 3; x1 = 15 if e else 12
    y0 = 0 if n else 3; y1 = 15 if s else 12
    rect(d, x0, y0, x1 - x0 + 1, y1 - y0 + 1, c)
    # soften corners
    r = rng("p", v, mask)
    for _ in range(6):
        d.point((r.randrange(x0, x1 + 1), r.randrange(y0, y1 + 1)), fill=cd)
    for _ in range(3):
        d.point((r.randrange(x0, x1 + 1), r.randrange(y0, y1 + 1)), fill=PATH_L)
    if not n: d.line([x0, y0, x1, y0], fill=cd)
    if not s: d.line([x0, y1, x1, y1], fill=cd)
    if not w: d.line([x0, y0, x0, y1], fill=cd)
    if not e: d.line([x1, y0, x1, y1], fill=cd)


def _water(d, v, mask):
    rect(d, 0, 0, T, T, WAT)
    r = rng("w", v)
    for _ in range(5):
        d.point((r.randrange(T), r.randrange(T)), fill=WAT_D)
    if v % 2 == 0:
        x, y = r.randrange(1, 9), r.randrange(4, 12)
        d.line([x, y, x + 3, y], fill=WAT_L); d.point((x + 4, y - 1), fill=WAT_L)
    n, e, s, w = mask
    if not n:
        rect(d, 0, 0, T, 3, BANK); d.line([0, 3, 15, 3], fill=FOAM)
    if not s:
        d.line([0, 14, 15, 14], fill=FOAM); d.line([0, 15, 15, 15], fill=WAT_L)
    if not w:
        rect(d, 0, 0, 2, T, BANK); d.line([2, 0, 2, 15], fill=FOAM)
    if not e:
        rect(d, 14, 0, 2, T, BANK); d.line([13, 0, 13, 15], fill=FOAM)


# ================================================================== buildings (draw into zone layers)
def outline_rect(d, x, y, w, h, fill, edge=OUT):
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=fill, outline=edge)


def stilt_house(bg, fg, x0, y0, roof=ROOF_R):
    """6x6 tiles. bottom 4 rows block; stairs at tile columns +2,+3 bottom row."""
    db, df = ImageDraw.Draw(bg), ImageDraw.Draw(fg)
    db.ellipse([x0 + 4, y0 + 84, x0 + 92, y0 + 95], fill=(70, 112, 52, 160))
    for sx in (8, 30, 62, 84):
        outline_rect(db, x0 + sx, y0 + 50, 6, 42, WOOD_D)
        rect(db, x0 + sx + 1, y0 + 51, 2, 40, WOOD)
    db.arc([x0 + 36, y0 + 64, x0 + 60, y0 + 82], 0, 180, fill=KRAMA, width=2)
    db.ellipse([x0 + 14, y0 + 76, x0 + 26, y0 + 92], fill=(124, 72, 42), outline=OUT)
    db.ellipse([x0 + 16, y0 + 76, x0 + 24, y0 + 79], fill=(60, 40, 30))
    for i in range(6):
        rect(db, x0 + 34, y0 + 60 + i * 6, 28, 3, WOOD_L)
        rect(db, x0 + 34, y0 + 62 + i * 6, 28, 1, WOOD_D)
    outline_rect(db, x0 + 31, y0 + 54, 3, 40, WOOD_D)
    outline_rect(db, x0 + 62, y0 + 54, 3, 40, WOOD_D)
    # upper floor
    outline_rect(df, x0 + 4, y0 + 28, 88, 28, WOOD)
    for i in range(6, 88, 6):
        df.line([x0 + 4 + i, y0 + 29, x0 + 4 + i, y0 + 54], fill=WOOD_D)
    rect(df, x0 + 4, y0 + 53, 88, 3, WOOD_D)
    for wx in (12, 70):
        outline_rect(df, x0 + wx, y0 + 34, 14, 12, (64, 38, 22))
        rect(df, x0 + wx + 6, y0 + 35, 2, 10, WOOD_L)
        rect(df, x0 + wx - 1, y0 + 46, 16, 2, WOOD_L)
    outline_rect(df, x0 + 40, y0 + 32, 16, 22, (74, 42, 24))
    rect(df, x0 + 47, y0 + 33, 2, 20, WOOD_L)
    # roof
    r, rd, rl = roof
    df.polygon([(x0 - 3, y0 + 31), (x0 + 48, y0 + 1), (x0 + 99, y0 + 31)], fill=r, outline=OUT)
    df.polygon([(x0 + 12, y0 + 28), (x0 + 48, y0 + 7), (x0 + 84, y0 + 28)], fill=rl)
    for i in range(5):
        yy = y0 + 9 + i * 4
        half = (yy - y0 - 1) * 1.65
        df.line([x0 + 48 - half, yy, x0 + 48 + half, yy], fill=rd)
    df.line([(x0 + 48, y0 + 1), (x0 + 48, y0 - 4)], fill=GOLD, width=2)
    df.line([(x0 - 3, y0 + 31), (x0 - 7, y0 + 25)], fill=GOLD, width=2)
    df.line([(x0 + 99, y0 + 31), (x0 + 103, y0 + 25)], fill=GOLD, width=2)


def spirit_house(bg, fg, x0, y0):
    db, df = ImageDraw.Draw(bg), ImageDraw.Draw(fg)
    outline_rect(db, x0 + 6, y0 + 18, 4, 14, WHITE_D)
    outline_rect(db, x0 + 2, y0 + 15, 12, 4, WHITE_D)
    outline_rect(df, x0 + 3, y0 + 7, 10, 9, WHITE)
    outline_rect(df, x0 + 6, y0 + 9, 4, 7, (122, 40, 30))
    df.polygon([(x0 + 1, y0 + 8), (x0 + 8, y0), (x0 + 15, y0 + 8)], fill=SAFFRON, outline=OUT)
    df.point((x0 + 8, y0 - 1), fill=GOLD)
    df.point((x0 + 4, y0 + 14), fill=(255, 224, 100)); df.point((x0 + 12, y0 + 14), fill=(240, 120, 160))


def basket(bg, x0, y0):
    d = ImageDraw.Draw(bg)
    d.ellipse([x0 + 1, y0 + 4, x0 + 14, y0 + 15], fill=(190, 142, 82), outline=OUT)
    for i in range(4, 13, 3):
        d.line([x0 + i, y0 + 7, x0 + i, y0 + 14], fill=(150, 108, 60))
    d.ellipse([x0 + 3, y0 + 3, x0 + 12, y0 + 7], fill=(112, 76, 40), outline=OUT)


def banana(bg, fg, x0, y0):
    """1 tile wide, 2 tall (top tile = fg)."""
    db, df = ImageDraw.Draw(bg), ImageDraw.Draw(fg)
    rect(db, x0 + 7, y0 + 20, 3, 11, (112, 150, 72))
    for (ax, ay, bx, by, dd) in [(8, 18, 0, 9, df), (8, 18, 16, 8, df), (8, 16, 4, 1, df), (8, 16, 13, 1, df),
                                 (8, 21, 0, 23, db), (8, 21, 16, 23, db)]:
        dd.line([x0 + ax, y0 + ay, x0 + bx, y0 + by], fill=LEAF_L, width=3)
        dd.line([x0 + ax, y0 + ay, x0 + bx, y0 + by], fill=LEAF, width=1)


def market_stall(bg, fg, x0, y0):
    """5x4 tiles"""
    db, df = ImageDraw.Draw(bg), ImageDraw.Draw(fg)
    outline_rect(db, x0 + 4, y0 + 36, 72, 24, WOOD)
    rect(db, x0 + 5, y0 + 37, 70, 3, WOOD_L)
    for px in (6, 71):
        outline_rect(db, x0 + px, y0 + 18, 4, 44, WOOD_D)
    for i, col in enumerate([(222, 60, 50), (244, 184, 52), (92, 172, 72), (152, 92, 172)]):
        bx = x0 + 10 + i * 15
        db.ellipse([bx, y0 + 29, bx + 12, y0 + 40], fill=(176, 132, 72), outline=OUT)
        for k in range(4):
            db.point((bx + 3 + k * 2, y0 + 30), fill=col); db.point((bx + 4 + k * 2, y0 + 31), fill=col)
    # Yeay Sok
    db.ellipse([x0 + 52, y0 + 20, x0 + 62, y0 + 30], fill=SKIN, outline=OUT)
    rect(db, x0 + 54, y0 + 19, 7, 3, (226, 226, 226))
    outline_rect(db, x0 + 51, y0 + 29, 13, 8, (98, 62, 146))
    db.point((x0 + 55, y0 + 25), fill=OUT); db.point((x0 + 59, y0 + 25), fill=OUT)
    for i in range(10):
        col = KRAMA if i % 2 == 0 else WHITE
        df.polygon([(x0 + i * 8, y0 + 8), (x0 + i * 8 + 8, y0 + 8), (x0 + i * 8 + 8, y0 + 21), (x0 + i * 8, y0 + 21)], fill=col)
        df.pieslice([x0 + i * 8, y0 + 17, x0 + i * 8 + 8, y0 + 25], 0, 180, fill=col)
    df.line([x0, y0 + 8, x0 + 79, y0 + 8], fill=OUT)
    rect(df, x0, y0 + 5, 80, 3, WOOD_D)


def noodle_stall(bg, fg, x0, y0):
    """3x3 tiles: kuy teav cart"""
    db, df = ImageDraw.Draw(bg), ImageDraw.Draw(fg)
    outline_rect(db, x0 + 4, y0 + 24, 40, 18, (196, 64, 50))
    rect(db, x0 + 6, y0 + 26, 36, 4, (230, 110, 80))
    db.ellipse([x0 + 8, y0 + 40, x0 + 16, y0 + 47], fill=OUT); db.ellipse([x0 + 32, y0 + 40, x0 + 40, y0 + 47], fill=OUT)
    db.ellipse([x0 + 10, y0 + 18, x0 + 22, y0 + 26], fill=(180, 180, 190), outline=OUT)   # pot
    for i in range(3):
        db.line([x0 + 13 + i * 3, y0 + 16, x0 + 12 + i * 3, y0 + 11], fill=(230, 230, 236))
    outline_rect(df, x0 + 2, y0 + 4, 44, 10, (240, 200, 70))
    for i in range(0, 44, 8):
        rect(df, x0 + 2 + i, y0 + 5, 4, 8, (220, 90, 60))
    for px in (5, 41):
        rect(df, x0 + px, y0 + 14, 2, 10, WOOD_D)


def well(bg, x0, y0):
    """2x2 tiles water well (water source)"""
    d = ImageDraw.Draw(bg)
    d.ellipse([x0 + 2, y0 + 8, x0 + 29, y0 + 30], fill=STONE, outline=OUT)
    d.ellipse([x0 + 7, y0 + 12, x0 + 24, y0 + 25], fill=WAT_D)
    d.ellipse([x0 + 10, y0 + 15, x0 + 18, y0 + 20], fill=WAT_L)
    rect(d, x0 + 3, y0 + 1, 3, 16, WOOD_D); rect(d, x0 + 26, y0 + 1, 3, 16, WOOD_D)
    d.line([x0 + 4, y0 + 2, x0 + 28, y0 + 2], fill=WOOD, width=2)


def wat(bg, fg, x0, y0):
    """10x8 tiles pagoda (vihara)"""
    db, df = ImageDraw.Draw(bg), ImageDraw.Draw(fg)
    outline_rect(db, x0 + 2, y0 + 112, 156, 14, STONE_D)
    outline_rect(db, x0 + 8, y0 + 104, 144, 10, WHITE_D)
    outline_rect(db, x0 + 16, y0 + 60, 128, 46, WHITE)
    for px in range(20, 144, 18):
        rect(db, x0 + px, y0 + 61, 5, 44, (232, 222, 202))
        rect(db, x0 + px, y0 + 61, 5, 4, GOLD)
    outline_rect(db, x0 + 68, y0 + 70, 24, 36, (126, 40, 30))
    rect(db, x0 + 79, y0 + 71, 2, 34, GOLD)
    db.polygon([(x0 + 64, y0 + 70), (x0 + 80, y0 + 58), (x0 + 96, y0 + 70)], fill=GOLD, outline=GOLD_D)
    for i in range(3):
        outline_rect(db, x0 + 58 - i * 4, y0 + 106 + i * 6, 44 + i * 8, 6, STONE_L)
    for nx in (54, 102):   # naga balustrade
        db.line([x0 + nx, y0 + 124, x0 + nx + 4, y0 + 108], fill=GOLD, width=3)

    def tier(top, h, inset, col, cd):
        df.polygon([(x0 + inset, top + h), (x0 + 80, top), (x0 + 160 - inset, top + h)], fill=col, outline=OUT)
        df.line([(x0 + inset + 2, top + h - 1), (x0 + 158 - inset, top + h - 1)], fill=cd, width=2)
        df.line([(x0 + inset, top + h), (x0 + inset - 7, top + h - 9)], fill=GOLD, width=2)
        df.line([(x0 + 160 - inset, top + h), (x0 + 167 - inset, top + h - 9)], fill=GOLD, width=2)
    tier(y0 + 30, 32, 2, (216, 106, 42), (152, 62, 22))
    tier(y0 + 14, 26, 24, (234, 136, 50), (164, 82, 26))
    tier(y0 + 2, 20, 44, (216, 106, 42), (152, 62, 22))
    outline_rect(df, x0 + 78, y0 - 10, 4, 14, GOLD)
    df.ellipse([x0 + 72, y0 + 38, x0 + 88, y0 + 54], fill=GOLD, outline=GOLD_D)
    df.ellipse([x0 + 76, y0 + 42, x0 + 84, y0 + 50], fill=(250, 220, 120))


def stupa(bg, fg, x0, y0):
    """2x4 tiles chedi"""
    db, df = ImageDraw.Draw(bg), ImageDraw.Draw(fg)
    outline_rect(db, x0 + 2, y0 + 50, 28, 12, WHITE_D)
    outline_rect(db, x0 + 6, y0 + 38, 20, 14, WHITE)
    df.ellipse([x0 + 7, y0 + 22, x0 + 25, y0 + 40], fill=WHITE, outline=OUT)
    df.polygon([(x0 + 11, y0 + 24), (x0 + 16, y0 + 2), (x0 + 21, y0 + 24)], fill=GOLD, outline=GOLD_D)
    for i in range(3):
        df.line([x0 + 12 + i, y0 + 18 - i * 5, x0 + 20 - i, y0 + 18 - i * 5], fill=GOLD_D)


def big_tree(bg, fg, x0, y0, w=4, h=5, col=LEAF):
    """decor tree (bodhi) w x h tiles; trunk in bg bottom, crown in fg."""
    db, df = ImageDraw.Draw(bg), ImageDraw.Draw(fg)
    W, H = w * T, h * T
    db.ellipse([x0 + 8, y0 + H - 12, x0 + W - 8, y0 + H - 2], fill=(60, 100, 46, 170))
    outline_rect(db, x0 + W // 2 - 5, y0 + H - 30, 10, 26, (118, 84, 56))
    r = rng("tree", x0, y0)
    cx, cy = x0 + W // 2, y0 + (H - 24) // 2 + 4
    for i in range(14):
        a = r.random() * math.tau; rr = r.uniform(0.3, 0.9)
        ex, ey = cx + math.cos(a) * (W / 2 - 10) * rr, cy + math.sin(a) * (H / 2 - 18) * rr
        s = r.randrange(9, 15)
        df.ellipse([ex - s, ey - s, ex + s, ey + s], fill=LEAF_D, outline=OUT)
    for i in range(14):
        a = r.random() * math.tau; rr = r.uniform(0.2, 0.7)
        ex, ey = cx + math.cos(a) * (W / 2 - 14) * rr, cy - 3 + math.sin(a) * (H / 2 - 22) * rr
        s = r.randrange(7, 12)
        df.ellipse([ex - s, ey - s, ex + s, ey + s], fill=col)
        df.ellipse([ex - s + 3, ey - s + 2, ex, ey - 1], fill=LEAF_L)
    # prayer cloth around trunk (bodhi)
    rect(db, x0 + W // 2 - 6, y0 + H - 22, 12, 3, SAFFRON)


def long_boat(bg, x0, y0, col=(150, 40, 40)):
    """7x1 tiles race boat on water"""
    d = ImageDraw.Draw(bg)
    d.polygon([(x0 + 2, y0 + 6), (x0 + 110, y0 + 6), (x0 + 104, y0 + 12), (x0 + 8, y0 + 12)], fill=col, outline=OUT)
    d.line([x0 + 6, y0 + 7, x0 + 106, y0 + 7], fill=GOLD)
    d.line([x0 + 110, y0 + 6, x0 + 114, y0 + 0], fill=GOLD, width=2)   # naga head
    d.point((x0 + 113, y0 + 1), fill=KRAMA)
    for i in range(8, 100, 10):
        d.ellipse([x0 + i, y0 + 1, x0 + i + 4, y0 + 6], fill=(220, 180, 60) if i % 20 else KRAMA)


def fishing_hut(bg, fg, x0, y0):
    """3x4 tiles hut on stilts over water"""
    db, df = ImageDraw.Draw(bg), ImageDraw.Draw(fg)
    for sx in (6, 22, 38):
        outline_rect(db, x0 + sx, y0 + 34, 4, 28, WOOD_D)
    outline_rect(db, x0 + 2, y0 + 30, 44, 6, WOOD)
    outline_rect(df, x0 + 6, y0 + 16, 36, 16, WOOD)
    outline_rect(df, x0 + 18, y0 + 20, 10, 12, (70, 40, 24))
    df.polygon([(x0, y0 + 18), (x0 + 24, y0 + 2), (x0 + 48, y0 + 18)], fill=(196, 170, 100), outline=OUT)
    for i in range(3):
        df.line([x0 + 6 + i * 2, y0 + 15 - i * 3, x0 + 42 - i * 2, y0 + 15 - i * 3], fill=(160, 134, 70))


def fence_line(bg, x0, y0, n, horizontal=True):
    d = ImageDraw.Draw(bg)
    for i in range(n):
        px = x0 + (i * T if horizontal else 0); py = y0 + (0 if horizontal else i * T)
        outline_rect(d, px + 6, py + 2, 4, 13, WOOD)
        if horizontal:
            rect(d, px, py + 5, 16, 2, WOOD_L); rect(d, px, py + 10, 16, 2, WOOD_L)


# ================================================================== object sprites (separate images)
def obj_tree():
    im, d = new(32, 48)
    d.ellipse([6, 42, 26, 47], fill=(50, 90, 40, 150))
    outline_rect(d, 13, 28, 7, 18, (120, 84, 54))
    d.line([15, 30, 15, 44], fill=(150, 108, 70))
    r = rng("objtree")
    for _ in range(9):
        cx, cy, s = r.randrange(9, 23), r.randrange(10, 26), r.randrange(6, 9)
        d.ellipse([cx - s, cy - s, cx + s, cy + s], fill=LEAF_D, outline=OUT)
    for _ in range(9):
        cx, cy, s = r.randrange(10, 22), r.randrange(9, 22), r.randrange(4, 7)
        d.ellipse([cx - s, cy - s, cx + s, cy + s], fill=LEAF)
        d.ellipse([cx - s + 2, cy - s + 1, cx, cy - 1], fill=LEAF_L)
    for (x, y) in ((10, 18), (20, 14), (16, 24)):   # mangoes
        d.ellipse([x, y, x + 3, y + 4], fill=(240, 196, 60), outline=OUT)
    return im


def obj_palm(tapped=False):
    im, d = new(48, 80)
    d.ellipse([14, 74, 34, 79], fill=(50, 90, 40, 150))
    for y in range(18, 78):
        w = 6 if y < 60 else 7
        x = 21 - (1 if y > 60 else 0)
        d.line([x, y, x + w - 1, y], fill=(126, 94, 62))
        if y % 4 == 0:
            d.line([x, y, x + w - 1, y], fill=(98, 72, 48))
    d.line([20, 18, 20, 78], fill=OUT); d.line([28, 18, 28, 78], fill=OUT)
    cx, cy = 24, 16
    for i in range(20):
        a = i / 20 * math.tau
        rr = 15 + (i % 3)
        ex, ey = cx + math.cos(a) * rr, cy + math.sin(a) * rr * 0.75
        d.line([cx, cy, ex, ey], fill=OUT, width=5)
    for i in range(20):
        a = i / 20 * math.tau
        rr = 14 + (i % 3)
        ex, ey = cx + math.cos(a) * rr, cy + math.sin(a) * rr * 0.75
        d.line([cx, cy, ex, ey], fill=LEAF_D if i % 2 else LEAF, width=3)
    d.ellipse([cx - 7, cy - 6, cx + 7, cy + 6], fill=LEAF, outline=OUT)
    d.ellipse([cx - 4, cy - 5, cx + 1, cy - 1], fill=LEAF_L)
    for dx in (-4, 0, 4):
        d.ellipse([cx + dx - 2, cy + 5, cx + dx + 2, cy + 9], fill=(74, 42, 30), outline=OUT)
    if tapped:
        outline_rect(d, 26, 24, 4, 10, (196, 176, 100))   # bamboo tube
        d.line([22, 22, 28, 24], fill=WOOD_D)
    return im


def obj_bamboo():
    im, d = new(32, 40)
    d.ellipse([4, 34, 28, 39], fill=(50, 90, 40, 150))
    for i, x in enumerate((7, 12, 17, 22, 26)):
        top = 4 + (i % 3) * 4
        d.line([x, 37, x, top], fill=OUT, width=4)
        d.line([x, 37, x, top + 1], fill=(150, 186, 80), width=2)
        for y in range(top + 5, 36, 6):
            d.line([x - 1, y, x + 1, y], fill=(96, 130, 50))
        d.line([x, top + 2, x - 5, top + 6], fill=LEAF); d.line([x, top + 4, x + 5, top + 7], fill=LEAF_L)
    return im


def obj_rock(copper=False):
    im, d = new()
    d.ellipse([1, 11, 15, 15], fill=(50, 90, 40, 130))
    d.polygon([(2, 13), (3, 6), (7, 3), (12, 4), (14, 9), (13, 13)], fill=(150, 146, 140), outline=OUT)
    d.polygon([(4, 7), (7, 4), (11, 5), (9, 8)], fill=(186, 182, 176))
    d.line([6, 10, 9, 12], fill=(116, 112, 108))
    if copper:
        for p in ((5, 9), (10, 7), (11, 11), (7, 12)):
            d.point(p, fill=(226, 130, 60)); d.point((p[0] + 1, p[1]), fill=(250, 170, 90))
    return im


def obj_clay():
    im, d = new()
    d.ellipse([1, 6, 15, 15], fill=(170, 100, 66), outline=(120, 66, 40))
    d.ellipse([4, 8, 9, 11], fill=(196, 128, 88))
    d.point((11, 12), fill=(130, 76, 48))
    return im


def obj_weeds():
    im, d = new()
    for (x, h, c) in ((4, 9, LEAF), (7, 12, LEAF_L), (10, 10, LEAF), (12, 7, LEAF_D)):
        d.line([x, 15, x - 1, 15 - h], fill=c); d.line([x, 15, x + 2, 15 - h + 2], fill=c)
    d.point((7, 3), fill=(240, 230, 120))
    return im


def obj_workbench():
    im, d = new(16, 24)
    outline_rect(d, 0, 8, 16, 6, WOOD_L)
    rect(d, 1, 9, 14, 1, (210, 160, 104))
    outline_rect(d, 1, 14, 3, 9, WOOD_D); outline_rect(d, 12, 14, 3, 9, WOOD_D)
    d.line([3, 6, 9, 3], fill=(170, 170, 176), width=2); d.line([9, 3, 10, 7], fill=WOOD_D)   # saw
    outline_rect(d, 10, 4, 5, 4, (120, 120, 124))   # hammer head
    return im


def obj_fence():
    im, d = new(16, 24)
    outline_rect(d, 6, 6, 4, 17, WOOD)
    d.polygon([(6, 6), (8, 3), (10, 6)], fill=WOOD, outline=OUT)
    rect(d, 0, 11, 16, 3, WOOD_L); rect(d, 0, 17, 16, 3, WOOD_L)
    d.line([0, 13, 15, 13], fill=WOOD_D); d.line([0, 19, 15, 19], fill=WOOD_D)
    return im


def obj_scarecrow():
    im, d = new(16, 32)
    outline_rect(d, 7, 12, 3, 19, WOOD_D)
    outline_rect(d, 1, 14, 14, 3, WOOD)
    outline_rect(d, 3, 12, 10, 10, (90, 120, 170))   # shirt
    for i in range(10):
        d.point((3 + i, 12), fill=KRAMA if i % 2 == 0 else WHITE)   # krama
    d.ellipse([4, 4, 12, 12], fill=(220, 196, 130), outline=OUT)
    d.point((6, 8), fill=OUT); d.point((10, 8), fill=OUT); d.line([7, 10, 9, 10], fill=OUT)
    d.polygon([(1, 5), (8, 0), (15, 5)], fill=(226, 196, 120), outline=OUT)
    return im


def obj_sprinkler():
    im, d = new()
    d.ellipse([2, 10, 14, 15], fill=(50, 90, 40, 130))
    outline_rect(d, 6, 4, 4, 10, (176, 196, 96))
    d.line([6, 7, 9, 7], fill=(120, 140, 60))
    outline_rect(d, 2, 3, 12, 3, (176, 196, 96))
    for p in ((1, 1), (14, 1), (8, 0)):
        d.point(p, fill=WAT_L)
    return im


def obj_jar():
    im, d = new(16, 24)
    d.ellipse([1, 19, 15, 23], fill=(50, 90, 40, 130))
    d.ellipse([1, 6, 15, 22], fill=(130, 74, 42), outline=OUT)
    d.ellipse([4, 4, 12, 9], fill=(108, 60, 34), outline=OUT)
    d.ellipse([5, 5, 11, 8], fill=WAT_D)
    d.line([3, 13, 13, 13], fill=(170, 104, 62)); d.point((4, 10), fill=(176, 116, 74))
    return im


def obj_trap(full=False):
    im, d = new()
    d.ellipse([1, 4, 15, 13], fill=(200, 176, 108), outline=OUT)
    for x in range(3, 14, 3):
        d.line([x, 5, x, 12], fill=(150, 126, 70))
    d.ellipse([12, 6, 15, 11], fill=(150, 126, 70), outline=OUT)
    if full:
        d.ellipse([5, 7, 10, 10], fill=(180, 190, 200))
    return im


# ================================================================== soil / crops / cursor
def soil(wet):
    im, d = new()
    base, fur = ((92, 62, 40), (66, 42, 26)) if wet else ((140, 96, 60), (108, 72, 44))
    d.rectangle([1, 1, 14, 14], fill=base, outline=fur)
    for y in (4, 8, 12):
        d.line([2, y, 13, y], fill=fur)
    d.point((3, 2), fill=(170, 126, 86) if not wet else (110, 76, 52))
    return im


def cursor():
    im, d = new()
    c = (255, 255, 255, 235)
    for a, b in [((0, 0), (4, 0)), ((0, 0), (0, 4)), ((11, 0), (15, 0)), ((15, 0), (15, 4)),
                 ((0, 15), (4, 15)), ((0, 11), (0, 15)), ((11, 15), (15, 15)), ((15, 11), (15, 15))]:
        d.line([a, b], fill=c)
    return im


def crop_seed():
    im, d = new()
    d.ellipse([4, 9, 11, 14], fill=(110, 76, 48))
    for p in ((6, 10), (9, 11), (7, 12)):
        d.point(p, fill=(236, 214, 150))
    return im


def crop_sprout():
    im, d = new()
    d.ellipse([4, 11, 11, 15], fill=(110, 76, 48))
    d.line([8, 12, 8, 7], fill=LEAF)
    d.ellipse([3, 5, 8, 8], fill=LEAF_L, outline=LEAF_D); d.ellipse([8, 4, 13, 7], fill=LEAF, outline=LEAF_D)
    return im


def crop_dead():
    im, d = new()
    d.line([8, 15, 8, 6], fill=(140, 110, 60))
    d.line([8, 9, 3, 6], fill=(150, 120, 70)); d.line([8, 8, 13, 5], fill=(150, 120, 70))
    return im


def _tall(d, col, cold, h, head=None):
    for i, x in enumerate((3, 6, 8, 10, 13)):
        top = 15 - h + (i % 2) * 2
        d.line([x, 15, x + (1 if i > 2 else -1), top], fill=col if i % 2 else cold)
    if head:
        for x in (2, 5, 9, 12):
            d.line([x, 15 - h + 1, x + 2, 15 - h - 1], fill=head)


def _bush(d, r=5):
    d.ellipse([8 - r, 14 - 2 * r, 8 + r, 14], fill=LEAF, outline=LEAF_D)
    d.ellipse([8 - r + 2, 14 - 2 * r + 1, 8, 14 - r], fill=LEAF_L)
    d.line([8, 15, 8, 13], fill=(110, 80, 50))


def crop(name, ripe):
    im, d = new()
    if name == "chili":
        _bush(d, 6 if ripe else 4)
        if ripe:
            for (x, y) in ((4, 9), (11, 8), (7, 11), (10, 12)):
                d.line([x, y, x, y + 3], fill=(222, 40, 40))
    elif name in ("watermelon", "pumpkin"):
        d.line([1, 13, 15, 12], fill=LEAF_D)
        for (x, y) in ((2, 11), (6, 12), (12, 10)):
            d.ellipse([x, y - 2, x + 3, y + 1], fill=LEAF)
        if ripe and name == "watermelon":
            d.ellipse([3, 6, 13, 14], fill=(52, 132, 52), outline=OUT)
            for x in (5, 8, 11): d.line([x, 7, x, 13], fill=(30, 90, 30))
        if ripe and name == "pumpkin":
            d.ellipse([3, 6, 13, 14], fill=(232, 142, 40), outline=OUT)
            for x in (6, 10): d.line([x, 7, x, 13], fill=(190, 100, 30))
            d.line([8, 6, 9, 4], fill=(90, 130, 50))
    elif name == "lemongrass":
        _tall(d, (152, 202, 92), (112, 172, 72), 12 if ripe else 7)
    elif name == "rice":
        if ripe: _tall(d, (212, 182, 72), (182, 152, 52), 12, head=(242, 212, 112))
        else: _tall(d, (100, 182, 72), (80, 152, 60), 9)
    elif name == "morning_glory":
        for (a, b) in [((8, 15), (3, 8)), ((8, 15), (13, 7)), ((8, 15), (8, 5))]:
            d.line([a, b], fill=(120, 170, 70))
        for (x, y) in ((2, 7), (12, 6), (7, 4), (4, 11), (11, 10)):
            if ripe or (x + y) % 2:
                d.polygon([(x, y), (x + 3, y - 2), (x + 3, y + 2)], fill=LEAF_L)
        if ripe:
            d.ellipse([5, 9, 9, 12], fill=(240, 240, 250))
    elif name == "corn":
        h = 14 if ripe else 9
        d.line([8, 15, 8, 15 - h], fill=(110, 170, 60))
        for i in range(3):
            y = 13 - i * 3
            d.line([8, y, 3 if i % 2 else 13, y - 3], fill=LEAF)
        if ripe:
            d.ellipse([9, 6, 12, 12], fill=(242, 212, 80), outline=(140, 170, 70))
    elif name == "long_bean":
        d.line([5, 15, 5, 1], fill=WOOD); d.line([11, 15, 11, 1], fill=WOOD)
        for y in range(3, 15, 3):
            d.ellipse([3, y, 7, y + 2], fill=LEAF); d.ellipse([9, y - 1, 13, y + 1], fill=LEAF_L)
        if ripe:
            for x in (6, 10, 8): d.line([x, 4, x, 12], fill=(140, 200, 80))
    elif name == "sugarcane":
        h = 15 if ripe else 9
        for x in (4, 8, 12):
            d.line([x, 15, x, 15 - h], fill=(152, 92, 122) if ripe else (130, 170, 80), width=2)
            d.line([x, 15 - h, x - 3, 15 - h + 3], fill=LEAF); d.line([x, 15 - h, x + 3, 15 - h + 2], fill=LEAF_L)
    return im


CROPS = ["chili", "watermelon", "lemongrass", "rice", "morning_glory", "corn", "long_bean", "pumpkin", "sugarcane"]
CROP_COL = {"chili": (222, 40, 40), "watermelon": (52, 132, 52), "lemongrass": (152, 202, 92), "rice": (232, 202, 100),
            "morning_glory": (90, 170, 80), "corn": (242, 212, 80), "long_bean": (120, 190, 70),
            "pumpkin": (232, 142, 40), "sugarcane": (152, 92, 122)}


# ================================================================== player (16x24, 4 dirs x 4 frames)
SHIRT = (58, 112, 176); SHIRT_L = (86, 140, 200); PANTS = (52, 50, 72); HAT = (228, 198, 122); HAT_D = (182, 150, 82); HAIR = (32, 24, 20)


def player(direction, frame):
    im, d = new(16, 24)
    step = (0, 1, 0, -1)[frame]
    d.ellipse([3, 21, 13, 24], fill=(0, 0, 0, 60))
    if direction == "side":
        rect(d, 6 + step, 18, 2, 5, PANTS); rect(d, 9 - step, 18, 2, 5, PANTS)
        rect(d, 5 + step, 22, 3, 2, OUT); rect(d, 9 - step, 22, 3, 2, OUT)
    else:
        l = 1 if step == 1 else 0; r_ = 1 if step == -1 else 0
        rect(d, 5, 18, 2, 5 - l, PANTS); rect(d, 9, 18, 2, 5 - r_, PANTS)
        rect(d, 5, 22 - l, 3, 1, OUT); rect(d, 9, 22 - r_, 3, 1, OUT)
    d.rectangle([4, 12, 11, 18], fill=SHIRT, outline=OUT)
    rect(d, 5, 13, 6, 1, SHIRT_L)
    if direction == "side":
        rect(d, 7 - step, 13, 3, 5, SKIN)
    else:
        rect(d, 2, 13 + max(0, step), 2, 5, SKIN); rect(d, 12, 13 + max(0, -step), 2, 5, SKIN)
    for i in range(8):
        d.point((4 + i, 11), fill=KRAMA if i % 2 == 0 else WHITE)
    if direction == "down":
        d.point((5, 12), fill=KRAMA); d.point((5, 13), fill=WHITE)
    d.rectangle([4, 4, 11, 11], fill=SKIN, outline=OUT)
    if direction == "down":
        d.point((6, 7), fill=OUT); d.point((9, 7), fill=OUT); d.line([7, 9, 8, 9], fill=SKIN_D)
        rect(d, 5, 5, 6, 1, HAIR)
    elif direction == "side":
        d.point((10, 7), fill=OUT); rect(d, 4, 4, 5, 5, HAIR)
    else:
        rect(d, 5, 5, 6, 6, HAIR)
    rect(d, 1, 3, 14, 2, HAT)
    d.polygon([(4, 3), (8, 0), (12, 3)], fill=HAT, outline=HAT_D)
    d.line([1, 4, 14, 4], fill=HAT_D)
    return im


# ================================================================== item icons (16x16)
def icon(name):
    im, d = new()
    if name in ("hoe", "copper_hoe"):
        metal = (220, 140, 80) if name == "copper_hoe" else (170, 170, 176)
        d.line([3, 14, 11, 4], fill=WOOD_D, width=2)
        d.polygon([(9, 2), (14, 4), (13, 7), (10, 5)], fill=metal, outline=OUT)
    elif name in ("watering_can", "copper_can"):
        body = (220, 140, 80) if name == "copper_can" else (110, 150, 190)
        d.rectangle([3, 6, 11, 13], fill=body, outline=OUT)
        d.line([11, 8, 15, 4], fill=OUT, width=2)
        d.arc([4, 2, 10, 9], 180, 360, fill=OUT)
        d.point((15, 3), fill=WAT_L)
    elif name == "axe":
        d.line([4, 15, 11, 3], fill=WOOD_D, width=2)
        d.polygon([(8, 2), (14, 3), (14, 8), (10, 6)], fill=(176, 176, 182), outline=OUT)
    elif name == "pickaxe":
        d.line([4, 15, 10, 5], fill=WOOD_D, width=2)
        d.arc([2, 1, 15, 12], 200, 340, fill=(176, 176, 182), width=2)
    elif name == "knife":
        d.line([3, 13, 7, 9], fill=WOOD_D, width=2)
        d.polygon([(7, 9), (13, 2), (14, 3), (9, 10)], fill=(206, 206, 212), outline=OUT)
    elif name.startswith("seed_"):
        c = CROP_COL[name[5:]]
        d.rectangle([3, 2, 12, 14], fill=(226, 206, 150), outline=OUT)
        d.rectangle([4, 5, 11, 11], fill=c)
        d.point((6, 7), fill=WHITE); d.point((9, 9), fill=WHITE)
    elif name in CROPS:
        im = crop(name, True)
    elif name == "wood":
        for y in (6, 10):
            d.rectangle([2, y, 13, y + 4], fill=WOOD, outline=OUT)
            d.ellipse([11, y, 15, y + 4], fill=WOOD_L, outline=OUT)
    elif name == "stone":
        im = obj_rock(False)
    elif name == "copper":
        d.polygon([(3, 12), (4, 6), (8, 3), (13, 6), (12, 12)], fill=(200, 116, 56), outline=OUT)
        d.point((6, 6), fill=(250, 180, 110)); d.point((9, 8), fill=(250, 180, 110))
    elif name == "bamboo":
        for x in (5, 9):
            d.line([x, 15, x + 2, 1], fill=OUT, width=3); d.line([x, 15, x + 2, 1], fill=(160, 192, 86), width=1)
    elif name == "fiber":
        for x in (4, 7, 10):
            d.arc([x - 2, 2, x + 6, 16], 90, 270, fill=(150, 180, 80))
        d.line([3, 10, 12, 10], fill=(190, 160, 90))
    elif name == "clay":
        im = obj_clay()
    elif name == "palm_juice":
        d.rectangle([5, 3, 10, 14], fill=(196, 176, 100), outline=OUT)
        rect(d, 6, 6, 4, 7, (250, 236, 200))
    elif name == "palm_sugar":
        d.ellipse([2, 6, 13, 14], fill=(150, 96, 46), outline=OUT)
        d.ellipse([4, 7, 9, 10], fill=(190, 132, 70))
    elif name == "krama":
        for y in range(3, 13):
            for x in range(2, 14):
                d.point((x, y), fill=KRAMA if (x // 2 + y // 2) % 2 else WHITE)
        d.rectangle([2, 3, 13, 12], outline=OUT)
    elif name == "fish":
        d.ellipse([2, 5, 12, 11], fill=(150, 170, 190), outline=OUT)
        d.polygon([(11, 8), (15, 4), (15, 12)], fill=(130, 150, 170), outline=OUT)
        d.point((4, 7), fill=OUT)
    elif name == "ak_ambok":
        d.ellipse([1, 7, 14, 15], fill=(110, 170, 80), outline=OUT)   # banana-leaf bowl
        for p in ((4, 8), (6, 7), (8, 8), (10, 7), (5, 10), (9, 10), (7, 9)):
            d.point(p, fill=(150, 200, 90)); d.point((p[0] + 1, p[1]), fill=(240, 230, 190))
    elif name in FISH_ART or name in EXTRA_ICONS:
        im = FISH_ART[name]() if name in FISH_ART else EXTRA_ICONS[name]()
    else:
        src = {"workbench": obj_workbench, "fence": obj_fence, "scarecrow": obj_scarecrow,
               "bamboo_sprinkler": obj_sprinkler, "water_jar": obj_jar, "fish_trap": obj_trap,
               "kiln": obj_kiln}.get(name)
        if src:
            s = src()
            s.thumbnail((16, 16), Image.NEAREST)
            im.alpha_composite(s, ((16 - s.width) // 2, (16 - s.height) // 2))
        else:
            d.text((4, 2), "?", fill=WHITE)
    return im


# ================================================================== UI pieces (1x; build script upscales 3x)
def ui_panel():
    im, d = new(24, 24)
    d.rectangle([0, 0, 23, 23], fill=(70, 42, 26), outline=OUT)
    d.rectangle([1, 1, 22, 22], fill=(120, 76, 44))
    d.rectangle([3, 3, 20, 20], fill=(238, 214, 168))
    d.rectangle([3, 3, 20, 20], outline=(168, 118, 70))
    for (x, y) in ((1, 1), (20, 1), (1, 20), (20, 20)):
        d.rectangle([x, y, x + 2, y + 2], fill=GOLD)
        d.point((x + 1, y + 1), fill=GOLD_D)
    return im


def ui_panel_dark():
    im, d = new(24, 24)
    d.rectangle([0, 0, 23, 23], fill=(40, 26, 18), outline=OUT)
    d.rectangle([1, 1, 22, 22], fill=(96, 60, 36))
    d.rectangle([3, 3, 20, 20], fill=(58, 36, 24))
    for (x, y) in ((1, 1), (20, 1), (1, 20), (20, 20)):
        d.rectangle([x, y, x + 2, y + 2], fill=GOLD)
    return im


def ui_slot(selected=False):
    im, d = new(20, 20)
    d.rectangle([0, 0, 19, 19], fill=(96, 60, 36), outline=OUT)
    d.rectangle([2, 2, 17, 17], fill=(226, 196, 146))
    d.line([2, 2, 17, 2], fill=(178, 136, 88)); d.line([2, 2, 2, 17], fill=(178, 136, 88))
    if selected:
        d.rectangle([0, 0, 19, 19], outline=(255, 214, 70))
        d.rectangle([1, 1, 18, 18], outline=(250, 180, 40))
    return im


def ui_banner():
    im, d = new(48, 16)
    d.polygon([(0, 2), (8, 2), (8, 14), (0, 14), (4, 8)], fill=(150, 30, 34), outline=OUT)
    d.polygon([(47, 2), (39, 2), (39, 14), (47, 14), (43, 8)], fill=(150, 30, 34), outline=OUT)
    d.rectangle([6, 0, 41, 13], fill=(196, 48, 52), outline=OUT)
    d.line([7, 2, 40, 2], fill=GOLD); d.line([7, 11, 40, 11], fill=GOLD)
    return im


def ui_bar_frame():
    im, d = new(12, 24)
    d.rectangle([0, 0, 11, 23], fill=(70, 42, 26), outline=OUT)
    d.rectangle([2, 2, 9, 21], fill=(30, 20, 14))
    return im


def ui_white():
    im, d = new(4, 4)
    d.rectangle([0, 0, 3, 3], fill=(255, 255, 255))
    return im


def ui_icon(name):
    im, d = new()
    if name == "sun":
        d.ellipse([4, 4, 11, 11], fill=(250, 210, 70), outline=(220, 150, 30))
        for a in range(8):
            x, y = 7.5 + math.cos(a * math.pi / 4) * 7, 7.5 + math.sin(a * math.pi / 4) * 7
            d.point((x, y), fill=(250, 190, 50))
    elif name == "rain":
        d.ellipse([2, 3, 9, 9], fill=(200, 210, 220), outline=(120, 130, 150))
        d.ellipse([6, 2, 14, 9], fill=(220, 226, 236), outline=(120, 130, 150))
        for x in (4, 8, 12):
            d.line([x, 11, x - 1, 14], fill=WAT_L)
    elif name == "moon":
        d.ellipse([3, 3, 12, 12], fill=(240, 232, 180))
        d.ellipse([6, 2, 14, 10], fill=(0, 0, 0, 0))
    elif name == "season_hot":
        d.ellipse([7, 1, 14, 8], fill=(250, 200, 60))
        d.line([5, 15, 6, 6], fill=(126, 94, 62), width=2)
        for a in range(6):
            d.line([6, 6, 6 + math.cos(a) * 5, 6 + math.sin(a) * 4], fill=LEAF)
    elif name == "season_rainy":
        d.ellipse([1, 2, 9, 9], fill=(170, 180, 200)); d.ellipse([5, 1, 15, 9], fill=(190, 198, 214))
        for x in (3, 7, 11):
            d.line([x, 11, x - 2, 15], fill=WAT)
    elif name == "season_cool":
        for a in range(6):
            x, y = 8 + math.cos(a * math.pi / 3) * 4, 8 + math.sin(a * math.pi / 3) * 4
            d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(240, 150, 190), outline=(200, 90, 140))
        d.ellipse([6, 6, 10, 10], fill=(250, 220, 110))
    elif name == "coin":
        d.ellipse([2, 2, 13, 13], fill=GOLD, outline=GOLD_D)
        d.rectangle([7, 4, 8, 11], fill=GOLD_D)
    elif name == "marker":
        d.ellipse([2, 2, 13, 13], fill=(230, 50, 50), outline=WHITE)
        d.ellipse([6, 6, 9, 9], fill=WHITE)
    elif name == "energy":
        d.polygon([(9, 1), (3, 9), (7, 9), (6, 15), (13, 6), (9, 6)], fill=(250, 210, 70), outline=OUT)
    return im


# ================================================================== layered, tintable character (16x24)
# Tinted layers are drawn in greys; the game multiplies them by the chosen colour.
CB, CS, CD, CO = (246, 246, 246), (198, 198, 198), (150, 150, 150), (84, 84, 84)
LAYER_STYLES = {"shadow": 1, "skin": 1, "pants": 3, "shirt": 4, "face": 1, "hair": 5, "hat": 3}


def _legs(direction, step):
    if direction == "side":
        return [(6 + step, 18, 2, 5), (9 - step, 18, 2, 5)]
    l = 1 if step == 1 else 0; r_ = 1 if step == -1 else 0
    return [(5, 18, 2, 5 - l), (9, 18, 2, 5 - r_)]


def _arms(direction, step):
    if direction == "side":
        return [(7 - step, 13, 3, 5)]
    return [(2, 13 + max(0, step), 2, 5), (12, 13 + max(0, -step), 2, 5)]


def player_layer(layer, style, direction, frame):
    im, d = new(16, 24)
    step = (0, 1, 0, -1)[frame]
    if layer == "shadow":
        d.ellipse([3, 21, 13, 24], fill=(0, 0, 0, 70))
    elif layer == "skin":
        for (x, y, w, h) in _legs(direction, step):
            rect(d, x, y, w, h, CB)
        for (x, y, w, h) in _arms(direction, step):
            rect(d, x, y, w, h, CB); d.point((x, y + h - 1), fill=CS)
        d.rectangle([4, 4, 11, 11], fill=CB, outline=CO)
        rect(d, 6, 11, 4, 1, CS)  # neck
        if direction == "side":
            d.point((6, 8), fill=CS)  # ear
    elif layer == "pants":
        if style == 3:   # sampot wrap skirt
            if direction == "side":
                d.polygon([(5, 17), (10, 17), (11, 22), (4, 22)], fill=CB, outline=CO)
            else:
                d.polygon([(4, 17), (11, 17), (12, 22), (3, 22)], fill=CB, outline=CO)
                d.line([8, 18, 9, 22], fill=CS)
            rect(d, 4, 17, 8, 1, CS)
        else:
            rect(d, 4, 17, 8, 2, CB)
            for (x, y, w, h) in _legs(direction, step):
                hh = h if style == 1 else 2
                rect(d, x, y, w, hh, CB)
                d.line([x, y, x, y + hh - 1], fill=CS)
            d.line([4, 17, 11, 17], fill=CS)
    elif layer == "shirt":
        d.rectangle([4, 12, 11, 18], fill=CB, outline=CO)
        rect(d, 5, 13, 6, 1, (255, 255, 255))
        if direction == "side":
            rect(d, 7 - step, 12, 3, 2, CB)
        else:
            rect(d, 2, 12, 2, 2, CB); rect(d, 12, 12, 2, 2, CB)
        if style == 2 and direction == "down":   # collar shirt
            d.point((6, 12), fill=(255, 255, 255)); d.point((9, 12), fill=(255, 255, 255))
            d.point((7, 13), fill=CD); d.point((8, 13), fill=CD)
            for y in (14, 16): d.point((8, y), fill=CD)
            rect(d, 9, 14, 2, 2, CS)
        if style == 2 and direction != "down":
            d.line([5, 12, 10, 12], fill=(255, 255, 255))
        if style == 3:   # stripes
            for y in (14, 16):
                d.line([5, y, 10, y], fill=CD)
        if style == 4:   # long sleeves
            for (x, y, w, h) in _arms(direction, step):
                rect(d, x, y - 1, w, h, CB); d.line([x, y - 1, x, y + h - 2], fill=CS)
        d.line([5, 18, 10, 18], fill=CS)
    elif layer == "face":
        sh = OUT
        for (x, y, w, h) in _legs(direction, step):   # shoes
            rect(d, x - (1 if direction == "side" and x < 8 else 0), y + h - 1, 3, 1, sh)
        if direction == "down":
            d.point((6, 7), fill=(36, 26, 24)); d.point((9, 7), fill=(36, 26, 24))
            d.line([7, 9, 8, 9], fill=(150, 80, 70))
            d.point((5, 9), fill=(230, 140, 130)); d.point((10, 9), fill=(230, 140, 130))
        elif direction == "side":
            d.point((10, 7), fill=(36, 26, 24)); d.point((10, 9), fill=(150, 80, 70))
    elif layer == "hair":
        _hair(d, style, direction)
    elif layer == "hat":
        if style == 1:   # straw hat (doun)
            rect(d, 1, 3, 14, 2, HAT); d.polygon([(4, 3), (8, 0), (12, 3)], fill=HAT, outline=HAT_D)
            d.line([1, 4, 14, 4], fill=HAT_D)
        elif style == 2:   # krama head wrap
            for x in range(3, 13):
                for y in range(2, 5):
                    d.point((x, y), fill=KRAMA if (x + y) % 2 else WHITE)
            d.line([3, 5, 12, 5], fill=(150, 30, 34))
            if direction != "up":
                kx = 12 if direction == "down" else 4
                d.point((kx, 6), fill=KRAMA); d.point((kx + (1 if direction == "down" else -1), 7), fill=WHITE)
            else:
                rect(d, 7, 5, 2, 3, KRAMA)
        elif style == 3:   # flower
            fx = 11 if direction != "up" else 5
            for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
                d.point((fx + dx, 4 + dy), fill=(240, 110, 170))
            d.point((fx, 4), fill=(255, 220, 90))
    return im


def _hair(d, style, direction):
    B, S, O = CB, CS, CO
    if direction == "down":
        d.rectangle([4, 2, 11, 5], fill=B, outline=O)
        rect(d, 4, 5, 1, 3, B); rect(d, 11, 5, 1, 3, B)
        d.point((6, 5), fill=S); d.point((9, 5), fill=S); rect(d, 5, 3, 3, 1, (255, 255, 255))
        if style == 2:
            for x in (4, 7, 10): d.polygon([(x, 2), (x + 1, 0), (x + 2, 2)], fill=B, outline=O)
        if style == 3:
            rect(d, 3, 4, 2, 10, B); rect(d, 11, 4, 2, 10, B)
            d.line([3, 4, 3, 13], fill=O); d.line([12, 4, 12, 13], fill=O); d.line([4, 6, 4, 13], fill=S)
        if style == 4:
            d.ellipse([6, -1, 9, 2], fill=B, outline=O)
        if style == 5:
            rect(d, 12, 5, 2, 4, B); d.line([13, 5, 13, 9], fill=O)
    elif direction == "side":
        d.rectangle([4, 2, 10, 5], fill=B, outline=O)
        rect(d, 4, 5, 3, 4, B); d.line([4, 5, 4, 8], fill=O)
        rect(d, 6, 3, 3, 1, (255, 255, 255))
        if style == 2:
            for x in (4, 7): d.polygon([(x, 2), (x + 1, 0), (x + 2, 2)], fill=B, outline=O)
        if style == 3:
            rect(d, 3, 4, 4, 10, B); d.line([3, 4, 3, 13], fill=O); d.line([5, 6, 5, 13], fill=S)
        if style == 4:
            d.ellipse([2, 1, 5, 4], fill=B, outline=O)
        if style == 5:
            rect(d, 2, 5, 2, 6, B); d.line([2, 5, 2, 10], fill=O)
    else:   # up: back of the head
        d.rectangle([4, 2, 11, 10], fill=B, outline=O)
        d.line([6, 4, 6, 9], fill=S); d.line([9, 4, 9, 9], fill=S)
        if style == 2:
            for x in (4, 7, 10): d.polygon([(x, 2), (x + 1, 0), (x + 2, 2)], fill=B, outline=O)
        if style == 3:
            d.rectangle([3, 4, 12, 14], fill=B, outline=O); d.line([7, 6, 7, 13], fill=S)
        if style == 4:
            d.ellipse([6, -1, 9, 2], fill=B, outline=O); d.line([6, 3, 9, 3], fill=S)
        if style == 5:
            rect(d, 7, 10, 2, 6, B); d.line([7, 10, 7, 15], fill=O)


# ================================================================== title logo (1x, upscaled by the build)
FONT5 = {
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
}


def logo():
    W_, H_ = 80, 36
    im, d = new(W_, H_)
    # sunset sun
    d.ellipse([28, 2, 52, 26], fill=(250, 170, 70))
    d.ellipse([31, 5, 49, 23], fill=(252, 200, 90))
    for y in range(18, 27, 3):
        d.line([26, y, 54, y], fill=(0, 0, 0, 0))
    # palm silhouettes
    for (px, top) in ((8, 4), (70, 6)):
        d.line([px, 34, px, top + 6], fill=(70, 46, 40), width=2)
        for a in range(10):
            ang = a / 10 * math.tau
            d.line([px, top + 6, px + math.cos(ang) * 7, top + 6 + math.sin(ang) * 5], fill=(60, 96, 50), width=2)
    # little tufts of rice at the palms' feet
    for px in (8, 70):
        for dx in (-4, -2, 0, 2, 4):
            d.line([px + dx, 34, px + dx + (1 if dx > 0 else -1), 30], fill=(120, 176, 80))
    # letters
    text = "SROK SRAE"
    total = sum(4 if c == " " else 6 for c in text) - 1
    x = (W_ - total) // 2
    y0 = 10
    layer = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); dl = ImageDraw.Draw(layer)
    for c in text:
        if c == " ":
            x += 4; continue
        for j, row in enumerate(FONT5[c]):
            for i, bit in enumerate(row):
                if bit == "1":
                    col = (255, 226, 110) if j < 3 else (240, 170, 50)
                    dl.point((x + i, y0 + j), fill=col)
        x += 6
    # outline + shadow
    out = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); do = ImageDraw.Draw(out)
    px = layer.load()
    for yy in range(H_):
        for xx in range(W_):
            if px[xx, yy][3]:
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1, 2):
                        do.point((xx + dx, yy + dy), fill=(90, 30, 24) if dy < 2 else (40, 16, 12))
    im.alpha_composite(out); im.alpha_composite(layer)
    return im


# ================================================================== v0.4: kiln, bobber, fish, new tools
def obj_kiln():
    im, d = new(16, 24)
    d.ellipse([0, 19, 16, 24], fill=(50, 90, 40, 130))
    d.polygon([(1, 22), (2, 10), (5, 5), (11, 5), (14, 10), (15, 22)], fill=(176, 104, 64), outline=OUT)
    d.line([3, 12, 13, 12], fill=(150, 84, 50)); d.line([3, 17, 13, 17], fill=(150, 84, 50))
    rect(d, 6, 2, 4, 4, (150, 84, 50)); d.rectangle([6, 2, 9, 5], outline=OUT)   # chimney
    d.ellipse([5, 14, 11, 21], fill=(40, 22, 16), outline=OUT)                    # mouth
    d.point((7, 18), fill=(250, 170, 60)); d.point((8, 17), fill=(255, 220, 90)); d.point((9, 18), fill=(240, 110, 40))
    d.point((7, 0), fill=(200, 200, 200, 160)); d.point((9, 1), fill=(220, 220, 220, 120))
    return im


def bobber(frame=0, bite=False):
    im, d = new()
    if bite:
        r = 3 + frame * 2
        d.ellipse([8 - r - 2, 10 - r // 2, 8 + r + 2, 10 + r // 2], outline=FOAM)
        for (x, y) in ((3, 4 - frame), (13, 3 - frame), (8, 1 + frame)):
            d.point((x, y), fill=FOAM)
        d.ellipse([6, 9, 10, 12], fill=(220, 50, 50), outline=OUT)
    else:
        dy = frame
        d.ellipse([3, 10, 13, 14], outline=(*WAT_L, 200))
        d.rectangle([5, 4 + dy, 10, 11 + dy], fill=OUT)
        d.rectangle([6, 5 + dy, 9, 7 + dy], fill=WHITE)
        d.rectangle([6, 8 + dy, 9, 10 + dy], fill=(220, 50, 50))
        d.line([7, 1 + dy, 7, 4 + dy], fill=OUT)
    return im


def _fish(body, belly, fin, length=12, height=6, eye=OUT, whiskers=False, stripes=None, spots=None):
    im, d = new()
    x0 = (16 - length) // 2 - 1; x1 = x0 + length; y0 = 8 - height // 2; y1 = y0 + height
    d.polygon([(x1 - 1, 8), (15, 8 - height // 2 - 1), (15, 8 + height // 2 + 1)], fill=fin, outline=OUT)   # tail
    d.ellipse([x0, y0, x1, y1], fill=body, outline=OUT)
    d.chord([x0 + 1, y0 + 1, x1 - 1, y1 - 1], 20, 160, fill=belly)
    d.polygon([(x0 + length // 3, y0 + 1), (x0 + length // 2, y0 - 2), (x0 + 2 * length // 3, y0 + 1)], fill=fin, outline=OUT)
    if stripes:
        for x in range(x0 + 4, x1 - 2, 3):
            d.line([x, y0 + 1, x - 1, y1 - 2], fill=stripes)
    if spots:
        for (x, y) in ((x0 + 4, y0 + 2), (x0 + 7, y0 + 3), (x0 + 9, y0 + 2)):
            d.point((x, y), fill=spots)
    d.point((x0 + 2, 8 - 1), fill=eye)
    if whiskers:
        d.line([x0, 8, x0 - 2, 10], fill=OUT); d.line([x0 + 1, 9, x0 - 1, 12], fill=OUT)
    return im


def _prawn():
    im, d = new()
    d.arc([2, 2, 14, 14], 200, 470, fill=(232, 120, 70), width=3)
    d.arc([2, 2, 14, 14], 200, 470, fill=(250, 170, 110), width=1)
    d.line([12, 4, 15, 1], fill=OUT); d.line([12, 5, 15, 5], fill=OUT)
    d.point((12, 6), fill=OUT)
    return im


FISH_ART = {
    "trey_riel": lambda: _fish((176, 190, 206), (226, 232, 238), (150, 166, 186), length=9, height=5),
    "snakehead": lambda: _fish((88, 74, 56), (170, 150, 110), (70, 58, 44), length=13, height=5, spots=(40, 30, 24)),
    "catfish": lambda: _fish((120, 124, 130), (190, 190, 186), (96, 100, 106), length=12, height=6, whiskers=True),
    "giant_barb": lambda: _fish((214, 176, 70), (246, 226, 150), (210, 70, 50), length=12, height=8, stripes=(180, 140, 46)),
    "mekong_catfish": lambda: _fish((92, 100, 112), (200, 204, 206), (70, 78, 90), length=14, height=8, whiskers=True, eye=(250, 220, 90)),
    "prawn": _prawn,
}


def _bar():
    im, d = new()
    d.polygon([(2, 11), (5, 6), (14, 6), (11, 11)], fill=(214, 128, 64), outline=OUT)
    d.polygon([(2, 11), (11, 11), (11, 13), (2, 13)], fill=(170, 92, 44), outline=OUT)
    d.polygon([(11, 11), (14, 6), (14, 8), (11, 13)], fill=(150, 80, 38), outline=OUT)
    d.line([6, 7, 12, 7], fill=(250, 186, 120))
    return im


def _rod(tip):
    im, d = new()
    d.line([2, 15, 13, 1], fill=OUT, width=3); d.line([2, 15, 13, 1], fill=(170, 196, 90), width=1)
    for (x, y) in ((5, 11), (8, 7), (11, 3)): d.point((x, y), fill=tip)
    d.line([13, 1, 15, 9], fill=(230, 230, 230)); d.point((15, 10), fill=(220, 50, 50))
    rect(d, 2, 12, 3, 3, (150, 96, 56))
    return im


def _tool_copper(kind):
    im = icon(kind)
    px = im.load()
    for y in range(16):
        for x in range(16):
            r, g, b, a = px[x, y]
            if a and abs(r - g) < 12 and r > 150:   # grey metal -> copper
                px[x, y] = (min(255, r + 30), int(g * 0.72), int(b * 0.45), a)
    return im


def _sickle():
    im, d = new()
    d.line([3, 15, 6, 10], fill=WOOD_D, width=2)
    d.arc([4, 1, 15, 12], 150, 360, fill=(220, 140, 80), width=2)
    d.point((14, 7), fill=WHITE)
    return im


def _amok():
    im, d = new()
    d.polygon([(2, 7), (4, 14), (12, 14), (14, 7)], fill=(96, 160, 70), outline=OUT)   # banana-leaf cup
    d.ellipse([3, 4, 13, 9], fill=(240, 196, 80), outline=OUT)
    d.point((6, 6), fill=(220, 60, 40)); d.point((9, 5), fill=(120, 180, 80)); d.point((10, 7), fill=WHITE)
    return im


def _grilled():
    im = _fish((170, 110, 60), (210, 160, 100), (140, 86, 46), length=11, height=6)
    d = ImageDraw.Draw(im)
    d.line([0, 14, 15, 2], fill=WOOD_L)
    for x in (5, 8, 11): d.line([x, 6, x - 1, 10], fill=(90, 52, 30))
    return im


EXTRA_ICONS = {
    "copper_bar": _bar, "bamboo_rod": lambda: _rod((140, 170, 80)), "copper_rod": lambda: _rod((220, 140, 80)),
    "copper_axe": lambda: _tool_copper("axe"), "copper_pickaxe": lambda: _tool_copper("pickaxe"), "sickle": _sickle,
    "fish_amok": _amok, "grilled_fish": _grilled,
}


# ================================================================== v0.5: NPCs (world sprites + dialogue portraits)
def _tint(im, c):
    out = im.copy(); px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            r, g, b, a = px[x, y]
            if a: px[x, y] = (r * c[0] // 255, g * c[1] // 255, b * c[2] // 255, a)
    return out


# look: skin, hair style (0 = none), hair col, shirt style, shirt col, pants style, pants col, hat (0 = none)
NPC_LOOKS = {
    "grandpa":  ((176, 120, 84), 1, (226, 222, 214), 2, (236, 232, 220), 1, (70, 66, 80), 0),
    "yeay_sok": ((200, 146, 104), 4, (52, 44, 44), 4, (128, 70, 150), 3, (90, 50, 110), 0),
    "monk":     ((190, 134, 92), 0, (0, 0, 0), 4, SAFFRON, 3, SAFFRON, 0),
    "pou_rith": ((150, 98, 66), 2, (34, 28, 28), 1, (60, 120, 170), 2, (84, 70, 52), 1),
}
NPCS = list(NPC_LOOKS)


def npc_sprite(nid, direction):
    skin, hs, hairc, ss, shirtc, ps, pantc, hat = NPC_LOOKS[nid]
    im = Image.new("RGBA", (16, 24), (0, 0, 0, 0))
    im.alpha_composite(player_layer("shadow", 1, direction, 0))
    im.alpha_composite(_tint(player_layer("skin", 1, direction, 0), skin))
    im.alpha_composite(_tint(player_layer("pants", ps, direction, 0), pantc))
    im.alpha_composite(_tint(player_layer("shirt", ss, direction, 0), shirtc))
    im.alpha_composite(player_layer("face", 1, direction, 0))
    if hs: im.alpha_composite(_tint(player_layer("hair", hs, direction, 0), hairc))
    if hat: im.alpha_composite(player_layer("hat", hat, direction, 0))
    d = ImageDraw.Draw(im)
    if nid == "grandpa":
        if direction == "down":
            d.line([6, 9, 9, 9], fill=WHITE)                     # moustache
            d.point((5, 7), fill=(60, 60, 60)); d.point((10, 7), fill=(60, 60, 60))
        d.line([13, 12, 14, 22], fill=WOOD_D)                    # walking cane
        for x in range(4, 12): d.point((x, 12), fill=KRAMA if x % 2 else WHITE)
    elif nid == "monk":
        d.line([4, 4, 11, 4], fill=(170, 120, 84))               # shaved head shading
        d.polygon([(4, 12), (11, 18), (11, 12)], fill=(200, 100, 30))   # robe drape
    elif nid == "yeay_sok":
        if direction != "up": d.point((4, 9), fill=GOLD); d.point((11, 9), fill=GOLD)
        for x in range(4, 12): d.point((x, 12), fill=KRAMA if x % 2 else WHITE)
    return im


def npc_marker(kind):
    im, d = new(16, 16)
    col = GOLD if kind == "quest" else (120, 200, 240)
    d.rounded_rectangle([4, 0, 11, 11], 2, fill=col, outline=OUT)
    d.polygon([(6, 11), (9, 11), (8, 14)], fill=col, outline=OUT)
    if kind == "quest":
        d.line([8, 2, 8, 6], fill=OUT, width=2); d.point((8, 9), fill=OUT); d.point((7, 9), fill=OUT)
    else:
        d.arc([5, 1, 10, 6], 180, 360, fill=OUT); d.line([10, 4, 8, 7], fill=OUT); d.point((8, 9), fill=OUT)
    return im


def portrait(nid, mood="neutral"):
    """48x48 bust for the dialogue box."""
    im, d = new(48, 48)
    skin, hs, hairc, ss, shirtc, ps, pantc, hat = NPC_LOOKS[nid]
    sd = tuple(int(c * 0.82) for c in skin)
    happy = mood == "happy"
    # shoulders + clothes
    d.polygon([(4, 47), (8, 38), (16, 34), (32, 34), (40, 38), (44, 47)], fill=shirtc, outline=OUT)
    rect(d, 20, 30, 8, 6, sd)                                       # neck
    if nid == "monk":
        d.polygon([(4, 47), (8, 38), (18, 34), (40, 47)], fill=(206, 104, 30), outline=OUT)   # robe over one shoulder
    if nid in ("grandpa", "yeay_sok"):
        for x in range(12, 37):
            for y in (34, 35, 36):
                d.point((x, y), fill=KRAMA if (x // 2 + y) % 2 else WHITE)
    if nid == "grandpa":
        for y in (40, 43): d.point((24, y), fill=WOOD_D)              # buttons
    # head
    d.ellipse([12, 6, 36, 33], fill=skin, outline=OUT)
    d.ellipse([9, 17, 14, 24], fill=skin, outline=OUT); d.ellipse([34, 17, 39, 24], fill=skin, outline=OUT)   # ears
    d.arc([13, 20, 35, 33], 30, 150, fill=sd)                         # jaw shade
    # eyes + brows
    if happy:
        d.arc([16, 18, 22, 23], 200, 340, fill=OUT, width=2); d.arc([26, 18, 32, 23], 200, 340, fill=OUT, width=2)
        d.chord([19, 24, 29, 31], 0, 180, fill=(120, 40, 36), outline=OUT)
        d.line([21, 25, 27, 25], fill=WHITE)
        d.point((15, 25), fill=(230, 130, 120)); d.point((33, 25), fill=(230, 130, 120))
    else:
        if nid == "monk":
            d.line([16, 20, 21, 20], fill=OUT, width=2); d.line([27, 20, 32, 20], fill=OUT, width=2)   # calm, half-closed
        else:
            rect(d, 17, 18, 3, 4, OUT); rect(d, 28, 18, 3, 4, OUT)
            d.point((18, 18), fill=WHITE); d.point((29, 18), fill=WHITE)
        d.line([21, 28, 27, 28], fill=(120, 60, 50))
    browc = hairc if hs else sd
    d.line([16, 15, 21, 14], fill=browc, width=2); d.line([27, 14, 32, 15], fill=browc, width=2)
    d.line([24, 21, 23, 25], fill=sd); d.point((24, 25), fill=sd)  # nose
    # hair / per-character details
    if nid == "grandpa":
        d.chord([12, 5, 36, 20], 180, 360, fill=sd)                   # balding top
        d.ellipse([11, 10, 17, 20], fill=hairc, outline=OUT); d.ellipse([31, 10, 37, 20], fill=hairc, outline=OUT)
        d.line([20, 27, 28, 27], fill=WHITE, width=2)                 # white moustache
        d.ellipse([15, 16, 22, 23], outline=(70, 70, 70)); d.ellipse([26, 16, 33, 23], outline=(70, 70, 70))   # glasses
        d.line([22, 19, 26, 19], fill=(70, 70, 70))
        d.line([15, 12, 19, 11], fill=sd); d.line([29, 11, 33, 12], fill=sd)   # wrinkles
    elif nid == "yeay_sok":
        d.chord([11, 3, 37, 22], 180, 360, fill=hairc, outline=OUT)
        rect(d, 11, 12, 3, 12, hairc); rect(d, 34, 12, 3, 12, hairc)
        d.ellipse([18, -1, 30, 9], fill=hairc, outline=OUT)            # bun
        d.line([20, 4, 28, 4], fill=(150, 150, 150))                   # grey streak
        d.point((24, 1), fill=(240, 110, 170)); d.point((25, 1), fill=(240, 110, 170))   # flower pin
        d.point((11, 25), fill=GOLD); d.point((37, 25), fill=GOLD)     # earrings
    elif nid == "monk":
        d.chord([12, 6, 36, 22], 180, 360, fill=tuple(int(c * 0.9) for c in skin))   # shaved head
        d.point((20, 9), fill=sd); d.point((26, 8), fill=sd); d.point((23, 11), fill=sd)
    elif nid == "pou_rith":
        d.chord([12, 6, 36, 20], 180, 360, fill=hairc)
        for x in range(15, 34, 3): d.point((x, 30), fill=sd)           # stubble
        d.ellipse([2, 6, 46, 14], fill=HAT, outline=OUT)               # wide straw hat
        d.polygon([(14, 9), (24, -1), (34, 9)], fill=HAT, outline=OUT)
        d.line([4, 10, 44, 10], fill=HAT_D)
        d.line([14, 12, 14, 28], fill=(150, 120, 70)); d.line([34, 12, 34, 28], fill=(150, 120, 70))   # chin strap
    return im


# ================================================================== v0.6: animals, pets, selection arrow
# Side view, facing right. Frames: 0 idle, 1-2 walk, 3 happy (birds: 2-3 = flying).
ANIMAL_COLS = {
    "dog_brown": ((168, 112, 64), (220, 180, 130)), "dog_black": ((52, 46, 46), (200, 190, 176)),
    "dog_cream": ((232, 214, 176), (248, 240, 222)),
    "cat_orange": ((228, 140, 60), (250, 220, 170)), "cat_grey": ((140, 142, 150), (214, 214, 220)),
    "cat_black": ((44, 40, 48), (90, 86, 96)),
    "rabbit_white": ((244, 240, 236), (250, 210, 210)), "rabbit_brown": ((150, 108, 76), (226, 200, 170)),
}
ANIMAL_SKINS = list(ANIMAL_COLS) + ["chicken", "duck", "bird", "buffalo"]


def _shadow(d, cx, y, rx):
    d.ellipse([cx - rx, y - 1, cx + rx, y + 1], fill=(0, 0, 0, 60))


def _legs4(d, xs, y0, y1, col, frame):
    for i, x in enumerate(xs):
        off = 0
        if frame in (1, 2):
            off = (1 if (i % 2 == 0) == (frame == 1) else -1)
        d.line([x + off, y0, x, y1], fill=col)


def _dog(skin, frame):
    body, light = ANIMAL_COLS[skin]
    dark = tuple(int(c * 0.7) for c in body)
    im, d = new(16, 16)
    _shadow(d, 8, 15, 6)
    if frame == 3:                                   # sitting, tongue out, tail up
        d.ellipse([4, 7, 11, 14], fill=body, outline=OUT)
        d.line([6, 12, 6, 14], fill=OUT); d.line([9, 12, 9, 14], fill=OUT)
        d.line([3, 9, 1, 5], fill=body, width=2); d.point((1, 4), fill=OUT)
        hx, hy = 8, 1
    else:
        bob = 1 if frame == 1 else 0
        d.rounded_rectangle([2, 7 - bob, 12, 11 - bob], 2, fill=body, outline=OUT)
        rect(d, 5, 10 - bob, 5, 1, light)
        _legs4(d, (3, 5, 9, 11), 12 - bob, 14, OUT, frame)
        tail = [(2, 8 - bob), (0, 5 - bob)] if frame != 2 else [(2, 8), (0, 7)]
        d.line(tail, fill=body, width=2)
        hx, hy = 9, 2 - bob
    d.rounded_rectangle([hx, hy + 1, hx + 5, hy + 6], 2, fill=body, outline=OUT)   # head
    rect(d, hx + 4, hy + 4, 3, 2, light); d.point((hx + 6, hy + 4), fill=OUT)         # snout + nose
    d.point((hx + 3, hy + 3), fill=OUT)                                                # eye
    d.polygon([(hx, hy + 1), (hx + 2, hy + 1), (hx + 1, hy + 5)], fill=dark, outline=OUT)   # floppy ear
    if frame == 3: d.point((hx + 5, hy + 6), fill=(230, 90, 100)); d.point((hx + 5, hy + 7), fill=(230, 90, 100))
    return im


def _cat(skin, frame):
    body, light = ANIMAL_COLS[skin]
    im, d = new(16, 16)
    _shadow(d, 8, 15, 5)
    if frame == 3:                                   # sitting, eyes closed
        d.ellipse([4, 8, 10, 14], fill=body, outline=OUT)
        d.arc([0, 6, 6, 14], 90, 270, fill=body, width=2)
        hx, hy = 6, 2
    else:
        bob = 1 if frame == 1 else 0
        d.rounded_rectangle([3, 8 - bob, 11, 11 - bob], 2, fill=body, outline=OUT)
        _legs4(d, (4, 6, 9, 10), 12 - bob, 14, OUT, frame)
        d.line([(3, 9 - bob), (1, 7), (1, 3 + frame % 2)], fill=body, width=1)    # thin tail
        d.point((1, 3 + frame % 2), fill=OUT)
        hx, hy = 9, 3 - bob
    d.ellipse([hx, hy + 1, hx + 5, hy + 6], fill=body, outline=OUT)
    d.polygon([(hx, hy + 2), (hx + 1, hy - 1), (hx + 2, hy + 1)], fill=body, outline=OUT)
    d.polygon([(hx + 3, hy + 1), (hx + 4, hy - 1), (hx + 5, hy + 2)], fill=body, outline=OUT)
    if frame == 3: d.line([hx + 3, hy + 3, hx + 4, hy + 3], fill=OUT)
    else: d.point((hx + 4, hy + 3), fill=(120, 200, 90) if skin == "cat_black" else OUT)
    d.point((hx + 5, hy + 4), fill=(230, 130, 140))
    if skin == "cat_orange":
        for x in (5, 7, 9): d.point((x, 8 - (1 if frame == 1 else 0)), fill=tuple(int(c * 0.75) for c in body))
    return im


def _rabbit(skin, frame):
    body, inner = ANIMAL_COLS[skin]
    im, d = new(16, 16)
    _shadow(d, 8, 15, 5)
    lift = {0: 0, 1: 3, 2: 1, 3: 0}[frame]
    d.ellipse([3, 8 - lift, 11, 14 - lift], fill=body, outline=OUT)
    d.ellipse([1, 9 - lift, 4, 12 - lift], fill=WHITE, outline=OUT)                 # puff tail
    d.ellipse([8, 5 - lift, 13, 10 - lift], fill=body, outline=OUT)                 # head
    ear = 0 if frame != 3 else 1
    d.ellipse([8 + ear, -1 - lift + 1, 10 + ear, 6 - lift], fill=body, outline=OUT)
    d.line([9 + ear, 1 - lift, 9 + ear, 4 - lift], fill=inner)
    d.point((11, 7 - lift), fill=OUT); d.point((13, 8 - lift), fill=(230, 130, 140))
    if frame == 3:
        d.point((14, 4), fill=(240, 100, 120)); d.point((13, 3), fill=(240, 100, 120)); d.point((15, 3), fill=(240, 100, 120))
    return im


def _chicken(frame):
    im, d = new(16, 16)
    _shadow(d, 8, 15, 4)
    peck = frame == 3
    bob = 1 if frame == 1 else 0
    d.ellipse([3, 6 - bob, 11, 12 - bob], fill=WHITE, outline=OUT)
    d.polygon([(3, 7 - bob), (1, 4 - bob), (4, 6 - bob)], fill=WHITE, outline=OUT)   # tail
    d.arc([4, 7 - bob, 9, 11 - bob], 0, 180, fill=WHITE_D)                         # wing
    hx, hy = (9, 6) if peck else (8, 2 - bob)
    d.ellipse([hx, hy, hx + 4, hy + 4], fill=WHITE, outline=OUT)
    rect(d, hx + 1, hy - 1, 2, 2, KRAMA)                                             # comb
    d.polygon([(hx + 4, hy + 2), (hx + 6, hy + 3), (hx + 4, hy + 3)], fill=GOLD)
    d.point((hx + 3, hy + 1), fill=OUT)
    rect(d, hx + 3, hy + 4, 1, 1, KRAMA)                                             # wattle
    off = (1 if frame == 1 else -1) if frame in (1, 2) else 0
    d.line([6 + off, 12 - bob, 6, 14], fill=GOLD_D); d.line([8 - off, 12 - bob, 8, 14], fill=GOLD_D)
    return im


def _duck(frame):
    im, d = new(16, 16)
    bob = 1 if frame == 1 else 0
    for x in range(1, 15, 2): d.point((x + frame % 2, 13), fill=FOAM)              # ripples
    d.ellipse([2, 8 + bob, 12, 13 + bob], fill=(150, 110, 70), outline=OUT)
    d.arc([4, 9 + bob, 10, 12 + bob], 0, 180, fill=(110, 80, 50))
    d.polygon([(2, 10 + bob), (0, 8 + bob), (3, 9 + bob)], fill=(150, 110, 70), outline=OUT)
    hx, hy = (10, 4 + bob) if frame != 3 else (10, 2)
    d.ellipse([hx - 1, hy, hx + 4, hy + 5], fill=(40, 120, 70), outline=OUT)        # green head
    rect(d, hx - 1, hy + 5, 5, 1, WHITE)                                             # neck ring
    d.polygon([(hx + 4, hy + 2), (hx + 7, hy + 3), (hx + 4, hy + 4)], fill=GOLD, outline=GOLD_D)
    d.point((hx + 2, hy + 2), fill=OUT)
    rect(d, 0, 14, 16, 2, (0, 0, 0, 0))
    return im


def _bird(frame):
    im, d = new(16, 16)
    brown, belly = (140, 96, 60), (226, 206, 170)
    if frame >= 2:                                   # flying: body higher, wings flapping
        y = 6
        d.ellipse([5, y, 11, y + 4], fill=brown, outline=OUT)
        if frame == 2: d.polygon([(6, y + 1), (9, y - 4), (10, y + 1)], fill=brown, outline=OUT)
        else: d.polygon([(6, y + 2), (9, y + 7), (10, y + 2)], fill=brown, outline=OUT)
        d.point((10, y + 1), fill=OUT); d.point((12, y + 2), fill=GOLD_D)
        return im
    _shadow(d, 8, 15, 3)
    hop = 1 if frame == 1 else 0
    d.ellipse([5, 9 - hop, 10, 13 - hop], fill=brown, outline=OUT)
    rect(d, 7, 11 - hop, 3, 1, belly)
    d.line([5, 11 - hop, 3, 10 - hop], fill=OUT)                                    # tail
    d.ellipse([8, 7 - hop, 11, 10 - hop], fill=brown, outline=OUT)
    d.point((10, 8 - hop), fill=OUT); d.point((12, 9 - hop), fill=GOLD_D)
    d.line([7, 13 - hop, 7, 14], fill=OUT); d.line([9, 13 - hop, 9, 14], fill=OUT)
    return im


def _buffalo(frame):
    im, d = new(24, 20)
    body, dark, horn = (92, 88, 96), (62, 58, 66), (226, 214, 190)
    _shadow(d, 12, 19, 10)
    bob = 1 if frame == 1 else 0
    d.rounded_rectangle([2, 7 - bob, 18, 14 - bob], 3, fill=body, outline=OUT)
    for i, x in enumerate((4, 7, 14, 17)):
        off = ((1 if i % 2 == 0 else -1) * (1 if frame == 1 else -1)) if frame in (1, 2) else 0
        d.line([x + off, 15 - bob, x, 18], fill=OUT, width=2)
    d.line([(2, 8 - bob), (0, 12 - bob)], fill=dark, width=1)                       # tail
    hy = 6 - bob if frame != 3 else 4
    d.rounded_rectangle([16, hy, 22, hy + 6], 2, fill=body, outline=OUT)
    rect(d, 20, hy + 3, 3, 3, dark); d.point((22, hy + 4), fill=OUT)                # muzzle
    d.point((19, hy + 2), fill=OUT if frame != 3 else body)
    if frame == 3: d.line([18, hy + 2, 19, hy + 2], fill=OUT)
    d.line([(17, hy + 1), (15, hy - 1), (13, hy - 1), (12, hy + 1)], fill=OUT, width=3)   # swept-back horns
    d.line([(17, hy + 1), (15, hy - 1), (13, hy - 1), (12, hy + 1)], fill=horn, width=1)
    d.line([(20, hy + 1), (21, hy - 1)], fill=horn)
    if frame != 3:
        d.point((11, 6 - bob), fill=(120, 116, 124)); d.point((7, 7 - bob), fill=(120, 116, 124))
    return im


def animal(skin, frame):
    if skin.startswith("dog"): return _dog(skin, frame)
    if skin.startswith("cat"): return _cat(skin, frame)
    if skin.startswith("rabbit"): return _rabbit(skin, frame)
    return {"chicken": _chicken, "duck": _duck, "bird": _bird, "buffalo": _buffalo}[skin](frame)


def heart():
    im, d = new(11, 10)
    d.polygon([(5, 9), (0, 4), (0, 2), (2, 0), (4, 0), (5, 2), (6, 0), (8, 0), (10, 2), (10, 4)], fill=(232, 70, 90), outline=OUT)
    d.point((2, 2), fill=(255, 190, 200)); d.point((3, 2), fill=(255, 190, 200))
    return im


def select_arrow():
    im, d = new(11, 9)
    d.polygon([(0, 0), (10, 0), (5, 7)], fill=(250, 240, 160), outline=OUT)
    d.polygon([(2, 1), (8, 1), (5, 5)], fill=GOLD)
    return im


def pet_shop(bg, fg, x0, y0):
    """Lina's Pet Corner: a 5x4-tile stall with a blue awning, cages and a paw sign."""
    d = ImageDraw.Draw(bg); f = ImageDraw.Draw(fg)
    w = 5 * T
    # back wall + counter (rows 2-3 block)
    outline_rect(d, x0 + 2, y0 + 20, w - 4, 26, WOOD)
    for x in range(x0 + 6, x0 + w - 6, 8): d.line([x, y0 + 22, x, y0 + 44], fill=WOOD_D)
    outline_rect(d, x0, y0 + 44, w, 18, WOOD_L)
    d.line([x0 + 1, y0 + 50, x0 + w - 2, y0 + 50], fill=WOOD)
    # cages on the counter
    for i, cx in enumerate((x0 + 6, x0 + 30, x0 + 54)):
        outline_rect(d, cx, y0 + 30, 20, 15, (90, 70, 50))
        rect(d, cx + 1, y0 + 31, 18, 13, (70, 52, 38))
        pet = animal(["dog_brown", "cat_orange", "rabbit_white"][i], 0)
        bg.alpha_composite(pet, (cx + 2, y0 + 28))
        for bx in range(cx + 3, cx + 20, 4): d.line([bx, y0 + 31, bx, y0 + 43], fill=(200, 190, 170))
    # posts
    for px in (x0 + 2, x0 + w - 5):
        rect(f, px, y0 + 6, 3, 40, WOOD_D)
    # striped awning
    for i in range(10):
        c = (70, 140, 200) if i % 2 == 0 else WHITE
        f.polygon([(x0 - 3 + i * 8.6, y0 + 2), (x0 + 5.6 + i * 8.6, y0 + 2), (x0 + 5.6 + i * 8.6, y0 + 14), (x0 - 3 + i * 8.6, y0 + 14)], fill=c)
    f.rectangle([x0 - 3, y0 + 2, x0 + w + 2, y0 + 14], outline=OUT)
    for i in range(10):
        f.pieslice([x0 - 3 + i * 8.6, y0 + 10, x0 + 5.6 + i * 8.6, y0 + 18], 0, 180,
                   fill=(70, 140, 200) if i % 2 == 0 else WHITE, outline=OUT)
    # paw-print sign on the roof
    outline_rect(f, x0 + w // 2 - 9, y0 - 8, 18, 12, (250, 236, 200))
    c = (200, 80, 60); cx, cy = x0 + w // 2, y0 - 1
    f.ellipse([cx - 3, cy - 2, cx + 3, cy + 3], fill=c)
    for dx, dy in ((-4, -4), (-1, -6), (2, -6), (4, -4)): f.point((cx + dx, cy + dy), fill=c); f.point((cx + dx, cy + dy + 1), fill=c)


NPC_LOOKS["lina"] = ((214, 160, 116), 5, (60, 40, 34), 3, (60, 160, 150), 1, (70, 70, 96), 3)
NPCS.append("lina")
_portrait_v05 = portrait


def portrait(nid, mood="neutral"):
    if nid != "lina": return _portrait_v05(nid, mood)
    # draw on a neutral base face (yeay_sok minus her hair), then add Lina's ponytail + flower
    im, d = new(48, 48)
    skin, hs, hairc, ss, shirtc, ps, pantc, hat = NPC_LOOKS[nid]
    sd = tuple(int(c * 0.82) for c in skin)
    happy = mood == "happy"
    d.polygon([(4, 47), (8, 38), (16, 34), (32, 34), (40, 38), (44, 47)], fill=shirtc, outline=OUT)
    for y in (39, 42, 45): d.line([10, y, 38, y], fill=tuple(int(c * 0.8) for c in shirtc))   # stripes
    rect(d, 20, 30, 8, 6, sd)
    d.ellipse([36, 10, 46, 30], fill=hairc, outline=OUT)                      # ponytail behind
    d.ellipse([12, 6, 36, 33], fill=skin, outline=OUT)
    d.ellipse([9, 17, 14, 24], fill=skin, outline=OUT); d.ellipse([34, 17, 39, 24], fill=skin, outline=OUT)
    if happy:
        d.arc([16, 18, 22, 23], 200, 340, fill=OUT, width=2); d.arc([26, 18, 32, 23], 200, 340, fill=OUT, width=2)
        d.chord([19, 24, 29, 31], 0, 180, fill=(120, 40, 36), outline=OUT); d.line([21, 25, 27, 25], fill=WHITE)
    else:
        rect(d, 17, 18, 3, 4, OUT); rect(d, 28, 18, 3, 4, OUT)
        d.point((18, 18), fill=WHITE); d.point((29, 18), fill=WHITE)
        d.arc([21, 25, 27, 29], 20, 160, fill=(150, 70, 60))                  # small smile
    d.point((15, 25), fill=(236, 140, 130)); d.point((33, 25), fill=(236, 140, 130))
    d.point((16, 25), fill=(236, 140, 130)); d.point((32, 25), fill=(236, 140, 130))
    d.line([16, 15, 21, 14], fill=hairc, width=2); d.line([27, 14, 32, 15], fill=hairc, width=2)
    d.line([24, 21, 23, 25], fill=sd)
    d.chord([11, 3, 37, 22], 180, 360, fill=hairc, outline=OUT)                # fringe
    d.polygon([(14, 12), (20, 8), (18, 15)], fill=hairc)
    rect(d, 34, 12, 3, 8, hairc)
    for (fx, fy) in ((33, 5), (36, 7)):                                        # frangipani flower
        d.ellipse([fx - 3, fy - 3, fx + 3, fy + 3], fill=WHITE, outline=OUT)
    d.point((34, 6), fill=GOLD); d.point((35, 6), fill=GOLD)
    return im


# ================================================================== v0.7: Stardew-style art pass
# Everything below re-draws the terrain, trees, rocks, soil and UI frames in a warmer, richer, more
# "cosy farm" style, and stylize() gives every sprite coloured outlines and a warm colour grade.
# Sizes are unchanged, so the game code doesn't care.
import colorsys

SV_GRASS = [(104, 166, 64), (96, 156, 58), (116, 176, 70), (70, 128, 50), (146, 196, 90), (52, 102, 44)]   # base, mid, light, dark, tip, outline
SV_FIELD = [(116, 160, 70), (108, 150, 64), (126, 170, 76), (84, 124, 54), (156, 192, 96), (62, 100, 46)]
SV_FOREST = [(78, 140, 62), (70, 130, 56), (90, 152, 68), (50, 104, 46), (128, 180, 84), (38, 84, 40)]
SV_DIRT = [(204, 156, 98), (188, 140, 86), (222, 178, 120), (160, 114, 70), (140, 98, 60)]                  # base, mid, light, dark, shadow
SV_SAND = [(240, 220, 164), (228, 204, 146), (250, 236, 190), (210, 182, 124), (190, 162, 108)]
SV_STONE = [(196, 186, 168), (178, 168, 150), (220, 212, 196), (146, 136, 122), (118, 108, 98)]
SV_WATER = [(62, 140, 214), (54, 126, 200), (96, 172, 236), (42, 104, 176), (168, 220, 248), (236, 250, 255)]  # base, mid, glint, deep, light, foam
SV_BANK = [(150, 104, 62), (122, 82, 50), (96, 62, 40)]
SV_WOOD = [(176, 116, 64), (148, 94, 50), (206, 148, 90), (112, 70, 38)]
_WAVE = [0, 1, 1, 0, -1, 0, 1, 0, 0, 1, 0, -1, -1, 0, 1, 0]


def _h(*k):
    return zlib.crc32(repr(k).encode())


def _sv_grass(px, v, pal, tufts=4, flowers=True):
    for y in range(T):
        for x in range(T):
            n = _h("g", (x + (y // 2) % 2) // 2, y // 2, v % 4) % 10
            m = _h("g1", x, y, v) % 23
            px[x, y] = pal[1] if n < 2 else (pal[2] if (n == 9 or m == 0) else pal[0])
    r = rng("tuft", v, pal[0])
    spots = []
    for _ in range(tufts + (1 if v % 3 == 0 else 0)):
        x, y = r.randrange(1, 11), r.randrange(3, 14)
        if any(abs(x - a) < 4 and abs(y - b) < 3 for a, b in spots): continue
        spots.append((x, y))
        for (dx, dy) in ((0, 1), (1, 0), (2, 1), (3, 0)): px[x + dx, y + dy] = pal[3]
        px[x + 1, y - 1] = pal[4]; px[x + 3, y - 1] = pal[2]
    if flowers and v == 5:
        for (fx, fy, c) in ((4, 5, (255, 236, 110)), (12, 11, (255, 255, 250))):
            for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)): px[fx + dx, fy + dy] = c
            px[fx, fy] = (246, 160, 60)
    if flowers and v == 6:
        for (fx, fy) in ((6, 9), (13, 4)):
            for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)): px[fx + dx, fy + dy] = (240, 120, 176)
            px[fx, fy] = (255, 228, 120)
    if v == 7:   # a little pebble
        px[10, 7] = (196, 192, 186); px[11, 7] = (176, 172, 168); px[10, 8] = (130, 126, 124); px[11, 8] = (130, 126, 124)


def _ground_mask(mask, x, y):
    """True where this pixel belongs to the inner kind (path/sand/stone), False where grass overhangs."""
    n, e, s, w = mask
    bn = 3 + _WAVE[x] if not n else -9
    bs = 3 + _WAVE[(x + 5) % 16] if not s else -9
    bw = 3 + _WAVE[y] if not w else -9
    be = 3 + _WAVE[(y + 9) % 16] if not e else -9
    if y < bn or 15 - y < bs or x < bw or 15 - x < be: return False
    for (cx, cy, ok) in ((bw, bn, not n and not w), (15 - be, bn, not n and not e), (bw, 15 - bs, not s and not w), (15 - be, 15 - bs, not s and not e)):
        if ok and abs(x - cx) + abs(y - cy) < 2: return False
    return True


def _sv_ground(px, mask, v, inner, grass=SV_GRASS):
    """grass with an inner area of another material and soft overhanging grass edges"""
    _sv_grass(px, v % 3, grass, tufts=2, flowers=False)
    ins = [[_ground_mask(mask, x, y) for x in range(T)] for y in range(T)]
    for y in range(T):
        for x in range(T):
            if ins[y][x]:
                px[x, y] = inner(x, y)
    for y in range(T):
        for x in range(T):
            if ins[y][x]:
                if y > 0 and not ins[y - 1][x]: px[x, y] = _shade(px[x, y], 0.82)      # shadow under the grass lip
            else:
                near = any(0 <= x + dx < T and 0 <= y + dy < T and ins[y + dy][x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                if near: px[x, y] = grass[5] if (y < T - 1 and ins[y + 1][x]) else grass[3]


def _shade(c, f):
    return tuple(max(0, min(255, int(ch * f))) for ch in c[:3])


def _dirt_tex(pal, v, kind):
    def f(x, y):
        n = _h(kind, x, y, v) % 23
        if n < 5: return pal[1]
        if n == 22: return pal[2]
        if n == 21: return pal[3]
        return pal[0]
    return f


def _stone_tex(v):
    # flagstones: two rows of stones with mortar lines, offset per row
    def f(x, y):
        row = 0 if y < 8 else 1
        off = (3 if (v + row) % 2 else 11)
        bx = (x - off) % 16
        if y in (7, 15) or bx == 0: return SV_STONE[3]
        if y in (0, 8) or bx == 1: return SV_STONE[2]
        if y in (6, 14) or bx == 15: return SV_STONE[1]
        return SV_STONE[1] if _h("st", x, y, v) % 9 == 0 else SV_STONE[0]
    return f


def _sv_water(px, v, mask):
    n, e, s, w = mask
    for y in range(T):
        for x in range(T):
            k = _h("w", x // 2, y, v % 4) % 9
            px[x, y] = SV_WATER[1] if k < 3 else SV_WATER[0]
    r = rng("glint", v)
    if v % 3 != 2:
        gx, gy = r.randrange(2, 10), r.randrange(4, 12)
        for i in range(4): px[gx + i, gy] = SV_WATER[2]
        px[gx + 1, gy] = SV_WATER[4]; px[gx + 2, gy] = SV_WATER[4]
        if v % 2: px[gx + 5, gy - 2] = SV_WATER[2]; px[gx + 6, gy - 2] = SV_WATER[2]
    # shore: deep shadow band under land, earth lip, grass overhang
    if not n:
        for x in range(T):
            g = 2 + (_WAVE[x] > 0)
            for y in range(0, g): px[x, y] = SV_GRASS[0] if y < g - 1 else SV_GRASS[5]
            px[x, g] = SV_BANK[0]; px[x, g + 1] = SV_BANK[1]; px[x, g + 2] = SV_BANK[2]
            px[x, g + 3] = SV_WATER[3]; px[x, g + 4] = SV_WATER[3] if x % 3 else SV_WATER[1]
    if not w:
        for y in range(T):
            if not n and y < 6: continue
            px[0, y] = SV_GRASS[0]; px[1, y] = SV_GRASS[5]; px[2, y] = SV_BANK[2]; px[3, y] = SV_WATER[3]
    if not e:
        for y in range(T):
            if not n and y < 6: continue
            px[15, y] = SV_GRASS[0]; px[14, y] = SV_GRASS[5]; px[13, y] = SV_BANK[2]; px[12, y] = SV_WATER[3]
    if not s:
        for x in range(T):
            if (not w and x < 2) or (not e and x > 13): continue
            px[x, 12] = SV_WATER[5] if (x + v) % 4 else SV_WATER[4]
            px[x, 13] = SV_WATER[4]
            px[x, 14] = SV_GRASS[5]; px[x, 15] = SV_GRASS[0]


def _sv_dock(px, v, mask):
    for y in range(T):
        plank = y // 4
        for x in range(T):
            c = SV_WOOD[0] if plank % 2 else SV_WOOD[1]
            if y % 4 == 0: c = SV_WOOD[2]
            if y % 4 == 3: c = SV_WOOD[3]
            if _h("dk", x, plank, v) % 13 == 0 and y % 4 in (1, 2): c = SV_WOOD[3]
            px[x, y] = c
    for y in (1, 5, 9, 13):
        px[2, y + 1] = (90, 80, 76); px[13, y + 1] = (90, 80, 76)
    if not mask[1]:
        for y in range(T): px[15, y] = SV_WOOD[3]
    if not mask[3]:
        for y in range(T): px[0, y] = SV_WOOD[3]


def tile(kind, variant, mask):
    key = ("sv", kind, variant, mask)
    if key in _cache:
        return _cache[key]
    im = Image.new("RGBA", (T, T), (0, 0, 0, 255))
    px = im.load()
    if kind == "grass": _sv_grass(px, variant, SV_GRASS)
    elif kind == "field": _sv_grass(px, variant, SV_FIELD, tufts=3, flowers=False)
    elif kind == "forest": _sv_grass(px, variant, SV_FOREST, tufts=5)
    elif kind == "path": _sv_ground(px, mask, variant, _dirt_tex(SV_DIRT, variant, "dirt"))
    elif kind == "sand_path": _sv_ground(px, mask, variant, _dirt_tex(SV_SAND, variant, "sand"))
    elif kind == "sand":
        f = _dirt_tex(SV_SAND, variant, "sand")
        for y in range(T):
            for x in range(T): px[x, y] = f(x, y)
        if variant == 3: px[5, 9] = (250, 220, 220); px[6, 9] = (236, 186, 186); px[5, 10] = (210, 160, 160)   # shell
    elif kind == "stone": _sv_ground(px, mask, variant, _stone_tex(variant))
    elif kind == "water": _sv_water(px, variant, mask)
    elif kind == "dock": _sv_dock(px, variant, mask)
    else: _sv_grass(px, variant, SV_GRASS)
    _cache[key] = im
    return im


# ------------------------------------------------------------------ leafy crowns (Stardew-style clumps)
LEAF_SV = [(40, 96, 46), (56, 122, 50), (80, 150, 58), (114, 180, 70), (164, 214, 98)]   # outline, shadow, mid, light, highlight


def crown(d, blobs, pal=LEAF_SV):
    """blobs: list of (cx, cy, r). Draws an outlined, 3-tone shaded clump of leaves."""
    for cx, cy, r in blobs: d.ellipse([cx - r - 1, cy - r - 1, cx + r + 1, cy + r + 1], fill=pal[0])
    for cx, cy, r in blobs: d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=pal[1])
    for cx, cy, r in blobs:
        rr = max(1, r - 2); d.ellipse([cx - rr - 1, cy - rr - 2, cx + rr - 1, cy + rr - 2], fill=pal[2])
    for cx, cy, r in blobs:
        rr = max(1, min(r - 4, int(r * 0.5)))
        if r >= 4: d.ellipse([cx - rr - 2, cy - rr - 3, cx + rr - 2, cy + rr - 3], fill=pal[3])
    for cx, cy, r in blobs:
        if r >= 5:
            d.point((cx - r // 2 - 1, cy - r // 2 - 2), fill=pal[4]); d.point((cx - r // 2, cy - r // 2 - 2), fill=pal[4])
            d.point((cx - r // 2 - 1, cy - r // 2 - 1), fill=pal[4])


def trunk(d, x, y0, y1, w=7):
    bark = [(140, 96, 60), (108, 72, 44), (176, 128, 82), (78, 50, 32)]
    d.rectangle([x, y0, x + w - 1, y1], fill=bark[0], outline=bark[3])
    d.line([x + 1, y0 + 1, x + 1, y1 - 1], fill=bark[2])
    for i, yy in enumerate(range(y0 + 3, y1 - 1, 4)):
        d.line([x + 3 + (i % 2), yy, x + 3 + (i % 2), yy + 2], fill=bark[1])
    d.polygon([(x - 2, y1), (x, y1 - 3), (x + 1, y1)], fill=bark[0], outline=bark[3])            # roots
    d.polygon([(x + w + 1, y1), (x + w - 1, y1 - 3), (x + w - 2, y1)], fill=bark[0], outline=bark[3])


def obj_tree():
    im, d = new(32, 48)
    d.ellipse([5, 41, 27, 47], fill=(30, 70, 30, 110))
    trunk(d, 13, 26, 44)
    crown(d, [(16, 22, 9), (8, 19, 6), (24, 19, 6), (10, 11, 7), (22, 11, 7), (16, 7, 7), (16, 15, 8)])
    for (x, y) in ((9, 18), (21, 14), (15, 22), (24, 21)):   # mangoes
        d.ellipse([x, y, x + 2, y + 3], fill=(250, 196, 60), outline=(150, 92, 30))
        d.point((x + 1, y + 1), fill=(255, 236, 150))
    return im


def big_tree(bg, fg, x0, y0, w=4, h=5, col=None):
    db, df = ImageDraw.Draw(bg), ImageDraw.Draw(fg)
    W, H = w * T, h * T
    db.ellipse([x0 + 6, y0 + H - 12, x0 + W - 6, y0 + H - 2], fill=(30, 70, 30, 120))
    trunk(db, x0 + W // 2 - 6, y0 + H - 34, y0 + H - 4, 12)
    rect(db, x0 + W // 2 - 7, y0 + H - 22, 14, 3, SAFFRON)       # prayer cloth (bodhi)
    r = rng("bigtree", x0, y0)
    cx, cy = x0 + W // 2, y0 + (H - 24) // 2 + 2
    blobs = [(cx, cy + 4, W // 3)]
    for _ in range(12):
        a = r.random() * math.tau; rr = r.uniform(0.35, 0.85)
        blobs.append((cx + math.cos(a) * (W / 2 - 12) * rr, cy + math.sin(a) * (H / 2 - 20) * rr, r.randrange(8, 13)))
    crown(df, blobs)


def obj_rock(copper=False):
    im, d = new()
    g = [(150, 148, 154), (186, 186, 190), (222, 222, 224), (110, 106, 116), (70, 64, 74)]
    d.ellipse([1, 12, 15, 16], fill=(30, 60, 30, 100))
    d.polygon([(1, 13), (2, 7), (6, 3), (11, 3), (14, 7), (15, 12), (13, 14), (3, 14)], fill=g[0], outline=g[4])
    d.polygon([(3, 8), (6, 4), (11, 4), (12, 7), (8, 9)], fill=g[1])
    d.line([5, 5, 8, 4], fill=g[2]); d.point((5, 6), fill=g[2])
    d.line([3, 13, 13, 13], fill=g[3]); d.line([13, 9, 14, 12], fill=g[3])
    d.line([8, 10, 10, 11], fill=g[3])
    if copper:
        for p in ((5, 10), (10, 6), (11, 11), (7, 7)):
            d.point(p, fill=(214, 112, 50)); d.point((p[0] + 1, p[1]), fill=(250, 170, 90)); d.point((p[0], p[1] + 1), fill=(150, 70, 30))
    return im


def obj_clay():
    im, d = new()
    c = [(184, 110, 72), (210, 138, 96), (140, 80, 50), (100, 56, 36)]
    d.ellipse([1, 12, 15, 16], fill=(30, 60, 30, 90))
    d.ellipse([1, 6, 15, 15], fill=c[0], outline=c[3])
    d.ellipse([3, 7, 9, 11], fill=c[1]); d.point((4, 8), fill=(236, 176, 132))
    d.arc([3, 9, 13, 15], 20, 160, fill=c[2])
    return im


def obj_weeds():
    im, d = new()
    pal = [(44, 100, 40), (70, 140, 52), (104, 176, 66), (150, 208, 90)]
    for (cx, cy, rx, ry) in ((5, 11, 4, 3), (11, 11, 4, 3), (8, 8, 4, 4), (4, 7, 2, 3), (12, 7, 2, 3)):
        d.ellipse([cx - rx - 1, cy - ry - 1, cx + rx + 1, cy + ry + 1], fill=pal[0])
    for (cx, cy, rx, ry) in ((5, 11, 4, 3), (11, 11, 4, 3), (8, 8, 4, 4), (4, 7, 2, 3), (12, 7, 2, 3)):
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=pal[1])
        d.ellipse([cx - rx + 1, cy - ry, cx, cy - 1], fill=pal[2])
    for p in ((7, 6), (4, 5), (12, 5), (10, 9)): d.point(p, fill=pal[3])
    return im


def soil(wet):
    im, d = new()
    if wet: pal = [(104, 70, 48), (86, 56, 38), (126, 90, 64), (64, 40, 28)]
    else: pal = [(164, 112, 70), (140, 94, 58), (188, 136, 90), (110, 72, 44)]
    d.rounded_rectangle([0, 0, 15, 15], 2, fill=pal[0], outline=pal[3])
    px = im.load()
    for y in range(1, 15):
        for x in range(1, 15):
            k = _h("soil", x, y) % 11
            if k < 2: px[x, y] = pal[1]
            elif k == 10: px[x, y] = pal[2]
    for y in (4, 8, 12):
        d.line([2, y, 13, y], fill=pal[1]); d.line([2, y - 1, 13, y - 1], fill=pal[2])
    if wet:
        for p in ((4, 6), (11, 10), (7, 13)): px[p] = (140, 120, 120)
    return im


# ------------------------------------------------------------------ houses: shingled roofs + plank shading
_stilt_house_v1 = stilt_house


def stilt_house(bg, fg, x0, y0, roof=ROOF_R):
    _stilt_house_v1(bg, fg, x0, y0, roof)
    r, rd, rl = roof
    sh = Image.new("RGBA", fg.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    for i, yy in enumerate(range(y0 + 4, y0 + 32, 4)):
        off = 0 if i % 2 else 3
        for xx in range(x0 - 6 + off, x0 + 104, 6):
            ds.rectangle([xx, yy, xx + 5, yy + 3], fill=rl if (i + xx // 6) % 5 == 0 else r)
            ds.line([xx, yy + 3, xx + 5, yy + 3], fill=rd)
            ds.line([xx + 5, yy, xx + 5, yy + 3], fill=rd)
    m = Image.new("L", fg.size, 0)
    ImageDraw.Draw(m).polygon([(x0 - 2, y0 + 30), (x0 + 48, y0 + 2), (x0 + 98, y0 + 30)], fill=255)
    fg.paste(sh, (0, 0), m)
    df = ImageDraw.Draw(fg)
    df.line([(x0 + 48, y0 + 2), (x0 + 98, y0 + 30)], fill=rl, width=1)   # sunny ridge
    df.line([(x0 + 48, y0 + 2), (x0 - 2, y0 + 30)], fill=rd)


# ------------------------------------------------------------------ UI frames (wooden, Stardew-like)
UI_OUT = (64, 30, 18)
UI_WOOD = [(222, 132, 62), (248, 176, 96), (170, 90, 44), (120, 60, 30)]
UI_PAPER = (255, 226, 166); UI_PAPER_D = (232, 190, 122)


def _frame(d, w, h):
    d.rounded_rectangle([0, 0, w - 1, h - 1], 3, fill=UI_OUT)
    d.rounded_rectangle([1, 1, w - 2, h - 2], 2, fill=UI_WOOD[0])
    d.line([3, 1, w - 4, 1], fill=UI_WOOD[1]); d.line([1, 3, 1, h - 4], fill=UI_WOOD[1])
    d.line([3, h - 2, w - 4, h - 2], fill=UI_WOOD[2]); d.line([w - 2, 3, w - 2, h - 4], fill=UI_WOOD[2])
    d.rectangle([3, 3, w - 4, h - 4], fill=UI_WOOD[3])


def ui_panel():
    im, d = new(24, 24)
    _frame(d, 24, 24)
    d.rectangle([4, 4, 19, 19], fill=UI_PAPER)
    d.line([4, 4, 19, 4], fill=UI_PAPER_D); d.line([4, 4, 4, 19], fill=UI_PAPER_D)
    for (x, y) in ((1, 1), (21, 1), (1, 21), (21, 21)): d.point((x + 1, y + 1), fill=GOLD)
    return im


def ui_panel_dark():
    im, d = new(24, 24)
    _frame(d, 24, 24)
    d.rectangle([4, 4, 19, 19], fill=(104, 58, 34))
    d.line([4, 4, 19, 4], fill=(76, 40, 22)); d.line([4, 4, 4, 19], fill=(76, 40, 22))
    for (x, y) in ((1, 1), (21, 1), (1, 21), (21, 21)): d.point((x + 1, y + 1), fill=GOLD)
    return im


def ui_slot(selected=False):
    im, d = new(20, 20)
    d.rounded_rectangle([0, 0, 19, 19], 2, fill=(150, 88, 44))
    d.rectangle([1, 1, 18, 18], fill=(244, 206, 142))
    d.line([1, 1, 18, 1], fill=(200, 146, 88)); d.line([1, 1, 1, 18], fill=(200, 146, 88))
    d.line([2, 2, 17, 2], fill=(222, 176, 114)); d.line([2, 2, 2, 17], fill=(222, 176, 114))
    d.line([2, 18, 18, 18], fill=(255, 234, 188)); d.line([18, 2, 18, 18], fill=(255, 234, 188))
    if selected:
        d.rounded_rectangle([0, 0, 19, 19], 2, outline=(214, 48, 34))
        d.rectangle([1, 1, 18, 18], outline=(250, 96, 60))
    return im


def ui_bar_frame():
    im, d = new(12, 24)
    _frame(d, 12, 24)
    d.rectangle([3, 3, 8, 20], fill=(46, 28, 20))
    return im


# ------------------------------------------------------------------ the stylize pass
def _grade(c):
    r, g, b = c[0] / 255, c[1] / 255, c[2] / 255
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    if 0.17 < h < 0.45: h -= 0.012                    # greens lean a little yellow
    if 0.5 < h < 0.7: h -= 0.008                      # blues lean a little cyan
    s = min(1.0, s * 1.12 + (0.02 if s > 0.05 else 0))
    v = min(1.0, v * 1.03)
    r, g, b = colorsys.hsv_to_rgb(h, s, v)
    return (int(r * 255 + 0.5), int(g * 255 + 0.5), int(b * 255 + 0.5))


_grade_cache = {}


def _is_out(c):
    return abs(c[0] - OUT[0]) + abs(c[1] - OUT[1]) + abs(c[2] - OUT[2]) < 10


def stylize(im, outlines=True):
    """Warm colour grade + coloured outlines: each flat dark-brown outline pixel takes a dark shade
    of the colour it borders, the way hand-made farm-game sprites do."""
    im = im.convert("RGBA")
    src = im.load()
    w, h = im.size
    out = im.copy()
    dst = out.load()
    for y in range(h):
        for x in range(w):
            c = src[x, y]
            if c[3] == 0: continue
            if outlines and _is_out(c):
                acc, n = [0, 0, 0], 0
                for rad in (1, 2):
                    for dx, dy in ((rad, 0), (-rad, 0), (0, rad), (0, -rad)):
                        xx, yy = x + dx, y + dy
                        if 0 <= xx < w and 0 <= yy < h:
                            q = src[xx, yy]
                            if q[3] > 0 and not _is_out(q):
                                acc[0] += q[0]; acc[1] += q[1]; acc[2] += q[2]; n += 1
                    if n: break
                if n:
                    m = (acc[0] / n, acc[1] / n, acc[2] / n)
                    dst[x, y] = (int(m[0] * 0.38 + 18), int(m[1] * 0.34 + 10), int(m[2] * 0.36 + 12), c[3])
                    continue
            key = c[:3]
            g = _grade_cache.get(key)
            if g is None:
                g = _grade(key); _grade_cache[key] = g
            dst[x, y] = g + (c[3],)
    return out


# ================================================================== v0.8: more props — forage, gold ore, decorations
RUMDUOL = [(250, 236, 176), (232, 200, 110), (176, 130, 60)]   # petals, centre, outline


def obj_flowers():
    """Rumduol flower bush (forage by hand)."""
    im, d = new()
    d.ellipse([2, 12, 14, 16], fill=(30, 60, 30, 80))
    crown(d, [(5, 11, 3), (11, 11, 3), (8, 9, 4)])
    for (x, y) in ((5, 8), (10, 7), (8, 11), (12, 10)):
        d.polygon([(x, y - 2), (x + 2, y + 1), (x - 2, y + 1)], fill=RUMDUOL[0], outline=RUMDUOL[2])
        d.point((x, y), fill=RUMDUOL[1])
    return im


def obj_mushroom():
    im, d = new()
    d.ellipse([3, 13, 13, 16], fill=(30, 60, 30, 80))
    for (x, y, s) in ((6, 9, 4), (11, 11, 3)):
        rect(d, x - 1, y, 3, 5 if s == 4 else 3, (238, 226, 200)); d.line([x - 1, y, x - 1, y + 4], fill=(200, 186, 160))
        d.chord([x - s, y - s, x + s, y + s // 2 + 1], 180, 360, fill=(200, 80, 60), outline=OUT)
        d.point((x - 1, y - s + 2), fill=WHITE); d.point((x + 1, y - 2), fill=WHITE)
    return im


def obj_gold_rock():
    im = obj_rock()
    d = ImageDraw.Draw(im)
    for p in ((5, 9), (10, 6), (11, 11), (7, 6), (8, 12)):
        d.point(p, fill=(240, 196, 50)); d.point((p[0] + 1, p[1]), fill=(255, 240, 150)); d.point((p[0], p[1] + 1), fill=(170, 120, 20))
    return im


def _icon_rumduol():
    im, d = new()
    for a in range(3):
        ang = a * 2.094 - 1.57
        x, y = 8 + math.cos(ang) * 3.5, 8 + math.sin(ang) * 3.5
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=RUMDUOL[0], outline=OUT)
    d.ellipse([6, 6, 10, 10], fill=RUMDUOL[1], outline=RUMDUOL[2])
    d.line([8, 11, 6, 15], fill=LEAF_D)
    return im


def _icon_mushroom():
    im, d = new()
    rect(d, 6, 8, 4, 6, (238, 226, 200)); d.rectangle([6, 8, 9, 13], outline=OUT)
    d.chord([1, 2, 14, 12], 180, 360, fill=(200, 80, 60), outline=OUT)
    d.point((5, 4), fill=WHITE); d.point((9, 3), fill=WHITE); d.point((11, 5), fill=WHITE)
    return im


def _icon_gold():
    im, d = new()
    d.polygon([(3, 11), (5, 6), (9, 4), (13, 7), (13, 12), (8, 14)], fill=(232, 182, 40), outline=OUT)
    d.polygon([(5, 7), (9, 5), (10, 8), (6, 10)], fill=(255, 236, 140))
    d.point((11, 11), fill=(170, 116, 20))
    return im


EXTRA_ICONS.update({"rumduol": _icon_rumduol, "mushroom": _icon_mushroom, "gold": _icon_gold})


# ---- decorations baked into the ground layer (not interactive)
def decor_flowers(bg, x0, y0, v=0):
    d = ImageDraw.Draw(bg)
    cols = [((255, 236, 110), (246, 160, 60)), ((240, 120, 176), (255, 228, 120)), ((250, 250, 246), (246, 200, 80)),
            ((150, 140, 240), (255, 240, 160)), ((240, 90, 70), (255, 220, 120))]
    r = rng("fl", x0, y0)
    for _ in range(4 + v % 3):
        fx, fy = x0 + r.randrange(2, 14), y0 + r.randrange(3, 14)
        pet, mid = cols[(v + r.randrange(2)) % len(cols)]
        d.point((fx, fy + 1), fill=(60, 120, 46)); d.point((fx, fy + 2), fill=(60, 120, 46))
        for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)): d.point((fx + dx, fy + dy), fill=pet)
        d.point((fx, fy), fill=mid)


def decor_tallgrass(bg, x0, y0, v=0):
    d = ImageDraw.Draw(bg)
    r = rng("tg", x0, y0)
    for _ in range(5):
        x = x0 + r.randrange(2, 14); h = r.randrange(5, 9)
        d.line([x, y0 + 14, x - 1, y0 + 14 - h], fill=(60, 120, 44))
        d.line([x + 1, y0 + 14, x + 2, y0 + 15 - h], fill=(108, 170, 64))
        d.point((x - 1, y0 + 14 - h), fill=(170, 210, 100))


def decor_stones(bg, x0, y0, v=0):
    d = ImageDraw.Draw(bg)
    for (x, y, w) in ((4, 10, 4), (9, 7, 3), (10, 12, 2)):
        d.ellipse([x0 + x, y0 + y, x0 + x + w, y0 + y + w - 1], fill=(170, 168, 170), outline=(96, 92, 100))
        d.point((x0 + x + 1, y0 + y + 1), fill=(214, 214, 216))


def decor_bush(bg, fg, x0, y0, v=0):
    """1-tile round bush (blocks walking)"""
    d = ImageDraw.Draw(bg)
    d.ellipse([x0 + 1, y0 + 12, x0 + 15, y0 + 16], fill=(30, 70, 30, 100))
    crown(d, [(x0 + 5, y0 + 10, 4), (x0 + 11, y0 + 10, 4), (x0 + 8, y0 + 6, 5)])
    if v % 3 == 0:   # berries
        for p in ((5, 8), (10, 6), (12, 10), (7, 11)): d.point((x0 + p[0], y0 + p[1]), fill=(220, 50, 70))


def decor_log(bg, fg, x0, y0, v=0):
    """2-tile fallen log (blocks walking)"""
    d = ImageDraw.Draw(bg)
    bark = [(140, 96, 60), (108, 72, 44), (176, 128, 82), (78, 50, 32)]
    d.ellipse([x0 + 2, y0 + 12, x0 + 30, y0 + 16], fill=(30, 70, 30, 100))
    d.rounded_rectangle([x0 + 2, y0 + 5, x0 + 28, y0 + 13], 3, fill=bark[0], outline=bark[3])
    d.line([x0 + 4, y0 + 6, x0 + 26, y0 + 6], fill=bark[2])
    for x in range(x0 + 7, x0 + 26, 6): d.line([x, y0 + 8, x + 3, y0 + 8], fill=bark[1])
    d.ellipse([x0 + 24, y0 + 5, x0 + 31, y0 + 13], fill=(206, 160, 104), outline=bark[3])
    d.ellipse([x0 + 26, y0 + 7, x0 + 29, y0 + 11], outline=(170, 124, 76))
    d.point((x0 + 10, y0 + 4), fill=(110, 176, 70)); d.point((x0 + 11, y0 + 3), fill=(110, 176, 70))   # sprout


def decor_stump(bg, fg, x0, y0, v=0):
    d = ImageDraw.Draw(bg)
    bark = [(140, 96, 60), (108, 72, 44), (176, 128, 82), (78, 50, 32)]
    d.ellipse([x0 + 2, y0 + 11, x0 + 14, y0 + 16], fill=(30, 70, 30, 100))
    d.rectangle([x0 + 3, y0 + 6, x0 + 12, y0 + 13], fill=bark[0], outline=bark[3])
    d.line([x0 + 5, y0 + 8, x0 + 5, y0 + 12], fill=bark[1]); d.line([x0 + 9, y0 + 9, x0 + 9, y0 + 12], fill=bark[1])
    d.ellipse([x0 + 3, y0 + 3, x0 + 12, y0 + 8], fill=(214, 168, 110), outline=bark[3])
    d.ellipse([x0 + 6, y0 + 4, x0 + 9, y0 + 7], outline=(176, 128, 82))
    d.polygon([(x0 + 1, y0 + 13), (x0 + 3, y0 + 10), (x0 + 4, y0 + 13)], fill=bark[0], outline=bark[3])


def decor_lily(bg, x0, y0, v=0):
    """lily pads / lotus on water"""
    d = ImageDraw.Draw(bg)
    r = rng("lily", x0, y0)
    for _ in range(2):
        x, y = x0 + r.randrange(2, 11), y0 + r.randrange(3, 11)
        d.pieslice([x, y, x + 6, y + 4], 30, 330, fill=(70, 150, 60), outline=(40, 96, 46))
        d.point((x + 2, y + 1), fill=(130, 196, 90))
    if v % 2 == 0:
        x, y = x0 + 9, y0 + 9
        d.polygon([(x, y), (x + 2, y - 4), (x + 4, y)], fill=(250, 170, 200), outline=(190, 90, 130))
        d.polygon([(x - 2, y), (x, y - 2), (x + 1, y)], fill=(255, 200, 220)); d.polygon([(x + 3, y), (x + 4, y - 2), (x + 6, y)], fill=(255, 200, 220))


def decor_reeds(bg, x0, y0, v=0):
    d = ImageDraw.Draw(bg)
    for i, x in enumerate((4, 7, 10, 12)):
        h = 8 + (i * 3) % 4
        d.line([x0 + x, y0 + 15, x0 + x, y0 + 15 - h], fill=(84, 140, 56))
        if i % 2 == 0:
            d.rectangle([x0 + x - 1, y0 + 15 - h - 1, x0 + x, y0 + 15 - h + 2], fill=(130, 82, 46))


def decor_fern(bg, x0, y0, v=0):
    d = ImageDraw.Draw(bg)
    for (ax, ay, bx, by) in ((8, 14, 2, 6), (8, 14, 14, 6), (8, 14, 5, 3), (8, 14, 11, 3), (8, 14, 8, 2)):
        d.line([x0 + ax, y0 + ay, x0 + bx, y0 + by], fill=(46, 104, 44), width=2)
        d.line([x0 + ax, y0 + ay, x0 + bx, y0 + by], fill=(96, 164, 62))


# ================================================================== v0.9: Stardew-style characters
# Same 16x24 frames and layer names as before (the game and the HUD doll don't change), but with a
# bigger round head, 2-pixel eyes, 3-tone shading, a walking bob and chunkier hair.
# Greys: CB light, CS mid, CD dark, CO outline (the runtime tint turns CO into a dark coloured outline).
CB, CS, CD, CO = (250, 250, 250), (212, 212, 212), (168, 168, 168), (78, 78, 78)
HI = (255, 255, 255)
EYE = (40, 28, 30); BLUSH = (238, 150, 140); SHOE = (86, 56, 40); SHOE_L = (122, 82, 56)
CONE = (230, 202, 128); CONE_D = (190, 156, 88); CONE_L = (246, 224, 160)


def _bob(frame):
    return 1 if frame in (1, 3) else 0


def _legs9(direction, step):
    """(x, y, w, h) of each bare leg, rows 18..21; a lifted leg is one pixel shorter."""
    if direction == "side":
        return [(6 + step, 18, 2, 4), (9 - step, 18, 2, 4)]
    return [(5, 18, 2, 4 - (1 if step == 1 else 0)), (9, 18, 2, 4 - (1 if step == -1 else 0))]


def _arms9(direction, step, b):
    if direction == "side":
        sw = -step * 2
        return [(7 + sw, 13 + b, 2, 5)]
    return [(2, 13 + b + max(0, step), 2, 5), (12, 13 + b + max(0, -step), 2, 5)]


def _head(d, direction, b):
    d.rounded_rectangle([3, 2 + b, 12, 11 + b], 3, fill=CB, outline=CO)
    if direction == "side":
        d.line([4, 10 + b, 10, 10 + b], fill=CS)           # under-jaw shade
        d.point((7, 8 + b), fill=CD); d.point((7, 9 + b), fill=CS)   # ear
        d.point((13, 8 + b), fill=CB); d.point((13, 9 + b), fill=CO)  # nose bump
    else:
        d.line([11, 4 + b, 11, 10 + b], fill=CS)             # right-side shade
        d.line([5, 10 + b, 10, 10 + b], fill=CS)
        d.point((2, 7 + b), fill=CS); d.point((13, 7 + b), fill=CD)  # ears
        d.point((2, 8 + b), fill=CO); d.point((13, 8 + b), fill=CO)


def player_layer(layer, style, direction, frame):
    im, d = new(16, 24)
    step = (0, 1, 0, -1)[frame]
    b = _bob(frame)
    if layer == "shadow":
        d.ellipse([3, 21, 12, 23], fill=(0, 0, 0, 72))
        d.ellipse([5, 21, 10, 23], fill=(0, 0, 0, 40))
    elif layer == "skin":
        for (x, y, w, h) in _legs9(direction, step):
            rect(d, x, y, w, h, CB); d.line([x + w - 1, y, x + w - 1, y + h - 1], fill=CS)
        for (x, y, w, h) in _arms9(direction, step, b):
            rect(d, x, y, w, h, CB)
            d.line([x + w - 1, y, x + w - 1, y + h - 1], fill=CS)
            rect(d, x, y + h - 2, w, 2, CB); d.point((x + w - 1, y + h - 1), fill=CD)   # hand
            d.point((x, y + h), fill=CO); d.point((x + w - 1, y + h), fill=CO)
        _head(d, direction, b)
    elif layer == "pants":
        y0 = 17 + b
        if style == 3:   # sampot: flared wrap skirt
            if direction == "side":
                d.polygon([(5, y0), (10, y0), (11, 21), (4, 21)], fill=CB, outline=CO)
                d.line([9, y0 + 1, 10, 20], fill=CS)
            else:
                d.polygon([(4, y0), (11, y0), (12, 21), (3, 21)], fill=CB, outline=CO)
                d.line([8, y0 + 1, 9, 20], fill=CD); d.line([10, y0 + 1, 11, 20], fill=CS)
                d.line([4, 21, 11, 21], fill=CS)
            d.line([4, y0, 11, y0], fill=CS)
        else:
            d.rectangle([4, y0, 11, y0 + 1], fill=CB, outline=None)
            d.line([4, y0, 11, y0], fill=CD)                      # belt line
            for (x, y, w, h) in _legs9(direction, step):
                hh = h if style == 1 else 2
                top = min(y, y0 + 1)
                rect(d, x, top, w, y + hh - top, CB)
                d.line([x + w - 1, top, x + w - 1, y + hh - 1], fill=CS)
                if style == 2: d.line([x, y + hh - 1, x + w - 1, y + hh - 1], fill=CS)   # cuff
            if direction != "side": d.point((7, y0 + 1), fill=CS); d.point((8, y0 + 1), fill=CS)
    elif layer == "shirt":
        if direction == "side":
            d.rounded_rectangle([5, 12 + b, 10, 17 + b], 1, fill=CB, outline=CO)
            d.line([9, 13 + b, 9, 16 + b], fill=CS)
        else:
            d.rounded_rectangle([4, 12 + b, 11, 17 + b], 1, fill=CB, outline=CO)
            d.line([10, 13 + b, 10, 16 + b], fill=CS)
            d.point((5, 13 + b), fill=HI); d.point((6, 13 + b), fill=HI)
        d.line([5, 17 + b, 10, 17 + b], fill=CD)
        sleeve_rows = 5 if style == 4 else 2
        for (x, y, w, h) in _arms9(direction, step, b):
            yy = y - 1
            rect(d, x, yy, w, sleeve_rows + 1, CB)
            d.line([x + w - 1, yy, x + w - 1, yy + sleeve_rows], fill=CS)
            if direction == "side": d.line([x - 1, yy, x - 1, yy + sleeve_rows], fill=CO)
            else: d.line([x, yy + sleeve_rows, x + w - 1, yy + sleeve_rows], fill=CD)
        if style == 2:   # collar shirt
            if direction == "down":
                d.point((6, 12 + b), fill=HI); d.point((9, 12 + b), fill=HI)
                d.point((7, 13 + b), fill=CD); d.point((8, 13 + b), fill=CD)
                for y in (14, 16): d.point((8, y + b), fill=CD)
            else:
                d.line([5, 12 + b, 10, 12 + b], fill=HI)
        if style == 3:   # stripes
            for y in (14, 16):
                d.line([5, y + b, 10, y + b], fill=CD)
    elif layer == "face":
        for (x, y, w, h) in _legs9(direction, step):    # boots
            yb = y + h - 1
            if direction == "side":
                rect(d, x, yb, 3, 2, SHOE); d.point((x + 2, yb), fill=SHOE_L)
            else:
                rect(d, x - (1 if x < 8 else 0), yb, 3, 2, SHOE); d.point((x, yb), fill=SHOE_L)
        if direction == "down":
            for ex in (5, 10):
                rect(d, ex, 7 + b, 1, 2, EYE)
            d.point((4, 9 + b), fill=BLUSH); d.point((11, 9 + b), fill=BLUSH)
        elif direction == "side":
            rect(d, 11, 7 + b, 1, 2, EYE); d.point((11, 9 + b), fill=BLUSH)
    elif layer == "hair":
        _hair9(d, style, direction, b)
    elif layer == "hat":
        if style == 1:   # conical straw hat (doun)
            d.polygon([(0, 6 + b), (7, 0 + b), (8, 0 + b), (15, 6 + b)], fill=CONE, outline=CONE_D)
            d.line([1, 6 + b, 14, 6 + b], fill=CONE_D)
            d.line([3, 4 + b, 7, 1 + b], fill=CONE_L); d.line([9, 2 + b, 12, 5 + b], fill=CONE_D)
            d.line([0, 7 + b, 15, 7 + b], fill=(150, 116, 60, 120))   # brim shadow on the face
        elif style == 2:   # krama head wrap
            for x in range(3, 13):
                for y in range(1, 5):
                    d.point((x, y + b), fill=KRAMA if (x + y) % 2 else WHITE)
            d.line([3, 5 + b, 12, 5 + b], fill=(150, 30, 34)); d.line([3, 0 + b, 12, 0 + b], fill=(150, 30, 34))
            if direction != "up":
                kx = 12 if direction == "down" else 3
                d.point((kx, 6 + b), fill=KRAMA); d.point((kx + (1 if direction == "down" else -1), 7 + b), fill=WHITE)
            else:
                rect(d, 7, 5 + b, 2, 3, KRAMA)
        elif style == 3:   # frangipani flower
            fx = 11 if direction != "up" else 4
            for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
                d.point((fx + dx, 3 + dy + b), fill=(252, 244, 228))
            d.point((fx, 3 + b), fill=(255, 210, 80))
            d.point((fx + 1, 4 + b), fill=(240, 120, 170))
    return im


def _hair9(d, style, direction, b):
    B, S, D, O = CB, CS, CD, CO
    y = b
    if direction == "down":
        d.rounded_rectangle([2, 1 + y, 13, 6 + y], 3, fill=B, outline=O)
        rect(d, 2, 6 + y, 2, 3, B); rect(d, 12, 6 + y, 2, 3, B)
        d.line([2, 6 + y, 2, 8 + y], fill=O); d.line([13, 6 + y, 13, 8 + y], fill=O)
        for x in (4, 7, 8, 11): d.point((x, 6 + y), fill=B)       # jagged fringe
        d.point((6, 6 + y), fill=S); d.point((9, 6 + y), fill=S)
        rect(d, 4, 2 + y, 4, 1, HI); d.point((9, 2 + y), fill=HI)   # shine
        d.line([12, 3 + y, 12, 5 + y], fill=S); d.line([4, 5 + y, 11, 5 + y], fill=S)
        if style == 2:
            for x in (3, 6, 9): d.polygon([(x, 2 + y), (x + 1, 0 + y), (x + 3, 2 + y)], fill=B, outline=O)
        if style == 3:
            rect(d, 2, 6 + y, 2, 9, B); rect(d, 12, 6 + y, 2, 9, B)
            d.line([1, 5 + y, 1, 14 + y], fill=O); d.line([14, 5 + y, 14, 14 + y], fill=O)
            d.line([3, 7 + y, 3, 14 + y], fill=S); d.line([13, 7 + y, 13, 14 + y], fill=D)
            d.line([2, 15 + y, 3, 15 + y], fill=O); d.line([12, 15 + y, 13, 15 + y], fill=O)
        if style == 4:
            d.ellipse([5, -2 + y, 10, 2 + y], fill=B, outline=O); d.point((6, -1 + y), fill=HI)
        if style == 5:
            rect(d, 13, 5 + y, 2, 6, B); d.line([15, 5 + y, 15, 10 + y], fill=O); d.point((14, 11 + y), fill=O)
            d.point((14, 7 + y), fill=S)
    elif direction == "side":
        d.rounded_rectangle([3, 1 + y, 12, 6 + y], 3, fill=B, outline=O)
        rect(d, 3, 6 + y, 4, 4, B); d.line([2, 5 + y, 2, 9 + y], fill=O); d.line([3, 10 + y, 6, 10 + y], fill=O)
        d.point((11, 6 + y), fill=B); d.point((12, 6 + y), fill=B); d.point((9, 6 + y), fill=S)
        rect(d, 6, 2 + y, 4, 1, HI)
        d.line([4, 7 + y, 4, 9 + y], fill=S); d.line([4, 5 + y, 10, 5 + y], fill=S)
        if style == 2:
            for x in (3, 6, 9): d.polygon([(x, 2 + y), (x + 1, 0 + y), (x + 3, 2 + y)], fill=B, outline=O)
        if style == 3:
            rect(d, 2, 6 + y, 5, 9, B); d.line([1, 5 + y, 1, 14 + y], fill=O)
            d.line([2, 15 + y, 6, 15 + y], fill=O); d.line([4, 8 + y, 4, 14 + y], fill=S); d.line([6, 9 + y, 6, 14 + y], fill=D)
        if style == 4:
            d.ellipse([1, 0 + y, 5, 4 + y], fill=B, outline=O); d.point((2, 1 + y), fill=HI)
        if style == 5:
            rect(d, 0, 5 + y, 3, 6, B); d.line([0, 5 + y, 0, 10 + y], fill=O); d.point((1, 11 + y), fill=O)
            d.point((1, 7 + y), fill=S)
    else:   # up: back of the head
        d.rounded_rectangle([2, 1 + y, 13, 11 + y], 3, fill=B, outline=O)
        rect(d, 4, 2 + y, 5, 1, HI)
        d.line([6, 4 + y, 6, 10 + y], fill=S); d.line([9, 4 + y, 9, 10 + y], fill=S); d.line([12, 4 + y, 12, 10 + y], fill=D)
        if style == 2:
            for x in (3, 6, 9): d.polygon([(x, 2 + y), (x + 1, 0 + y), (x + 3, 2 + y)], fill=B, outline=O)
        if style == 3:
            d.rounded_rectangle([2, 4 + y, 13, 15 + y], 2, fill=B, outline=O)
            d.line([7, 6 + y, 7, 14 + y], fill=S); d.line([11, 6 + y, 11, 14 + y], fill=D)
        if style == 4:
            d.ellipse([5, -2 + y, 10, 2 + y], fill=B, outline=O); d.line([5, 3 + y, 10, 3 + y], fill=S)
        if style == 5:
            rect(d, 7, 11 + y, 2, 5, B); d.line([6, 11 + y, 6, 15 + y], fill=O); d.line([9, 11 + y, 9, 15 + y], fill=O)
            d.line([7, 16 + y, 8, 16 + y], fill=O); d.point((8, 13 + y), fill=S)


def npc_sprite(nid, direction):
    skin, hs, hairc, ss, shirtc, ps, pantc, hat = NPC_LOOKS[nid]
    im = Image.new("RGBA", (16, 24), (0, 0, 0, 0))
    im.alpha_composite(player_layer("shadow", 1, direction, 0))
    im.alpha_composite(_tint(player_layer("skin", 1, direction, 0), skin))
    im.alpha_composite(_tint(player_layer("pants", ps, direction, 0), pantc))
    im.alpha_composite(_tint(player_layer("shirt", ss, direction, 0), shirtc))
    im.alpha_composite(player_layer("face", 1, direction, 0))
    if hs: im.alpha_composite(_tint(player_layer("hair", hs, direction, 0), hairc))
    if hat: im.alpha_composite(player_layer("hat", hat, direction, 0))
    d = ImageDraw.Draw(im)
    if nid == "grandpa":
        if direction == "down":
            d.line([6, 9, 9, 9], fill=WHITE); d.point((5, 10), fill=WHITE_D); d.point((10, 10), fill=WHITE_D)   # moustache
            rect(d, 4, 7, 3, 1, (70, 70, 70)); rect(d, 9, 7, 3, 1, (70, 70, 70))   # glasses
            d.point((5, 7), fill=(170, 200, 220)); d.point((10, 7), fill=(170, 200, 220))
        if direction == "side":
            d.line([10, 7, 12, 7], fill=(70, 70, 70)); d.point((12, 9), fill=WHITE)
        d.line([14, 13, 14, 22], fill=WOOD_D); d.line([13, 13, 14, 13], fill=WOOD)   # walking cane
        for x in range(4, 12): d.point((x, 12), fill=KRAMA if x % 2 else WHITE)
    elif nid == "monk":
        if direction != "up":
            d.line([5, 3, 10, 3], fill=tuple(int(c * 0.86) for c in skin))
        d.polygon([(4, 12), (11, 17), (11, 12)], fill=(204, 102, 30))       # robe drape
        d.line([4, 12, 11, 17], fill=(160, 74, 20))
    elif nid == "yeay_sok":
        if direction != "up": d.point((3, 9), fill=GOLD); d.point((12, 9), fill=GOLD)
        for x in range(4, 12): d.point((x, 12), fill=KRAMA if x % 2 else WHITE)
    elif nid == "pou_rith":
        if direction == "down":
            for x in (5, 7, 8, 10): d.point((x, 10), fill=tuple(int(c * 0.78) for c in skin))   # stubble
    return im


# ---- portraits: 48x48, soft 3-tone shading in the Stardew style
def _lt(c, f=1.18): return tuple(min(255, int(v * f + 8)) for v in c[:3])
def _dk(c, f=0.78): return tuple(int(v * f) for v in c[:3])


def _p_eyes(d, happy, lashes=False, calm=False, iris=(64, 40, 30)):
    if happy:
        for x0 in (16, 27):
            d.arc([x0, 18, x0 + 6, 24], 200, 340, fill=OUT, width=2)
        return
    if calm:
        for x0 in (16, 27):
            d.arc([x0, 17, x0 + 6, 23], 20, 160, fill=OUT, width=2)
        return
    for x0 in (17, 27):
        rect(d, x0, 18, 4, 4, (250, 248, 244))        # white
        rect(d, x0 + 1, 18, 2, 4, iris)                 # iris
        rect(d, x0 + 1, 19, 2, 2, (22, 14, 14))         # pupil
        d.point((x0 + 1, 18), fill=WHITE)               # shine
        d.line([x0 - (1 if lashes else 0), 17, x0 + 3, 17], fill=OUT)
        if lashes: d.point((x0 + 4, 17), fill=OUT); d.point((x0 - 1, 18), fill=OUT)


def _p_mouth(d, happy, sd):
    if happy:
        d.chord([19, 25, 29, 32], 0, 180, fill=(140, 50, 44), outline=OUT)
        d.line([21, 26, 27, 26], fill=WHITE); d.point((24, 30), fill=(220, 110, 110))
    else:
        d.arc([20, 25, 28, 30], 30, 150, fill=(140, 70, 60))


def _p_base(d, skin, shirtc, collar=None):
    sd, sl = _dk(skin), _lt(skin, 1.08)
    # shoulders: light left, shade right
    d.polygon([(2, 47), (6, 38), (15, 34), (33, 34), (42, 38), (46, 47)], fill=shirtc, outline=OUT)
    d.polygon([(30, 35), (41, 39), (45, 47), (34, 47)], fill=_dk(shirtc, 0.82))
    d.line([8, 39, 14, 36], fill=_lt(shirtc))
    rect(d, 19, 29, 10, 7, skin); rect(d, 19, 29, 10, 2, sd); d.line([28, 29, 28, 35], fill=sd)   # neck
    d.line([18, 29, 18, 35], fill=OUT); d.line([29, 29, 29, 35], fill=OUT)
    if collar: d.polygon([(18, 34), (24, 40), (30, 34)], fill=collar, outline=OUT)
    # head with soft right-side shading
    d.ellipse([11, 4, 37, 33], fill=skin, outline=OUT)
    d.chord([11, 4, 37, 33], 300, 60, fill=sd)
    d.ellipse([12, 5, 34, 32], fill=skin)
    d.ellipse([15, 8, 22, 14], fill=sl)                                   # forehead light
    d.ellipse([8, 16, 14, 25], fill=skin, outline=OUT); d.ellipse([34, 16, 40, 25], fill=sd, outline=OUT)
    d.point((11, 20), fill=sd); d.point((37, 20), fill=_dk(skin, 0.65))
    d.line([25, 21, 25, 24], fill=sd); d.point((24, 25), fill=sd); d.point((26, 25), fill=sd)   # nose
    for x in (15, 16, 32, 33): d.point((x, 25), fill=BLUSH)
    for x in (16, 32): d.point((x, 26), fill=BLUSH)


def portrait(nid, mood="neutral"):
    """48x48 bust for the dialogue box (v0.9: shaded, Stardew-like)."""
    im, d = new(48, 48)
    skin, hs, hairc, ss, shirtc, ps, pantc, hat = NPC_LOOKS[nid]
    sd = _dk(skin)
    happy = mood == "happy"
    hl, hd = _lt(hairc, 1.35), _dk(hairc, 0.7)
    if nid == "lina":   # ponytail behind the head
        d.ellipse([34, 8, 46, 32], fill=hairc, outline=OUT); d.arc([36, 12, 44, 30], 300, 80, fill=hl)
    if nid == "yeay_sok":   # bun behind
        d.ellipse([16, -1, 32, 11], fill=hairc, outline=OUT); d.arc([19, 1, 29, 9], 200, 300, fill=hl)
    _p_base(d, skin, shirtc, collar=(236, 232, 220) if nid == "grandpa" else None)
    if nid == "monk":
        d.polygon([(2, 47), (6, 38), (18, 34), (44, 47)], fill=SAFFRON, outline=OUT)
        d.polygon([(6, 40), (18, 35), (30, 47), (12, 47)], fill=(206, 104, 30))
        d.line([18, 35, 40, 47], fill=(246, 170, 80))
    if nid in ("grandpa", "yeay_sok"):
        for x in range(12, 37):
            for y in (34, 35, 36):
                d.point((x, y), fill=KRAMA if (x // 2 + y) % 2 else WHITE)
    if nid == "lina":
        for y in (39, 42, 45): d.line([8, y, 40, y], fill=_dk(shirtc, 0.8))
    _p_eyes(d, happy, lashes=nid in ("lina", "yeay_sok"), calm=(nid == "monk" and not happy))
    _p_mouth(d, happy, sd)
    browc = hd if hs else sd
    if nid != "monk" and not happy:
        d.line([16, 15, 21, 14], fill=browc, width=2); d.line([27, 14, 32, 15], fill=browc, width=2)
    if nid == "grandpa":
        d.chord([12, 4, 36, 18], 180, 360, fill=_lt(skin, 1.04))          # bald, shiny top
        d.arc([16, 6, 24, 12], 200, 300, fill=WHITE)
        for (a, b2) in ((10, 17), (31, 38)):
            d.ellipse([a, 9, b2, 21], fill=hairc, outline=OUT); d.arc([a + 1, 10, b2 - 1, 18], 200, 300, fill=WHITE)
        d.line([19, 27, 29, 27], fill=WHITE, width=2); d.line([18, 28, 19, 29], fill=WHITE_D); d.line([29, 28, 30, 29], fill=WHITE_D)
        d.ellipse([15, 16, 22, 23], outline=(70, 70, 76)); d.ellipse([26, 16, 33, 23], outline=(70, 70, 76))
        d.line([22, 19, 26, 19], fill=(70, 70, 76))
        d.point((16, 17), fill=(220, 236, 244)); d.point((27, 17), fill=(220, 236, 244))
        d.line([15, 12, 19, 11], fill=sd); d.line([29, 11, 33, 12], fill=sd)
        d.line([13, 28, 15, 30], fill=sd); d.line([35, 28, 33, 30], fill=sd)
    elif nid == "yeay_sok":
        d.chord([10, 2, 38, 24], 180, 360, fill=hairc, outline=OUT)
        rect(d, 11, 12, 3, 13, hairc); rect(d, 34, 12, 3, 13, hairc)
        d.line([10, 12, 10, 24], fill=OUT); d.line([37, 12, 37, 24], fill=OUT)
        d.arc([14, 4, 30, 14], 200, 320, fill=hl)
        d.line([20, 5, 28, 5], fill=(170, 170, 176))                        # grey streak
        d.ellipse([22, -1, 27, 3], fill=(240, 110, 170), outline=OUT); d.point((24, 1), fill=GOLD)
        d.ellipse([9, 25, 12, 28], fill=GOLD, outline=GOLD_D); d.ellipse([36, 25, 39, 28], fill=GOLD, outline=GOLD_D)
        d.line([15, 12, 18, 11], fill=sd)
    elif nid == "monk":
        d.chord([11, 4, 37, 22], 180, 360, fill=_dk(skin, 0.9))
        d.arc([16, 6, 26, 14], 200, 300, fill=_lt(skin))
        for (x, y) in ((20, 9), (26, 8), (23, 11), (29, 10)): d.point((x, y), fill=sd)
        d.line([16, 15, 21, 15], fill=sd); d.line([27, 15, 32, 15], fill=sd)
    elif nid == "pou_rith":
        d.chord([12, 6, 36, 20], 180, 360, fill=hairc)
        for x in range(15, 34, 2): d.point((x, 31 - (x % 4 == 1)), fill=sd)
        d.ellipse([0, 5, 47, 15], fill=CONE, outline=OUT)                    # wide straw hat
        d.polygon([(13, 9), (24, -2), (35, 9)], fill=CONE, outline=OUT)
        d.line([18, 6, 24, 0], fill=CONE_L); d.line([25, 0, 31, 6], fill=CONE_D)
        d.line([3, 11, 44, 11], fill=CONE_D); d.line([4, 15, 43, 15], fill=_dk(skin, 0.6))
        d.line([14, 15, 14, 29], fill=(150, 120, 70)); d.line([34, 15, 34, 29], fill=(150, 120, 70))
    elif nid == "lina":
        d.chord([10, 2, 38, 24], 180, 360, fill=hairc, outline=OUT)
        d.polygon([(13, 12), (20, 8), (19, 16)], fill=hairc); d.polygon([(28, 9), (35, 12), (34, 17)], fill=hairc)
        rect(d, 34, 12, 3, 9, hairc); d.line([37, 12, 37, 20], fill=OUT)
        d.arc([14, 4, 30, 14], 200, 320, fill=hl)
        for (fx, fy) in ((33, 5), (37, 8)):
            d.ellipse([fx - 3, fy - 3, fx + 3, fy + 3], fill=(252, 244, 228), outline=OUT)
            d.point((fx, fy), fill=GOLD)
    return im


# ================================================================== v0.9: more breakable things
BARK = [(140, 96, 60), (108, 72, 44), (176, 128, 82), (78, 50, 32)]
TEAK = [(34, 82, 52), (46, 104, 58), (66, 130, 66), (98, 160, 80), (146, 198, 104)]
GREY = [(150, 148, 154), (186, 186, 190), (222, 222, 224), (110, 106, 116), (70, 64, 74)]


def obj_teak():
    """tall, darker tree (more wood than the mango tree)"""
    im, d = new(32, 48)
    d.ellipse([6, 41, 26, 47], fill=(30, 70, 30, 110))
    trunk(d, 13, 22, 44, 6)
    crown(d, [(16, 30, 7), (10, 26, 6), (22, 26, 6), (16, 20, 8), (11, 14, 6), (21, 14, 6), (16, 8, 6), (16, 4, 4)], TEAK)
    return im


def obj_sapling():
    im, d = new(16, 24)
    d.ellipse([3, 20, 13, 23], fill=(30, 70, 30, 100))
    d.rectangle([7, 12, 8, 21], fill=BARK[0], outline=BARK[3])
    crown(d, [(8, 9, 4), (5, 12, 3), (11, 12, 3), (8, 5, 3)])
    return im


def obj_stump():
    im, d = new()
    d.ellipse([1, 11, 15, 16], fill=(30, 70, 30, 100))
    d.rectangle([3, 6, 12, 13], fill=BARK[0], outline=BARK[3])
    d.line([4, 7, 4, 12], fill=BARK[2])
    d.line([6, 8, 6, 12], fill=BARK[1]); d.line([10, 9, 10, 12], fill=BARK[1])
    d.ellipse([3, 3, 12, 8], fill=(214, 168, 110), outline=BARK[3])
    d.ellipse([6, 4, 9, 7], outline=(176, 128, 82)); d.point((7, 5), fill=(176, 128, 82))
    d.polygon([(0, 14), (3, 10), (4, 14)], fill=BARK[0], outline=BARK[3])
    d.polygon([(15, 14), (12, 10), (11, 14)], fill=BARK[0], outline=BARK[3])
    return im


def obj_log():
    im, d = new()
    d.ellipse([0, 12, 16, 16], fill=(30, 70, 30, 100))
    d.rounded_rectangle([0, 5, 12, 13], 3, fill=BARK[0], outline=BARK[3])
    d.line([2, 6, 11, 6], fill=BARK[2])
    d.line([3, 9, 6, 9], fill=BARK[1]); d.line([8, 11, 10, 11], fill=BARK[1])
    d.ellipse([9, 5, 15, 13], fill=(206, 160, 104), outline=BARK[3])
    d.ellipse([11, 7, 13, 11], outline=(170, 124, 76))
    d.point((4, 4), fill=(110, 176, 70)); d.point((5, 3), fill=(110, 176, 70)); d.point((5, 4), fill=(80, 140, 60))
    return im


def obj_bush(berries=True):
    im, d = new()
    d.ellipse([1, 12, 15, 16], fill=(30, 70, 30, 100))
    crown(d, [(5, 10, 4), (11, 10, 4), (8, 6, 5)])
    if berries:
        for p in ((5, 8), (10, 6), (12, 10), (7, 11)):
            d.point(p, fill=(220, 50, 70)); d.point((p[0], p[1] - 1), fill=(255, 140, 150))
    return im


def obj_boulder():
    im, d = new()
    d.ellipse([0, 12, 16, 16], fill=(30, 60, 30, 110))
    d.polygon([(0, 13), (0, 7), (3, 2), (8, 0), (13, 2), (15, 6), (15, 13), (12, 15), (3, 15)], fill=GREY[0], outline=GREY[4])
    d.polygon([(2, 7), (4, 3), (8, 1), (12, 3), (11, 7), (6, 8)], fill=GREY[1])
    d.line([4, 3, 8, 2], fill=GREY[2]); d.point((4, 4), fill=GREY[2]); d.point((5, 3), fill=GREY[2])
    d.line([1, 13, 14, 13], fill=GREY[3]); d.line([13, 7, 14, 12], fill=GREY[3])
    d.line([7, 9, 9, 12], fill=GREY[4]); d.line([9, 12, 11, 11], fill=GREY[4])   # crack
    for p in ((3, 11), (11, 4)): d.point(p, fill=(110, 160, 80))                   # moss
    d.point((4, 11), fill=(90, 140, 70))
    return im


def obj_twig():
    im, d = new()
    d.line([3, 12, 12, 8], fill=BARK[3], width=2)
    d.line([3, 11, 12, 7], fill=BARK[0])
    d.line([8, 10, 10, 13], fill=BARK[3]); d.point((9, 12), fill=BARK[2])
    d.line([6, 11, 5, 8], fill=BARK[3]); d.point((5, 8), fill=(110, 176, 70)); d.point((4, 7), fill=(110, 176, 70))
    return im


def obj_pebble():
    im, d = new()
    for (x, y, w, h) in ((3, 9, 6, 4), (9, 10, 4, 3), (6, 6, 4, 3)):
        d.ellipse([x, y, x + w, y + h], fill=GREY[1], outline=GREY[4])
        d.point((x + 1, y + 1), fill=GREY[2])
    return im


NEW_OBJECTS = {"obj_teak": obj_teak, "obj_sapling": obj_sapling, "obj_stump": obj_stump, "obj_log": obj_log,
               "obj_bush": obj_bush, "obj_boulder": obj_boulder, "obj_twig": obj_twig, "obj_pebble": obj_pebble}


# ================================================================== v0.10: new art modules
from art_v10a import *          # crops, fruit trees, farm animals, product icons
from art_v10b import *          # buildings, shops, ruins, beach, sugar palm redesign, Cambodian flag


# ================================================================== v0.10: cosy UI pieces
BTN_WOOD = [(176, 110, 58), (206, 142, 80), (134, 80, 40), (236, 182, 112)]   # base, light, shade, highlight


def ui_button(hot=False):
    """32x12 wooden plank button (the build upscales 3x; slice 24/18)."""
    im, d = new(32, 12)
    base, light, shade, hi = BTN_WOOD
    if hot: base, light, shade, hi = (206, 140, 70), (236, 176, 100), (160, 98, 48), (255, 220, 150)
    d.rounded_rectangle([0, 0, 31, 11], 3, fill=UI_OUT)
    d.rounded_rectangle([1, 1, 30, 10], 2, fill=base)
    d.line([3, 1, 28, 1], fill=hi); d.line([2, 2, 29, 2], fill=light)
    d.line([3, 10, 28, 10], fill=shade); d.line([2, 9, 29, 9], fill=_shade(base, 0.9))
    for (x0, y) in ((6, 4), (17, 6), (10, 7), (22, 4)):        # wood grain
        d.line([x0, y, x0 + 5, y], fill=_shade(base, 0.86))
    for x in (3, 28):                                         # nails
        d.point((x, 5), fill=(90, 70, 60)); d.point((x, 4), fill=(200, 190, 180))
    if hot:
        d.rounded_rectangle([0, 0, 31, 11], 3, outline=(250, 214, 110))
    return im


def _ui_heart():
    im, d = new()
    d.polygon([(8, 14), (1, 7), (1, 4), (3, 2), (6, 2), (8, 4), (10, 2), (13, 2), (15, 4), (15, 7)], fill=(222, 52, 64), outline=OUT)
    d.point((4, 4), fill=(255, 170, 170)); d.point((5, 4), fill=(255, 170, 170)); d.point((4, 5), fill=(255, 140, 140))
    d.line([9, 12, 13, 8], fill=(160, 30, 44))
    return im


def _ui_hunger():
    im, d = new()   # bowl of rice
    d.chord([2, 4, 14, 12], 180, 360, fill=(252, 250, 240), outline=OUT)
    for p in ((5, 6), (8, 5), (11, 6), (7, 7)): d.point(p, fill=(220, 214, 200))
    d.chord([1, 6, 15, 15], 0, 180, fill=(60, 120, 170), outline=OUT)
    d.line([3, 10, 13, 10], fill=(110, 170, 210)); d.line([5, 13, 11, 13], fill=(40, 90, 140))
    d.line([10, 1, 14, 5], fill=WOOD_D); d.line([12, 1, 15, 4], fill=WOOD_D)    # chopsticks
    return im


def _ui_thirst():
    im, d = new()   # water drop
    d.polygon([(8, 1), (13, 8), (13, 11), (11, 14), (5, 14), (3, 11), (3, 8)], fill=(80, 170, 230), outline=OUT)
    d.line([5, 9, 5, 11], fill=(200, 236, 252)); d.point((6, 7), fill=(200, 236, 252))
    d.line([10, 12, 12, 10], fill=(40, 120, 190))
    return im


_ui_icon_v9 = ui_icon


def ui_icon(name):
    extra = {"heart": _ui_heart, "hunger": _ui_hunger, "thirst": _ui_thirst}
    if name in extra: return extra[name]()
    return _ui_icon_v9(name)
from art_v10c import *
from art_v10d import *
from art_v10e import *
from art_v10f import *
