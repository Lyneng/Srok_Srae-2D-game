"""Generates all pixel art + the collision map (main/map.lua) for Srok Srae.
Run:  python3 tools/make_art.py  (from the project root)
Edit LAYOUT/objects below, re-run, and the map image + collision stay in sync.
"""
import os, random
from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
IMG = os.path.join(ROOT, "assets", "images")
MAPIMG = os.path.join(ROOT, "assets", "map")
os.makedirs(IMG, exist_ok=True)
os.makedirs(MAPIMG, exist_ok=True)

T = 16
COLS, ROWS = 48, 30
random.seed(7)

# ---------------- palette ----------------
GRASS = [(106, 170, 76), (98, 160, 70), (114, 178, 82), (92, 150, 66)]
GRASS_DARK = (78, 132, 58)
FARM = [(124, 160, 72), (118, 152, 68), (130, 166, 78)]
PATH = [(204, 168, 112), (196, 160, 104), (212, 176, 120)]
PATH_EDGE = (176, 140, 90)
WATER = [(58, 130, 186), (64, 138, 194)]
WATER_HI = (140, 200, 230)
SAND = (226, 204, 150)
WOOD = (140, 92, 52)
WOOD_D = (96, 60, 34)
WOOD_L = (178, 124, 74)
ROOF = (176, 62, 44)
ROOF_D = (124, 40, 30)
ROOF_L = (210, 96, 64)
GOLD = (232, 184, 56)
GOLD_D = (178, 128, 30)
WHITE = (240, 236, 222)
WHITE_D = (200, 192, 172)
LEAF = (60, 128, 52)
LEAF_D = (38, 92, 40)
LEAF_L = (96, 168, 72)
OUT = (40, 30, 26)
KRAMA_R = (196, 48, 52)
SKIN = (196, 140, 96)
SKIN_D = (160, 108, 70)


def rect(d, x, y, w, h, c):
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=c)


def save(im, name, folder=IMG):
    im.save(os.path.join(folder, name + ".png"))


# =========================================================
#  MAP LAYOUT
# =========================================================
# terrain codes: g grass, f farmable, p path, w water, d dock(wood), s sand
terrain = [["g"] * COLS for _ in range(ROWS)]
block = [[False] * COLS for _ in range(ROWS)]
interact = {}  # (x,y) -> kind

def set_t(x, y, c):
    if 0 <= x < COLS and 0 <= y < ROWS:
        terrain[y][x] = c

# river across the top (the Tonle)
for y in range(0, 3):
    for x in range(COLS):
        set_t(x, y, "w")
for x in range(COLS):
    set_t(x, 3, "s")
# dock
for y in range(1, 4):
    for x in (30, 31):
        set_t(x, y, "d")
interact[(30, 0)] = "dock"
interact[(31, 0)] = "dock"
# paths
for x in range(COLS):
    set_t(x, 12, "p")
for y in range(4, ROWS):
    set_t(24, y, "p")
for y in range(4, 12):
    set_t(30, y, "p"); set_t(31, y, "p")
for y in range(10, 12):
    set_t(5, y, "p"); set_t(6, y, "p")
for y in range(12, 22):
    set_t(29, y, "p"); set_t(30, y, "p")
# farm field
for y in range(14, 27):
    for x in range(3, 22):
        set_t(x, y, "f")
# pond
cx, cy, rx, ry = 41.5, 23.5, 4.2, 3.0
for y in range(ROWS):
    for x in range(COLS):
        if ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 <= 1:
            set_t(x, y, "w")

objects = []  # (kind, tx, ty) top-left in tiles

def add_obj(kind, tx, ty, blocked, inter=None):
    objects.append((kind, tx, ty))
    for (bx, by) in blocked:
        block[by][bx] = True
    if inter:
        for (ix, iy), k in inter.items():
            interact[(ix, iy)] = k

# house: 6x6 tiles at (3,4). bottom 4 rows block. stairs = bed/sleep
add_obj("house", 3, 4, [(x, y) for x in range(3, 9) for y in range(6, 10)],
        {(5, 9): "bed", (6, 9): "bed"})
# shipping basket
add_obj("bin", 9, 9, [(9, 9)], {(9, 9): "bin"})
# spirit house (neak ta shrine)
add_obj("spirit", 11, 8, [(11, 9)], {(11, 9): "spirit"})
# wat: 10x8 at (32,4)  bottom 5 rows block
add_obj("wat", 32, 4, [(x, y) for x in range(32, 42) for y in range(7, 12)],
        {(36, 11): "wat", (37, 11): "wat"})
# market stall: 5x4 at (27,17)
add_obj("market", 27, 17, [(x, y) for x in range(27, 32) for y in range(19, 21)],
        {(28, 20): "shop", (29, 20): "shop", (30, 20): "shop"})

palms = [(1, 5), (13, 5), (16, 8), (20, 6), (1, 15), (1, 22), (24 - 2, 28), (26, 7),
         (44, 14), (46, 6), (34, 16), (36, 28), (45, 28), (14, 28), (8, 28), (27, 26), (46, 19)]
for (x, y) in palms:
    if terrain[y][x] in ("g", "s"):
        add_obj("palm", x - 1, y - 3, [(x, y)])
bananas = [(12, 11), (19, 10), (43, 11), (26, 14), (33, 22), (2, 12 + 1), (22, 25), (46, 25)]
for (x, y) in bananas:
    if terrain[y][x] == "g" and not block[y][x]:
        add_obj("banana", x, y - 1, [(x, y)])

# =========================================================
#  TILE PAINTERS (background)
# =========================================================
bg = Image.new("RGBA", (COLS * T, ROWS * T), (0, 0, 0, 0))
fg = Image.new("RGBA", (COLS * T, ROWS * T), (0, 0, 0, 0))
db = ImageDraw.Draw(bg)
df = ImageDraw.Draw(fg)


def paint_grass(x0, y0, pal=GRASS):
    rect(db, x0, y0, T, T, pal[0])
    for _ in range(10):
        db.point((x0 + random.randrange(T), y0 + random.randrange(T)), fill=random.choice(pal))
    if random.random() < .35:
        gx, gy = x0 + random.randrange(2, 13), y0 + random.randrange(3, 14)
        db.point((gx, gy), fill=GRASS_DARK); db.point((gx + 1, gy - 1), fill=GRASS_DARK); db.point((gx + 2, gy), fill=GRASS_DARK)
    if random.random() < .06:
        fx, fy = x0 + random.randrange(3, 13), y0 + random.randrange(3, 13)
        col = random.choice([(240, 220, 90), (240, 240, 240), (230, 120, 170)])
        for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
            db.point((fx + dx, fy + dy), fill=col)
        db.point((fx, fy), fill=(250, 200, 60))


def paint_path(x0, y0):
    rect(db, x0, y0, T, T, PATH[0])
    for _ in range(14):
        db.point((x0 + random.randrange(T), y0 + random.randrange(T)), fill=random.choice(PATH + [PATH_EDGE]))


def paint_water(x0, y0):
    rect(db, x0, y0, T, T, WATER[0])
    for _ in range(6):
        db.point((x0 + random.randrange(T), y0 + random.randrange(T)), fill=WATER[1])
    if random.random() < .5:
        wx, wy = x0 + random.randrange(1, 10), y0 + random.randrange(2, 14)
        db.line([wx, wy, wx + 4, wy], fill=WATER_HI)


def paint_dock(x0, y0):
    rect(db, x0, y0, T, T, WOOD)
    for i in range(0, T, 4):
        db.line([x0, y0 + i, x0 + T - 1, y0 + i], fill=WOOD_D)
    db.point((x0 + 2, y0 + 2), fill=WOOD_L); db.point((x0 + 12, y0 + 10), fill=WOOD_L)


def paint_sand(x0, y0):
    rect(db, x0, y0, T, T, SAND)
    for _ in range(8):
        db.point((x0 + random.randrange(T), y0 + random.randrange(T)), fill=(210, 186, 130))


for y in range(ROWS):
    for x in range(COLS):
        c = terrain[y][x]; x0, y0 = x * T, y * T
        {"g": lambda: paint_grass(x0, y0), "f": lambda: paint_grass(x0, y0, FARM),
         "p": lambda: paint_path(x0, y0), "w": lambda: paint_water(x0, y0),
         "d": lambda: paint_dock(x0, y0), "s": lambda: paint_sand(x0, y0)}[c]()

# water edge shading (shore)
for y in range(ROWS):
    for x in range(COLS):
        if terrain[y][x] == "w":
            for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < COLS and 0 <= ny < ROWS and terrain[ny][nx] not in ("w", "d"):
                    x0, y0 = x * T, y * T
                    if dy == 1: rect(db, x0, y0 + T - 2, T, 2, WATER_HI)
                    if dy == -1: rect(db, x0, y0, T, 2, (40, 100, 150))
                    if dx == -1: rect(db, x0, y0, 1, T, WATER_HI)
                    if dx == 1: rect(db, x0 + T - 1, y0, 1, T, WATER_HI)
# farm border
for y in range(14, 27):
    for x in range(3, 22):
        x0, y0 = x * T, y * T
        if y == 14: db.line([x0, y0, x0 + T - 1, y0], fill=GRASS_DARK)
        if y == 26: db.line([x0, y0 + T - 1, x0 + T - 1, y0 + T - 1], fill=GRASS_DARK)
        if x == 3: db.line([x0, y0, x0, y0 + T - 1], fill=GRASS_DARK)
        if x == 21: db.line([x0 + T - 1, y0, x0 + T - 1, y0 + T - 1], fill=GRASS_DARK)

# lotus pads on pond
for (x, y) in [(39, 22), (42, 24), (44, 23), (40, 25), (43, 22)]:
    x0, y0 = x * T + 4, y * T + 5
    db.ellipse([x0, y0, x0 + 8, y0 + 5], fill=(70, 150, 70))
    db.point((x0 + 4, y0 + 2), fill=(50, 120, 50))
    if (x + y) % 2 == 0:
        db.polygon([(x0 + 3, y0), (x0 + 5, y0 - 4), (x0 + 7, y0)], fill=(236, 140, 180))
        db.point((x0 + 5, y0 - 1), fill=(250, 220, 120))


# =========================================================
#  OBJECT PAINTERS (bg = base, fg = parts drawn above player)
# =========================================================
def draw_house(tx, ty):
    x0, y0 = tx * T, ty * T  # 96x96
    # shadow
    db.rectangle([x0 + 6, y0 + 86, x0 + 92, y0 + 94], fill=(70, 110, 50))
    # stilts
    for sx in (8, 30, 62, 84):
        rect(db, x0 + sx, y0 + 52, 5, 40, WOOD_D)
        rect(db, x0 + sx + 1, y0 + 52, 2, 40, WOOD)
    # hammock under house
    db.arc([x0 + 34, y0 + 66, x0 + 60, y0 + 84], 0, 180, fill=(200, 60, 60), width=2)
    # water jar
    db.ellipse([x0 + 14, y0 + 76, x0 + 26, y0 + 92], fill=(120, 70, 40), outline=OUT)
    # stairs
    for i in range(6):
        rect(db, x0 + 34, y0 + 60 + i * 6, 28, 2, WOOD_L)
    rect(db, x0 + 32, y0 + 56, 2, 38, WOOD_D); rect(db, x0 + 62, y0 + 56, 2, 38, WOOD_D)
    # walls (upper floor)
    rect(df, x0 + 4, y0 + 30, 88, 26, WOOD)
    for i in range(0, 88, 6):
        df.line([x0 + 4 + i, y0 + 30, x0 + 4 + i, y0 + 55], fill=WOOD_D)
    rect(df, x0 + 4, y0 + 54, 88, 3, WOOD_D)
    # windows & door
    for wx in (12, 70):
        rect(df, x0 + wx, y0 + 36, 12, 10, (60, 36, 20)); rect(df, x0 + wx + 5, y0 + 36, 2, 10, WOOD_L)
    rect(df, x0 + 40, y0 + 34, 16, 20, (70, 40, 22)); rect(df, x0 + 47, y0 + 34, 2, 20, WOOD_L)
    # roof (steep Khmer gable)
    df.polygon([(x0 - 2, y0 + 32), (x0 + 48, y0 + 2), (x0 + 98, y0 + 32)], fill=ROOF)
    df.polygon([(x0 + 10, y0 + 30), (x0 + 48, y0 + 8), (x0 + 86, y0 + 30)], fill=ROOF_L)
    for i in range(4):
        yy = y0 + 12 + i * 5
        df.line([x0 + 48 - (yy - y0) * 1.6, yy, x0 + 48 + (yy - y0) * 1.6, yy], fill=ROOF_D)
    df.line([(x0 - 2, y0 + 32), (x0 + 48, y0 + 2), (x0 + 98, y0 + 32)], fill=OUT, width=1)
    # gable finials (horn-like ends)
    df.line([(x0 + 48, y0 + 2), (x0 + 48, y0 - 3)], fill=GOLD, width=2)
    df.point((x0 + 47, y0 - 4), fill=GOLD); df.point((x0 + 49, y0 - 4), fill=GOLD)
    df.line([(x0 - 2, y0 + 32), (x0 - 6, y0 + 26)], fill=GOLD, width=2)
    df.line([(x0 + 98, y0 + 32), (x0 + 102, y0 + 26)], fill=GOLD, width=2)


def draw_wat(tx, ty):
    x0, y0 = tx * T, ty * T  # 160x128
    db.rectangle([x0 + 4, y0 + 118, x0 + 156, y0 + 127], fill=(180, 170, 150))  # platform
    rect(db, x0 + 8, y0 + 110, 144, 10, WHITE_D)
    # walls + pillars
    rect(db, x0 + 16, y0 + 62, 128, 50, WHITE)
    for px_ in range(20, 144, 18):
        rect(db, x0 + px_, y0 + 62, 5, 50, (230, 220, 200))
        rect(db, x0 + px_, y0 + 62, 5, 4, GOLD)
    # door
    rect(db, x0 + 68, y0 + 74, 24, 38, (120, 40, 30)); rect(db, x0 + 79, y0 + 74, 2, 38, GOLD)
    db.polygon([(x0 + 66, y0 + 74), (x0 + 80, y0 + 64), (x0 + 94, y0 + 74)], fill=GOLD)
    # steps
    for i in range(3):
        rect(db, x0 + 60 - i * 3, y0 + 112 + i * 4, 40 + i * 6, 4, (220, 210, 190))
    # tiered roof (foreground so player walks behind it)
    def tier(top, h, inset, col, col_d):
        df.polygon([(x0 + inset, top + h), (x0 + 80, top), (x0 + 160 - inset, top + h)], fill=col)
        df.line([(x0 + inset, top + h), (x0 + 160 - inset, top + h)], fill=col_d, width=2)
        # naga finials (chovea) at the eaves
        df.line([(x0 + inset, top + h), (x0 + inset - 6, top + h - 8)], fill=GOLD, width=2)
        df.line([(x0 + 160 - inset, top + h), (x0 + 166 - inset, top + h - 8)], fill=GOLD, width=2)
    tier(y0 + 30, 34, 2, (214, 104, 40), (150, 60, 20))
    tier(y0 + 14, 26, 24, (230, 132, 48), (160, 80, 24))
    tier(y0 + 2, 20, 44, (214, 104, 40), (150, 60, 20))
    rect(df, x0 + 78, y0 - 8, 4, 12, GOLD)  # spire
    df.point((x0 + 80, y0 - 10), fill=GOLD)
    # gable sun emblem
    df.ellipse([x0 + 72, y0 + 40, x0 + 88, y0 + 56], fill=GOLD, outline=GOLD_D)


def draw_market(tx, ty):
    x0, y0 = tx * T, ty * T  # 80x64
    rect(db, x0 + 4, y0 + 36, 72, 24, WOOD)
    rect(db, x0 + 4, y0 + 36, 72, 3, WOOD_L)
    for px_ in (6, 72):
        rect(db, x0 + px_, y0 + 20, 3, 42, WOOD_D)
    # baskets of produce
    for i, col in enumerate([(220, 60, 50), (240, 180, 50), (90, 170, 70), (150, 90, 170)]):
        bx = x0 + 10 + i * 16
        db.ellipse([bx, y0 + 30, bx + 12, y0 + 40], fill=(170, 130, 70), outline=WOOD_D)
        for k in range(4):
            db.point((bx + 3 + k * 2, y0 + 31), fill=col); db.point((bx + 4 + k * 2, y0 + 32), fill=col)
    # vendor (Yeay Sok)
    db.ellipse([x0 + 50, y0 + 22, x0 + 60, y0 + 32], fill=SKIN)
    rect(db, x0 + 49, y0 + 31, 12, 6, (90, 60, 140))
    rect(db, x0 + 51, y0 + 21, 8, 3, (230, 230, 230))
    # striped awning (fg)
    for i in range(10):
        col = KRAMA_R if i % 2 == 0 else WHITE
        df.polygon([(x0 + i * 8, y0 + 8), (x0 + i * 8 + 8, y0 + 8), (x0 + i * 8 + 8, y0 + 22), (x0 + i * 8, y0 + 22)], fill=col)
    for i in range(10):
        df.pieslice([x0 + i * 8, y0 + 18, x0 + i * 8 + 8, y0 + 26], 0, 180, fill=KRAMA_R if i % 2 == 0 else WHITE)
    rect(df, x0, y0 + 6, 80, 3, WOOD_D)


def draw_palm(tx, ty):
    x0, y0 = tx * T, ty * T  # 48x64 ; trunk tile = (tx+1, ty+3)
    trunk_x = x0 + 21
    db.ellipse([x0 + 14, y0 + 58, x0 + 34, y0 + 63], fill=(70, 110, 50))
    rect(db, trunk_x, y0 + 44, 6, 18, (120, 90, 60))
    for yy in range(44, 62, 3):
        db.line([trunk_x, y0 + yy, trunk_x + 5, y0 + yy], fill=(96, 70, 46))
    rect(df, trunk_x, y0 + 14, 6, 30, (120, 90, 60))
    for yy in range(14, 44, 3):
        df.line([trunk_x, y0 + yy, trunk_x + 5, y0 + yy], fill=(96, 70, 46))
    # spherical fan-leaf crown of the sugar palm (thnot)
    cx_, cy_ = x0 + 24, y0 + 14
    import math
    for i in range(18):
        a = i / 18 * 2 * math.pi
        r = 13 + (i % 3)
        ex, ey = cx_ + math.cos(a) * r, cy_ + math.sin(a) * r * .8
        df.line([cx_, cy_, ex, ey], fill=LEAF_D if i % 2 else LEAF, width=3)
    df.ellipse([cx_ - 7, cy_ - 6, cx_ + 7, cy_ + 6], fill=LEAF)
    df.ellipse([cx_ - 4, cy_ - 5, cx_ + 2, cy_], fill=LEAF_L)
    for dx in (-4, 0, 4):
        df.ellipse([cx_ + dx - 2, cy_ + 5, cx_ + dx + 2, cy_ + 9], fill=(70, 40, 30))


def draw_banana(tx, ty):
    x0, y0 = tx * T, ty * T  # 16x32
    rect(db, x0 + 7, y0 + 18, 3, 13, (110, 150, 70))
    for (ax, ay, bx, by) in [(8, 18, 0, 10), (8, 18, 16, 9), (8, 16, 3, 2), (8, 16, 14, 2), (8, 20, 1, 22), (8, 20, 15, 22)]:
        db.line([x0 + ax, y0 + ay, x0 + bx, y0 + by], fill=LEAF_L, width=3)
        db.line([x0 + ax, y0 + ay, x0 + bx, y0 + by], fill=LEAF, width=1)


def draw_bin(tx, ty):
    x0, y0 = tx * T, ty * T
    db.ellipse([x0 + 1, y0 + 4, x0 + 14, y0 + 15], fill=(186, 140, 80), outline=WOOD_D)
    for i in range(3, 14, 3):
        db.line([x0 + i, y0 + 6, x0 + i, y0 + 14], fill=(150, 108, 60))
    db.ellipse([x0 + 2, y0 + 3, x0 + 13, y0 + 7], fill=(120, 80, 40))


def draw_spirit(tx, ty):
    x0, y0 = tx * T, ty * T  # 16x32 Neak Ta spirit house on a post
    rect(db, x0 + 7, y0 + 18, 3, 13, WHITE_D)
    rect(db, x0 + 3, y0 + 16, 11, 3, WHITE_D)
    rect(df, x0 + 3, y0 + 8, 11, 8, WHITE)
    rect(df, x0 + 6, y0 + 10, 5, 6, (120, 40, 30))
    df.polygon([(x0 + 1, y0 + 9), (x0 + 8, y0 + 1), (x0 + 15, y0 + 9)], fill=(214, 104, 40))
    df.point((x0 + 8, y0), fill=GOLD)
    df.point((x0 + 5, y0 + 15), fill=(250, 220, 90))  # candle
    df.point((x0 + 11, y0 + 15), fill=(240, 120, 160))  # flower offering


painters = {"house": draw_house, "wat": draw_wat, "market": draw_market, "palm": draw_palm,
            "banana": draw_banana, "bin": draw_bin, "spirit": draw_spirit}
for kind, tx, ty in sorted(objects, key=lambda o: o[2]):
    painters[kind](tx, ty)

save(bg, "map_bg", MAPIMG)
save(fg, "map_fg", MAPIMG)

# =========================================================
#  COLLISION MAP -> main/map.lua
# =========================================================
rows = []
for y in range(ROWS):
    r = ""
    for x in range(COLS):
        t = terrain[y][x]
        if block[y][x]:
            r += "#"
        elif t == "w":
            r += "~"
        elif t == "f":
            r += "F"
        else:
            r += "."
    rows.append(r)

lua = ["-- GENERATED by tools/make_art.py -- do not edit by hand, edit the script and re-run.",
       "-- '.' walkable  'F' farmable soil  '#' blocked  '~' water (refill can here)",
       "local M = {}", f"M.cols = {COLS}", f"M.rows = {ROWS}", f"M.tile = {T}", "M.grid = {"]
for r in rows:
    lua.append(f'\t"{r}",')
lua.append("}")
lua.append("-- interact[x .. ',' .. y] = kind   (tile coords, y=0 is the top row)")
lua.append("M.interact = {")
for (x, y), k in sorted(interact.items()):
    lua.append(f'\t["{x},{y}"] = "{k}",')
lua.append("}")
lua.append("M.start = { x = 6, y = 11 }")
lua.append("return M")
with open(os.path.join(ROOT, "main", "map.lua"), "w") as f:
    f.write("\n".join(lua) + "\n")


# =========================================================
#  SPRITES (16x16 unless noted)
# =========================================================
def new(w=16, h=16):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)

# soil
for name, base, furrow in [("soil", (134, 92, 58), (104, 70, 44)), ("soil_wet", (92, 62, 40), (68, 44, 28))]:
    im, d = new()
    rect(d, 1, 1, 14, 14, base)
    for yy in (4, 8, 12):
        d.line([2, yy, 13, yy], fill=furrow)
    d.rectangle([1, 1, 14, 14], outline=furrow)
    save(im, name)

# cursor
im, d = new()
c = (255, 255, 255, 230)
for (a, b) in [((0, 0), (4, 0)), ((0, 0), (0, 4)), ((11, 0), (15, 0)), ((15, 0), (15, 4)),
               ((0, 15), (4, 15)), ((0, 11), (0, 15)), ((11, 15), (15, 15)), ((15, 11), (15, 15))]:
    d.line([a, b], fill=c, width=1)
save(im, "cursor")

# seed + sprout (shared)
im, d = new()
d.ellipse([4, 9, 11, 14], fill=(110, 76, 48))
for p in ((6, 10), (9, 11), (7, 12)):
    d.point(p, fill=(236, 214, 150))
save(im, "crop_seed")
im, d = new()
d.ellipse([4, 11, 11, 15], fill=(110, 76, 48))
d.line([8, 12, 8, 7], fill=LEAF)
d.ellipse([3, 5, 8, 8], fill=LEAF_L); d.ellipse([8, 4, 13, 7], fill=LEAF)
save(im, "crop_sprout")
im, d = new()
d.line([8, 15, 8, 6], fill=(140, 110, 60))
d.line([8, 9, 3, 6], fill=(150, 120, 70)); d.line([8, 8, 13, 5], fill=(150, 120, 70))
save(im, "crop_dead")


def tall_grass(d, col, col_d, h, head=None):
    for i, x in enumerate((3, 6, 8, 10, 13)):
        top = 15 - h + (i % 2) * 2
        d.line([x, 15, x + (1 if i > 2 else -1), top], fill=col if i % 2 else col_d)
    if head:
        for x in (2, 5, 9, 12):
            d.line([x, 15 - h + 1, x + 2, 15 - h - 1], fill=head)


def bush(d, col, col_d, r=5):
    d.ellipse([8 - r, 14 - 2 * r, 8 + r, 14], fill=col)
    d.ellipse([8 - r + 2, 14 - 2 * r + 1, 8, 14 - r], fill=col_d)
    d.line([8, 15, 8, 13], fill=(110, 80, 50))


crops_art = {}
# chili: bush with red pods
def chili(st):
    im, d = new(); bush(d, LEAF, LEAF_L, 4 if st == 0 else 6)
    if st == 1:
        for (x, y) in ((4, 9), (11, 8), (7, 11), (10, 12)):
            d.line([x, y, x, y + 3], fill=(220, 40, 40))
    return im
def watermelon(st):
    im, d = new(); d.line([1, 13, 15, 12], fill=LEAF_D, width=1)
    for (x, y) in ((2, 11), (6, 12), (12, 10)):
        d.ellipse([x, y - 2, x + 3, y + 1], fill=LEAF)
    if st == 1:
        d.ellipse([3, 6, 13, 14], fill=(50, 130, 50), outline=(30, 80, 30))
        for x in (5, 8, 11): d.line([x, 7, x, 13], fill=(30, 90, 30))
    return im
def lemongrass(st):
    im, d = new(); tall_grass(d, (150, 200, 90), (110, 170, 70), 7 if st == 0 else 12); return im
def rice(st):
    im, d = new()
    if st == 0: tall_grass(d, (100, 180, 70), (80, 150, 60), 9)
    else: tall_grass(d, (210, 180, 70), (180, 150, 50), 12, head=(240, 210, 110))
    return im
def morning_glory(st):
    im, d = new()
    for (a, b) in [((8, 15), (3, 8)), ((8, 15), (13, 7)), ((8, 15), (8, 5))]:
        d.line([a, b], fill=(120, 170, 70))
    for (x, y) in ((2, 7), (12, 6), (7, 4), (4, 11), (11, 10)):
        if st == 1 or (x + y) % 2: d.polygon([(x, y), (x + 3, y - 2), (x + 3, y + 2)], fill=LEAF_L)
    if st == 1:
        d.ellipse([5, 9, 9, 12], fill=(240, 240, 250))
    return im
def corn(st):
    im, d = new(); h = 9 if st == 0 else 14
    d.line([8, 15, 8, 15 - h], fill=(110, 170, 60))
    for i in range(3):
        y = 13 - i * 3
        d.line([8, y, 3 if i % 2 else 13, y - 3], fill=LEAF)
    if st == 1:
        d.ellipse([9, 6, 12, 12], fill=(240, 210, 80), outline=(140, 170, 70))
        d.line([8, 1, 8, 3], fill=(230, 200, 120))
    return im
def long_bean(st):
    im, d = new(); d.line([5, 15, 5, 1], fill=WOOD); d.line([11, 15, 11, 1], fill=WOOD)
    for y in range(3, 15, 3):
        d.point((5 + (y % 2), y), fill=LEAF); d.point((11 - (y % 2), y), fill=LEAF)
        d.ellipse([3, y, 7, y + 2], fill=LEAF); d.ellipse([9, y - 1, 13, y + 1], fill=LEAF_L)
    if st == 1:
        for x in (6, 10, 8): d.line([x, 4, x, 12], fill=(140, 200, 80))
    return im
def pumpkin(st):
    im, d = watermelon(0), None
    d = ImageDraw.Draw(im)
    if st == 1:
        d.ellipse([3, 6, 13, 14], fill=(230, 140, 40), outline=(160, 90, 20))
        for x in (6, 10): d.line([x, 7, x, 13], fill=(190, 100, 30))
        d.line([8, 6, 9, 4], fill=(90, 130, 50))
    return im
def sugarcane(st):
    im, d = new(); h = 9 if st == 0 else 15
    for x in (4, 8, 12):
        d.line([x, 15, x, 15 - h], fill=(150, 90, 120) if st == 1 else (130, 170, 80), width=2)
        for y in range(15 - h + 2, 15, 3): d.point((x, y), fill=(90, 60, 70))
        d.line([x, 15 - h, x - 3, 15 - h + 3], fill=LEAF); d.line([x, 15 - h, x + 3, 15 - h + 2], fill=LEAF_L)
    return im

for nm, fn in [("chili", chili), ("watermelon", watermelon), ("lemongrass", lemongrass), ("rice", rice),
               ("morning_glory", morning_glory), ("corn", corn), ("long_bean", long_bean),
               ("pumpkin", pumpkin), ("sugarcane", sugarcane)]:
    save(fn(0), f"crop_{nm}_young")
    save(fn(1), f"crop_{nm}_ripe")


# ---------------- player 16x24, krama + straw hat ----------------
SHIRT = (60, 110, 170); PANTS = (50, 50, 70); HAT = (226, 196, 120); HAT_D = (180, 150, 80); HAIR = (30, 24, 20)

def player(direction, frame):
    im, d = new(16, 24)
    step = 1 if frame == 1 else 0
    # legs
    if direction == "side":
        rect(d, 6 - step, 18, 2, 5, PANTS); rect(d, 9 + step, 18, 2, 5, PANTS)
        rect(d, 5 - step, 22, 3, 2, OUT); rect(d, 9 + step, 22, 3, 2, OUT)
    else:
        rect(d, 5, 18, 2, 5 - step, PANTS); rect(d, 9, 18, 2, 5 - (1 - step), PANTS)
        rect(d, 5, 23 - step, 3, 1, OUT); rect(d, 9, 22 + step, 3, 1, OUT)
    # body
    rect(d, 4, 12, 8, 7, SHIRT)
    rect(d, 4, 12, 8, 1, (80, 130, 190))
    # arms
    swing = -1 if frame == 1 else 1
    if direction == "side":
        rect(d, 7, 13 + (1 if frame else 0), 3, 5, SKIN)
    else:
        rect(d, 2, 13 + max(0, swing), 2, 5, SKIN); rect(d, 12, 13 + max(0, -swing), 2, 5, SKIN)
    # krama (checked scarf)
    for i in range(8):
        d.point((4 + i, 11), fill=KRAMA_R if i % 2 == 0 else WHITE)
    if direction != "up":
        d.point((10 if direction == "side" else 5, 12), fill=KRAMA_R)
    # head
    rect(d, 4, 4, 8, 7, SKIN)
    if direction == "down":
        d.point((6, 7), fill=OUT); d.point((9, 7), fill=OUT)
        d.line([7, 9, 8, 9], fill=SKIN_D)
        rect(d, 4, 4, 8, 2, HAIR)
    elif direction == "side":
        d.point((10, 7), fill=OUT)
        rect(d, 4, 4, 5, 5, HAIR)
    else:
        rect(d, 4, 4, 8, 6, HAIR)
    # straw hat
    rect(d, 1, 3, 14, 2, HAT)
    d.polygon([(4, 3), (8, 0), (12, 3)], fill=HAT)
    d.line([1, 4, 14, 4], fill=HAT_D)
    return im

for dname in ("down", "up", "side"):
    for fr in (0, 1):
        save(player(dname, fr), f"player_{dname}_{fr}")

# ---------------- preview composite for the README ----------------
prev = bg.copy()
pl = player("down", 0)
sx, sy = 6 * T, 11 * T - 8
prev.alpha_composite(pl, (sx, sy))
soil = Image.open(os.path.join(IMG, "soil_wet.png")); soil_d = Image.open(os.path.join(IMG, "soil.png"))
for i, nm in enumerate(["chili", "watermelon", "lemongrass", "rice", "morning_glory", "corn", "long_bean", "pumpkin", "sugarcane"]):
    for j in range(2):
        x, y = (4 + i * 2) * T, (15 + j * 2) * T
        prev.alpha_composite(soil if j else soil_d, (x, y))
        prev.alpha_composite(Image.open(os.path.join(IMG, f"crop_{nm}_{'ripe' if j else 'young'}.png")), (x, y))
prev.alpha_composite(fg)
prev = prev.resize((prev.width * 2, prev.height * 2), Image.NEAREST)
prev.save(os.path.join(ROOT, "preview_map.png"))
print("art done:", len(os.listdir(IMG)), "sprites")
