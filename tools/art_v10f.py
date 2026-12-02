"""v0.12 art pack F: the MODULAR player. Instead of a few big layers, the player is built from separate body parts
(legs, boots, pants, torso, arms, sleeves, head, eyes, hair, accessory, hat), each its own sprite with its own styles."""
from art import *
import art as _A

PARTS = ["shadow", "legs", "pants", "boots", "torso", "arms", "sleeves", "head", "eyes", "hair", "acc", "hat"]
PART_STYLES = {"shadow": 1, "legs": 1, "pants": 3, "boots": 2, "torso": 4, "arms": 1, "sleeves": 4,
               "head": 3, "eyes": 3, "hair": 5, "acc": 5, "hat": 3}
_A.LAYER_STYLES.update(PART_STYLES)

BOOT = _A.SHOE; BOOT_L = _A.SHOE_L


def _head_shape(d, shape, direction, b):
    x0, x1, r = {1: (3, 12, 3), 2: (4, 11, 4), 3: (3, 12, 1)}[shape]
    d.rounded_rectangle([x0, 2 + b, x1, 11 + b], r, fill=CB, outline=CO)
    if shape == 3: d.point((x0, 2 + b), fill=CO); d.point((x1, 2 + b), fill=CO)
    if direction == "side":
        d.line([x0 + 1, 10 + b, x1 - 2, 10 + b], fill=CS)
        d.point((7, 8 + b), fill=CD); d.point((7, 9 + b), fill=CS)
        d.point((x1 + 1, 8 + b), fill=CB); d.point((x1 + 1, 9 + b), fill=CO)
    else:
        d.line([x1 - 1, 4 + b, x1 - 1, 10 + b], fill=CS)
        d.line([x0 + 2, 10 + b, x1 - 2, 10 + b], fill=CS)
        d.point((x0 - 1, 7 + b), fill=CS); d.point((x1 + 1, 7 + b), fill=CD)          # ears
        d.point((x0 - 1, 8 + b), fill=CO); d.point((x1 + 1, 8 + b), fill=CO)
    rect(d, 6, 11 + b, 4, 1, CS)                                                       # neck


def part_layer(layer, style, direction, frame):
    im, d = new(16, 24)
    step = (0, 1, 0, -1)[frame]
    b = _A._bob(frame)
    if layer == "legs":
        for (x, y, w, h) in _A._legs9(direction, step):
            rect(d, x, y, w, h, CB); d.line([x + w - 1, y, x + w - 1, y + h - 1], fill=CS)
    elif layer == "pants":
        # the old pants layer already is its own part; reuse it
        return _A._player_layer_old("pants", style, direction, frame)
    elif layer == "boots":
        for (x, y, w, h) in _A._legs9(direction, step):
            yb = y + h - 1
            if style == 1:      # leather boots
                if direction == "side":
                    rect(d, x, yb, 3, 2, BOOT); d.point((x + 2, yb), fill=BOOT_L)
                else:
                    rect(d, x - (1 if x < 8 else 0), yb, 3, 2, BOOT); d.point((x, yb), fill=BOOT_L)
            else:               # sandals: a sole and one strap
                if direction == "side":
                    rect(d, x, yb + 1, 3, 1, BOOT); d.point((x + 1, yb), fill=BOOT_L)
                else:
                    rect(d, x - (1 if x < 8 else 0), yb + 1, 3, 1, BOOT); d.point((x, yb), fill=BOOT_L)
    elif layer == "torso":
        if direction == "side":
            d.rounded_rectangle([5, 12 + b, 10, 17 + b], 1, fill=CB, outline=CO)
            d.line([9, 13 + b, 9, 16 + b], fill=CS)
        else:
            d.rounded_rectangle([4, 12 + b, 11, 17 + b], 1, fill=CB, outline=CO)
            d.line([10, 13 + b, 10, 16 + b], fill=CS)
            d.point((5, 13 + b), fill=HI); d.point((6, 13 + b), fill=HI)
        d.line([5, 17 + b, 10, 17 + b], fill=CD)
        if style == 2:
            if direction == "down":
                d.point((6, 12 + b), fill=HI); d.point((9, 12 + b), fill=HI)
                d.point((7, 13 + b), fill=CD); d.point((8, 13 + b), fill=CD)
                for y in (14, 16): d.point((8, y + b), fill=CD)
            else:
                d.line([5, 12 + b, 10, 12 + b], fill=HI)
        if style == 3:
            for y in (14, 16): d.line([5, y + b, 10, y + b], fill=CD)
    elif layer == "arms":
        for (x, y, w, h) in _A._arms9(direction, step, b):
            rect(d, x, y, w, h, CB)
            d.line([x + w - 1, y, x + w - 1, y + h - 1], fill=CS)
            rect(d, x, y + h - 2, w, 2, CB); d.point((x + w - 1, y + h - 1), fill=CD)
            d.point((x, y + h), fill=CO); d.point((x + w - 1, y + h), fill=CO)
    elif layer == "sleeves":
        rows = 5 if style == 4 else 2
        for (x, y, w, h) in _A._arms9(direction, step, b):
            yy = y - 1
            rect(d, x, yy, w, rows + 1, CB)
            d.line([x + w - 1, yy, x + w - 1, yy + rows], fill=CS)
            if direction == "side": d.line([x - 1, yy, x - 1, yy + rows], fill=CO)
            else: d.line([x, yy + rows, x + w - 1, yy + rows], fill=CD)
    elif layer == "head":
        _head_shape(d, style, direction, b)
    elif layer == "eyes":
        if direction == "down":
            for ex in (5, 10):
                if style == 1: rect(d, ex, 7 + b, 1, 2, EYE)
                elif style == 2: rect(d, ex, 7 + b, 2, 2, EYE); d.point((ex, 7 + b), fill=HI)
                else: d.point((ex - 1, 8 + b), fill=EYE); d.point((ex, 7 + b), fill=EYE); d.point((ex + 1, 8 + b), fill=EYE)
            d.point((4, 9 + b), fill=BLUSH); d.point((11, 9 + b), fill=BLUSH)
        elif direction == "side":
            if style == 1: rect(d, 11, 7 + b, 1, 2, EYE)
            elif style == 2: rect(d, 10, 7 + b, 2, 2, EYE); d.point((10, 7 + b), fill=HI)
            else: d.point((10, 8 + b), fill=EYE); d.point((11, 7 + b), fill=EYE); d.point((12, 8 + b), fill=EYE)
            d.point((11, 9 + b), fill=BLUSH)
    else:
        return _A._player_layer_old(layer, style, direction, frame)
    return im


_A._player_layer_old = _A.player_layer
_NEW = {"legs", "boots", "torso", "arms", "sleeves", "head", "eyes"}


def player_layer(layer, style, direction, frame):
    if layer in _NEW: return part_layer(layer, style, direction, frame)
    return _A._player_layer_old(layer, style, direction, frame)


_A.player_layer = player_layer
player_layer_modular = player_layer
