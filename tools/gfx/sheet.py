"""Relabel sprite sheets: lettering on a transparent sheet, one label per FRM frame.

relabel_frame() samples the old label's colours (fill gradient, outline, soft glow), clears the frame and draws the
English in the same style, shrunk to fit the frame. to_palette() maps the result back onto the original 256 colours
(alpha included), so tools/build.py can pack it unchanged.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

SS = 4
FONTS = Path(__file__).resolve().parents[2] / 'src/font'  # Nunito and Crimson Pro, SIL Open Font License
ROUND = str(FONTS / 'Nunito-Black.ttf')
SERIF = str(FONTS / 'CrimsonPro-Bold.ttf')


def lum(p):
    return 0.3 * p[0] + 0.59 * p[1] + 0.11 * p[2]


def rgba_of(im: Image.Image) -> Image.Image:
    """The paletted SPD picture as RGBA with alpha on the 0-255 scale (the game's opaque is 0x80)."""
    out = im.convert('RGBA')
    out.putalpha(out.getchannel('A').point(lambda a: min(255, a * 2)))
    return out


def mean(ps):
    ps = list(ps)
    return tuple(round(sum(p[c] for p in ps) / len(ps)) for c in range(3)) if ps else (0, 0, 0)


def style(im: Image.Image, box) -> dict:
    """Colours of the lettering inside box (x, y, w, h): fill top/bottom, outline, glow (with its strongest alpha).
    None when the box holds nothing solid."""
    x0, y0, w, h = box
    px = im.load()
    solid = [(x, y, px[x, y]) for y in range(y0, y0 + h) for x in range(x0, x0 + w) if px[x, y][3] > 230]
    soft = [px[x, y] for y in range(y0, y0 + h) for x in range(x0, x0 + w) if 20 < px[x, y][3] <= 230]
    if not solid:
        return None
    solid.sort(key=lambda t: lum(t[2]))
    n = max(1, len(solid) // 3)
    bright, dark = solid[-n:], solid[:n]
    mid = sum(t[1] for t in bright) / len(bright)
    top = [t[2] for t in bright if t[1] <= mid] or [t[2] for t in bright]
    bot = [t[2] for t in bright if t[1] > mid] or [t[2] for t in bright]
    return {'top': mean(top), 'bottom': mean(bot), 'outline': mean(t[2] for t in dark),
            'glow': mean(soft) if soft else None, 'glow_a': max((p[3] for p in soft), default=0)}


def fit_font(s: str, path: str, size: float, width: float, stroke: float):
    while True:
        f = ImageFont.truetype(path, round(size * SS))
        l, _, r, _ = f.getbbox(s, stroke_width=round(stroke * SS))
        if (r - l) / SS <= width or size <= 6:
            return f
        size -= 0.25


def draw_label(size, s: str, st: dict, font_path=ROUND, px=13.0, outline=1.2, glow=1.5, center=None, width=None,
               anchor='mm'):
    """RGBA layer of `size` with s drawn in the style st, centred at `center` (x, y)."""
    w, h = size
    cx, cy = center
    f = fit_font(s, font_path, px, width or w, outline + glow)
    big = (w * SS, h * SS)
    pos = (cx * SS, cy * SS)
    layer = Image.new('RGBA', big, (0, 0, 0, 0))
    if st.get('glow') and glow:
        g = Image.new('L', big, 0)
        ImageDraw.Draw(g).text(pos, s, font=f, fill=255, anchor=anchor, stroke_width=round((outline + glow) * SS))
        g = g.filter(ImageFilter.GaussianBlur(glow * SS * 0.6)).point(lambda a: a * st['glow_a'] // 255)
        layer.paste(Image.new('RGBA', big, st['glow'] + (255,)), mask=g)
    o = Image.new('L', big, 0)
    ImageDraw.Draw(o).text(pos, s, font=f, fill=255, anchor=anchor, stroke_width=round(outline * SS))
    layer.alpha_composite(Image.composite(Image.new('RGBA', big, st['outline'] + (255,)), Image.new('RGBA', big, (0, 0, 0, 0)), o))
    m = Image.new('L', big, 0)
    ImageDraw.Draw(m).text(pos, s, font=f, fill=255, anchor=anchor)
    bb = m.getbbox() or (0, 0, 1, big[1])
    grad = Image.new('RGBA', big)
    gd = ImageDraw.Draw(grad)
    for y in range(big[1]):
        t = min(1, max(0, (y - bb[1]) / max(1, bb[3] - bb[1])))
        gd.line([(0, y), (big[0], y)], fill=tuple(round(a + (b - a) * t) for a, b in zip(st['top'], st['bottom'])) + (255,))
    layer.alpha_composite(Image.composite(grad, Image.new('RGBA', big, (0, 0, 0, 0)), m))
    return layer.resize(size, Image.LANCZOS)


def relabel_frame(im: Image.Image, box, s: str, st=None, heal=None, **kw):
    """Clear frame box (x, y, w, h) of the RGBA sheet and draw s there in the old label's style. With heal (a window
    (x0, y0, x1, y1) to copy texture from), the box is refilled from the art instead of made transparent: text
    baked onto a button."""
    import relabel
    x0, y0, w, h = box
    st = st or style(im, box)
    if st is None:  # an empty frame stays empty
        return None
    if heal in ('rows', 'sides'):
        refill_rows(im, box, sides=heal == 'sides')
    elif heal:
        relabel.heal_box(im, (x0, y0, x0 + w, y0 + h), window=heal)
    else:
        im.paste((0, 0, 0, 0), (x0, y0, x0 + w, y0 + h))
    if not s:
        return st
    kw.setdefault('px', h * 0.72)
    cx = kw.pop('cx', w / 2)
    # drawn over a margin around the box, so a label may run past a box that only covered the old lettering
    m = 40
    ax, ay = max(0, x0 - m), max(0, y0 - m)
    area = (min(im.width, x0 + w + m) - ax, min(im.height, y0 + h + m) - ay)
    lab = draw_label(area, s, st, center=(x0 - ax + cx, y0 - ay + h / 2 + kw.pop('dy', 0.5)),
                     width=kw.pop('width', w - 2), **kw)
    im.alpha_composite(lab, (ax, ay))
    return st


def refill_rows(im: Image.Image, box, keep=0.5, sides=False):
    """Paint over lettering on a band with grain running across (wood strips, plates): each row becomes its own
    typical colour, taken from the pixels nearest the box's overall median (the lettering's fill and outline lie
    far from it), with the original row's light variation kept at strength `keep`. sides=True takes each row's colour
    from the 3 pixels just left and right of the box instead (a box inside a larger board), blending across."""
    x0, y0, w, h = box
    px = im.load()
    allp = sorted((px[x, y] for y in range(y0, y0 + h) for x in range(x0, x0 + w)), key=lum)
    med = allp[len(allp) // 2]

    def dist(p):
        return sum((p[c] - med[c]) ** 2 for c in range(3))
    for y in range(y0, y0 + h):
        row = [px[x, y] for x in range(x0, x0 + w)]
        bg = sorted(row, key=dist)[:max(1, len(row) // 3)]
        m = mean(bg)
        mlum = lum(m)
        if sides:
            left = mean(px[x, y] for x in range(x0 - 3, x0))
            right = mean(px[x, y] for x in range(x0 + w, x0 + w + 3))
        for x in range(x0, x0 + w):
            p = px[x, y]
            if sides:
                t = (x - x0 + 0.5) / w
                m = tuple(left[c] + (right[c] - left[c]) * t for c in range(3))
                mlum = lum(m)
            jitter = (lum(p) - mlum) * keep if dist(p) < 900 and not sides else 0
            px[x, y] = tuple(max(0, min(255, round(m[c] + jitter))) for c in range(3)) + (p[3],)


def to_palette(im: Image.Image, rgba: bytes) -> Image.Image:
    """Nearest original colour for every pixel, alpha counted (game alpha doubled to compare)."""
    pal = [(rgba[i * 4], rgba[i * 4 + 1], rgba[i * 4 + 2], min(255, rgba[i * 4 + 3] * 2)) for i in range(256)]
    clear = min(range(256), key=lambda i: pal[i][3])
    cache = {}
    out = []
    for p in im.getdata():
        if p[3] < 12:
            out.append(clear)
            continue
        k = cache.get(p)
        if k is None:
            k = min(range(256), key=lambda i: (pal[i][0] - p[0]) ** 2 * 0.3 + (pal[i][1] - p[1]) ** 2 * 0.59
                    + (pal[i][2] - p[2]) ** 2 * 0.11 + (pal[i][3] - p[3]) ** 2 * 0.5)
            cache[p] = k
        out.append(k)
    q = Image.new('P', im.size)
    q.putdata(out)
    q.putpalette(rgba, 'RGBA')
    return q
