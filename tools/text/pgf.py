"""Letter advances of a PSP system font (PGF revision 2, such as jpn0.pgf), in 1/64 px at the font's own size."""

import struct
from pathlib import Path


def advances(path: Path, chars: str) -> dict:
    d = path.read_bytes()
    if d[4:8] != b'PGF0' or struct.unpack_from('<I', d, 8)[0] != 2:
        raise ValueError('not a revision 2 PGF')
    map_len, ptr_len, map_bits, ptr_bits = struct.unpack_from('<4I', d, 0x10)
    first, = struct.unpack_from('<H', d, 0xB6)
    scale, dims, xs, ys, adv = struct.unpack_from('<H4B', d, 0x100)
    p = struct.unpack_from('<H', d, 2)[0] + 8 * (dims + xs + ys)
    table = [struct.unpack_from('<i', d, p + 8 * i)[0] for i in range(adv)]
    charmap = p + 8 * adv
    pointers = charmap + (map_len * map_bits + 31) // 32 * 4
    glyphs = pointers + (ptr_len * ptr_bits + 31) // 32 * 4

    def bits(base, at, n):
        start = base + at // 8
        return int.from_bytes(d[start:start + 8], 'little') >> at % 8 & (1 << n) - 1

    out = {}
    for c in chars:
        glyph = bits(charmap, (ord(c) - first) * map_bits, map_bits)
        at = bits(pointers, glyph * ptr_bits, ptr_bits) * scale * 8
        flags = bits(glyphs, at + 42, 6)
        at += 64  # size, box, flags, shadow
        for flag, full in ((4, 64), (8, 64), (16, 64)):  # dimension, x and y adjust: table index or value
            at += 8 if flags & flag else full
        out[c] = table[bits(glyphs, at, 8)] if flags & 32 else bits(glyphs, at, 32)
    return out
