"""W_SCHD3: the schedule's activity names, repacked for English.

The Japanese sheet holds fixed-width names, and a lesson is two sprites (name + rank). English words need their own
widths, so the whole sheet is laid out again (one half per colour) and the frame table rewritten to match.
"""

from PIL import Image, ImageFont

import sheet

# frame number: name. Frames 42-83 repeat 0-41 in the second colour.
NAMES = {0: 'Housework', 1: 'Babysitting', 2: 'Farm', 3: 'Church', 4: 'Diner', 5: 'Maid', 6: 'Woodcutter', 7: 'Inn',
         8: 'Market', 9: 'Tavern', 10: 'Tutor', 11: 'Maid Tavern', 12: 'Shady Tavern', 13: 'Casino', 38: 'Day Off',
         39: 'Vacation', 40: 'Outing', 41: 'Recovery'}
LESSONS = ['Academics', 'Fencing', 'Magic', 'Etiquette', 'Art', 'Dance']  # frames 14-37, four ranks each
RANKS = ['Novice', 'Adept', 'Expert', 'Master']
HALF, WIDTH, ROW, SIZE, GAP = 153, 153, 16, 10.5, 3


def layout():
    """({word: (x, y, w)} in the first colour's half, the new frame table)."""
    font = ImageFont.truetype(sheet.ROUND, round(SIZE * sheet.SS))
    words = list(NAMES.values()) + LESSONS + RANKS
    width = {s: -(-round(font.getlength(s)) // sheet.SS) + 4 for s in words}
    rows, at = [], {}
    for s in sorted(words, key=width.get, reverse=True):  # first fit, widest first
        row = next((i for i, used in enumerate(rows) if used + width[s] <= WIDTH), None)
        if row is None:
            row = len(rows)
            rows.append(0)
        at[s] = (rows[row], row * ROW, width[s])
        rows[row] += width[s]
    if len(rows) > 144 // ROW:
        raise ValueError(f'schedule names need {len(rows)} rows')

    def part(s, half, dx=0):
        x, y, w = at[s]
        return (dx, 0, x + half, y, w, ROW)

    frames = []
    for half in (0, HALF):
        for i in range(42):
            if i in NAMES:
                frames.append([part(NAMES[i], half)])
            else:
                lesson = LESSONS[(i - 14) // 4]
                frames.append([part(lesson, half), part(RANKS[(i - 14) % 4], half, width[lesson] + GAP)])
    return at, frames


def draw(im: Image.Image, old: list) -> Image.Image:
    """The new sheet from the original one (RGBA) and its frame table."""
    at, _ = layout()
    out = Image.new('RGBA', im.size, (0, 0, 0, 0))
    for half, sample in ((0, 1), (HALF, 43)):
        st = sheet.style(im, old[sample][0][2:])
        for s, (x, y, w) in at.items():
            out.alpha_composite(sheet.draw_label((w, ROW), s, st, px=SIZE, outline=1.0, glow=0.8,
                                                 center=(w / 2, ROW / 2), width=w), (x + half, y))
    return out
