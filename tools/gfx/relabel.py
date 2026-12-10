"""Replace lettering inside textured art without touching the art around it.

clear_text() finds the pixels of the old lettering (ink plus its light outline) inside a zone and refills each from
the nearest untouched pixel in the same row, so paper grain and stripes carry on. put_text() draws the English at a
given centre and angle with an outline, rendered at 4x and scaled down.
"""

import math
from PIL import Image, ImageDraw, ImageFilter

SS = 4


def lum(p):
    return 0.3 * p[0] + 0.59 * p[1] + 0.11 * p[2]


def zone(size, cx, cy, w, h, angle=0.0):
    """L mask of a w x h rectangle centred on (cx, cy) turned by `angle` degrees (clockwise on screen)."""
    m = Image.new('L', size, 0)
    a = math.radians(angle)
    pts = []
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        x, y = sx * w / 2, sy * h / 2
        pts.append((cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)))
    ImageDraw.Draw(m).polygon(pts, fill=255)
    return m


def clear_text(im, zmask, dark=True, ink_thr=105, halo_thr=232, halo_r=3, grow=2, margin=2):
    """Remove lettering inside zmask. dark=True: dark ink with a white outline; False: light ink on a dark plate."""
    w, h = im.size
    px, zp = im.load(), zmask.load()
    ink = Image.new('L', im.size, 0)
    ip = ink.load()
    for y in range(h):
        for x in range(w):
            if zp[x, y] and px[x, y][3] > 0:
                l = lum(px[x, y])
                if (l < ink_thr) if dark else (l > ink_thr):
                    ip[x, y] = 255
    near = ink.filter(ImageFilter.MaxFilter(2 * halo_r + 1))
    grown = ink.filter(ImageFilter.MaxFilter(2 * grow + 1))
    np_, gp = near.load(), grown.load()
    mask = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if not zp[x, y]:
                continue
            if gp[x, y]:
                mask[y][x] = True
            elif dark and np_[x, y] and lum(px[x, y]) >= halo_thr:
                mask[y][x] = True
    mimg = Image.new('L', im.size, 0)
    mimg.putdata([255 if mask[y][x] else 0 for y in range(h) for x in range(w)])
    wide = mimg.filter(ImageFilter.MaxFilter(2 * margin + 1)).load()  # sources stay clear of the old outline's fringe
    heal(im, {(x, y) for y in range(h) for x in range(w) if mask[y][x]}, avoid=wide)
    return ink.getbbox()


def heal(im, todo, window=None, avoid=None, tile=12, reach=(48, 24)):
    """Refill the pixels in `todo` with clean texture copied from the same art. Tile by tile, the offset whose pixels
    best match the ones just around the hole is copied (plus the mean colour difference, so shading carries on).
    window (x0, y0, x1, y1): copy only from there; otherwise from within `reach` px. avoid: mask never copied."""
    w, h = im.size
    px = im.load()
    todo = set(todo)
    bad = set(todo)
    if avoid is not None:
        bad |= {(x, y) for y in range(h) for x in range(w) if avoid[x, y]}
    tiles = {}
    for x, y in todo:
        tiles.setdefault((y // tile, x // tile), []).append((x, y))
    for _, pts in sorted(tiles.items()):
        own = set(pts)
        near = {(x + dx, y + dy) for x, y in pts for dx in range(-3, 4) for dy in range(-3, 4)}
        alpha = any(px[p][3] < 255 for p in pts)
        ring = [p for p in sorted(near - todo) if 0 <= p[0] < w and 0 <= p[1] < h and (alpha or px[p][3] == 255)]
        ring = ring[::max(1, len(ring) // 40)]
        x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts)
        y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts)
        if window:
            offs = [(dx, dy) for dy in range(window[1] - y0, window[3] - y1) for dx in range(window[0] - x0, window[2] - x1)]
            offs = offs[::max(1, len(offs) // 500)]
        else:
            offs = [(dx, dy) for dy in range(-reach[1], reach[1] + 1) for dx in range(-reach[0], reach[0] + 1, 1 if dy == 0 else 3)]
        best = None
        corners = [(x0, y0), (x1, y0), (x0, y1), (x1, y1)]
        for dx, dy in offs:
            if any(not (0 <= x + dx < w and 0 <= y + dy < h) for x, y in corners):
                continue
            if any((x + dx, y + dy) in bad or px[x + dx, y + dy][3] < 255 for x, y in pts):
                continue
            cost, n, shift = 0, 0, [0, 0, 0]
            for x, y in ring:
                X, Y = x + dx, y + dy
                if not (0 <= X < w and 0 <= Y < h) or (X, Y) in bad:
                    continue
                d = [px[x, y][c] - px[X, Y][c] for c in range(3)]
                n += 1
                for c in range(3):
                    shift[c] += d[c]
                    cost += d[c] * d[c]
            if not window and n < len(ring) // 2:
                continue
            m = [v / n if n else 0 for v in shift]
            # after the shift, the leftover mismatch counts in full, the shift itself a little
            score = (cost / n - 0.8 * sum(v * v for v in m)) if n else 1e9
            if best is None or score < best[0]:
                best = (score, dx, dy, m)
        if best:
            _, dx, dy, m = best
            new = {(x, y): tuple(max(0, min(255, round(px[x + dx, y + dy][c] + m[c]))) for c in range(3)) + (px[x, y][3],)
                   for x, y in pts}
        else:  # nowhere to copy from: the nearest clean pixel
            new = {}
            for x, y in pts:
                near = sorted(((X, Y) for Y in range(max(0, y - 14), min(h, y + 15)) for X in range(max(0, x - 14), min(w, x + 15))
                               if (X, Y) not in todo), key=lambda q: (q[0] - x) ** 2 + (q[1] - y) ** 2)
                new[x, y] = px[near[0]] if near else px[x, y]
        for q, c in new.items():
            px[q] = c
        todo -= own


def heal_box(im, box, window=None, **kw):
    """Refill a whole box (x0, y0, x1, y1), for lettering too soft to pick out."""
    heal(im, {(x, y) for y in range(box[1], box[3]) for x in range(box[0], box[2])}, window, **kw)


def put_text(im, cx, cy, s, font, fill, outline=None, ow=0.0, angle=0.0, anchor='mm'):
    """Outlined text centred on (cx, cy), turned by `angle` degrees (clockwise on screen)."""
    w, h = im.size
    layer = Image.new('RGBA', (w * SS, h * SS), (0, 0, 0, 0))
    ImageDraw.Draw(layer).text((cx * SS, cy * SS), s, font=font, fill=fill, anchor=anchor,
                               stroke_width=round(ow * SS), stroke_fill=outline or fill)
    if angle:
        layer = layer.rotate(-angle, resample=Image.BICUBIC, center=(cx * SS, cy * SS))
    im.alpha_composite(layer.resize((w, h), Image.LANCZOS))


def text_lines(im, x0, x1, alpha=60, gap=2, ymin=0, ymax=None):
    """Lines of lettering on a transparent sheet inside columns x0..x1: [(xa, ya, xb, yb)] top to bottom."""
    px = im.load()
    ymax = ymax or im.height
    rows = [y for y in range(ymin, ymax) if any(px[x, y][3] > alpha for x in range(x0, x1 + 1))]
    out = []
    for y in rows:
        if out and y - out[-1][1] <= gap:
            out[-1][1] = y
        else:
            out.append([y, y])
    res = []
    for ya, yb in out:
        xs = [x for x in range(x0, x1 + 1) if any(px[x, y][3] > alpha for y in range(ya, yb + 1))]
        res.append((xs[0], ya, xs[-1], yb))
    return res
