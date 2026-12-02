"""Builds "Srok Pixel", the game's cosy pixel font, as a TrueType file Defold can load.

Each glyph is a crisp 1-bit bitmap (rendered from Bitter Bold at 13 px, an OFL font, then cleaned up), and every
lit pixel becomes a little square in the outline. Advances are whole pixels (glyph width + 1), so spacing is even.
1 font pixel = 100 font units and the em is 16 pixels, so a Defold font size of 32 draws each pixel as 2x2.

Run by tools/build_world.py, or on its own: python3 tools/font.py
Writes assets/fonts/srok_pixel.ttf, assets/fonts/cosy.font and assets/fonts/OFL.txt.
"""
import os
from PIL import Image, ImageDraw, ImageFont
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(ROOT, "assets", "fonts")
SRC = "/usr/share/fonts/truetype/google-fonts/ofl/bitter/Bitter[wght].ttf"
PX = 100           # font units per pixel
EM = 16            # pixels per em
SIZE = 13          # source render size
CHARS = [chr(c) for c in range(32, 127)]


def _source_font():
    """Bitter at weight 700 (the file is a variable font)."""
    cache = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".bitter700.ttf")
    if not os.path.exists(cache):
        from fontTools.ttLib import TTFont
        from fontTools.varLib import instancer
        f = TTFont(SRC)
        instancer.instantiateVariableFont(f, {"wght": 700}, inplace=True)
        f.save(cache)
    return ImageFont.truetype(cache, SIZE)


# hand-tuned glyphs (rows from the cap/x-height top down to the baseline), replacing the auto-traced ones
FIX = {
    "r": ["###.##.",
          ".####..",
          ".##....",
          ".##....",
          ".##....",
          ".##....",
          "####..."],
    "1": ["..##.",
          ".###.",
          "####.",
          "..##.",
          "..##.",
          "..##.",
          "..##.",
          "..##.",
          "#####"],
}


def _apply_fix(ch, rows, asc):
    pat = FIX[ch]
    w = len(pat[0])
    blank = [[0] * w for _ in rows]
    top = asc - len(pat)
    for i, line in enumerate(pat):
        blank[top + i] = [1 if c == "#" else 0 for c in line]
    # drop the trailing empty column that only sets the advance
    while all(r[-1] == 0 for r in blank): [r.pop() for r in blank]
    return blank


def glyph_bitmaps():
    """{char: (rows of 0/1, baseline row)} with the glyph's left edge at x = 0."""
    font = _source_font()
    asc, desc = font.getmetrics()
    out = {}
    for ch in CHARS:
        im = Image.new("L", (SIZE * 2, asc + desc + 2), 0)
        d = ImageDraw.Draw(im)
        d.fontmode = "1"
        d.text((2, asc), ch, font=font, fill=255, anchor="ls")
        px = im.load()
        cols = [x for x in range(im.width) if any(px[x, y] for y in range(im.height))]
        if not cols:
            out[ch] = ([], asc)
            continue
        x0, x1 = min(cols), max(cols)
        rows = [[1 if px[x, y] > 127 else 0 for x in range(x0, x1 + 1)] for y in range(im.height)]
        if ch in FIX: rows = _apply_fix(ch, rows, asc)
        out[ch] = (rows, asc)
    return out, asc, desc


def _glyph(rows, base):
    """Squares for each run of lit pixels in a row (clockwise contours, y up)."""
    pen = TTGlyphPen(None)
    for r, row in enumerate(rows):
        y_top = (base - r) * PX
        y_bot = y_top - PX
        x = 0
        while x < len(row):
            if row[x]:
                s = x
                while x < len(row) and row[x]: x += 1
                pen.moveTo((s * PX, y_bot)); pen.lineTo((s * PX, y_top))
                pen.lineTo((x * PX, y_top)); pen.lineTo((x * PX, y_bot)); pen.closePath()
            else:
                x += 1
    return pen.glyph()


def build():
    os.makedirs(OUT, exist_ok=True)
    if not os.path.exists(SRC) and os.path.exists(os.path.join(OUT, "srok_pixel.ttf")):
        return None   # the source font isn't on this machine: keep the TTF that ships with the project
    bitmaps, asc, desc = glyph_bitmaps()
    names = {" ": "space"}
    order = [".notdef"]
    glyphs, metrics, cmap = {}, {}, {}
    empty = TTGlyphPen(None)
    glyphs[".notdef"] = empty.glyph(); metrics[".notdef"] = (6 * PX, 0)
    for ch in CHARS:
        name = names.get(ch, "uni%04X" % ord(ch))
        rows, base = bitmaps[ch]
        if ch == " " or not rows:
            glyphs[name] = TTGlyphPen(None).glyph(); metrics[name] = (4 * PX, 0)
        else:
            w = len(rows[0])
            glyphs[name] = _glyph(rows, base)
            metrics[name] = ((w + 1) * PX, 0)
        order.append(name); cmap[ord(ch)] = name
    fb = FontBuilder(EM * PX, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(metrics)
    ascent, descent = (asc + 1) * PX, (desc + 1) * PX
    fb.setupHorizontalHeader(ascent=ascent, descent=-descent)
    fb.setupNameTable({"familyName": "Srok Pixel", "styleName": "Regular"})
    fb.setupOS2(sTypoAscender=ascent, sTypoDescender=-descent, sTypoLineGap=2 * PX,
                usWinAscent=ascent, usWinDescent=descent)
    fb.setupPost()
    fb.save(os.path.join(OUT, "srok_pixel.ttf"))
    # Defold font: 2x2 screen pixels per font pixel, with a soft brown outline and drop shadow available per node
    with open(os.path.join(OUT, "cosy.font"), "w") as f:
        f.write('font: "/assets/fonts/srok_pixel.ttf"\n'
                'material: "/builtins/fonts/font.material"\n'
                'size: 32\n'
                'antialias: 1\n'
                'alpha: 1.0\n'
                'outline_alpha: 1.0\n'
                'outline_width: 3.0\n'
                'shadow_alpha: 1.0\n'
                'shadow_blur: 0\n'
                'shadow_x: 2.0\n'
                'shadow_y: -2.0\n'
                'extra_characters: ""\n'
                'output_format: TYPE_BITMAP\n'
                'all_chars: false\n'
                'cache_width: 0\n'
                'cache_height: 0\n'
                'render_mode: MODE_SINGLE_LAYER\n')
    lic = os.path.join(os.path.dirname(SRC), "OFL.txt")
    if os.path.exists(lic):
        with open(lic) as a, open(os.path.join(OUT, "OFL.txt"), "w") as b:
            b.write("Srok Pixel is derived from Bitter (https://github.com/solmatas/BitterPro), "
                    "used under the SIL Open Font License 1.1:\n\n" + a.read())
    return bitmaps


if __name__ == "__main__":
    build()
    print("wrote", os.path.join(OUT, "srok_pixel.ttf"))
