"""English for the pictures whose lettering sits on art: activity cards, festival plates and awards, title subtitle,
intro and ending captions, button help."""

import statistics

from PIL import Image, ImageFont

import relabel
import sheet

CARDS = ['Housework', 'Babysitting', 'Farm', 'Church', 'Diner', 'Maid', 'Woodcutter', 'Inn', 'Market', 'Tavern',
         'Tutor', 'Maid Tavern', 'Shady Tavern', 'Casino', 'Academics', 'Fencing', 'Magic', 'Etiquette', 'Art', 'Dance',
         'Day Off', 'Rest at Home', 'Hospital Stay']
PLATES = {'HAR03': 'Tournament', 'HAR04': 'Dance Contest', 'HAR05': 'Art Festival', 'HAR06': 'Awards'}
AWARDS = dict(zip([f'HAR{n:02}' for n in range(7, 14)], ['Champion', 'Runner-up', 'Technique Prize',
                  'Artistry Prize', 'Gold Prize', 'Silver Prize', 'Bronze Prize']))
# Circle's row, then Cross's: the patch swaps the two buttons (tools/exe/patch_eboot.py).
HELP = [(71, 'Cancel/Back'), (96, 'Confirm/Next'), (122, 'Skip Text'), (148, 'Hide Window'), (183, 'Select')]


def centred(im, s, st, centre, px, width, **kw):
    im.alpha_composite(sheet.draw_label(im.size, s, st, center=centre, px=px, width=width, **kw))


def card(im, name, frames):
    """The title strip of each card frame. Art overlapping the strip differs from the other frames and is kept."""
    boxes = [f[0][2:] for f in frames]
    x, y, w, h = 27, 3, 64, 15
    strips = [im.crop((b[0] + x, b[1] + y, b[0] + x + w, b[1] + y + h)) for b in boxes]
    pixels = [list(s.getdata()) for s in strips]
    middle = [tuple(int(statistics.median_low(c)) for c in zip(*group)) for group in zip(*pixels)]
    ref = Image.new('RGBA', (w + 8, h))
    ref.paste(Image.new('RGBA', (w, h)), (4, 0))
    clean = Image.new('RGBA', (w, h))
    clean.putdata(middle)
    full = im.crop((boxes[0][0] + x - 4, boxes[0][1] + y, boxes[0][0] + x + w + 4, boxes[0][1] + y + h))
    full.paste(clean, (4, 0))
    st = sheet.style(full, (4, 0, w, h))
    sheet.refill_rows(full, (4, 0, w, h), sides=True)
    st = {'top': (214, 240, 196), 'bottom': (182, 222, 168), 'outline': (66, 112, 82), 'glow': None}
    centred(full, name, st, (full.width / 2, h / 2), 11, w + 4, outline=1.2)
    new = full.crop((4, 0, 4 + w, h)).getdata()
    for b, strip, old in zip(boxes, strips, pixels):
        out = [n if len(boxes) == 1 or sum(abs(a - c) for a, c in zip(o, m)) < 60 else o
               for n, o, m in zip(new, old, middle)]
        strip.putdata(out)
        im.paste(strip, (b[0] + x, b[1] + y))


def award(im, name):
    relabel.heal_box(im, (10, 6, im.width - 10, 34), window=(14, 36, im.width - 14, 62))
    st = {'top': (214, 160, 40), 'bottom': (186, 126, 20), 'outline': (255, 244, 214), 'glow': None}
    centred(im, AWARDS[name], st, (im.width / 2, 20), 15, im.width - 18, font_path=sheet.SERIF, outline=1.0)


def plate(im, name):
    w, h = im.size
    inset = {'HAR03': 42, 'HAR04': 14, 'HAR05': 46, 'HAR06': 16}[name]
    if name == 'HAR05':  # the ornaments leave no clean sides: shade the wood from just above to just below the words
        px = im.load()
        top, low = (sheet.mean(px[x, y] for x in range(56, w - 56)) for y in (12, h - 12))
        for y in range(13, h - 12):
            t = (y - 12) / (h - 24)
            for x in range(43, w - 42):
                grain = sheet.lum(px[x, 4 + y % 8]) - sheet.lum(sheet.mean(px[i, 4 + y % 8] for i in range(56, w - 56)))
                edge = min(1, (x - 42) / 2, (w - 42 - x) / 2)
                new = [top[c] + (low[c] - top[c]) * t + grain for c in range(3)]
                px[x, y] = tuple(max(0, min(255, round(px[x, y][c] + (new[c] - px[x, y][c]) * edge)))
                                 for c in range(3)) + (px[x, y][3],)
    else:
        sheet.refill_rows(im, (inset, 12, w - 2 * inset, h - 24), sides=True)
    top = (150, 45, 80) if name == 'HAR06' else (244, 240, 232)
    st = {'top': top, 'bottom': top, 'outline': (255, 236, 226) if name == 'HAR06' else (104, 62, 66), 'glow': None}
    centred(im, PLATES[name], st, (w / 2, h / 2), 28, w - 2 * inset + 6, outline=1.8)


def fill(im, box, ink, grow):
    """Paint out lettering: the pixels of box that ink(pixel) accepts, widened by `grow`, take the average of their
    surroundings, spread inwards until smooth."""
    x0, y0, x1, y1 = box
    px = im.load()
    hit = {(x, y) for y in range(y0, y1) for x in range(x0, x1) if ink(px[x, y])}
    todo = {(x + dx, y + dy) for x, y in hit for dx in range(-grow, grow + 1) for dy in range(-grow, grow + 1)}
    value = {}
    left = set(todo)
    while left:  # first guess, ring by ring
        ring = {}
        for x, y in left:
            near = [value.get(p) or px[p] for p in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
                    if p not in left]
            if near:
                ring[x, y] = tuple(sum(c) / len(near) for c in zip(*near))
        value |= ring
        left -= ring.keys()
    for _ in range(150):
        for x, y in value:
            near = [value.get(p) or px[p] for p in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))]
            value[x, y] = tuple(sum(c) / 4 for c in zip(*near))
    for p, v in value.items():
        px[p] = tuple(round(c) for c in v)


def harvest(im):
    fill(im, (122, 96, 358, 160), lambda p: p[1] > p[0] - 12, 4)  # the lettering is the only green there
    st = {'top': (190, 226, 150), 'bottom': (130, 180, 105), 'outline': (86, 118, 76), 'glow': (250, 250, 225),
          'glow_a': 220}
    centred(im, 'Harvest Festival', st, (240, 128), 38, 232, outline=1.8, glow=2.0)


def caption(im, lines, glow):
    im.paste((0, 0, 0, 255), (0, 0, *im.size))
    st = {'top': (255, 255, 255), 'bottom': (255, 255, 255), 'outline': (255, 255, 255),
          'glow': (200, 200, 190) if glow else None, 'glow_a': 200}
    for n, s in enumerate(lines):
        centred(im, s, st, (240, 132 - 24 * (len(lines) - 1) + 48 * n), 27, 440, font_path=sheet.SERIF, outline=0,
                glow=2.5 if glow else 0)


def button_help(im):
    st = {'top': (250, 205, 215), 'bottom': (240, 170, 190), 'outline': (90, 30, 30), 'glow': None}
    for y, s in HELP:
        sheet.refill_rows(im, (88, y - 9, 158, 18), sides=True)
        centred(im, s, st, (167, y), 14, 160)
    sheet.refill_rows(im, (113, 27, 60, 19), sides=True)
    centred(im, 'Controls', st, (143, 36), 12, 62, outline=1.0)


def subtitle(im):
    """The Japanese line under the logo: the same title in small capitals."""
    fill(im, (126, 63, 293, 76), lambda p: sheet.lum(p) < 150 or sheet.lum(p) > 232, 1)
    st = {'top': (150, 52, 70), 'bottom': (120, 36, 50), 'outline': (255, 240, 230), 'glow': None}
    centred(im, 'PRINCESS MAKER 4 PORTABLE', st, (209, 69.5), 10, 166, outline=1.4)


def build(name: str, im: Image.Image, frames: list) -> bool:
    if name.startswith('SCHD'):
        card(im, CARDS[int(name[4:]) - 1], frames)
    elif name in AWARDS:
        award(im, name)
    elif name in PLATES:
        plate(im, name)
    elif name == 'HAR01':
        harvest(im)
    elif name == 'INTRO1':
        caption(im, ['And so,', 'seven years went by...'], False)
    elif name == 'ED00':
        caption(im, ['And so, time went by...'], True)
    elif name == 'EXPLA':
        button_help(im)
    elif name.startswith('TMENU1'):
        subtitle(im)
    else:
        return False
    return True


NAMES = [f'SCHD{n:02}' for n in range(1, 24)] + list(AWARDS) + list(PLATES) + [
    'HAR01', 'INTRO1', 'ED00', 'EXPLA', 'TMENU1', 'TMENU1A', 'TMENU1B']
