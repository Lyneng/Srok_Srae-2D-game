"""v0.11 art pack E: Angkor Wat - moat walls, gopura gate, corner towers and scaled prasats."""
from art import *
import art as _A
from art_v10b import _canvas, _commit, _split, _shadow, _sst_block, SST, LAT, MOSS, DARK, M as _M, _paste


def _wall_blocks(db, x0, y0, w, h, seed):
    _sst_block(db, x0, y0, w, h, SST, seed=seed)
    for yy in range(y0 + 5, y0 + h - 1, 5): db.line([x0 + 1, yy, x0 + w - 2, yy], fill=SST[3])
    db.line([x0 + 1, y0 + 1, x0 + w - 2, y0 + 1], fill=SST[2])


def angkor_wall_h(bg, fg, x0, y0):      # 4x2 tiles of enclosure wall, with a little moss
    b, f, db, df = _canvas(4, 2)
    _shadow(db, 1, 27, 62, 31, 70)
    _wall_blocks(db, 0, 6, 64, 24, 1)
    for bx in (6, 22, 38, 54): db.rectangle([bx, 2, bx + 4, 8], fill=SST[0], outline=OUT)     # crenel blocks
    db.ellipse([20, 8, 30, 12], fill=MOSS[0]); db.ellipse([44, 20, 52, 24], fill=MOSS[2])
    _split(b, f, 14)
    _commit(bg, fg, x0, y0, b, f)


def angkor_wall_v(bg, fg, x0, y0):      # 1x2 tiles, side walls and naga balustrades
    b, f, db, df = _canvas(1, 2)
    _wall_blocks(db, 3, 0, 10, 31, 2)
    db.rectangle([2, 0, 13, 3], fill=SST[2], outline=OUT)
    db.ellipse([4, 14, 9, 18], fill=MOSS[0])
    _commit(bg, fg, x0, y0, b, f)


def corner_tower(bg, fg, x0, y0):       # 3x4 tiles, a squat 3-tier prasat
    b, f, db, df = _canvas(3, 4)
    _shadow(db, 2, 54, 46, 63)
    _sst_block(db, 2, 48, 44, 14)
    _sst_block(db, 7, 28, 34, 22)
    db.rectangle([18, 36, 29, 49], fill=DARK, outline=OUT)
    for (tx, ty, tw, th) in ((6, 20, 36, 10), (11, 11, 26, 10), (16, 4, 16, 9), (20, 0, 8, 6)):
        _sst_block(df, tx, ty, tw, th, seed=ty)
        for kx in range(tx + 3, tx + tw - 2, 5): df.line([kx, ty + 2, kx, ty + th - 3], fill=SST[1])
    db.ellipse([10, 30, 16, 33], fill=MOSS[0])
    _commit(bg, fg, x0, y0, b, f)


def gopura(bg, fg, x0, y0):             # 6x4 tiles, the entrance gate in the south wall
    b, f, db, df = _canvas(6, 4)
    _shadow(db, 2, 56, 94, 63)
    _sst_block(db, 0, 36, 96, 26)
    db.rectangle([34, 30, 61, 62], fill=DARK, outline=OUT)
    db.pieslice([32, 22, 63, 44], 180, 360, fill=SST[1], outline=OUT)
    db.rectangle([40, 40, 55, 62], fill=(20, 14, 12))
    for cx in (12, 80): _sst_block(db, cx - 6, 26, 12, 30, SST, seed=cx)
    for (tx, ty, tw, th) in ((22, 14, 52, 12), (30, 6, 36, 10), (38, 0, 20, 8)):
        _sst_block(df, tx, ty, tw, th, seed=ty)
        for kx in range(tx + 3, tx + tw - 2, 6): df.line([kx, ty + 2, kx, ty + th - 3], fill=SST[1])
    for tx in (4, 72): _sst_block(df, tx, 22, 20, 14, SST, seed=tx)
    _commit(bg, fg, x0, y0, b, f)


def scaled(fn, wt, ht, w2, h2):
    """Render a building fn drawn on a (wt x ht)-tile footprint, then shrink it to (w2 x h2) tiles."""
    def art_fn(bg, fg, x0, y0):
        W, H = wt * T, ht * T
        tb = Image.new("RGBA", (W + 2 * _M, H + 2 * _M)); tf = Image.new("RGBA", (W + 2 * _M, H + 2 * _M))
        fn(tb, tf, _M, _M)
        sz = (int(tb.width * w2 / wt), int(tb.height * h2 / ht))
        tb, tf = tb.resize(sz, Image.NEAREST), tf.resize(sz, Image.NEAREST)
        ox = int(_M * w2 / wt)
        _paste(bg, tb, x0 - ox, y0 - int(_M * h2 / ht)); _paste(fg, tf, x0 - ox, y0 - int(_M * h2 / ht))
    return art_fn


angkor_main = scaled(_A.prasat_tower, 5, 7, 6, 8)
small_prasat = scaled(_A.prasat_tower, 5, 7, 4, 5)
