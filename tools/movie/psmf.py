"""PSMF movies (.SFD here): MPEG program stream packs after a header, H.264 video in stream E0, audio in BD.

The video is replaced in place: every access unit keeps its byte count, so the packs, timestamps, audio and the
header's index stay as they are.
"""

import re
import struct


def slots(d: bytes) -> list:
    """(offset, length) of every video payload, in order."""
    if d[:4] != b'PSMF':
        raise ValueError('not a PSMF file')
    p, size = struct.unpack_from('>II', d, 8)
    end, out = p + size, []
    while p < end:
        if d[p:p + 3] != b'\0\0\1':
            raise ValueError(f'no start code at {p:#x}')
        sid = d[p + 3]
        n = 14 + (d[p + 13] & 7) if sid == 0xBA else 4 if sid == 0xB9 else 6 + struct.unpack_from('>H', d, p + 4)[0]
        if sid == 0xE0:
            head = 9 + d[p + 8]
            out.append((p + head, n - head))
        p += n
    return out


def video(d: bytes) -> bytes:
    return b''.join(d[at:at + n] for at, n in slots(d))


def units(es: bytes) -> list:
    """Access units (each starts with its delimiter)."""
    starts = [m.start() for m in re.finditer(rb'\x00?\x00\x00\x01\x09', es)]
    if not starts or starts[0]:
        raise ValueError('the stream does not start with an access unit delimiter')
    return [es[a:b] for a, b in zip(starts, starts[1:] + [len(es)])]


def nal_types(unit: bytes) -> list:
    return [unit[m.end()] & 31 for m in re.finditer(rb'\x00\x00\x01', unit)]


def replace(d: bytes, es: bytes) -> bytes:
    out, p = bytearray(d), 0
    for at, n in slots(d):
        out[at:at + n] = es[p:p + n]
        p += n
    if p != len(es):
        raise ValueError(f'video is {len(es)} bytes, the file holds {p}')
    return bytes(out)
