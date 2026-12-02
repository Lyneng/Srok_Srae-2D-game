"""v10b: village buildings, Angkor ruins, beach props, the sugar palm and the Cambodian flag.
Every building draws onto local canvases (bg / fg) with a margin, then is alpha-composited into the
zone layers, so shadows blend and roofs may overhang the box a little."""
from art import *
import art as _A

M = 16   # canvas margin around each building box


# ------------------------------------------------------------------ drawing plumbing
class _Dr:
    """ImageDraw proxy that shifts every coordinate by (ox, oy)."""
    def __init__(s, im, ox, oy):
        s.d = ImageDraw.Draw(im); s.ox = ox; s.oy = oy

    def _t(s, xy):
        if isinstance(xy[0], (tuple, list)): return [(p[0] + s.ox, p[1] + s.oy) for p in xy]
        return [v + (s.ox if i % 2 == 0 else s.oy) for i, v in enumerate(xy)]

    def __getattr__(s, name):
        fn = getattr(s.d, name)
        def w(xy, *a, **k): return fn(s._t(xy), *a, **k)
        return w


class _L:
    """A local layer: image + shifted draw, origin = building box top-left."""
    def __init__(s, w, h):
        s.im = Image.new("RGBA", (w + 2 * M, h + 2 * M), (0, 0, 0, 0))
        s.d = _Dr(s.im, M, M)


def _canvas(wt, ht):
    b, f = _L(wt * T, ht * T), _L(wt * T, ht * T)
    return b, f, b.d, f.d


def _paste(dst, src, x, y):
    sx0, sy0 = max(0, -x), max(0, -y)
    ex, ey = min(src.width, dst.width - x), min(src.height, dst.height - y)
    if ex <= sx0 or ey <= sy0: return
    dst.alpha_composite(src.crop((sx0, sy0, ex, ey)), (x + sx0, y + sy0))


def _commit(bg, fg, x0, y0, b, f):
    _paste(bg, b.im, x0 - M, y0 - M)
    _paste(fg, f.im, x0 - M, y0 - M)


def _split(b, f, cut):
    """Move everything drawn on b above local row `cut` onto f (for statues / trees)."""
    w = b.im.width
    top = b.im.crop((0, 0, w, cut + M))
    f.im.alpha_composite(top, (0, 0))
    b.im.paste((0, 0, 0, 0), (0, 0, w, cut + M))


def _tex_poly(L, pts, painter, outline=OUT):
    """Fill polygon pts (local coords) with a texture painter(d, w, h, seed)."""
    pts = [(p[0] + M, p[1] + M) for p in pts]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    bx0, by0, bx1, by1 = int(min(xs)), int(min(ys)), int(max(xs)) + 1, int(max(ys)) + 1
    tmp = Image.new("RGBA", (bx1 - bx0 + 1, by1 - by0 + 1), (0, 0, 0, 0))
    painter(ImageDraw.Draw(tmp), tmp.width, tmp.height, (bx0, by0))
    m = Image.new("L", tmp.size, 0)
    ImageDraw.Draw(m).polygon([(x - bx0, y - by0) for x, y in pts], fill=255)
    L.im.paste(tmp, (bx0, by0), m)
    if outline: ImageDraw.Draw(L.im).polygon(pts, outline=outline)


def _tex_rect(L, x, y, w, h, painter, outline=OUT):
    _tex_poly(L, [(x, y), (x + w - 1, y), (x + w - 1, y + h - 1), (x, y + h - 1)], painter, outline)


def _shadow(d, x0, y0, x1, y1, a=110):
    d.ellipse([x0, y0, x1, y1], fill=(30, 60, 30, a))


def _sh(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c[:3])


# ------------------------------------------------------------------ palettes
PLANK = [(176, 116, 66), (146, 92, 50), (206, 150, 92), (108, 66, 36)]     # base, shade, light, dark
TEAKW = [(150, 92, 54), (118, 70, 40), (182, 124, 76), (84, 50, 30)]
THATCH = [(206, 172, 98), (170, 134, 72), (234, 208, 136), (126, 94, 50)]
PALMTH = [(176, 162, 92), (138, 126, 64), (208, 196, 124), (100, 90, 46)]
BAMBOO = [(214, 192, 118), (176, 152, 84), (238, 222, 152), (128, 108, 58)]
BAMBOO_G = [(150, 176, 84), (116, 142, 62), (186, 206, 112), (80, 104, 44)]
TIN = [(156, 166, 172), (120, 130, 138), (196, 204, 208), (86, 92, 102)]
RUST = (170, 96, 56)
SST = [(180, 168, 138), (150, 138, 112), (208, 198, 168), (112, 102, 84)]   # Angkor sandstone
SST_P = [(196, 172, 150), (164, 140, 120), (220, 200, 178), (124, 104, 90)]  # pinkish (Banteay Srei)
LAT = [(172, 98, 64), (140, 76, 50), (198, 128, 88), (102, 56, 38)]
MOSS = [(96, 140, 64), (70, 112, 50), (132, 172, 82)]
TERRA = ((196, 94, 58), (148, 64, 40), (226, 134, 88))
SILK = [(214, 42, 110), (240, 186, 46), (40, 150, 150), (128, 58, 160), (236, 112, 40), (46, 96, 186), (60, 160, 80)]
FLAG_B = (34, 62, 158); FLAG_B_D = (22, 42, 116); FLAG_R = (214, 36, 50); FLAG_R_D = (160, 24, 38)
DARK = (58, 38, 30)
INTERIOR = (86, 58, 40)


# ------------------------------------------------------------------ texture painters
def p_shingle(pal, sw=6, sh=4):
    r, rd, rl = pal
    def f(d, w, h, seed):
        d.rectangle([0, 0, w, h], fill=r)
        for i, yy in enumerate(range(0, h, sh)):
            off = 0 if i % 2 else sw // 2
            for xx in range(-sw + off, w + sw, sw):
                k = (xx * 7 + i * 13 + seed[0] + seed[1]) % 11
                c = rl if k == 0 else (_sh(r, 0.92) if k == 5 else r)
                d.rectangle([xx, yy, xx + sw - 1, yy + sh - 1], fill=c)
                d.point((xx, yy), fill=_sh(rl, 1.04))
                d.line([xx, yy + sh - 1, xx + sw - 1, yy + sh - 1], fill=rd)
                d.line([xx + sw - 1, yy, xx + sw - 1, yy + sh - 1], fill=rd)
    return f


def p_tile(pal):
    """round clay tiles (vertical rows of half-pipes)"""
    r, rd, rl = pal
    def f(d, w, h, seed):
        d.rectangle([0, 0, w, h], fill=r)
        for xx in range(0, w, 4):
            d.line([xx, 0, xx, h], fill=rd)
            d.line([xx + 1, 0, xx + 1, h], fill=rl)
        for i, yy in enumerate(range(2, h, 5)):
            d.line([0, yy, w, yy], fill=rd)
            for xx in range(0, w, 4): d.point((xx + 1, yy + 1), fill=rl)
    return f


def p_thatch(pal, row=5):
    base, dark, light, deep = pal
    def f(d, w, h, seed):
        r = rng("thatch", seed, w, h)
        d.rectangle([0, 0, w, h], fill=base)
        for yy in range(0, h + row, row):
            for xx in range(w):
                k = r.random()
                if k < 0.30: d.line([xx, yy + 1, xx, yy + 1 + r.randrange(1, 3)], fill=light)
                elif k < 0.48: d.line([xx, yy + 2, xx, yy + row - 1], fill=dark)
            for xx in range(w):           # jagged fringe of the row above
                d.line([xx, yy - 1, xx, yy - 1 + (r.random() < 0.5)], fill=dark if r.random() < 0.7 else deep)
    return f


def p_tin(pal):
    base, dark, light, deep = pal
    def f(d, w, h, seed):
        r = rng("tin", seed, w, h)
        d.rectangle([0, 0, w, h], fill=base)
        for xx in range(0, w, 4):
            d.line([xx, 0, xx, h], fill=light); d.line([xx + 2, 0, xx + 2, h], fill=dark)
        for yy in range(9, h, 10): d.line([0, yy, w, yy], fill=deep)
        for _ in range(w * h // 90):
            x, y = r.randrange(w), r.randrange(h)
            d.rectangle([x, y, x + r.randrange(1, 3), y + r.randrange(2, 5)], fill=RUST)
            d.point((x, y), fill=_sh(RUST, 1.2))
    return f


def p_planks(pal, step=4, vertical=True):
    base, sh, li, dk = pal
    def f(d, w, h, seed):
        r = rng("plank", seed, w, h)
        d.rectangle([0, 0, w, h], fill=base)
        rng_len = w if vertical else h
        for i, p in enumerate(range(0, rng_len, step)):
            if vertical:
                if r.random() < 0.3: d.rectangle([p, 0, p + step - 1, h], fill=_sh(base, 0.95))
                d.line([p, 0, p, h], fill=sh); d.line([p + 1, 0, p + 1, h], fill=li if i % 3 == 0 else base)
                if r.random() < 0.4:
                    y = r.randrange(2, max(3, h - 2)); d.point((p + 2, y), fill=dk)
            else:
                d.line([0, p, w, p], fill=sh); d.line([0, p + 1, w, p + 1], fill=li if i % 2 == 0 else base)
                if r.random() < 0.5:
                    x = r.randrange(2, max(3, w - 2)); d.point((x, p + 2), fill=dk)
    return f


def p_weave(pal):
    base, dark, light, deep = pal
    def f(d, w, h, seed):
        d.rectangle([0, 0, w, h], fill=base)
        for y in range(h):
            for x in range(w):
                if ((x // 3) + (y // 3)) % 2 == 0:
                    if y % 3 == 0: d.point((x, y), fill=light)
                    elif y % 3 == 2: d.point((x, y), fill=dark)
                else:
                    if x % 3 == 0: d.point((x, y), fill=light)
                    elif x % 3 == 2: d.point((x, y), fill=dark)
    return f


def p_blocks(pal, bw=10, bh=6, moss=0.0, seed_k=0):
    base, sh, li, dk = pal
    def f(d, w, h, seed):
        r = rng("blocks", seed, w, h, seed_k)
        d.rectangle([0, 0, w, h], fill=base)
        for i, yy in enumerate(range(0, h, bh)):
            off = (i % 2) * (bw // 2)
            for xx in range(-off, w, bw):
                c = base if r.random() < 0.6 else (_sh(base, 0.93) if r.random() < 0.5 else _sh(base, 1.05))
                d.rectangle([xx, yy, xx + bw - 1, yy + bh - 1], fill=c)
                d.line([xx, yy, xx + bw - 2, yy], fill=li)
                d.line([xx, yy + bh - 1, xx + bw - 1, yy + bh - 1], fill=dk)
                d.line([xx + bw - 1, yy, xx + bw - 1, yy + bh - 1], fill=sh)
                if r.random() < 0.25: d.point((xx + r.randrange(1, bw - 1), yy + r.randrange(1, bh - 1)), fill=sh)
                if r.random() < moss:
                    mx = xx + r.randrange(0, bw - 2)
                    d.rectangle([mx, yy, mx + r.randrange(2, 5), yy + r.randrange(1, 3)], fill=MOSS[1])
                    d.line([mx, yy, mx + 2, yy], fill=MOSS[2])
    return f


def p_laterite(d, w, h, seed):
    r = rng("lat", seed, w, h)
    p_blocks(LAT, 12, 7)(d, w, h, seed)
    for _ in range(w * h // 12):
        d.point((r.randrange(w), r.randrange(h)), fill=LAT[3] if r.random() < 0.6 else LAT[2])


# ------------------------------------------------------------------ shared building parts
def roof_trap(f, xl, xr, ye, yt, inset, pal, kind="shingle"):
    """front slope of a hipped roof: trapezoid, eave at ye, ridge at yt."""
    pts = [(xl, ye), (xl + inset, yt), (xr - inset, yt), (xr, ye)]
    painter = {"shingle": lambda: p_shingle(pal), "tile": lambda: p_tile(pal), "thatch": lambda: p_thatch(pal),
               "palm": lambda: p_thatch(pal, 4), "tin": lambda: p_tin(pal)}[kind]()
    _tex_poly(f, pts, painter)
    d = f.d
    li = pal[2]; dk = pal[1] if kind in ("shingle", "tile") else pal[3]
    d.line([xl + inset + 1, yt + 1, xr - inset - 1, yt + 1], fill=li)   # sunlit ridge
    d.line([xl + 1, ye - 1, xr - 1, ye - 1], fill=dk)                   # eave shadow
    d.line([xl + 1, ye - 1, xl + inset, yt + 1], fill=li)               # left hip catches light
    d.line([xr - 1, ye - 1, xr - inset, yt + 1], fill=dk)


def ridge_cap(d, xl, xr, y, col=OUT, cap=None):
    d.rectangle([xl, y - 2, xr, y + 1], fill=cap or _sh(col, 1), outline=OUT)


def finial_horn(d, x, y, side, col=GOLD, h=6):
    """Khmer chovea: upturned naga-horn finial curling outward from (x, y)."""
    s = -1 if side < 0 else 1
    pts = [(x, y), (x + s * 1, y - 2), (x + s * 2, y - h + 2), (x + s * 3, y - h), (x + s * 4, y - h + 1)]
    d.line(pts, fill=OUT, width=3)
    d.line(pts, fill=col, width=1)


def apex_spire(d, x, y, h=7):
    d.line([x, y, x, y - h], fill=OUT, width=3)
    d.line([x, y, x, y - h], fill=GOLD)
    d.point((x, y - h - 1), fill=GOLD)


def gable(f, cx, yb, half, yp, pal, face=None, trim=GOLD, rays=True):
    """Front gable: decorated wooden face with sunburst, roof-coloured bargeboards, gold finials."""
    d = f.d
    face = face or TEAKW
    r, rd, rl = pal
    # bargeboard (roof edge) strip
    d.polygon([(cx - half - 3, yb + 1), (cx, yp - 3), (cx + half + 3, yb + 1)], fill=r, outline=OUT)
    d.line([(cx - half - 1, yb), (cx, yp - 2)], fill=rl)
    d.polygon([(cx - half + 1, yb), (cx, yp + 1), (cx + half - 1, yb)], fill=face[0], outline=OUT)
    if rays:
        n = 7
        for i in range(n + 1):
            t = i / n
            ex = cx - half + 3 + t * (2 * half - 6)
            ey = yb - (1 - abs(2 * t - 1)) * (yb - yp - 4) - 1
            d.line([cx, yb - 1, ex, ey], fill=face[1] if i % 2 else face[2])
        d.pieslice([cx - 5, yb - 5, cx + 5, yb + 5], 180, 360, fill=trim, outline=OUT)
        d.point((cx, yb - 3), fill=WHITE)
    d.line([(cx - half + 2, yb - 1), (cx, yp + 2)], fill=trim)
    d.line([(cx + half - 2, yb - 1), (cx, yp + 2)], fill=_sh(trim, 0.78))
    finial_horn(d, cx - half - 3, yb + 1, -1, trim)
    finial_horn(d, cx + half + 3, yb + 1, 1, trim)
    apex_spire(d, cx, yp - 3)


def window(d, x, y, w=10, h=10, shutter=TEAKW, frame=PLANK, open_=True, lit=False):
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=(250, 214, 120) if lit else DARK, outline=OUT)
    if not lit:
        d.line([x + 1, y + 1, x + w - 2, y + 1], fill=(40, 26, 20))
        d.line([x + w // 2, y + 1, x + w // 2, y + h - 2], fill=frame[1])
    else:
        d.line([x + w // 2, y + 1, x + w // 2, y + h - 2], fill=frame[3])
    if open_:
        for sx in (x - 4, x + w):
            d.rectangle([sx, y, sx + 3, y + h - 1], fill=shutter[0], outline=OUT)
            for yy in range(y + 2, y + h - 1, 2): d.line([sx + 1, yy, sx + 2, yy], fill=shutter[1])
            d.point((sx + 1, y + 1), fill=shutter[2])
    d.rectangle([x - 1, y + h - 1, x + w, y + h], fill=frame[2], outline=OUT)


def post(d, x, y0, y1, w=4, pal=TEAKW, foot=True):
    d.rectangle([x, y0, x + w - 1, y1], fill=pal[0], outline=OUT)
    d.line([x + 1, y0 + 1, x + 1, y1 - 1], fill=pal[2])
    if w > 3: d.line([x + w - 2, y0 + 1, x + w - 2, y1 - 1], fill=pal[1])
    if foot:
        d.rectangle([x - 1, y1 - 2, x + w, y1 + 1], fill=STONE_D, outline=OUT)
        d.line([x, y1 - 1, x + w - 1, y1 - 1], fill=STONE_L)


def bamboo_pole(d, x, y0, y1, w=3, pal=BAMBOO):
    d.rectangle([x, y0, x + w - 1, y1], fill=pal[0], outline=OUT)
    d.line([x + 1, y0 + 1, x + 1, y1 - 1], fill=pal[2])
    for yy in range(y0 + 5, y1 - 1, 7):
        d.line([x, yy, x + w - 1, yy], fill=pal[3])


def jar(d, x, y, w=12, h=13, col=(150, 82, 50)):
    """peang: big glazed clay water jar"""
    li, dk = _sh(col, 1.3), _sh(col, 0.7)
    d.ellipse([x, y + 2, x + w - 1, y + h - 1], fill=col, outline=OUT)
    d.ellipse([x + 2, y + 4, x + w // 2, y + h // 2 + 1], fill=li)
    d.arc([x + 1, y + 3, x + w - 2, y + h - 2], 20, 110, fill=dk)
    d.rectangle([x + 2, y, x + w - 3, y + 3], fill=dk, outline=OUT)
    d.line([x + 3, y + 1, x + w - 4, y + 1], fill=(40, 70, 110))


def hammock(d, x0, x1, y, h=7):
    for i, c in enumerate((OUT, KRAMA, WHITE, KRAMA)):
        d.arc([x0, y - h + i, x1, y + h + i], 0, 180, fill=c, width=1)
    d.line([x0, y, x0 + 3, y + 1], fill=OUT); d.line([x1, y, x1 - 3, y + 1], fill=OUT)


def steps(d, x, y, w, n, step=5, pal=PLANK, stringers=True):
    for i in range(n):
        yy = y + i * step
        d.rectangle([x, yy, x + w - 1, yy + step - 2], fill=pal[2], outline=OUT)
        d.line([x + 1, yy + step - 2, x + w - 2, yy + step - 2], fill=pal[1])
    if stringers:
        d.rectangle([x - 3, y - 2, x - 1, y + n * step - 1], fill=pal[1], outline=OUT)
        d.rectangle([x + w, y - 2, x + w + 2, y + n * step - 1], fill=pal[3], outline=OUT)


def flowerpot(d, x, y, flower=(236, 90, 120), leaf=LEAF_SV):
    d.polygon([(x, y + 4), (x + 7, y + 4), (x + 6, y + 9), (x + 1, y + 9)], fill=TERRA[0], outline=OUT)
    d.line([x + 1, y + 5, x + 2, y + 8], fill=TERRA[2])
    crown(d, [(x + 2, y + 2, 2), (x + 5, y + 2, 2), (x + 4, y, 2)], leaf)
    for p in ((x + 2, y), (x + 5, y + 1), (x + 4, y - 2)): d.point(p, fill=flower)


def banana_bunch(d, x, y):
    d.line([x + 3, y - 3, x + 3, y], fill=OUT)
    for i, (dx, dy) in enumerate(((0, 0), (3, 1), (6, 0), (1, 4), (5, 4), (3, 7))):
        d.ellipse([x + dx - 1, y + dy, x + dx + 2, y + dy + 4], fill=(246, 210, 60), outline=OUT)
        d.point((x + dx, y + dy + 1), fill=(255, 240, 150))


def basket_of(d, x, y, w, items, seed=0, kind="round"):
    """woven basket with a heap of produce on top: items = list of (colour, light)"""
    r = rng("basket", x, y, seed)
    h = 7
    for (c, cl) in items:   # heap
        pass
    heap = []
    for i in range(int(w * 1.4)):
        hx = x + 2 + r.randrange(0, max(1, w - 4))
        hy = y - 1 - r.randrange(0, 3) + abs(hx - (x + w // 2)) // 4
        heap.append((hx, hy, items[i % len(items)]))
    for hx, hy, (c, cl) in sorted(heap, key=lambda t: t[1]):
        d.ellipse([hx - 2, hy - 2, hx + 1, hy + 1], fill=c, outline=OUT)
        d.point((hx - 1, hy - 1), fill=cl)
    d.polygon([(x, y), (x + w - 1, y), (x + w - 3, y + h), (x + 2, y + h)], fill=BAMBOO[0], outline=OUT)
    for yy in range(y + 2, y + h, 2): d.line([x + 2, yy, x + w - 3, yy], fill=BAMBOO[1])
    d.line([x + 1, y + 1, x + w - 2, y + 1], fill=BAMBOO[2])


def silk_hang(d, x, y, w, h, col, pat=None, top=True):
    """a hanging sampot/scarf with woven stripes"""
    li, dk = _sh(col, 1.25), _sh(col, 0.7)
    pat = pat or GOLD
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=col, outline=OUT)
    d.line([x + 1, y + 1, x + 1, y + h - 2], fill=li)
    d.line([x + w - 2, y + 1, x + w - 2, y + h - 2], fill=dk)
    for yy in range(y + 3, y + h - 3, 4):
        for xx in range(x + 1, x + w - 1):
            if (xx + yy) % 2 == 0: d.point((xx, yy), fill=pat)
    d.line([x + 1, y + h - 3, x + w - 2, y + h - 3], fill=pat)
    for xx in range(x + 1, x + w - 1, 2): d.point((xx, y + h), fill=col)   # fringe
    if top: d.line([x - 1, y, x + w, y], fill=WOOD_D)


# ================================================================== 1. big house (8x7)
def big_house(bg, fg, x0, y0, roof=ROOF_R):
    b, f, db, df = _canvas(8, 7)
    W = 128
    _shadow(db, 2, 98, 126, 111)
    # shade under the house
    db.rectangle([4, 74, 123, 104], fill=(40, 60, 36, 70))
    # under-house life: hammock, water jars, woodpile, a loom-ish bench
    hammock(db, 12, 32, 84, 6)
    jar(db, 98, 90, 13, 14); jar(db, 110, 93, 10, 11, (120, 92, 60))
    for i in range(3):   # firewood
        db.rectangle([36, 100 - i * 3, 47, 102 - i * 3], fill=PLANK[1] if i % 2 else PLANK[0], outline=OUT)
        db.point((36, 101 - i * 3), fill=PLANK[2])
    db.rectangle([84, 96, 95, 99], fill=PLANK[2], outline=OUT)   # low bench (kre)
    db.line([85, 100, 85, 104], fill=OUT); db.line([94, 100, 94, 104], fill=OUT)
    # stilts
    for sx in (6, 34, 90, 118):
        post(db, sx, 72, 106, 5)
    # floor beam with joist ends
    db.rectangle([0, 70, W - 1, 76], fill=TEAKW[0], outline=OUT)
    db.line([1, 71, W - 2, 71], fill=TEAKW[2])
    for jx in range(4, W - 4, 8): db.rectangle([jx, 73, jx + 2, 75], fill=TEAKW[3])
    # upper wall
    _tex_rect(b, 4, 38, 120, 34, p_planks(PLANK, 4))
    db.rectangle([5, 39, 122, 44], fill=(70, 44, 30, 120))                 # eave shadow
    db.rectangle([110, 44, 122, 70], fill=(60, 36, 24, 60))                # right side in shade
    for wx in (16, 98):
        window(db, wx, 48, 12, 12)
        db.rectangle([wx + 1, 61, wx + 10, 63], fill=TERRA[1], outline=OUT)  # flower box
        for k in range(5): db.point((wx + 2 + k * 2, 60), fill=[(240, 90, 120), (250, 220, 90)][k % 2])
    # carved band under the windows
    for xx in range(6, 122, 6):
        db.point((xx, 66), fill=GOLD_D); db.point((xx + 1, 65), fill=GOLD_D); db.point((xx + 2, 66), fill=GOLD_D)
    # door
    db.rectangle([54, 44, 73, 70], fill=(120, 50, 34), outline=OUT)
    db.line([63, 45, 63, 69], fill=(80, 32, 22)); db.line([64, 45, 64, 69], fill=(150, 70, 46))
    db.rectangle([56, 46, 61, 54], outline=GOLD_D); db.rectangle([66, 46, 71, 54], outline=GOLD_D)
    db.pieslice([54, 38, 73, 50], 180, 360, fill=GOLD, outline=OUT)
    db.point((63, 42), fill=WHITE)
    # balcony: platform + turned balusters
    db.rectangle([38, 68, 89, 74], fill=PLANK[0], outline=OUT)
    db.line([39, 69, 88, 69], fill=PLANK[2])
    for bx in range(40, 88, 4):
        if 50 <= bx <= 76: continue
        db.rectangle([bx, 60, bx + 1, 68], fill=PLANK[2]); db.point((bx + 1, 64), fill=PLANK[1])
        db.line([bx + 2, 60, bx + 2, 68], fill=OUT)
    db.rectangle([37, 58, 50, 60], fill=TEAKW[0], outline=OUT)
    db.rectangle([77, 58, 90, 60], fill=TEAKW[0], outline=OUT)
    post(db, 37, 52, 74, 3, foot=False); post(db, 88, 52, 74, 3, foot=False)
    flowerpot(db, 41, 60, (250, 220, 90)); flowerpot(db, 80, 60, (240, 90, 120))
    # stairs (front centre, foot at cols 3-4 of row 6)
    steps(db, 52, 75, 24, 7, 5)
    db.rectangle([50, 108, 77, 111], fill=STONE, outline=OUT)
    db.line([51, 109, 76, 109], fill=STONE_L)
    # ---- roof (fg)
    roof_trap(f, -6, W + 5, 44, 14, 22, roof)
    roof_trap(f, 10, W - 11, 22, 4, 12, (_sh(roof[0], 0.93), roof[1], roof[2]))  # upper tier
    df.line([22, 4, W - 23, 4], fill=GOLD)
    finial_horn(df, -6, 44, -1); finial_horn(df, W + 5, 44, 1)
    finial_horn(df, 10, 22, -1, h=5); finial_horn(df, W - 11, 22, 1, h=5)
    gable(f, 64, 46, 30, 6, roof)
    # little hanging lanterns at the eave
    for lx in (14, 112):
        df.line([lx, 44, lx, 47], fill=OUT)
        df.ellipse([lx - 2, 47, lx + 2, 52], fill=KRAMA, outline=OUT); df.point((lx - 1, 48), fill=(250, 150, 120))
    _commit(bg, fg, x0, y0, b, f)


# ================================================================== 2. small house (5x5)
def small_house(bg, fg, x0, y0, roof=ROOF_B, wall=None):
    b, f, db, df = _canvas(5, 5)
    W = 80
    pal = PLANK
    if wall:
        pal = [wall, _sh(wall, 0.8), _sh(wall, 1.15), _sh(wall, 0.55)]
    _shadow(db, 2, 70, 78, 79)
    db.rectangle([4, 66, 75, 74], fill=(40, 60, 36, 70))
    for sx in (4, 24, 52, 72):
        post(db, sx, 62, 74, 4)
    db.rectangle([1, 60, W - 2, 65], fill=TEAKW[0], outline=OUT)
    db.line([2, 61, W - 3, 61], fill=TEAKW[2])
    _tex_rect(b, 3, 30, W - 6, 31, p_planks(pal, 4))
    db.rectangle([4, 31, W - 5, 35], fill=(70, 44, 30, 110))
    db.rectangle([66, 35, W - 5, 59], fill=(60, 36, 24, 55))
    window(db, 11, 40, 10, 10, open_=True)
    window(db, 59, 40, 10, 10, open_=True)
    # door + little porch
    db.rectangle([33, 38, 46, 60], fill=(110, 56, 36), outline=OUT)
    db.line([39, 39, 39, 59], fill=(80, 38, 24)); db.line([40, 39, 40, 59], fill=(140, 76, 50))
    db.pieslice([33, 33, 46, 43], 180, 360, fill=GOLD, outline=OUT)
    hang = KRAMA
    db.rectangle([34, 39, 45, 42], fill=hang); db.line([34, 43, 45, 43], fill=OUT)    # krama curtain valance
    for xx in range(34, 46, 2): db.point((xx, 40), fill=WHITE)
    steps(db, 32, 66, 16, 3, 5)
    jar(db, 54, 66, 11, 12)
    flowerpot(db, 20, 67, (240, 120, 160))
    # ---- roof (fg): layered gable roof, skirt roofs to either side
    roof_trap(f, -4, W + 3, 36, 18, 10, roof)
    gable(f, 40, 34, 26, 2, roof, rays=True)
    _commit(bg, fg, x0, y0, b, f)


# ================================================================== 3. hut (4x4)
def hut(bg, fg, x0, y0):
    b, f, db, df = _canvas(4, 4)
    W = 64
    _shadow(db, 2, 54, 62, 63)
    db.rectangle([4, 52, 59, 58], fill=(40, 60, 36, 70))
    for sx in (5, 31, 55):
        bamboo_pole(db, sx, 48, 60, 4)
        db.rectangle([sx - 1, 59, sx + 4, 61], fill=STONE_D, outline=OUT)
    db.rectangle([2, 47, W - 3, 51], fill=BAMBOO[1], outline=OUT)
    db.line([3, 48, W - 4, 48], fill=BAMBOO[2])
    _tex_rect(b, 4, 26, W - 8, 22, p_weave(BAMBOO))
    db.rectangle([5, 27, W - 6, 30], fill=(70, 44, 30, 110))
    for px in (4, W - 8):
        bamboo_pole(db, px, 26, 47, 4)
    # door with a hanging mat rolled up
    db.rectangle([17, 30, 29, 47], fill=DARK, outline=OUT)
    db.rectangle([16, 29, 30, 32], fill=PALMTH[0], outline=OUT)
    db.line([17, 30, 29, 30], fill=PALMTH[2])
    # small window
    db.rectangle([41, 33, 50, 40], fill=DARK, outline=OUT)
    db.line([45, 34, 45, 39], fill=BAMBOO[1])
    db.line([40, 41, 51, 41], fill=BAMBOO[2])
    # ladder down to the ground
    for yy in (52, 56, 60):
        db.rectangle([18, yy, 28, yy + 1], fill=BAMBOO[2], outline=OUT)
    db.line([17, 50, 17, 63], fill=BAMBOO[3]); db.line([29, 50, 29, 63], fill=BAMBOO[3])
    # basket + clay pot by the door
    basket_of(db, 38, 55, 10, [((96, 160, 60), (150, 210, 90))])
    db.ellipse([48, 54, 56, 62], fill=(170, 92, 56), outline=OUT); db.point((50, 56), fill=(210, 140, 96))
    # ---- thatch roof (fg): steep, shaggy
    roof_trap(f, -4, W + 3, 32, 2, 18, PALMTH, "palm")
    for xx in range(-3, W + 3, 2):    # ragged eave
        if (xx * 5) % 3: df.line([xx, 32, xx, 33 + (xx * 7) % 3], fill=PALMTH[3])
    df.rectangle([12, 0, 51, 3], fill=PALMTH[1], outline=OUT)
    df.line([13, 1, 50, 1], fill=PALMTH[2])
    for xx in (14, 26, 38, 49):   # ridge tie-downs
        df.line([xx, -1, xx + 2, 4], fill=BAMBOO[3])
    _commit(bg, fg, x0, y0, b, f)


# ================================================================== shared shop front (v10, by the main build)
AWN_RW = ((212, 52, 52), (248, 240, 226))      # red / white
AWN_GW = ((60, 150, 110), (246, 236, 214))     # green / cream
AWN_BY = ((46, 110, 186), (250, 214, 90))      # blue / yellow
AWN_PK = ((214, 80, 140), (250, 236, 240))     # pink / white


def _awning(d, x0, x1, y0, y1, cols, scallop=True):
    w = 6
    for i, x in enumerate(range(x0, x1, w)):
        d.rectangle([x, y0, min(x + w - 1, x1), y1], fill=cols[i % 2])
    d.rectangle([x0, y0, x1, y1], outline=OUT)
    d.line([x0 + 1, y0 + 1, x1 - 1, y0 + 1], fill=(255, 255, 255))
    if scallop:
        for i, x in enumerate(range(x0, x1, w)):
            d.pieslice([x, y1 - 3, min(x + w - 1, x1), y1 + 3], 0, 180, fill=cols[i % 2], outline=OUT)


def _shopfront(Wt, Ht, solid_row, roof_pal=None, roof_kind="tile", awn=AWN_RW, wall=PLANK, goods=None, sign=None):
    """A building whose front opens onto a counter. Returns (b, f) local layers ready to commit."""
    b, f, db, df = _canvas(Wt, Ht)
    W, H = Wt * T, Ht * T
    top = solid_row * T                  # front wall top (first solid row)
    _shadow(db, 2, H - 10, W - 2, H - 1)
    # back wall (inside, shaded) and side posts
    _tex_rect(b, 3, top - 10, W - 6, H - top + 4, p_planks(wall, 4))
    db.rectangle([4, top - 9, W - 5, top + 2], fill=(50, 30, 20, 120))
    for px in (2, W - 7):
        post(db, px, top - 12, H - 4, 5)
    # counter along the front
    cy = H - 13
    db.rectangle([6, cy, W - 7, H - 4], fill=TEAKW[0], outline=OUT)
    db.line([7, cy + 1, W - 8, cy + 1], fill=TEAKW[2])
    db.rectangle([6, cy - 2, W - 7, cy], fill=PLANK[2], outline=OUT)
    for xx in range(12, W - 10, 12): db.line([xx, cy + 3, xx, H - 6], fill=TEAKW[1])
    if goods: goods(db, W, H, top, cy)
    # roof + awning on fg
    if roof_pal:
        roof_trap(f, -4, W + 3, top - 10, max(0, top - 30), 10, roof_pal, roof_kind)
    _awning(df, 0, W - 1, top - 12, top - 4, awn)
    if sign:
        sx = W // 2 - 10
        df.rectangle([sx, top - 30, sx + 20, top - 21], fill=sign, outline=OUT)
        df.line([sx + 2, top - 26, sx + 18, top - 26], fill=_sh(sign, 1.4))
    return b, f


def _goods_veg(db, W, H, top, cy):
    kinds = [((222, 60, 50), (250, 140, 120)), ((240, 200, 60), (255, 236, 150)), ((80, 160, 60), (150, 210, 100)),
             ((150, 70, 160), (200, 130, 210)), ((240, 140, 40), (255, 200, 120))]
    n = (W - 16) // 14
    for i in range(n):
        basket_of(db, 9 + i * 14, cy - 6, 12, [kinds[i % len(kinds)]], seed=i)
    banana_bunch(db, 10, top - 2); banana_bunch(db, W - 20, top)
    # hand scale
    db.line([W // 2, top - 2, W // 2, top + 6], fill=OUT)
    db.line([W // 2 - 6, top + 6, W // 2 + 6, top + 6], fill=OUT)
    for sx in (W // 2 - 6, W // 2 + 6): db.chord([sx - 3, top + 6, sx + 3, top + 11], 0, 180, fill=GOLD_D, outline=OUT)


def market_stall(bg, fg, x0, y0):
    b, f = _shopfront(5, 4, 2, TIN, "tin", AWN_GW, BAMBOO, _goods_veg)
    _commit(bg, fg, x0, y0, b, f)


def _goods_food(db, W, H, top, cy):
    # big noodle pot with steam, a charcoal grill with skewers, bowls
    db.rectangle([10, cy - 12, 26, cy - 1], fill=(170, 170, 176), outline=OUT)
    db.line([11, cy - 11, 25, cy - 11], fill=(220, 220, 226))
    for i, sx in enumerate((13, 18, 23)): db.line([sx, cy - 16 - i % 2, sx + 1, cy - 20], fill=(240, 240, 240, 150))
    db.rectangle([W - 34, cy - 6, W - 12, cy - 1], fill=(60, 50, 50), outline=OUT)
    for gx in range(W - 32, W - 13, 4):
        db.line([gx, cy - 10, gx + 1, cy - 5], fill=WOOD_D); db.ellipse([gx - 1, cy - 9, gx + 2, cy - 6], fill=(180, 80, 40))
    for bx in (32, 42, 52):
        if bx < W - 36: db.chord([bx, cy - 6, bx + 8, cy], 0, 180, fill=WHITE, outline=OUT); db.line([bx + 2, cy - 4, bx + 6, cy - 4], fill=(240, 200, 120))
    # menu board on the back wall
    db.rectangle([W // 2 - 10, top - 4, W // 2 + 10, top + 8], fill=(40, 60, 40), outline=OUT)
    for yy in (top - 1, top + 2, top + 5): db.line([W // 2 - 7, yy, W // 2 + 5, yy], fill=(220, 220, 200))


def _stools(db, W, H, n=2, col=(214, 52, 52)):
    """little plastic stools + low table in front, drawn just below the counter (on the walkable row above? no: at sides)"""
    for i in range(n):
        x = 4 + i * (W - 16)
        db.ellipse([x, H - 4, x + 7, H + 1], fill=col, outline=OUT)


def food_shop(bg, fg, x0, y0):
    b, f = _shopfront(6, 5, 2, ROOF_R, "tile", AWN_RW, PLANK, _goods_food, sign=(214, 52, 52))
    _commit(bg, fg, x0, y0, b, f)


def _goods_cafe(db, W, H, top, cy):
    for i, (c, cl) in enumerate((((130, 80, 40), (170, 120, 70)), ((240, 200, 120), (255, 230, 170)), ((120, 200, 90), (170, 230, 130)), ((250, 160, 60), (255, 210, 130)))):
        jx = 10 + i * 12
        db.rectangle([jx, cy - 11, jx + 8, cy - 1], fill=(220, 236, 240), outline=OUT)
        db.rectangle([jx + 1, cy - 7, jx + 7, cy - 2], fill=c); db.point((jx + 2, cy - 6), fill=cl)
        db.rectangle([jx + 2, cy - 13, jx + 6, cy - 11], fill=WOOD, outline=OUT)
    # iced coffee glasses + sugarcane press
    for gx in (W - 30, W - 22):
        db.rectangle([gx, cy - 8, gx + 5, cy - 1], fill=(150, 96, 52), outline=OUT); db.line([gx + 1, cy - 7, gx + 4, cy - 7], fill=(240, 230, 210))
        db.line([gx + 4, cy - 12, gx + 3, cy - 7], fill=(220, 60, 60))
    for sx in range(W - 14, W - 9, 2): db.line([sx, top - 4, sx, cy - 2], fill=(150, 190, 80))
    # hanging plants
    for hx in (12, W - 16):
        db.line([hx + 3, top - 10, hx + 3, top - 4], fill=OUT)
        crown(db, [(hx + 3, top - 1, 4), (hx, top + 1, 3), (hx + 6, top + 1, 3)])


def cafe(bg, fg, x0, y0):
    b, f = _shopfront(6, 5, 2, ROOF_B, "shingle", AWN_BY, TEAKW, _goods_cafe, sign=(46, 110, 186))
    _commit(bg, fg, x0, y0, b, f)


def _goods_silk(db, W, H, top, cy):
    for i, x in enumerate(range(8, W - 14, 11)):
        silk_hang(db, x, top - 6, 8, 18, SILK[i % len(SILK)], SILK[(i + 3) % len(SILK)])
    for i in range(3):   # bolts of fabric on the counter
        c = SILK[(i * 2) % len(SILK)]
        db.ellipse([12 + i * 14, cy - 7, 24 + i * 14, cy - 1], fill=c, outline=OUT); db.line([14 + i * 14, cy - 5, 22 + i * 14, cy - 5], fill=_sh(c, 1.3))
    # mannequin in a silk dress
    mx = W - 16
    db.ellipse([mx - 3, top - 2, mx + 3, top + 4], fill=(230, 210, 180), outline=OUT)
    db.polygon([(mx - 5, top + 5), (mx + 5, top + 5), (mx + 7, cy - 1), (mx - 7, cy - 1)], fill=SILK[3], outline=OUT)
    for yy in range(top + 8, cy - 2, 3): db.line([mx - 5, yy, mx + 5, yy], fill=GOLD)


def clothes_shop(bg, fg, x0, y0):
    b, f = _shopfront(7, 6, 2, ROOF_R, "shingle", AWN_PK, PLANK, _goods_silk, sign=SILK[0])
    gable(f, 7 * T // 2, 2 * T - 30, 24, 2, ROOF_R)
    _commit(bg, fg, x0, y0, b, f)


def _goods_gold(db, W, H, top, cy):
    db.rectangle([8, cy - 10, W - 9, cy - 1], fill=(200, 230, 240), outline=OUT)   # glass case
    db.line([9, cy - 9, W - 10, cy - 9], fill=WHITE)
    for gx in range(11, W - 12, 5):
        db.ellipse([gx, cy - 6, gx + 3, cy - 3], outline=GOLD); db.point((gx + 1, cy - 6), fill=(255, 240, 160))
    db.line([W // 2, top - 4, W // 2, top + 4], fill=OUT)
    db.line([W // 2 - 5, top + 4, W // 2 + 5, top + 4], fill=GOLD_D)


def goldsmith_stall(bg, fg, x0, y0):
    b, f = _shopfront(4, 3, 1, None, "tile", ((150, 30, 34), GOLD), TEAKW, _goods_gold)
    _commit(bg, fg, x0, y0, b, f)


def _goods_sea(db, W, H, top, cy):
    for i in range(2):
        basket_of(db, 8 + i * 16, cy - 6, 13, [((220, 90, 50), (250, 150, 110))], seed=i + 7)
    for sx in range(W - 26, W - 10, 4):
        db.line([sx, cy - 10, sx + 1, cy - 2], fill=WOOD_D); db.ellipse([sx - 1, cy - 9, sx + 3, cy - 5], fill=(240, 220, 200), outline=OUT)


def seafood_stall(bg, fg, x0, y0):
    b, f = _shopfront(4, 3, 1, PALMTH, "palm", AWN_BY, BAMBOO, _goods_sea)
    _commit(bg, fg, x0, y0, b, f)


# ------------------------------------------------------------------ farm buildings
def cow_house(bg, fg, x0, y0):
    b, f, db, df = _canvas(6, 5)
    W, H = 96, 80
    _shadow(db, 2, 70, 94, 79)
    db.rectangle([4, 34, W - 5, 72], fill=(120, 84, 50), outline=OUT)            # dim interior
    _tex_rect(b, 4, 30, W - 8, 16, p_planks(PLANK, 5))                           # back wall
    for i in range(3):                                                           # hay heaps inside
        hx = 8 + i * 28
        db.pieslice([hx, 46, hx + 26, 72], 180, 360, fill=THATCH[0], outline=OUT)
        for xx in range(hx + 3, hx + 24, 3): db.line([xx, 52, xx + 1, 58], fill=THATCH[2])
    for px in (2, 32, 60, W - 7):
        post(db, px, 28, H - 4, 5)
    # long feed trough along the front
    db.rectangle([20, H - 14, W - 21, H - 5], fill=PLANK[1], outline=OUT)
    db.rectangle([22, H - 13, W - 23, H - 10], fill=(110, 150, 60))
    for xx in range(24, W - 24, 3): db.point((xx, H - 13), fill=(170, 200, 90))
    roof_trap(f, -5, W + 4, 32, 2, 14, TIN, "tin")
    df.line([4, 33, W - 5, 33], fill=RUST)
    _commit(bg, fg, x0, y0, b, f)


def chicken_coop(bg, fg, x0, y0):
    b, f, db, df = _canvas(4, 4)
    W, H = 64, 64
    _shadow(db, 2, 54, 62, 63)
    for px in (6, 54):
        bamboo_pole(db, px, 34, 60, 4)
    _tex_rect(b, 4, 18, W - 8, 24, p_weave(BAMBOO))
    db.rectangle([24, 26, 38, 40], fill=DARK, outline=OUT)                       # pop hole
    for nx in (8, 44):                                                           # nest boxes with eggs
        db.rectangle([nx, 24, nx + 11, 32], fill=THATCH[0], outline=OUT)
        db.ellipse([nx + 3, 26, nx + 7, 31], fill=(232, 208, 170), outline=OUT)
    db.polygon([(30, 41), (36, 41), (44, 58), (38, 58)], fill=PLANK[0], outline=OUT)   # ramp
    for yy in (45, 50, 55): db.line([33 + (yy - 41) // 3, yy, 38 + (yy - 41) // 3, yy], fill=PLANK[3])
    db.rectangle([14, 52, 30, 59], fill=PLANK[1], outline=OUT)                   # feeder
    db.rectangle([16, 53, 28, 55], fill=(220, 190, 110))
    roof_trap(f, -4, W + 3, 22, 0, 14, PALMTH, "palm")
    _commit(bg, fg, x0, y0, b, f)


def shophouse(bg, fg, x0, y0, wall=(230, 200, 140)):
    b, f, db, df = _canvas(6, 6)
    W, H = 96, 96
    wl, wd = _sh(wall, 1.1), _sh(wall, 0.82)
    _shadow(db, 2, 86, 94, 95)
    db.rectangle([3, 20, W - 4, H - 4], fill=wall, outline=OUT)
    db.rectangle([W - 14, 21, W - 5, H - 5], fill=wd)
    db.line([4, 21, W - 5, 21], fill=wl)
    for wx in (12, 40, 68):                                                      # upper shuttered windows
        window(db, wx + 2, 30, 10, 14, shutter=((60, 130, 120), (40, 96, 90), (90, 170, 150)))
    db.rectangle([3, 50, W - 4, 54], fill=wd, outline=OUT)                       # balcony ledge
    for bx in range(6, W - 6, 4): db.line([bx, 46, bx, 50], fill=OUT)
    db.line([4, 46, W - 5, 46], fill=OUT)
    flowerpot(db, 8, 40); flowerpot(db, W - 18, 40, (250, 220, 90))
    for i, dx in enumerate((10, 38, 66)):                                        # ground floor: shop doors
        db.rectangle([dx, 60, dx + 20, H - 5], fill=(80, 60, 50) if i != 1 else (110, 70, 44), outline=OUT)
        for yy in range(62, H - 6, 3): db.line([dx + 1, yy, dx + 19, yy], fill=(100, 80, 66) if i != 1 else (140, 92, 58))
    _awning(db, 6, W - 7, 54, 60, AWN_GW if wall[0] > 200 else AWN_RW, scallop=False)
    roof_trap(f, -3, W + 2, 22, 4, 6, ROOF_R, "tile")
    _commit(bg, fg, x0, y0, b, f)


def flag_pole(bg, fg, x0, y0):
    b, f, db, df = _canvas(1, 4)
    _shadow(db, 1, 58, 14, 63)
    db.rectangle([4, 56, 11, 62], fill=STONE, outline=OUT)
    db.rectangle([6, 2, 8, 57], fill=(190, 190, 196), outline=OUT)
    df.ellipse([5, -1, 9, 3], fill=GOLD, outline=OUT)
    fl = ui_flag(1)
    f.im.alpha_composite(fl, (M + 9, M + 2))
    _split(b, f, 40)
    _commit(bg, fg, x0, y0, b, f)


# ------------------------------------------------------------------ Angkor ruins
def _sst_block(d, x, y, w, h, pal=SST, seed=0):
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=pal[0], outline=OUT)
    d.line([x + 1, y + 1, x + w - 2, y + 1], fill=pal[2])
    d.line([x + w - 2, y + 2, x + w - 2, y + h - 2], fill=pal[1])
    r = rng("sst", x, y, seed)
    for _ in range(w * h // 40):
        d.point((x + r.randrange(1, max(2, w - 1)), y + r.randrange(2, max(3, h - 1))), fill=pal[1])


def prasat_tower(bg, fg, x0, y0):
    b, f, db, df = _canvas(5, 7)
    W, H = 80, 112
    _shadow(db, 2, 100, 78, 111)
    _sst_block(db, 4, 92, 72, 16)                                                # plinth
    _sst_block(db, 12, 56, 56, 38)                                               # cella
    db.rectangle([32, 64, 47, 93], fill=DARK, outline=OUT)                       # doorway
    db.pieslice([30, 56, 49, 72], 180, 360, fill=SST[1], outline=OUT)
    for cx in (20, 58):                                                          # carved devata panels
        db.rectangle([cx - 4, 62, cx + 4, 86], fill=SST[2], outline=OUT)
        db.ellipse([cx - 2, 64, cx + 2, 68], fill=SST[1]); db.line([cx, 69, cx, 84], fill=SST[1])
    # lotus-bud tiers (fg, the player walks behind)
    tiers = [(10, 44, 60, 14), (16, 32, 48, 14), (22, 20, 36, 14), (28, 10, 24, 12), (33, 2, 14, 10)]
    for (tx, ty, tw, th) in tiers:
        _sst_block(df, tx, ty, tw, th, seed=ty)
        for kx in range(tx + 3, tx + tw - 2, 6): df.line([kx, ty + 3, kx, ty + th - 3], fill=SST[1])
    for (mx, my) in ((14, 50), (60, 47), (24, 25), (50, 36), (6, 100), (70, 96)):  # moss
        (df if my < 56 else db).ellipse([mx, my, mx + 6, my + 3], fill=MOSS[0])
    _commit(bg, fg, x0, y0, b, f)


def ruin_wall(bg, fg, x0, y0):
    b, f, db, df = _canvas(4, 2)
    _shadow(db, 1, 26, 63, 31)
    for i, (x, y, w, h) in enumerate(((2, 12, 20, 18), (22, 6, 22, 24), (44, 14, 18, 16))):
        _sst_block(db, x, y, w, h, LAT, seed=i)
        for yy in range(y + 5, y + h - 1, 6): db.line([x + 1, yy, x + w - 2, yy], fill=LAT[3])
    db.ellipse([18, 4, 30, 10], fill=MOSS[0], outline=OUT); db.ellipse([40, 12, 50, 17], fill=MOSS[2])
    for (x, y) in ((8, 30), (55, 29), (30, 30)): db.rectangle([x, y - 2, x + 5, y], fill=LAT[1], outline=OUT)
    _split(b, f, 14)
    _commit(bg, fg, x0, y0, b, f)


def stone_lion(bg, fg, x0, y0):
    b, f, db, df = _canvas(2, 2)
    _shadow(db, 2, 26, 30, 31)
    _sst_block(db, 4, 22, 24, 8)
    db.polygon([(8, 22), (8, 12), (12, 6), (22, 6), (25, 10), (24, 22)], fill=SST[0], outline=OUT)   # sitting body
    db.ellipse([9, 2, 23, 14], fill=SST[2], outline=OUT)                         # mane/head
    db.point((13, 7), fill=OUT); db.point((19, 7), fill=OUT); db.line([14, 11, 18, 11], fill=SST[3])
    for y in (4, 7, 10): db.point((10, y), fill=SST[1]); db.point((22, y), fill=SST[1])
    db.ellipse([4, 24, 10, 28], fill=MOSS[0])
    _split(b, f, 14)
    _commit(bg, fg, x0, y0, b, f)


def naga_statue(bg, fg, x0, y0):
    b, f, db, df = _canvas(3, 2)
    _shadow(db, 2, 26, 46, 31)
    _sst_block(db, 2, 20, 44, 10)
    for i, hx in enumerate((10, 17, 24, 31, 38)):                                 # fan of naga heads
        hy = 4 + abs(i - 2) * 3
        db.ellipse([hx - 4, hy, hx + 4, hy + 9], fill=SST[0] if i % 2 else SST[2], outline=OUT)
        db.point((hx - 1, hy + 4), fill=OUT); db.point((hx + 1, hy + 4), fill=OUT)
    db.polygon([(6, 20), (12, 12), (36, 12), (42, 20)], fill=SST[1], outline=OUT)
    _split(b, f, 14)
    _commit(bg, fg, x0, y0, b, f)


def strangler_tree(bg, fg, x0, y0):
    b, f, db, df = _canvas(5, 5)
    W = 80
    _shadow(db, 4, 66, 76, 79)
    for i, (x, y, w, h) in enumerate(((8, 52, 22, 18), (48, 50, 24, 20), (26, 60, 30, 14))):
        _sst_block(db, x, y, w, h, seed=i)
    root = (200, 190, 176); root_d = (150, 140, 128)
    for (ax, ay, bx2, by2) in ((40, 30, 14, 70), (40, 30, 64, 72), (40, 30, 30, 76), (40, 30, 52, 76), (40, 30, 6, 60), (40, 30, 74, 62)):
        db.line([ax, ay, bx2, by2], fill=OUT, width=6); db.line([ax, ay, bx2, by2], fill=root, width=4)
        db.line([ax - 1, ay, bx2 - 1, by2], fill=root_d)
    db.rectangle([34, 6, 46, 40], fill=root, outline=OUT); db.line([36, 8, 36, 38], fill=WHITE)
    crown(df, [(40, 10, 16), (18, 16, 12), (62, 16, 12), (28, 0, 11), (52, 0, 11)])
    _commit(bg, fg, x0, y0, b, f)


# ------------------------------------------------------------------ beach
def coconut_palm(bg, fg, x0, y0):
    b, f, db, df = _canvas(3, 5)
    _shadow(db, 6, 72, 34, 79)
    for y in range(16, 78):
        t = (78 - y) / 62
        x = 18 + int(14 * t * t)
        db.line([x, y, x + 4, y], fill=(150, 112, 72) if y % 3 else (112, 82, 52))
        db.point((x - 1, y), fill=OUT); db.point((x + 5, y), fill=OUT)
    import art_v10a as _VA
    for (ang, L, dr) in ((-175, 18, 10), (-10, 14, 9), (-145, 16, 4), (-35, 13, 4), (-95, 12, -1), (165, 16, 9), (20, 12, 8)):
        _VA._frond(df, 34, 14, ang, L, dr)
    for (x, y) in ((30, 15), (35, 16), (32, 18)): df.ellipse([x, y, x + 4, y + 4], fill=(106, 160, 60), outline=OUT)
    _split(b, f, 40)
    _commit(bg, fg, x0, y0, b, f)


def fishing_boat(bg, fg, x0, y0):
    b, f, db, df = _canvas(4, 2)
    _shadow(db, 2, 24, 62, 31)
    db.polygon([(2, 12), (62, 10), (56, 26), (8, 26)], fill=(64, 110, 160), outline=OUT)
    db.polygon([(4, 12), (60, 10), (58, 14), (6, 15)], fill=WHITE, outline=OUT)
    db.line([10, 20, 54, 19], fill=(214, 52, 52))
    db.line([30, 2, 30, 12], fill=WOOD_D)
    for i in range(4): db.line([36 + i * 4, 14, 38 + i * 4, 24], fill=(40, 70, 110))
    db.rectangle([18, 8, 26, 12], fill=(120, 96, 70), outline=OUT)            # net bundle
    _commit(bg, fg, x0, y0, b, f)


# ------------------------------------------------------------------ the sugar palm, redesigned
def obj_palm(tapped=False):
    im, d = new(48, 80)
    d.ellipse([12, 74, 36, 79], fill=(30, 70, 30, 110))
    bark = [(96, 84, 74), (70, 60, 54), (130, 116, 102), (50, 42, 38)]
    for y in range(26, 78):                                       # tall straight trunk, swollen at the base
        w = 6 + (3 if y > 70 else 0) + (1 if y > 74 else 0)
        x = 24 - w // 2
        d.line([x, y, x + w - 1, y], fill=bark[0])
        d.point((x + 1, y), fill=bark[2]); d.point((x + w - 2, y), fill=bark[1])
        d.point((x - 1, y), fill=OUT); d.point((x + w, y), fill=OUT)
        if y % 5 == 0: d.line([x, y, x + w - 1, y], fill=bark[1])   # leaf-scar rings
    for (sx, sy) in ((19, 27), (27, 28), (21, 31), (26, 32)):     # old leaf-base stubs
        d.polygon([(sx, sy), (sx + 3, sy - 4), (sx + 4, sy)], fill=bark[2], outline=OUT)
    for (ang, L) in ((110, 14), (70, 14), (95, 12)):              # dry brown leaves hanging below the crown
        a = math.radians(ang); ex, ey = 24 + math.cos(a) * L, 22 + math.sin(a) * L
        d.line([24, 22, ex, ey], fill=(120, 92, 50), width=2)
        d.polygon([(ex - 4, ey), (ex + 4, ey), (ex, ey + 6)], fill=(170, 130, 70), outline=OUT)
    fan = [(40, 96, 46), (60, 126, 52), (86, 156, 62), (126, 190, 82), (176, 220, 120)]
    leaves = []
    for i in range(14):                                           # a ball of stiff fan leaves
        a = -math.pi + i * (math.pi * 1.25 / 13) - 0.15
        leaves.append((24 + math.cos(a) * 13, 16 + math.sin(a) * 11, a))
    leaves += [(24 + math.cos(a) * 6, 13 + math.sin(a) * 5, a) for a in (-2.4, -1.6, -0.8, 0, 3.0)]
    for (lx, ly, a) in sorted(leaves, key=lambda t: t[1]):
        d.line([24, 18, lx, ly], fill=(86, 120, 60))
        r = 7
        pts = [(lx, ly)]
        for k in range(-3, 4):
            aa = a + k * 0.32
            pts.append((lx + math.cos(aa) * r, ly + math.sin(aa) * r))
        d.polygon(pts, fill=fan[2], outline=fan[0])
        for k in (-2, 0, 2):                                      # pleats
            aa = a + k * 0.32
            d.line([lx, ly, lx + math.cos(aa) * (r - 1), ly + math.sin(aa) * (r - 1)], fill=fan[1] if k else fan[3])
    d.ellipse([20, 13, 28, 20], fill=fan[1], outline=fan[0])
    d.point((22, 14), fill=fan[4]); d.point((23, 14), fill=fan[4])
    if tapped:
        for y in range(30, 76, 5): d.line([18, y, 30, y], fill=(200, 180, 110))   # bamboo ladder rungs
        d.line([18, 28, 18, 77], fill=(150, 130, 70)); d.line([30, 28, 30, 77], fill=(150, 130, 70))
        for tx in (19, 28):                                                       # sap tubes
            d.rectangle([tx, 22, tx + 2, 30], fill=(214, 192, 118), outline=OUT)
            d.point((tx + 1, 23), fill=(240, 226, 160))
    return im


_A.obj_palm = obj_palm


# ------------------------------------------------------------------ Cambodian flag (UI)
def ui_flag(frame=0):
    im, d = new(24, 16)
    base = Image.new("RGBA", (22, 14), (0, 0, 0, 0)); bd = ImageDraw.Draw(base)
    bd.rectangle([0, 0, 21, 3], fill=FLAG_B); bd.rectangle([0, 4, 21, 9], fill=FLAG_R); bd.rectangle([0, 10, 21, 13], fill=FLAG_B)
    wt = (250, 250, 250)                                                          # Angkor Wat: three towers on a base
    bd.rectangle([6, 8, 15, 9], fill=wt)
    for (tx, th) in ((7, 3), (10, 4), (13, 3)):
        bd.rectangle([tx, 8 - th, tx + 1, 8], fill=wt)
    bd.point((10, 3), fill=wt); bd.point((11, 3), fill=wt)
    bd.line([5, 9, 16, 9], fill=wt)
    bd.line([0, 0, 21, 0], fill=_sh(FLAG_B, 1.3))
    px = base.load()
    for x in range(22):                                                           # wave: shift columns vertically
        off = int(round(math.sin((x / 22) * math.tau + frame * 2.1) * 1.0))
        for y in range(14):
            c = px[x, y]
            if c[3] and 0 <= y + off + 1 < 16:
                shade = 1.0 + 0.12 * math.cos((x / 22) * math.tau + frame * 2.1)
                im.putpixel((x + 1, y + off + 1), _sh(c, shade) + (255,))
    # dark outline around the cloth
    out = im.copy(); op = out.load(); ip = im.load()
    for y in range(16):
        for x in range(24):
            if ip[x, y][3] == 0 and any(0 <= x + dx < 24 and 0 <= y + dy < 16 and ip[x + dx, y + dy][3]
                                         for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                op[x, y] = OUT + (255,)
    return out


def ui_flagpole():
    im, d = new(4, 48)
    d.rectangle([1, 3, 2, 47], fill=(196, 160, 90)); d.line([1, 3, 1, 47], fill=(236, 210, 140))
    d.ellipse([0, 0, 3, 3], fill=GOLD, outline=OUT)
    return im


BUILDINGS_V10 = {"big_house": (8, 7), "small_house": (5, 5), "hut": (4, 4), "cow_house": (6, 5), "chicken_coop": (4, 4),
                 "clothes_shop": (7, 6), "shophouse": (6, 6), "goldsmith_stall": (4, 3), "market_stall": (5, 4),
                 "seafood_stall": (4, 3), "food_shop": (6, 5), "cafe": (6, 5), "flag_pole": (1, 4),
                 "prasat_tower": (5, 7), "ruin_wall": (4, 2), "stone_lion": (2, 2), "naga_statue": (3, 2),
                 "strangler_tree": (5, 5), "coconut_palm": (3, 5), "fishing_boat": (4, 2)}
