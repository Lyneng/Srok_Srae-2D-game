"""v0.13 HD pass: every world sprite and tile is rendered at 2x (32px tiles).
hd() is Scale2x/EPX, which doubles the size and rounds off stair-stepped edges without blurring colours."""
from PIL import Image


def hd(im):
    im = im.convert("RGBA")
    w, h = im.size
    src = im.load()
    out = Image.new("RGBA", (w * 2, h * 2))
    dst = out.load()
    for y in range(h):
        for x in range(w):
            p = src[x, y]
            a = src[x, y - 1] if y > 0 else p
            c = src[x - 1, y] if x > 0 else p
            b = src[x + 1, y] if x < w - 1 else p
            d = src[x, y + 1] if y < h - 1 else p
            e0 = a if (c == a and c != d and a != b) else p
            e1 = b if (a == b and a != c and b != d) else p
            e2 = c if (d == c and d != b and c != a) else p
            e3 = d if (b == d and b != a and d != c) else p
            dst[2 * x, 2 * y] = e0; dst[2 * x + 1, 2 * y] = e1
            dst[2 * x, 2 * y + 1] = e2; dst[2 * x + 1, 2 * y + 1] = e3
    return out
