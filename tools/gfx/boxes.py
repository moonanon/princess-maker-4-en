"""Wider choice and menu boxes.

The boxes are fixed-width art (W_SLCT.SPD: top cap, item row, bottom cap) and the scripts give each box's text width in
hundredths of a 24-unit cell. Each frame is widened by repeating a plain slice of the art on both sides of the
ornament, so the texture is unchanged.
"""

import struct

import spd

NARROW, WIDE = (600, 800), (1100, 1300)  # (original, new) script width
LINE = 108  # the argument after the width in the same engine call

# first frame: (extra pixels per side, start of the plain slice from the art's edge, slice length)
FRAMES = {0: (16, 20, 32), 3: (16, 10, 12)}


def widen(part, extra: int, start: int, length: int) -> list:
    dx, dy, x, y, w, h = part

    def fill(at):
        return [(at, min(length, extra - n)) for n in range(0, extra, length)]

    cuts = [(x, start), *fill(x + start), (x + start, w - 2 * start), *fill(x + w - start - length),
            (x + w - start, start)]
    out, pos = [], dx - extra
    for sx, sw in cuts:
        out.append((pos, dy, sx, y, sw, h))
        pos += sw
    return out


def art(data: bytes) -> bytes:
    """W_SLCT.SPD with the wider frames."""
    frames = spd.frames(data)
    for first, (extra, start, length) in FRAMES.items():
        for i in range(first, first + 3):
            part, = frames[i]
            frames[i] = widen(part, extra, start, length)
    return spd.set_frames(data, frames)


STAT_EXTRA = 11  # the status screen's birthday panel grows to the left by this much


def status(data: bytes) -> bytes:
    """W_STAT2.SPD with a wider birthday panel: its left part, with the labels baked in, is drawn further left (the game
    draws the values where it did). The gap is filled from a plain stretch; the rest, with the date's slash, stays."""
    frames = spd.frames(data)
    (dx, dy, x, y, w, h), = frames[0]
    cut, n = 62, STAT_EXTRA  # past the labels, before the slash
    frames[0] = [(dx - n, dy, x, y, cut, h), (dx - n + cut, dy, x + cut, y, n, h), (dx + cut, dy, x + cut, y, w - cut, h)]
    return spd.set_frames(data, frames)


def script(data: bytes) -> bytes:
    """A script with the new widths in its three box setups (one wide, two narrow)."""
    for (old, new), count in ((WIDE, 1), (NARROW, 2)):
        a, b = (struct.pack('<BIBIBI', 3, n, 3, LINE, 5, 0x118E) for n in (old, new))
        if data.count(a) != count:
            raise SystemExit(f'box width {old}: {data.count(a)} setups, expected {count}')
        data = data.replace(a, b)
    return data
