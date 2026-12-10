"""GAINAX "G2CD0460" compiled script (PRIME4.G2, ROOM.G2): parse to instructions and reassemble with relocation.

File: "G2CD0460" 1B, u32 source line count, u32 n + n labels (u32 code offset, string), u32 n + n u32 return points
(code offsets, indexed by op 14), 1B, code. A string is u32 length + bytes, each stored as byte + length + index.
"""

import struct

MAGIC = b'G2CD0460\x1b'
STRINGS = {0x01, 0x02}  # 01 = print dialogue, 02 = push string
JUMPS = {0x07, 0x08, 0x09, 0x0A, 0x13}  # operand is a code offset
WORDS = {0x03, 0x05, 0x14, 0x20, 0x21, 0x40, 0x41, 0x42, 0x44, 0x45, 0x51, 0x53}
BARE = {0x04, 0x06, 0x0D, 0x0E, 0x11, 0x16} | set(range(0x80, 0x100))


def decode(b: bytes) -> bytes:
    n = len(b)
    return bytes((c - n - i) & 0xFF for i, c in enumerate(b))


def encode(b: bytes) -> bytes:
    n = len(b)
    return bytes((c + n + i) & 0xFF for i, c in enumerate(b))


def _string(d: bytes, p: int):
    n, = struct.unpack_from('<I', d, p)
    if p + 4 + n > len(d):
        raise ValueError(f'string at {p:#x} runs past the end')
    return decode(d[p + 4:p + 4 + n]), p + 4 + n


class Script:
    """labels: [(offset, name)], returns: [offset], code: [[offset, op, operand]]; offsets are the original ones."""

    def __init__(self, d: bytes):
        if d[:9] != MAGIC:
            raise ValueError('not a G2CD0460 script')
        self.lines, n = struct.unpack_from('<II', d, 9)
        p = 17
        self.labels = []
        for _ in range(n):
            off, = struct.unpack_from('<I', d, p)
            name, p = _string(d, p + 4)
            self.labels.append((off, name.decode('cp932')))
        n, = struct.unpack_from('<I', d, p)
        self.returns = list(struct.unpack_from(f'<{n}I', d, p + 4))
        p += 4 + 4 * n
        if d[p] != 0x1B:
            raise ValueError('no code marker')
        base = p = p + 1
        self.code = []
        while p < len(d):
            start, op = p - base, d[p]
            if op in STRINGS:
                arg, p = _string(d, p + 1)
            elif op in JUMPS or op in WORDS:
                arg, = struct.unpack_from('<I', d, p + 1)
                p += 5
            elif op in BARE:
                arg, p = None, p + 1
            else:
                raise ValueError(f'unknown op {op:02X} at code {start:#x}')
            self.code.append([start, op, arg])
        self.size = p - base

    def build(self) -> bytes:
        new, p = {}, 0
        for off, op, arg in self.code:
            new[off] = p
            p += 5 + len(arg) if op in STRINGS else 1 if arg is None else 5
        new[self.size] = p
        out = bytearray(MAGIC + struct.pack('<II', self.lines, len(self.labels)))
        for off, name in self.labels:
            raw = name.encode('cp932')
            out += struct.pack('<II', new[off], len(raw)) + encode(raw)
        out += struct.pack(f'<I{len(self.returns)}I', len(self.returns), *(new[o] for o in self.returns)) + b'\x1b'
        for _, op, arg in self.code:
            out.append(op)
            if op in STRINGS:
                out += struct.pack('<I', len(arg)) + encode(arg)
            elif arg is not None:
                out += struct.pack('<I', new[arg] if op in JUMPS else arg)
        return bytes(out)
