"""Latin name-entry grids: redraws ENTRY2A / ENTRY2B and writes the matching letter tables.

    /usr/bin/python3 tools/gfx/entry.py          # needs Pillow; reads roms/base.iso

Writes src/gfx/ENTRY2A.png, ENTRY2B.png (paletted with the originals' colours; tools/build.py packs them into the SPD
files) and the 12 grid rows of BOOT.BIN into src/text/script-en.json. The game types the two bytes of the picked cell
(the grid is 15 cells by 6 rows, two pages), so each cell is a full-width Latin letter; blank cells type nothing.
"""

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'tools' / d) for d in ('rom', 'gfx')]
import cvm  # noqa: E402
import relabel  # noqa: E402
import spd  # noqa: E402

FONT = Path(__file__).resolve().parents[2] / 'src/font/Nunito-Bold.ttf'
INK = (113, 50, 9, 255)
ROWS_AT = 0x1004FC  # file offset of the first row string in BOOT.BIN; rows are 0x20 apart, 6 per page
PUNCT = '．，’－'
UP1, UP2 = 'ABCDEFGHIJKLMNO', 'PQRSTUVWXYZ'
LO1, LO2 = UP1.lower(), UP2.lower()
BLANK = '　' * 15


def full(s: str) -> str:
    """ASCII letters as full-width ones (the cells' two bytes)."""
    return ''.join(chr(ord(c) + 0xFEE0) if 'A' <= c <= 'z' else c for c in s)


def rows(first: tuple) -> list:
    """First is the (line 1, line 2) pair of the page's top letters, the other case second."""
    other = (LO1, LO2) if first == (UP1, UP2) else (UP1, UP2)
    return [first[0], first[1] + PUNCT, other[0], other[1] + PUNCT, '', '']


PAGES = {'ENTRY2A': (UP1, UP2), 'ENTRY2B': (LO1, LO2)}
LABELS = [(115.5, 'ABC'), (198.5, 'abc'), (280.5, 'Back'), (363.5, 'Done')]
COL0, PITCH = 88.5, 21.57
ROW_Y = [101, 122.5, 144, 165.5, 187]


def draw(name: str, lines: list, w) -> Image.Image:
    d = cvm.read(w, name + '.SPD')
    base = spd.read(d)
    rgba = base.info['rgba']
    im = base.convert('RGBA')
    for box in ((76, 88, 402, 222), (82, 226, 392, 246)):
        relabel.clear_text(im, relabel.zone(im.size, (box[0] + box[2]) / 2, (box[1] + box[3]) / 2, box[2] - box[0], box[3] - box[1]), ink_thr=200, grow=3)
    big = ImageFont.truetype(str(FONT), round(17 * relabel.SS))
    small = ImageFont.truetype(str(FONT), round(15 * relabel.SS))
    for r, line in enumerate(lines[:5]):
        for c, ch in enumerate(line):
            if ch not in ' 　':
                s = {'．': '.', '，': ',', '’': '’', '－': '-'}.get(ch, ch)
                relabel.put_text(im, COL0 + PITCH * c, ROW_Y[r] + 6.5, s, big, INK, anchor='ms')
    for x, s in LABELS:
        relabel.put_text(im, x, 241, s, small, INK, anchor='ms')
    pal = Image.new('P', (1, 1))
    pal.putpalette(bytes(v for i in range(256) for v in rgba[i * 4:i * 4 + 3]))
    out = im.convert('RGB').quantize(palette=pal, dither=Image.Dither.NONE)
    assert out.size == base.size
    return out


def main():
    w = cvm.inner(open(ROOT / 'roms/base.iso', 'rb'))
    (ROOT / 'src/gfx').mkdir(exist_ok=True)
    table = {}
    for page, (name, first) in enumerate(PAGES.items()):
        lines = rows(first)
        draw(name, lines, w).save(ROOT / 'src/gfx' / f'{name}.png')
        for r in range(6):
            line = lines[r].ljust(15, '　') if lines[r] else BLANK
            table[f'{ROWS_AT + 0x20 * (6 * page + r):x}'] = full(line)
    # the game has hiragana first (page 0) and katakana second; our pages keep that order
    path = ROOT / 'src/text/script-en.json'
    texts = json.loads(path.read_text('utf-8'))
    texts.setdefault('BOOT.BIN', {}).update(table)
    body = ',\n'.join('"%s": {\n%s\n}' % (n, ',\n'.join(f'"{k}": {json.dumps(v, ensure_ascii=False)}' for k, v in t.items()))
                      for n, t in texts.items())
    path.write_text('{\n' + body + '\n}', 'utf-8')
    print('wrote', len(table), 'rows and 2 images')


if __name__ == '__main__':
    main()
