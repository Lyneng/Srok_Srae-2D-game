"""Builds all generated content for Srok Srae.

    python3 tools/build_world.py        (run from the project root; needs Pillow)

Outputs
  assets/images/*.png        sprites (player, crops, objects)       -> main/game.atlas
  assets/ui/*.png            item icons + UI pieces                 -> main/ui.atlas
  assets/ui/worldmap.png     the full map picture (M)               -> main/worldmap.atlas
  assets/tiles/terrain.png   every unique 16x16 tile of every zone  -> assets/tiles/terrain.tilesource
  main/zones/<zone>_ground.tilemap / <zone>_overhead.tilemap   (edit these in the Defold editor!)
  main/zones.lua             zone names, exits, interaction points, map rectangles
  main/*.go, main.collection, atlases, game.project, input bindings

After the first build you can paint the tilemaps in the Defold editor. Re-running this script
OVERWRITES them, so only re-run it if you want to regenerate the world from the layouts below.
"""
import os, sys, zlib, random, math
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(__file__))
import art
from art_hd import hd
import art_v13 as n32
import font as _font
_font.build()   # assets/fonts: the "Srok Pixel" TTF + cosy.font
from art import T

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
def P(*a):
    p = os.path.join(ROOT, *a); os.makedirs(os.path.dirname(p), exist_ok=True); return p
def write(rel, s):
    open(P(rel), "w").write(s)

MARKERS = ["tree", "sugar_palm", "bamboo", "rock", "copper_rock", "clay", "weeds", "flowers", "mushroom", "gold_rock",
           "teak", "sapling", "stump", "log", "bush", "boulder", "twig", "pebble"]   # tileset index 2k, k = 4..


# ====================================================================== zone model
class Zone:
    def __init__(self, zid, name, khmer, cols, rows, base="grass", desc=""):
        self.id, self.name, self.khmer, self.cols, self.rows, self.desc = zid, name, khmer, cols, rows, desc
        self.base = base
        self.old = (cols, rows)            # size in v0.9 (old saves: objects outside this area are new)
        self.reserved = set()              # kept free of scattered props (animal pens, doorways)
        self.walkers = []                  # v0.10 wandering villagers
        self.doff = (0, 0)                 # pixel offset for draws made before grow()
        self.terrain = [[base] * cols for _ in range(rows)]
        self.block, self.farm, self.water_extra = set(), set(), set()
        self.markers, self.interact, self.npcs = {}, {}, {}
        self.decor = set()
        self.exits, self.draws = [], []
        self.spawn = (cols // 2, rows // 2)
        self.r = random.Random(zlib.crc32(zid.encode()))

    def t(self, x, y, k):
        if 0 <= x < self.cols and 0 <= y < self.rows: self.terrain[y][x] = k
    def fill(self, x, y, w, h, k):
        for yy in range(y, y + h):
            for xx in range(x, x + w): self.t(xx, yy, k)
    def ellipse(self, cx, cy, rx, ry, k):
        for y in range(self.rows):
            for x in range(self.cols):
                if ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 <= 1: self.t(x, y, k)
    def blk(self, x, y, w=1, h=1):
        for yy in range(y, y + h):
            for xx in range(x, x + w): self.block.add((xx, yy))
    def draw(self, gy, fn, *a):
        self.draws.append((gy, fn, a, (0, 0)))
    def grow(self, top, right):
        """v0.10: enlarge the zone. Rows are added at the TOP and columns at the RIGHT, so the game's tile
        coordinates (origin bottom-left) of everything that was already here stay the same (old saves keep working)."""
        for row in self.terrain: row.extend([self.base] * right)
        self.terrain = [[self.base] * (self.cols + right) for _ in range(top)] + self.terrain
        sh = lambda c: (c[0], c[1] + top)
        self.block = {sh(c) for c in self.block}; self.farm = {sh(c) for c in self.farm}
        self.water_extra = {sh(c) for c in self.water_extra}; self.decor = {sh(c) for c in self.decor}
        self.reserved = {sh(c) for c in self.reserved}
        self.markers = {sh(c): k for c, k in self.markers.items()}
        self.interact = {sh(c): k for c, k in self.interact.items()}
        self.npcs = {sh(c): k for c, k in self.npcs.items()}
        self.draws = [(gy + top, fn, a, (o[0], o[1] + top * T)) for (gy, fn, a, o) in self.draws]
        self.exits = []
        self.spawn = sh(self.spawn)
        self.cols, self.rows = self.cols + right, self.rows + top
    def reserve(self, x, y, w, h):
        for yy in range(y, y + h):
            for xx in range(x, x + w): self.reserved.add((xx, yy))
    def building(self, fn, x, y, w, solid, interact=None, kind=None, h=None):
        """a v0.10 building: art fn(bg, fg, px, py) with its top-left at tile (x, y); solid = (first, last) solid row."""
        self.draw(y + (h or 0), fn, x * T, y * T)
        self.blk(x, y + solid[0], w, solid[1] - solid[0] + 1)
        for (ix, iy) in (interact or []): self.interact[(x + ix, y + iy)] = kind
        self.reserve(x - 1, y - 1, w + 2, (h or solid[1] + 1) + 2)
    def free(self, x, y):
        return (0 <= x < self.cols and 0 <= y < self.rows and (x, y) not in self.block and (x, y) not in self.reserved
                and (x, y) not in self.markers and (x, y) not in self.decor and (x, y) not in self.interact
                and (x, y) not in self.npcs and self.terrain[y][x] not in ("water", "path", "dock", "stone", "sand_path"))
    def mark(self, x, y, kind):
        if self.free(x, y): self.markers[(x, y)] = kind
    def exit(self, x, y, w, h, to, spawn):
        self.exits.append((x, y, w, h, to, spawn))
    def scatter(self, kinds, n, area, avoid=()):
        x0, y0, x1, y1 = area
        tries = 0
        while n > 0 and tries < n * 40:
            tries += 1
            x, y = self.r.randrange(x0, x1 + 1), self.r.randrange(y0, y1 + 1)
            if any(abs(x - ax) <= 1 and abs(y - ay) <= 1 for (ax, ay) in avoid): continue
            if not self.free(x, y): continue
            kind = self.r.choices([k for k, _ in kinds], [w for _, w in kinds])[0]
            if kind in TALL and any((x + dx, y + dy) in self.markers and self.markers[(x + dx, y + dy)] in TALL
                                                                for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                continue
            self.markers[(x, y)] = kind; n -= 1


TALL = ("tree", "sugar_palm", "bamboo", "teak", "sapling")


def house(z, x, y, roof=art.ROOF_R, interact=None):
    z.draw(y, art.stilt_house, x * T, y * T, roof)
    z.blk(x, y + 2, 6, 4)
    if interact:
        z.interact[(x + 2, y + 5)] = interact; z.interact[(x + 3, y + 5)] = interact

def banana(z, x, y):
    z.draw(y, art.banana, x * T, (y - 1) * T); z.blk(x, y)

def big_tree(z, x, y, w=4, h=5):
    z.draw(y, art.big_tree, x * T, y * T, w, h); z.blk(x + w // 2 - 1, y + h - 1, 2, 1)


# ====================================================================== the five zones
def build_farm():
    z = Zone("farm", "Srae", "Farm", 40, 30, desc="Grandpa's farm. Fields, your stilt house and the shipping basket.")
    z.fill(10, 13, 19, 13, "field")
    for y in range(13, 26):
        for x in range(10, 29): z.farm.add((x, y))
    z.fill(2, 9, 38, 2, "path"); z.fill(5, 8, 2, 1, "path"); z.fill(7, 11, 2, 19, "path")
    z.ellipse(34, 21, 3.6, 3.0, "water")
    house(z, 3, 2, art.ROOF_R, "bed")
    z.draw(7, art.basket, 9 * T, 7 * T); z.blk(9, 7); z.interact[(9, 7)] = "bin"
    z.draw(6, art.spirit_house, 11 * T, 6 * T); z.blk(11, 7); z.interact[(11, 7)] = "spirit"
    z.draw(7, art.fence_line, 13 * T, 7 * T, 4); z.blk(13, 7, 4, 1)
    for (x, y) in [(1, 13), (30, 4), (37, 13), (4, 27), (24, 28), (37, 26)]: banana(z, x, y)
    for (x, y) in [(1, 3), (15, 3), (19, 5), (24, 3), (31, 7), (37, 4), (2, 17), (2, 24), (31, 15), (36, 17), (13, 28), (29, 27)]:
        z.mark(x, y, "sugar_palm")
    # the field starts overgrown, Stardew-style: clear it to make room for crops (none of it grows back here)
    z.scatter([("tree", 2), ("teak", 1), ("sapling", 2)], 9, (11, 14, 27, 24))
    z.scatter([("weeds", 6), ("rock", 3), ("clay", 1), ("twig", 3), ("pebble", 2), ("stump", 2), ("log", 1), ("boulder", 1)], 46, (10, 13, 28, 25))
    z.scatter([("tree", 3), ("teak", 2), ("sapling", 1), ("weeds", 2), ("rock", 1), ("stump", 1)], 16, (30, 12, 38, 28), avoid=[(39, 9)])
    z.exit(39, 9, 1, 2, "village", (2, 13))
    z.exit(7, 29, 2, 1, "forest", (7, 2))
    z.npcs[(8, 8)] = "grandpa"
    z.spawn = (5, 8)
    return z


def build_village():
    z = Zone("village", "Phum", "Village", 40, 28, desc="Srok Srae village. Yeay Sok's market, the well and the noodle cart.")
    z.fill(0, 13, 40, 2, "path"); z.fill(19, 0, 2, 13, "path"); z.fill(14, 15, 12, 6, "path")
    z.fill(13, 9, 3, 4, "path")                                          # path up to Lina's Pet Corner
    z.draw(5, art.pet_shop, 12 * T, 5 * T); z.blk(12, 7, 5, 2)
    for x in (13, 14, 15): z.interact[(x, 8)] = "petshop"
    house(z, 3, 2, art.ROOF_R); house(z, 27, 2, art.ROOF_B); house(z, 4, 18, art.ROOF_T); house(z, 31, 20, art.ROOF_B)
    z.draw(15, art.market_stall, 15 * T, 15 * T); z.blk(15, 17, 5, 2)
    for x in (16, 17, 18): z.interact[(x, 18)] = "shop"
    z.draw(16, art.well, 22 * T, 16 * T); z.blk(22, 16, 2, 2)
    for x in (22, 23):
        for y in (16, 17): z.water_extra.add((x, y))
    z.draw(16, art.noodle_stall, 27 * T, 16 * T); z.blk(27, 17, 3, 2)
    for (x, y) in [(11, 4), (24, 9), (36, 10), (2, 11), (12, 25), (26, 25)]: banana(z, x, y)
    for (x, y) in [(10, 8), (14, 3), (35, 14 + 2), (24, 24), (15, 24), (38, 3), (1, 25), (38, 25)]: z.mark(x, y, "sugar_palm")
    z.exit(0, 13, 1, 2, "farm", (37, 9))
    z.exit(19, 0, 2, 1, "river", (18, 15))
    z.exit(39, 13, 1, 2, "wat", (2, 15))
    z.npcs[(20, 18)] = "yeay_sok"
    z.npcs[(17, 8)] = "lina"
    z.spawn = (2, 13)
    return z


def build_wat():
    z = Zone("wat", "Wat", "Pagoda", 32, 24, desc="The village pagoda. Visit during festivals to make merit.")
    z.fill(6, 2, 22, 20, "stone"); z.fill(0, 15, 6, 2, "path")
    z.draw(3, art.wat, 11 * T, 3 * T); z.blk(11, 6, 10, 5)
    z.interact[(15, 10)] = "wat"; z.interact[(16, 10)] = "wat"
    for x in (7, 23):
        z.draw(4, art.stupa, x * T, 4 * T); z.blk(x, 6, 2, 2)
    big_tree(z, 8, 13)
    z.ellipse(22.5, 17.5, 3.2, 2.2, "water")
    for (x, y) in [(2, 3), (29, 4), (3, 21), (29, 20), (1, 9)]: z.mark(x, y, "sugar_palm")
    for (x, y) in [(4, 7), (30, 12), (2, 19)]: banana(z, x, y)
    z.exit(0, 15, 1, 2, "village", (37, 13))
    z.npcs[(18, 12)] = "monk"
    z.spawn = (2, 15)
    return z


def build_river():
    z = Zone("river", "Tonle Sap", "Great Lake", 40, 18, desc="The Tonle Sap. Fish from the shore with a rod; the dock hosts the Bon Om Touk boat race.")
    z.fill(0, 0, 40, 9, "water"); z.fill(0, 9, 40, 2, "sand")
    z.fill(18, 3, 2, 8, "dock"); z.fill(18, 11, 2, 7, "path")
    z.interact[(18, 2)] = "dock"; z.interact[(19, 2)] = "dock"
    z.draw(3, art.long_boat, 3 * T, 3 * T, (150, 40, 40))
    z.draw(5, art.long_boat, 24 * T, 5 * T, (40, 90, 150))
    z.draw(4, art.fishing_hut, 32 * T, 4 * T)
    for (x, y) in [(3, 13), (9, 15), (28, 13), (35, 15), (13, 12)]: z.mark(x, y, "sugar_palm")
    for (x, y) in [(6, 10), (12, 9), (30, 10), (34, 9), (24, 10)]: z.mark(x, y, "clay")
    for (x, y) in [(24, 15), (31, 16), (1, 15)]: banana(z, x, y)
    z.exit(18, 17, 2, 1, "village", (19, 2))
    z.npcs[(32, 10)] = "pou_rith"
    z.spawn = (18, 15)
    return z


def build_forest():
    z = Zone("forest", "Prey", "Forest", 40, 30, base="forest", desc="The forest. Wood, bamboo, stone, copper and clay.")
    z.fill(7, 0, 2, 10, "path"); z.fill(7, 8, 22, 2, "path"); z.fill(30, 8, 8, 2, "path")
    z.fill(26, 0, 2, 30, "water"); z.fill(26, 8, 2, 2, "dock")
    for (x, y) in [(1, 1), (33, 1), (1, 24), (34, 24)]: big_tree(z, x, y)
    keep = [(7, 0), (8, 0), (7, 2), (8, 2)]
    z.scatter([("clay", 1)], 10, (23, 1, 30, 28), avoid=keep)
    z.scatter([("bamboo", 1)], 12, (20, 1, 31, 28), avoid=keep)
    z.scatter([("tree", 6), ("weeds", 3), ("rock", 2)], 70, (0, 0, 25, 29), avoid=keep)
    z.scatter([("tree", 3), ("rock", 3), ("copper_rock", 2), ("weeds", 1)], 40, (28, 0, 39, 29), avoid=keep)
    z.exit(7, 0, 2, 1, "farm", (7, 27))
    z.spawn = (7, 2)
    return z


# ====================================================================== v0.10: bigger zones + three new ones
def palm(z, x, y):          # coconut palm: 3x5 art, only the trunk blocks
    z.draw(y + 4, art.coconut_palm, x * T, y * T); z.blk(x + 1, y + 4)

def strangler(z, x, y):     # Ta Prohm-style strangler fig over fallen stones
    z.draw(y + 4, art.strangler_tree, x * T, y * T); z.blk(x + 1, y + 3, 3, 2); z.reserve(x, y, 5, 5)

def fence(z, x, y, n):
    z.draw(y, art.fence_line, x * T, y * T, n); z.blk(x, y, n, 1)


def v10_farm(z):
    z.grow(10, 12)
    z.fill(40, 19, 12, 2, "path")                          # the village road runs on to the new east edge
    for y in range(8, 17):                                  # a second field north of the road
        for x in range(12, 31):
            if (x, y) not in z.markers and (x, y) not in z.block and (x, y) not in z.decor:
                z.t(x, y, "field"); z.farm.add((x, y))
    # animal buildings east of the pond, with pens in front
    z.building(art.chicken_coop, 40, 21, 4, (1, 3), [(1, 3), (2, 3)], "coop", h=4)
    z.building(art.cow_house, 45, 21, 6, (2, 4), [(2, 4), (3, 4)], "barn", h=5)
    z.reserve(39, 26, 13, 9)
    fence(z, 40, 35, 12)
    z.exit(51, 19, 1, 2, "village", (2, 25))
    z.exit(7, 39, 2, 1, "forest", (7, 2))


def v10_village(z):
    z.grow(12, 20)
    z.fill(40, 25, 20, 2, "path"); z.fill(19, 0, 2, 12, "path"); z.fill(45, 0, 2, 25, "path")
    z.fill(38, 27, 22, 1, "path")                           # shop fronts
    z.building(art.big_house, 48, 15, 8, (3, 6), [(3, 6), (4, 6)], "chief_house", h=7)
    z.npcs[(53, 23)] = "chief"
    z.building(art.flag_pole, 43, 20, 1, (3, 3), h=4)
    z.building(art.food_shop, 39, 29, 6, (2, 4), [(2, 4), (3, 4)], "v:food_shop", h=5)
    z.npcs[(45, 33)] = "srey"
    z.building(art.cafe, 49, 29, 6, (2, 4), [(2, 4), (3, 4)], "v:cafe", h=5)
    z.npcs[(55, 33)] = "vuth"
    z.building(art.small_house, 52, 2, 5, (2, 4), h=5)
    z.building(art.small_house, 36, 3, 5, (2, 4), h=5)
    z.building(art.big_house, 26, 1, 8, (3, 6), h=7)
    z.building(art.hut, 8, 3, 4, (2, 3), h=4)
    z.building(art.hut, 13, 2, 4, (2, 3), h=4)
    z.building(art.hut, 41, 35, 4, (2, 3), h=4)
    z.building(art.small_house, 48, 35, 5, (2, 4), h=5)
    z.building(art.hut, 55, 35, 4, (2, 3), h=4)
    z.exit(0, 25, 1, 2, "farm", (49, 19))
    z.exit(19, 0, 2, 1, "river", (18, 19))
    z.exit(59, 25, 1, 2, "wat", (2, 23))
    z.exit(45, 0, 2, 1, "town", (22, 31))
    z.walkers = ["man1", "woman1", "kid_boy", "kid_girl", "grandma", "man2", "woman2"]


def v10_wat(z):
    z.grow(8, 8)
    z.fill(28, 10, 8, 20, "stone")
    for (x, y) in [(31, 9), (31, 22)]:
        z.draw(y, art.stupa, x * T, y * T); z.blk(x, y + 2, 2, 2); z.reserve(x - 1, y - 1, 4, 5)
    z.building(art.naga_statue, 12, 25, 3, (1, 1), h=2)
    z.building(art.naga_statue, 18, 25, 3, (1, 1), h=2)
    big_tree(z, 34, 1)
    z.npcs[(13, 21)] = "achar"
    z.exit(0, 23, 1, 2, "village", (57, 25))
    z.walkers = ["woman3", "kid_small", "grandma"]


def v10_river(z):
    z.grow(4, 12)
    z.fill(0, 0, 52, 4, "water"); z.fill(40, 4, 12, 9, "water"); z.fill(40, 13, 12, 2, "sand")
    z.building(art.fishing_boat, 44, 6, 4, (1, 1), h=2)
    z.exit(18, 21, 2, 1, "village", (19, 2))
    z.exit(51, 13, 1, 2, "kep", (2, 13))


def v10_forest(z):
    z.grow(10, 12)
    z.fill(7, 0, 2, 10, "path"); z.fill(26, 0, 2, 10, "water"); z.fill(38, 18, 14, 2, "path")
    z.exit(7, 0, 2, 1, "farm", (7, 37))
    z.exit(51, 18, 1, 2, "ruins", (2, 30))
    z.spawn = (7, 2)


def build_town():
    z = Zone("town", "Phsar", "Town", 48, 34, desc="Phsar, the market town. Clothes, accessories, gold and livestock.")
    z.fill(0, 16, 48, 2, "path"); z.fill(22, 18, 2, 16, "path"); z.fill(17, 13, 14, 3, "stone")
    z.building(art.clothes_shop, 2, 9, 7, (2, 5), [(2, 5), (3, 5), (4, 5)], "v:clothes", h=6)
    z.npcs[(9, 15)] = "chantrea"
    z.building(art.goldsmith_stall, 12, 12, 4, (1, 2), [(1, 2), (2, 2)], "v:goldsmith", h=3)
    z.npcs[(16, 15)] = "meas"
    z.building(art.flag_pole, 23, 10, 1, (3, 3), h=4)
    for x in (28, 41):
        z.building(art.shophouse, x, 8, 6, (2, 5), h=6)
    z.building(art.accessories_shop, 35, 8, 6, (2, 5), [(2, 5), (3, 5)], "v:accessories", h=6)   # v0.11
    z.npcs[(39, 15)] = "sreypov"
    for x in (27, 34, 41):
        z.building(art.market_stall, x, 19, 5, (2, 3), h=4)
    z.building(art.cow_house, 4, 20, 6, (2, 4), [(2, 4), (3, 4)], "v:livestock", h=5)
    z.npcs[(10, 24)] = "chea"
    z.reserve(2, 25, 12, 6); fence(z, 2, 31, 12)
    z.building(art.big_house, 32, 25, 8, (3, 6), h=7)
    z.building(art.hut, 14, 27, 4, (2, 3), h=4)
    z.building(art.small_house, 42, 26, 5, (2, 4), h=5)
    z.exit(22, 33, 2, 1, "village", (45, 2))
    z.spawn = (22, 31)
    z.walkers = ["man2", "man3", "woman1", "woman3", "kid_girl", "kid_small", "grandma"]
    return z


def build_kep():
    z = Zone("kep", "Kep", "Beach", 48, 28, desc="Kep beach. Crab market, coconut palms and the sea. Fish from the shore!")
    z.fill(0, 0, 48, 10, "water"); z.fill(0, 10, 48, 9, "sand")
    z.building(art.seafood_stall, 20, 15, 4, (1, 2), [(1, 2), (2, 2)], "v:seafood", h=3)
    z.npcs[(24, 17)] = "nimol"
    z.building(art.cafe, 6, 20, 6, (2, 4), [(2, 4), (3, 4)], "v:cafe", h=5)
    z.building(art.fishing_boat, 10, 5, 4, (1, 1), h=2)
    z.building(art.fishing_boat, 31, 3, 4, (1, 1), h=2)
    for (x, y) in [(3, 7), (13, 8), (28, 8), (36, 9), (43, 7), (15, 17), (32, 16), (44, 15), (1, 16)]: palm(z, x, y)
    z.building(art.hut, 34, 20, 4, (2, 3), h=4)
    z.building(art.hut, 40, 21, 4, (2, 3), h=4)
    z.building(art.small_house, 26, 21, 5, (2, 4), h=5)
    z.exit(0, 13, 1, 2, "river", (49, 13))
    z.spawn = (2, 13)
    z.walkers = ["man1", "woman2", "kid_boy", "kid_girl"]
    return z


def build_ruins():
    z = Zone("ruins", "Angkor Wat", "Temple", 48, 36, base="forest",
             desc="Angkor Wat, the great temple. A moat, five towers and gold glittering in the old stones.")
    z.fill(5, 2, 38, 25, "water")                        # the moat
    z.fill(7, 4, 34, 21, "grass")                        # temple grounds
    z.fill(9, 5, 30, 13, "stone")                        # the courtyard
    z.fill(22, 18, 4, 8, "stone")                        # stairs down to the gate
    z.fill(22, 25, 4, 6, "stone")                        # naga causeway across the moat
    z.fill(22, 27, 4, 8, "stone"); z.fill(22, 31, 4, 5, "path")
    z.fill(0, 30, 22, 2, "path")                         # the road from the forest
    z.fill(22, 30, 3, 2, "path")
    for x in range(8, 40, 4):                            # north wall
        z.building(art.angkor_wall_h, x, 4, 4, (1, 1), h=2)
    for y in range(6, 22, 2):                            # side walls
        z.building(art.angkor_wall_v, 7, y, 1, (0, 1), h=2); z.building(art.angkor_wall_v, 40, y, 1, (0, 1), h=2)
    for x in (8, 12, 16, 28, 32, 36):                    # south wall, with the gate gap in the middle
        z.building(art.angkor_wall_h, x, 22, 4, (1, 1), h=2)
    z.building(art.gopura, 21, 20, 6, (2, 3), h=4)
    for cx in (22, 23, 24, 25): z.block.discard((cx, 23))
    for (x, y) in ((6, 3), (39, 3), (6, 20), (39, 20)):   # corner towers
        z.building(art.corner_tower, x, y, 3, (1, 3), h=4)
    z.building(art.angkor_main, 21, 3, 6, (4, 7), h=8)   # the central prasat
    for (x, y) in ((13, 6), (31, 6), (13, 12), (31, 12)):
        z.building(art.small_prasat, x, y, 4, (2, 4), h=5)
    for (x, y) in ((10, 8), (36, 8), (10, 14), (36, 14)): palm(z, x, y)
    for y in range(23, 30, 2):                           # naga balustrades along the causeway
        z.building(art.angkor_wall_v, 21, y, 1, (0, 1), h=2); z.building(art.angkor_wall_v, 26, y, 1, (0, 1), h=2)
    z.building(art.naga_statue, 19, 29, 3, (1, 1), h=2); z.building(art.naga_statue, 26, 29, 3, (1, 1), h=2)
    z.building(art.stone_lion, 19, 25, 2, (1, 1), h=2); z.building(art.stone_lion, 28, 25, 2, (1, 1), h=2)
    for (x, y) in [(0, 0), (0, 22), (42, 27), (43, 0)]: strangler(z, x, y)
    z.exit(0, 30, 1, 2, "forest", (49, 18))
    z.spawn = (2, 30)
    return z


_farm, _village, _wat, _river, _forest = build_farm(), build_village(), build_wat(), build_river(), build_forest()
v10_farm(_farm); v10_village(_village); v10_wat(_wat); v10_river(_river); v10_forest(_forest)
ZONES = [_farm, _village, _wat, _river, _forest, build_town(), build_kep(), build_ruins()]



# ====================================================================== v0.8: more props everywhere
def keep_clear(z):
    """tiles around exits, arrival spots, NPCs and interaction points stay empty"""
    pts = [z.spawn] + list(z.npcs) + list(z.interact)
    for (x, y, w, h, to, sp) in z.exits:
        pts += [(xx, yy) for xx in range(x, x + w) for yy in range(y, y + h)]
    for q in ZONES:
        for (x, y, w, h, to, sp) in q.exits:
            if to == z.id: pts.append(sp)
    return [(px + dx, py + dy) for (px, py) in pts for dx in (-1, 0, 1) for dy in (-1, 0, 1)]


def decorate(z, kinds, n, area, where="land"):
    """bake decorations into the ground. kinds = [(fn, weight, blocks, width)]"""
    x0, y0, x1, y1 = area
    clear = set(keep_clear(z))
    tries = 0
    while n > 0 and tries < n * 60:
        tries += 1
        x, y = z.r.randrange(x0, x1 + 1), z.r.randrange(y0, y1 + 1)
        fn, _, blocks, w = z.r.choices(kinds, [k[1] for k in kinds])[0]
        cells = [(x + i, y) for i in range(w)]
        if any(c in clear or c in z.decor for c in cells): continue
        if where == "water":
            if not all(0 < cx < z.cols - 1 and 0 < y < z.rows - 1 and all(z.terrain[y + dy][cx + dx] == "water"
                       for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))) and (cx, y) not in z.interact for cx, _ in cells):
                continue
        else:
            if not all(z.free(cx, cy) and (cx, cy) not in z.farm for cx, cy in cells): continue
            if blocks and any(not (0 <= cx + dx < z.cols and 0 <= cy + dy < z.rows) or (cx + dx, cy + dy) in z.block
                              or z.terrain[cy + dy][cx + dx] in ("path", "dock", "stone", "sand_path", "water")
                              for cx, cy in cells for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                continue
        for c in cells:
            z.decor.add(c)
            if blocks: z.block.add(c)
        z.draw(y, fn, x * T, y * T, z.r.randrange(6))
        n -= 1


def scatter_clear(z, kinds, n, area):
    z.scatter(kinds, n, area, avoid=keep_clear(z) + [c for c in z.farm])


FLAT = lambda *k: [(getattr(art, "decor_" + name), w, False, 1) for name, w in k]
BLOCK = lambda *k: [(getattr(art, "decor_" + name), w, True, 2 if name == "log" else 1) for name, w in k]


def enrich(z):
    W, H = z.cols - 1, z.rows - 1
    if z.id == "farm":
        for area in ((0, 21, 8, 39), (29, 21, 38, 39), (12, 0, 51, 18), (0, 0, 11, 11)):
            scatter_clear(z, [("tree", 3), ("teak", 2), ("sapling", 1), ("rock", 2), ("flowers", 3), ("weeds", 2),
                              ("copper_rock", 1), ("stump", 2), ("bush", 2), ("log", 1), ("boulder", 1), ("twig", 1)], 11, area)
        decorate(z, BLOCK(("bush", 1)), 3, (0, 0, W, H))
        decorate(z, FLAT(("flowers", 4), ("tallgrass", 3), ("stones", 1)), 54, (0, 0, W, H))
        decorate(z, FLAT(("lily", 1)), 4, (0, 0, W, H), "water")
    elif z.id == "village":
        scatter_clear(z, [("tree", 3), ("teak", 1), ("rock", 1), ("flowers", 4), ("bush", 2), ("stump", 1)], 20, (0, 0, W, H))
        decorate(z, BLOCK(("bush", 4)), 5, (0, 0, W, H))
        decorate(z, FLAT(("flowers", 4), ("tallgrass", 2), ("stones", 1)), 48, (0, 0, W, H))
    elif z.id == "wat":
        scatter_clear(z, [("flowers", 3), ("tree", 1), ("teak", 1), ("bush", 1), ("pebble", 1)], 13, (0, 0, W, H))
        decorate(z, BLOCK(("bush", 1)), 4, (0, 0, W, H))
        decorate(z, FLAT(("flowers", 3), ("tallgrass", 1)), 28, (0, 0, W, H))
        decorate(z, FLAT(("lily", 1)), 3, (0, 0, W, H), "water")
    elif z.id == "river":
        scatter_clear(z, [("rock", 2), ("flowers", 3), ("tree", 1), ("teak", 1), ("boulder", 1), ("twig", 1), ("pebble", 1), ("bush", 1)], 16, (0, 11, W, H))
        decorate(z, FLAT(("lily", 3), ("reeds", 1)), 14, (0, 0, W, 8), "water")
        decorate(z, BLOCK(("bush", 1)), 3, (0, 11, W, H))
        decorate(z, FLAT(("flowers", 3), ("tallgrass", 2), ("stones", 1)), 28, (0, 11, W, H))
    elif z.id == "forest":
        scatter_clear(z, [("mushroom", 3), ("flowers", 2), ("twig", 2)], 20, (0, 0, W, H))
        scatter_clear(z, [("teak", 3), ("tree", 1), ("sapling", 2), ("stump", 2), ("log", 2), ("bush", 2)], 22, (0, 0, W, H))
        scatter_clear(z, [("gold_rock", 1), ("copper_rock", 2), ("boulder", 2), ("rock", 1)], 12, (28, 0, W, H))
        decorate(z, BLOCK(("stump", 1), ("log", 1), ("bush", 1)), 6, (0, 0, W, H))
        decorate(z, FLAT(("fern", 4), ("tallgrass", 3), ("flowers", 2), ("stones", 1)), 90, (0, 0, W, H))
        scatter_clear(z, [("teak", 2), ("tree", 2), ("rock", 1), ("copper_rock", 1), ("bush", 1), ("mushroom", 1)], 26, (28, 0, W, 9))
        scatter_clear(z, [("gold_rock", 1), ("copper_rock", 2), ("boulder", 1), ("teak", 2), ("log", 1)], 18, (40, 20, W, H))
    elif z.id == "town":
        scatter_clear(z, [("tree", 2), ("flowers", 3), ("bush", 1)], 10, (0, 0, W, H))
        scatter_clear(z, [("tree", 3), ("teak", 1), ("sugar_palm", 1), ("bush", 1)], 14, (0, 0, W, 6))
        decorate(z, FLAT(("flowers", 3), ("tallgrass", 1), ("stones", 1)), 26, (0, 0, W, H))
    elif z.id == "kep":
        scatter_clear(z, [("pebble", 2), ("twig", 1), ("rock", 1)], 9, (0, 10, W, 18))
        scatter_clear(z, [("flowers", 2), ("bush", 1), ("tree", 1)], 8, (0, 19, W, H))
        decorate(z, FLAT(("flowers", 2), ("tallgrass", 2)), 18, (0, 19, W, H))
        decorate(z, FLAT(("reeds", 1)), 3, (0, 0, W, 9), "water")
    elif z.id == "ruins":
        scatter_clear(z, [("gold_rock", 3), ("copper_rock", 2), ("boulder", 2), ("rock", 2)], 26, (0, 0, W, H))
        scatter_clear(z, [("teak", 3), ("tree", 1), ("bush", 2), ("log", 1), ("stump", 1), ("mushroom", 2), ("flowers", 1)], 40, (0, 0, W, H))
        decorate(z, FLAT(("fern", 4), ("tallgrass", 2), ("stones", 3)), 60, (0, 0, W, H))


for _z in ZONES: enrich(_z)


# ====================================================================== render zones
TH = T * 2   # HD tile size

def render(z):
    bg = Image.new("RGBA", (z.cols * TH, z.rows * TH), (0, 0, 0, 0))   # v0.13: native 32px terrain
    fg = Image.new("RGBA", (z.cols * T, z.rows * T), (0, 0, 0, 0))     # buildings are drawn at 16px, then upscaled
    for y in range(z.rows):
        for x in range(z.cols):
            k = z.terrain[y][x]
            def same(nx, ny):
                if not (0 <= nx < z.cols and 0 <= ny < z.rows): return True
                o = z.terrain[ny][nx]
                if k == "water": return o in ("water", "dock")
                return o == k
            mask = (same(x, y - 1), same(x + 1, y), same(x, y + 1), same(x - 1, y))
            v = zlib.crc32(f"{z.id}{x},{y}".encode()) % 16
            if v >= 8: v = v % 5
            bg.alpha_composite(n32.tile32(k, v, mask), (x * TH, y * TH))
    layer = Image.new("RGBA", fg.size, (0, 0, 0, 0))   # buildings get the stylize pass; the terrain is already final
    import inspect
    for gy, fn, a, off in sorted(z.draws, key=lambda d: d[0]):
        two = list(inspect.signature(fn).parameters)[:2] == ["bg", "fg"]
        if off == (0, 0):
            if two: fn(layer, fg, *a)
            else: fn(layer, *a)
        else:   # drawn before grow(): paint on a temporary canvas and shift it into place
            tl = Image.new("RGBA", layer.size, (0, 0, 0, 0)); tf = Image.new("RGBA", layer.size, (0, 0, 0, 0))
            if two: fn(tl, tf, *a)
            else: fn(tl, *a)
            layer.alpha_composite(tl, off); fg.alpha_composite(tf, off)
    bg.alpha_composite(hd(art.stylize(layer)))
    return bg, hd(art.stylize(fg))


# ====================================================================== sprites
def save(im, *path):
    im.save(P(*path))

def up3(im):
    return im.resize((im.width * 3, im.height * 3), Image.NEAREST)

for f in os.listdir(P("assets", "images", "x")[:-1]) if os.path.isdir(P("assets", "images", "x")[:-1]) else []:
    os.remove(os.path.join(P("assets", "images", "x")[:-1], f))

obj_sprites = {
    "obj_tree": art.obj_tree(), "obj_palm": art.obj_palm(), "obj_palm_tapped": art.obj_palm(True),
    "obj_bamboo": art.obj_bamboo(), "obj_rock": art.obj_rock(), "obj_copper_rock": art.obj_rock(True),
    "obj_clay": art.obj_clay(), "obj_weeds": art.obj_weeds(), "obj_workbench": art.obj_workbench(),
    "obj_fence": art.obj_fence(), "obj_scarecrow": art.obj_scarecrow(), "obj_sprinkler": art.obj_sprinkler(),
    "obj_jar": art.obj_jar(), "obj_trap": art.obj_trap(), "obj_trap_full": art.obj_trap(True),
    "obj_kiln": art.obj_kiln(),
    "obj_flowers": art.obj_flowers(), "obj_mushroom": art.obj_mushroom(), "obj_gold_rock": art.obj_gold_rock(),
}
obj_sprites.update({k: fn() for k, fn in art.NEW_OBJECTS.items()})   # v0.9
obj_sprites = {k: art.stylize(v) for k, v in obj_sprites.items()}   # v0.7: coloured outlines + warm grade
STYLED = set(obj_sprites)
sprites = dict(obj_sprites)
sprites.update({"soil": art.soil(False), "soil_wet": art.soil(True), "cursor": art.cursor(),
                "crop_seed": art.crop_seed(), "crop_sprout": art.crop_sprout(), "crop_dead": art.crop_dead(),
                "bobber_0": art.bobber(0), "bobber_1": art.bobber(1),
                "bobber_bite_0": art.bobber(0, True), "bobber_bite_1": art.bobber(1, True)})
for c in art.CROPS:
    sprites[f"crop_{c}_young"] = art.crop(c, False); sprites[f"crop_{c}_ripe"] = art.crop(c, True)
for c in art.NEW_CROPS:                                                  # v0.10
    sprites[f"crop_{c}_young"] = art.crop_v10(c, False); sprites[f"crop_{c}_ripe"] = art.crop_v10(c, True)
for k in art.FRUIT_TREES:
    for st in range(4): sprites[f"ftree_{k}_{st}"] = art.fruit_tree(k, st)
for nid in art.WANDERERS:
    for d in ("down", "up", "side"):
        for f in range(4): sprites[f"npc_{nid}_{d}_{f}"] = n32.npc_frame32(nid, d, f)
PLAYER_LAYERS = art.PARTS   # v0.12: modular body parts
for layer in PLAYER_LAYERS:
    for st in range(1, art.LAYER_STYLES[layer] + 1):
        for d in ("down", "up", "side"):
            for f in range(4):
                sprites[f"{layer}_{st}_{d}_{f}"] = n32.part(layer, st, d, f)
import glob as _glob
for old in _glob.glob(P("assets", "images", "player_*.png")): os.remove(old)
for nid in list(art.NPCS) + list(art.WANDERERS):
    for d in ("down", "up", "side"):
        sprites[f"npc_{nid}_{d}"] = n32.npc_frame32(nid, d, 0)
sprites["mark_quest"] = art.npc_marker("quest"); sprites["mark_turnin"] = art.npc_marker("turnin")
for skin in art.ANIMAL_SKINS:
    for f in range(4):
        sprites[f"{skin}_{f}"] = art.animal(skin, f)
sprites["heart"] = art.heart(); sprites["select_arrow"] = art.select_arrow()
NATIVE32 = lambda n: n.startswith("npc_") and not n.startswith("npc_marker") and not n.startswith("mark_") or n.split("_")[0] in n32.NATIVE_LAYERS and n.count("_") == 3
for n, im in sprites.items():
    if NATIVE32(n): save(im, "assets", "images", n + ".png"); continue     # drawn natively at 32px
    save(hd(im if n in STYLED or n == "cursor" else art.stylize(im)), "assets", "images", n + ".png")

ITEM_ICONS = ["hoe", "copper_hoe", "watering_can", "copper_can", "axe", "pickaxe", "knife", "wood", "stone", "copper",
              "bamboo", "fiber", "clay", "palm_juice", "palm_sugar", "krama", "fish", "ak_ambok", "workbench", "fence",
              "scarecrow", "bamboo_sprinkler", "water_jar", "fish_trap", "kiln"] + list(art.FISH_ART) + list(art.EXTRA_ICONS) + art.CROPS + ["seed_" + c for c in art.CROPS]
ui = {}
for n in ITEM_ICONS: ui["icon_" + n] = art.icon(n)
for n in ["sun", "rain", "moon", "season_hot", "season_rainy", "season_cool", "coin", "marker", "energy", "heart", "hunger", "thirst"]: ui["ui_" + n] = art.ui_icon(n)
for n in art.ICONS_V10: ui["icon_" + n] = art.icon_v10(n)                                   # v0.10 items
for n in art.FOODS_V10: ui["icon_" + n] = art.icon_food(n)
for n in art.TOOL_ICONS: ui["icon_" + n] = art.icon_tool(n)                               # v0.11 cosy tools
for n in art.ACC_ICONS: ui["icon_acc_" + n] = art.icon_acc(n)                              # v0.11 accessories
NATIVE_ICONS = set()
for n in art.TOOL_ICONS: ui["icon_" + n] = n32.tool32(n); NATIVE_ICONS.add("icon_" + n)           # v0.13 native 32px
for n in art.ACC_ICONS: ui["icon_acc_" + n] = n32.acc_icon32(n); NATIVE_ICONS.add("icon_acc_" + n)
ui.update({"button": up3(art.ui_button()), "button_hot": up3(art.ui_button(True)), "flagpole": up3(art.ui_flagpole())})
for _f in range(3): ui[f"flag_{_f}"] = art.ui_flag(_f).resize((96, 64), Image.NEAREST)
ui.update({"panel": up3(art.ui_panel()), "panel_dark": up3(art.ui_panel_dark()), "slot": up3(art.ui_slot()),
           "slot_selected": up3(art.ui_slot(True)), "banner": up3(art.ui_banner()), "bar_frame": up3(art.ui_bar_frame()),
           "white": art.ui_white(), "logo": art.logo().resize((480, 216), Image.NEAREST)})
for nid in list(art.NPCS) + list(art.WANDERERS):
    for mood in ("neutral", "happy"):
        ui[f"portrait_{nid}_{mood}"] = up3(art.stylize(art.portrait(nid, mood)))
for n, im in ui.items():
    if n in NATIVE_ICONS: save(im, "assets", "ui", n + ".png"); continue
    if n.startswith("icon_") or n.startswith("ui_") or n == "banner": im = art.stylize(im)
    if n.startswith("icon_") or n.startswith("ui_"): im = hd(im)   # v0.13: sharper icons (nodes have fixed sizes)
    save(im, "assets", "ui", n + ".png")


# ====================================================================== tileset + tilemaps
tiles = [None] * (2 * (4 + len(MARKERS)) + 2)
blank = Image.new("RGBA", (T, T), (0, 0, 0, 0))
for i in range(len(tiles)): tiles[i] = blank
def helper(col, label):
    im = Image.new("RGBA", (T, T), col + (110,)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 15, 15], outline=col + (230,)); d.text((5, 2), label, fill=(255, 255, 255, 230))
    return im
tiles[2] = helper((230, 40, 40), "X")      # collision
tiles[4] = helper((40, 90, 230), "W")      # water
tiles[6] = helper((240, 210, 40), "F")     # farmable
MARKER_SPRITE = {"tree": "obj_tree", "sugar_palm": "obj_palm", "bamboo": "obj_bamboo", "rock": "obj_rock",
                 "copper_rock": "obj_copper_rock", "clay": "obj_clay", "weeds": "obj_weeds",
                 "flowers": "obj_flowers", "mushroom": "obj_mushroom", "gold_rock": "obj_gold_rock"}
for _m in MARKERS: MARKER_SPRITE.setdefault(_m, "obj_" + _m)
for k, m in enumerate(MARKERS, start=4):
    im = Image.new("RGBA", (T, T), (230, 60, 200, 70)); s = obj_sprites[MARKER_SPRITE[m]].copy()
    s.thumbnail((14, 14), Image.NEAREST); im.alpha_composite(s, ((T - s.width) // 2, (T - s.height) // 2))
    ImageDraw.Draw(im).rectangle([0, 0, 15, 15], outline=(230, 60, 200, 230))
    tiles[2 * k] = im
lookup = {}
def tile_index(im):
    if im.getbbox() is None: return None
    b = im.tobytes()
    if b not in lookup:
        lookup[b] = len(tiles); tiles.append(im)
    return lookup[b]

zone_layers = {}
renders = {}
for z in ZONES:
    bg, fg = render(z); renders[z.id] = (bg, fg)
    ground, over = [], []
    for gy in range(z.rows):
        for gx in range(z.cols):
            box = (gx * TH, gy * TH, gx * TH + TH, gy * TH + TH)
            ty = z.rows - 1 - gy
            gi = tile_index(bg.crop(box)); oi = tile_index(fg.crop(box))
            if gi is not None: ground.append((gx, ty, gi))
            if oi is not None: over.append((gx, ty, oi))
    coll = [(x, z.rows - 1 - y, 2) for (x, y) in sorted(z.block)]
    water = [(x, z.rows - 1 - y, 4) for y in range(z.rows) for x in range(z.cols)
             if z.terrain[y][x] == "water" and (x, y) not in z.interact] + \
            [(x, z.rows - 1 - y, 4) for (x, y) in sorted(z.water_extra)]
    water += [(x, z.rows - 1 - y, 4) for (x, y) in z.interact if z.terrain[y][x] == "water"]
    farm = [(x, z.rows - 1 - y, 6) for (x, y) in sorted(z.farm)]
    marks = [(x, z.rows - 1 - y, 2 * (4 + MARKERS.index(k))) for (x, y), k in sorted(z.markers.items())]
    zone_layers[z.id] = ([("ground", 0.0, ground), ("collision", 0.01, coll), ("water", 0.02, water),
                          ("farm", 0.03, farm), ("objects", 0.04, marks)], [("overhead", 0.0, over)])

COLS_TS = 64
rows_ts = (len(tiles) + COLS_TS - 1) // COLS_TS
ts = Image.new("RGBA", (COLS_TS * TH, rows_ts * TH), (0, 0, 0, 0))
for i, im in enumerate(tiles):
    ts.alpha_composite(im if im.width == TH else hd(im), ((i % COLS_TS) * TH, (i // COLS_TS) * TH))
ts.save(P("assets", "tiles", "terrain.png"))
write("assets/tiles/terrain.tilesource", """image: "/assets/tiles/terrain.png"
tile_width: 32
tile_height: 32
tile_margin: 0
tile_spacing: 0
extrude_borders: 2
inner_padding: 0
""")

def tilemap_text(layers):
    s = 'tile_set: "/assets/tiles/terrain.tilesource"\n'
    for (lid, z, cells) in layers:
        s += f'layers {{\n  id: "{lid}"\n  z: {z}\n  is_visible: 1\n'
        for (x, y, t) in cells:
            s += f'  cell {{\n    x: {x}\n    y: {y}\n    tile: {t}\n    h_flip: 0\n    v_flip: 0\n  }}\n'
        s += '}\n'
    s += 'material: "/builtins/materials/tile_map.material"\nblend_mode: BLEND_MODE_ALPHA\n'
    return s

for zid, (g, o) in zone_layers.items():
    write(f"main/zones/{zid}_ground.tilemap", tilemap_text(g))
    write(f"main/zones/{zid}_overhead.tilemap", tilemap_text(o))
    write(f"main/zones/{zid}.go", f'''components {{
  id: "ground"
  component: "/main/zones/{zid}_ground.tilemap"
  scale {{
    x: 0.5
    y: 0.5
    z: 1.0
  }}
}}
components {{
  id: "overhead"
  component: "/main/zones/{zid}_overhead.tilemap"
  position {{
    x: 0.0
    y: 0.0
    z: 0.9
  }}
  scale {{
    x: 0.5
    y: 0.5
    z: 1.0
  }}
}}
''')


# ====================================================================== world map picture
MW, MH = 960, 540
SC = 0.22
LAYOUT = {"river": (290, 26), "kep": (512, 28), "farm": (40, 178), "village": (272, 170), "wat": (530, 196),
          "forest": (40, 362), "ruins": (272, 372), "town": (560, 352)}
wm = Image.new("RGBA", (MW, MH), (232, 212, 166, 255))
dw = ImageDraw.Draw(wm)
r = random.Random(3)
for _ in range(9000):
    x, y = r.randrange(MW), r.randrange(MH)
    dw.point((x, y), fill=(218, 196, 148) if r.random() < .7 else (240, 224, 184))
for i in range(0, MW, 12):    # krama border
    for j, yy in enumerate((0, MH - 12)):
        dw.rectangle([i, yy, i + 11, yy + 11], fill=art.KRAMA if (i // 12 + j) % 2 == 0 else art.WHITE)
for i in range(0, MH, 12):
    for j, xx in enumerate((0, MW - 12)):
        dw.rectangle([xx, i, xx + 11, i + 11], fill=art.KRAMA if (i // 12 + j) % 2 == 0 else art.WHITE)
map_rects = {}
for z in ZONES:
    bg, fg = renders[z.id]
    bg = bg.resize((z.cols * T, z.rows * T), Image.BOX); fg = fg.resize((z.cols * T, z.rows * T), Image.BOX)   # the map picture stays 16px/tile
    comp = bg.copy()
    for (x, y), k in z.markers.items():
        s = obj_sprites[MARKER_SPRITE[k]]
        comp.alpha_composite(s, (x * T + T // 2 - s.width // 2, y * T + T - s.height))
    comp.alpha_composite(fg)
    w, h = int(comp.width * SC), int(comp.height * SC)
    small = comp.resize((w, h), Image.BOX)
    x0, y0 = LAYOUT[z.id]
    dw.rectangle([x0 - 4, y0 - 4, x0 + w + 3, y0 + h + 3], fill=(120, 84, 50))
    wm.alpha_composite(small, (x0, y0))
    map_rects[z.id] = (x0, MH - (y0 + h), w, h)
def link(a, b):
    ax, ay, aw, ah = map_rects[a]; bx, by, bw, bh = map_rects[b]
    p1 = (ax + aw / 2, MH - (ay + ah / 2)); p2 = (bx + bw / 2, MH - (by + bh / 2))
    n = int(math.dist(p1, p2) / 10)
    for i in range(n):
        if i % 2 == 0:
            t0, t1 = i / n, (i + 1) / n
            dw.line([p1[0] + (p2[0] - p1[0]) * t0, p1[1] + (p2[1] - p1[1]) * t0,
                     p1[0] + (p2[0] - p1[0]) * t1, p1[1] + (p2[1] - p1[1]) * t1], fill=(150, 104, 60), width=3)
wm2 = Image.new("RGBA", (MW, MH)); wm2.alpha_composite(wm)
dw = ImageDraw.Draw(wm)
for a, b in [("farm", "village"), ("village", "river"), ("village", "wat"), ("farm", "forest"), ("river", "kep"),
             ("forest", "ruins"), ("village", "town")]: link(a, b)
for z in ZONES:   # redraw zone images over the dotted lines
    x0, y0b, w, h = map_rects[z.id]; y0 = MH - y0b - h
    wm.alpha_composite(wm2.crop((x0 - 4, y0 - 4, x0 + w + 4, y0 + h + 4)), (x0 - 4, y0 - 4))
# compass
cx, cy = 880, 470
dw.polygon([(cx, cy - 30), (cx + 7, cy), (cx, cy + 30), (cx - 7, cy)], fill=(120, 84, 50))
dw.polygon([(cx, cy - 30), (cx + 7, cy), (cx - 7, cy)], fill=art.KRAMA)
wm.save(P("assets", "ui", "worldmap.png"))
# fixed: make sure the dotted path drawing above did not leave the map without zones
wm.save(P("assets", "ui", "worldmap.png"))


# ====================================================================== zones.lua
def lua_str(s): return '"' + s.replace('"', '\\"') + '"'
L = ["-- GENERATED by tools/build_world.py. Exits, interaction points and map rectangles per zone.",
     "-- Tile coordinates: 0-based, origin bottom-left (tx = floor(x / 16), ty = floor(y / 16)).",
     "local M = {}", "M.order = { " + ", ".join(lua_str(z.id) for z in ZONES) + " }",
     "-- objects-layer marker tiles: value v from tilemap.get_tile -> math.floor(v / 2) -> object type",
     "M.markers = { " + ", ".join(f"[{4 + i}] = {lua_str(m)}" for i, m in enumerate(MARKERS)) + " }",
     "M.list = {"]
for z in ZONES:
    fy = lambda gy: z.rows - 1 - gy
    L.append(f"\t{z.id} = {{")
    L.append(f"\t\tname = {lua_str(z.name)}, sub = {lua_str(z.khmer)}, desc = {lua_str(z.desc)},")
    L.append(f'\t\tcols = {z.cols}, rows = {z.rows}, go = "/zone_{z.id}",')
    L.append(f"\t\tspawn = {{ {z.spawn[0]}, {fy(z.spawn[1])} }},")
    L.append(f"\t\told = {{ {z.old[0]}, {z.old[1]} }},")
    L.append("\t\twalkers = { " + ", ".join(lua_str(w) for w in z.walkers) + " },")
    mx, my, mw, mh = map_rects[z.id]
    L.append(f"\t\tmap = {{ x = {mx}, y = {my}, w = {mw}, h = {mh} }},")
    L.append("\t\tinteract = {")
    for (x, y), k in sorted(z.interact.items()):
        L.append(f'\t\t\t["{x},{fy(y)}"] = {lua_str(k)},')
    L.append("\t\t},")
    L.append("\t\tnpcs = {")
    for (x, y), k in sorted(z.npcs.items()):
        L.append(f'\t\t\t{{ id = {lua_str(k)}, x = {x}, y = {fy(y)} }},')
    L.append("\t\t},")
    L.append("\t\texits = {")
    for (x, y, w, h, to, sp) in z.exits:
        dest = next(q for q in ZONES if q.id == to)
        L.append(f"\t\t\t{{ x = {x}, y = {z.rows - y - h}, w = {w}, h = {h}, to = {lua_str(to)}, spawn = {{ {sp[0]}, {dest.rows - 1 - sp[1]} }} }},")
    L.append("\t\t},")
    L.append("\t},")
L.append("}")
L.append("M.MAP_W, M.MAP_H = %d, %d" % (MW, MH))
L.append("return M")
write("main/zones.lua", "\n".join(L) + "\n")


# ====================================================================== atlases + Defold resources
def atlas(images, anims="", folder="assets/images"):
    s = "".join(f'images {{\n  image: "/{folder}/{n}.png"\n}}\n' for n in images)
    return s + anims + "margin: 0\nextrude_borders: 2\ninner_padding: 0\n"
anims = ""
for layer in PLAYER_LAYERS:
    for st in range(1, art.LAYER_STYLES[layer] + 1):
        for d in ("down", "up", "side"):
            anims += f'animations {{\n  id: "{layer}_{st}_walk_{d}"\n'
            for f in (1, 0, 3, 2):
                anims += f'  images {{\n    image: "/assets/images/{layer}_{st}_{d}_{f}.png"\n  }}\n'
            anims += '  playback: PLAYBACK_LOOP_FORWARD\n  fps: 8\n  flip_horizontal: 0\n  flip_vertical: 0\n}\n'
for aid, frames, fps in (("bobber", ("bobber_0", "bobber_1"), 3), ("bobber_bite", ("bobber_bite_0", "bobber_bite_1"), 8)):
    anims += f'animations {{\n  id: "{aid}"\n'
    for f in frames:
        anims += f'  images {{\n    image: "/assets/images/{f}.png"\n  }}\n'
    anims += f'  playback: PLAYBACK_LOOP_FORWARD\n  fps: {fps}\n  flip_horizontal: 0\n  flip_vertical: 0\n}}\n'
for skin in art.ANIMAL_SKINS:   # <skin>_walk (birds: bird_walk = hop, bird_fly)
    groups = [("walk", (1, 2), 5 if skin.startswith("rabbit") else 6)]
    if skin == "bird": groups = [("walk", (0, 1), 5), ("fly", (2, 3), 12)]
    for name, frames, fps in groups:
        anims += f'animations {{\n  id: "{skin}_{name}"\n'
        for f in frames:
            anims += f'  images {{\n    image: "/assets/images/{skin}_{f}.png"\n  }}\n'
        anims += f'  playback: PLAYBACK_LOOP_FORWARD\n  fps: {fps}\n  flip_horizontal: 0\n  flip_vertical: 0\n}}\n'
for nid in art.WANDERERS:   # v0.10 villagers: npc_<id>_walk_<dir>
    for d in ("down", "up", "side"):
        anims += f'animations {{\n  id: "npc_{nid}_walk_{d}"\n'
        for f in (1, 0, 3, 2):
            anims += f'  images {{\n    image: "/assets/images/npc_{nid}_{d}_{f}.png"\n  }}\n'
        anims += '  playback: PLAYBACK_LOOP_FORWARD\n  fps: 7\n  flip_horizontal: 0\n  flip_vertical: 0\n}\n'
write("main/game.atlas", atlas(sorted(sprites), anims))
write("main/ui.atlas", atlas(sorted(ui), folder="assets/ui"))
write("main/worldmap.atlas", atlas(["worldmap"], folder="assets/ui"))

def sprite_go(anim, atlas_path, y=0.0, cid="sprite", z=0.0):
    data = (f'default_animation: \\"{anim}\\"\\n"\n  "material: \\"/builtins/materials/sprite.material\\"\\n"\n'
            f'  "textures {{\\n"\n  "  sampler: \\"texture_sampler\\"\\n"\n  "  texture: \\"{atlas_path}\\"\\n"\n  "}}\\n"\n  ""')
    return (f'embedded_components {{\n  id: "{cid}"\n  type: "sprite"\n  data: "{data}\n'
            f'  position {{\n    x: 0.0\n    y: {y}\n    z: {z:.6f}\n  }}\n'
            f'  scale {{\n    x: 0.5\n    y: 0.5\n    z: 1.0\n  }}\n}}\n')

write("main/player.go", "".join(sprite_go(f"{l}_1_down_0", "/main/game.atlas", 10.0, l, i * 0.000001)
                                for i, l in enumerate(PLAYER_LAYERS)))
write("main/plot.go", sprite_go("soil", "/main/game.atlas"))
write("main/crop.go", sprite_go("crop_seed", "/main/game.atlas"))
write("main/obj.go", sprite_go("obj_weeds", "/main/game.atlas"))
write("main/cursor.go", sprite_go("cursor", "/main/game.atlas"))
write("main/bobber.go", sprite_go("bobber", "/main/game.atlas"))
write("main/npc.go", sprite_go("npc_grandpa_down", "/main/game.atlas", 10.0) + sprite_go("mark_quest", "/main/game.atlas", 34.0, "marker", 0.01))
write("main/animal.go", sprite_go("dog_brown_0", "/main/game.atlas", 8.0))
write("main/animal.factory", 'prototype: "/main/animal.go"\nload_dynamically: false\n')
write("main/selector.go", sprite_go("select_arrow", "/main/game.atlas"))
write("main/heart.go", sprite_go("heart", "/main/game.atlas"))
write("main/npc.factory", 'prototype: "/main/npc.go"\nload_dynamically: false\n')
write("main/plot.factory", 'prototype: "/main/plot.go"\nload_dynamically: false\n')
write("main/crop.factory", 'prototype: "/main/crop.go"\nload_dynamically: false\n')
write("main/obj.factory", 'prototype: "/main/obj.go"\nload_dynamically: false\n')
write("main/camera.go", '''embedded_components {
  id: "camera"
  type: "camera"
  data: "aspect_ratio: 1.0\\n"
  "fov: 0.7854\\n"
  "near_z: -1.0\\n"
  "far_z: 1.0\\n"
  "auto_aspect_ratio: 1\\n"
  "orthographic_projection: 1\\n"
  "orthographic_zoom: 3.0\\n"
  ""
}
''')
write("main/game.go", "".join(f'components {{\n  id: "{i}"\n  component: "{c}"\n}}\n' for i, c in [
    ("game", "/main/game.script"), ("hud", "/main/hud.gui"), ("plotfactory", "/main/plot.factory"),
    ("cropfactory", "/main/crop.factory"), ("objfactory", "/main/obj.factory"), ("npcfactory", "/main/npc.factory"),
    ("animalfactory", "/main/animal.factory")]))
write("main/hud.gui", '''script: "/main/hud.gui_script"
fonts {
  name: "default"
  font: "/assets/fonts/cosy.font"
}
textures {
  name: "ui"
  texture: "/main/ui.atlas"
}
textures {
  name: "game"
  texture: "/main/game.atlas"
}
textures {
  name: "worldmap"
  texture: "/main/worldmap.atlas"
}
material: "/builtins/materials/gui.material"
adjust_reference: ADJUST_REFERENCE_PARENT
max_nodes: 2048
''')
def inst(i, proto, x, y, z):
    return f'instances {{\n  id: "{i}"\n  prototype: "{proto}"\n  position {{\n    x: {x}\n    y: {y}\n    z: {z}\n  }}\n}}\n'
coll = 'name: "main"\n'
for z in ZONES: coll += inst(f"zone_{z.id}", f"/main/zones/{z.id}.go", 0.0, 0.0, 0.0)
coll += inst("cursor", "/main/cursor.go", 0.0, 0.0, 0.7)
coll += inst("bobber", "/main/bobber.go", 0.0, 0.0, 0.65)
coll += inst("selector", "/main/selector.go", 0.0, 0.0, 0.8)
coll += inst("heart", "/main/heart.go", 0.0, 0.0, 0.8)
coll += inst("player", "/main/player.go", 88.0, 344.0, 0.5)
coll += inst("camera", "/main/camera.go", 320.0, 240.0, 0.0)
coll += inst("game", "/main/game.go", 0.0, 0.0, 0.0)
coll += "scale_along_z: 0\n"
write("main/main.collection", coll)

write("game.project", """[project]
title = Srok Srae
version = 0.14.1

[bootstrap]
main_collection = /main/main.collectionc

[input]
game_binding = /input/game.input_bindingc

[display]
width = 1280
height = 720
high_dpi = 0

[script]
shared_state = 1

[graphics]
default_texture_min_filter = linear
default_texture_mag_filter = linear

[collection]
max_instances = 4096

[sprite]
max_count = 4096

[tilemap]
max_count = 32
max_tile_count = 65536

[gui]
max_count = 8
""")

keys = [("KEY_W", "up"), ("KEY_UP", "up"), ("KEY_S", "down"), ("KEY_DOWN", "down"), ("KEY_A", "left"),
        ("KEY_LEFT", "left"), ("KEY_D", "right"), ("KEY_RIGHT", "right"), ("KEY_SPACE", "use"),
        ("KEY_E", "interact"), ("KEY_ENTER", "interact"), ("KEY_F", "eat"), ("KEY_ESC", "back"),
        ("KEY_I", "inventory"), ("KEY_TAB", "inventory"), ("KEY_C", "craft"), ("KEY_M", "map"),
        ("KEY_BACKSPACE", "backspace"), ("KEY_ENTER", "confirm"), ("KEY_P", "pause"), ("KEY_Q", "quests"),
        ("KEY_LSHIFT", "sprint"), ("KEY_RSHIFT", "sprint")]
keys += [(f"KEY_{i % 10}", f"hot{i}") for i in range(1, 11)]
s = "".join(f'key_trigger {{\n  input: {k}\n  action: "{a}"\n}}\n' for k, a in keys)
s += 'mouse_trigger {\n  input: MOUSE_BUTTON_LEFT\n  action: "click"\n}\n'
s += 'mouse_trigger {\n  input: MOUSE_BUTTON_RIGHT\n  action: "interact"\n}\n'
s += 'mouse_trigger {\n  input: MOUSE_WHEEL_UP\n  action: "hot_prev"\n}\n'
s += 'mouse_trigger {\n  input: MOUSE_WHEEL_DOWN\n  action: "hot_next"\n}\n'
s += 'text_trigger {\n  input: TEXT\n  action: "text"\n}\n'
write("input/game.input_binding", s)

print("zones:", ", ".join(f"{z.id} {z.cols}x{z.rows} ({len(z.markers)} objects)" for z in ZONES))
print("tiles in tileset:", len(tiles), "| sprites:", len(sprites), "| ui images:", len(ui))
