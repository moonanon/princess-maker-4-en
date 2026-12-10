"""SPD images: a GIM picture (8-bit indexed, swizzled, 256 RGBA colors) plus a frame table (FRM).

    /usr/bin/python3 -I tools/gfx/spd.py dump [build/data] [reference/gfx/png]   # every file to PNG, checks repacking
"""

import struct
import sys
from pathlib import Path

from PIL import Image


def _blocks(d: bytes):
    """Offsets of the index and palette blocks' data headers."""
    found = {}
    count, = struct.unpack_from('<I', d, 8)
    _, size, gim, _ = next(e for e in (struct.unpack_from('<4I', d, 16 + 16 * i) for i in range(count)) if e[0] == 1)
    p = gim + 16
    while p < gim + size:
        kind, _, length, _, start = struct.unpack_from('<HHIII', d, p)
        if kind in (4, 5):
            found[kind] = p + start
        p += 16 if kind in (2, 3) else length  # 2 and 3 only wrap the blocks that follow
    return found[4], found[5]


def _layout(d: bytes, p: int):
    fmt, order, w, h = struct.unpack_from('<4H', d, p + 4)
    if (fmt, order) != (5, 1):
        raise ValueError(f'format {fmt}, order {order}')
    return w, h, -(-w // 16) * 16, -(-h // 8) * 8, p + struct.unpack_from('<I', d, p + 0x1C)[0]


def _order(stride: int, rows: int):
    """Linear offset of each swizzled 16-byte run."""
    return [(by + y) * stride + x for by in range(0, rows, 8) for x in range(0, stride, 16) for y in range(8)]


def read(d: bytes) -> Image.Image:
    """Paletted image; the RGBA palette is in .info['rgba']."""
    index, pal = _blocks(d)
    w, h, stride, rows, _ = _layout(d, index)
    im = Image.frombytes('P', (stride, rows), bytes(read_padded(d))).crop((0, 0, w, h))
    start = pal + struct.unpack_from('<I', d, pal + 0x1C)[0]
    rgba = d[start:start + 1024]
    im.putpalette(rgba, 'RGBA')
    im.info['rgba'] = rgba
    return im


def write(d: bytes, im: Image.Image, rgba: bytes) -> bytes:
    """The same file with new pixels (paletted, same size) and palette."""
    index, pal = _blocks(d)
    w, h, stride, rows, data = _layout(d, index)
    if im.mode != 'P' or im.size != (w, h) or len(rgba) != 1024:
        raise ValueError('need a paletted image of the same size and 256 RGBA colors')
    px, out = im.tobytes(), bytearray(d)
    old = read_padded(d)
    for y in range(h):
        old[y * stride:y * stride + w] = px[y * w:y * w + w]
    for i, o in enumerate(_order(stride, rows)):
        out[data + 16 * i:data + 16 * i + 16] = old[o:o + 16]
    start = pal + struct.unpack_from('<I', d, pal + 0x1C)[0]
    out[start:start + 1024] = rgba
    return bytes(out)


def frames(d: bytes) -> list:
    """The FRM table: per sprite, its parts as (dx, dy, x, y, w, h): drawn at offset (dx, dy), cut from (x, y, w, h)."""
    count, = struct.unpack_from('<I', d, 8)
    found = [e for e in (struct.unpack_from('<4I', d, 16 + 16 * i) for i in range(count)) if e[0] == 2]
    if not found:
        return []
    _, size, off, _ = found[0]
    f = d[off:off + size]
    n, = struct.unpack_from('<I', f, 16)
    return [[struct.unpack_from('<6h', f, o + 12 * j) for j in range(k)]
            for k, o in (struct.unpack_from('<2I', f, 20 + 8 * i) for i in range(n))]


def set_frames(d: bytes, frames: list) -> bytes:
    """The file with a new FRM table (as returned by frames()); it may be larger."""
    entry = next(16 + 16 * i for i in range(struct.unpack_from('<I', d, 8)[0])
                 if struct.unpack_from('<I', d, 16 + 16 * i)[0] == 2)
    size, off = struct.unpack_from('<2I', d, entry + 4)
    if off + size != len(d):
        raise ValueError('the frame table is not last')
    at = -(-(20 + 8 * len(frames)) // 16) * 16
    index, body = bytearray(), bytearray()
    for parts in frames:
        index += struct.pack('<2I', len(parts), at + len(body))
        body += b''.join(struct.pack('<6h', *p) for p in parts)
        body += bytes(-len(body) % 16)
    table = bytearray(d[off:off + 16]) + struct.pack('<I', len(frames)) + index
    table += bytes(at - len(table)) + body
    struct.pack_into('<I', table, 4, len(table))
    out = bytearray(d[:off]) + table
    struct.pack_into('<I', out, 4, len(out))
    struct.pack_into('<I', out, entry + 4, len(table))
    return bytes(out)


def read_padded(d: bytes) -> bytearray:
    w, h, stride, rows, data = _layout(d, _blocks(d)[0])
    px = bytearray(stride * rows)
    for i, o in enumerate(_order(stride, rows)):
        px[o:o + 16] = d[data + 16 * i:data + 16 * i + 16]
    return px


def main():
    if sys.argv[1:2] != ['dump']:
        raise SystemExit(__doc__)
    src, out = (Path(p) for p in (sys.argv[2:] + ['build/data', 'reference/gfx/png'][len(sys.argv[2:]):])[:2])
    out.mkdir(parents=True, exist_ok=True)
    files = sorted(src.glob('*.SPD'))
    for f in files:
        d = f.read_bytes()
        im = read(d)
        if write(d, im, im.info['rgba']) != d:
            raise SystemExit(f'{f.name}: repacking differs')
        png = im.convert('RGBA')
        png.putalpha(png.getchannel('A').point(lambda a: min(255, a * 2)))  # the game's opaque is 0x80
        png.save(out / f'{f.stem}.png')
    print(len(files), 'images, all repack identical')


if __name__ == '__main__':
    main()
