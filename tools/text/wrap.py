"""Wrap English dialogue to the game's boxes with the PSP font's real letter widths.

A page is every string printed until the game waits for a button; its pieces share one box. In the English text a
line break is kept as written, and long lines are broken at spaces.
"""

import json
from pathlib import Path

WIDTHS = json.loads((Path(__file__).parent / 'widths.json').read_text('utf-8'))  # 1/64 px, from pgf.py
FULL_WIDTH = 18 * 64  # kana, kanji and cp932 symbols
SPACING = 0x18  # same as tools/exe/patch_eboot.py
SCALE = 2050  # dialogue text /0x1000: 0.625, narrowed to 80% by patch_eboot.py
NAME = 'Mmmmmmm'  # room kept for a typed name
LETTERS = 220  # most letters on one screen; the game's display list overflows and it stalls at 250
BOX = {'box': (222, 3), 'full': (346, 11)}  # px, lines; full = the text-only screens between TextFull and TextFullEnd


def width(text: str) -> int:
    return sum(((WIDTHS.get(c, FULL_WIDTH) + SPACING) * SCALE >> 12 >> 6) + 1 for c in text)


def wrap(text: str, kind: str, used: int = 0) -> str:
    """Break lines; `used` is the width already taken on the first line by the page's earlier pieces."""
    limit = BOX[kind][0]
    out = []
    for line in text.split('\n'):
        now = None  # not '': a space that opens the text, after a printed name, is kept
        for word in line.split(' '):
            trial = word if now is None else f'{now} {word}'
            if (now or used) and width(trial) + used > limit:
                out.append(now or '')
                now, used = word, 0
            else:
                now = trial
        out.append(now)
        used = 0
    return '\n'.join(out)


def page(pieces: list, before: list, kind: str, fresh: list):
    """Wrapped pieces of one page and a list of problems. before: how many inserted names precede each piece;
    fresh: whether the game breaks the line before it."""
    limit, lines = BOX[kind]
    shown, done = '', []
    for text, names, new in zip(pieces, before, fresh):
        if new and done:
            shown += '\n'
        unit = NAME * names + text.split('\n')[0].split(' ')[0]  # the name and the punctuation stuck to it
        if names and not new and done and done[-1].endswith(' ') and width(shown.split('\n')[-1] + unit) > limit:
            done[-1] = done[-1][:-1] + '\n'
            shown = shown[:-1] + '\n'
        shown += NAME * names
        done.append(wrap(text, kind, width(shown.split('\n')[-1])))
        shown += done[-1]
    rows = shown.rstrip('\n').split('\n')
    bad = [f'{width(r)} px: {r}' for r in rows if width(r) > limit]
    if len(rows) > lines:
        bad.append(f'{len(rows)} lines')
    return done, bad


def screens(pieces: list, before: list, fresh: list) -> list:
    """Indexes of the pieces of a text-only page that must start a new screen to stay within the lines and LETTERS."""
    cuts, start = [], 0
    for i in range(1, len(pieces) + 1):
        shown = ''.join(page([pieces[start].lstrip('\n'), *pieces[start + 1:i]], before[start:i], 'full', fresh[start:i])[0])
        if i - start > 1 and (len(shown) > LETTERS or shown.count('\n') + sum(fresh[start + 1:i]) >= BOX['full'][1]):
            cut = i - 1
            while before[cut] and cut > start + 1:  # the name in front of a piece is already on the screen
                cut -= 1
            if before[cut]:
                continue
            start = cut
            cuts.append(start)
    return cuts
