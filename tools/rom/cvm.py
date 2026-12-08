"""DATA.BIN is a CRI CVM: a 0x1800-byte header (CVMH, ZONE) and then a plain ISO 9660 image with 1,320 flat files.

    python3 -I tools/rom/cvm.py extract [roms/base.iso] [build/data]
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import iso  # noqa: E402

HEADER = 0x1800
DATA = 'PSP_GAME/USRDIR/DATA.BIN'


class Window:
    """Seekable view of a file from a base offset, so iso.py can read the inner image in place."""

    def __init__(self, f, base: int):
        self.f, self.base = f, base

    def seek(self, pos: int):
        return self.f.seek(self.base + pos) - self.base

    def read(self, n: int) -> bytes:
        return self.f.read(n)


def inner(f) -> Window:
    """The image inside DATA.BIN, given the open PSP disc image."""
    base = iso.find(f, DATA)[1] * iso.SECTOR
    f.seek(base)
    if f.read(4) != b'CVMH':
        raise ValueError('DATA.BIN is not a CVM')
    return Window(f, base + HEADER)


def files(w: Window):
    """{name: (record offset, extent, length)} of the inner image; a path part is upper-cased by the game."""
    import struct
    w.seek(16 * iso.SECTOR + 156)
    lba, size = struct.unpack_from('<I4xI', w.read(34), 2)
    return {n: (r, e, s) for r, n, e, s in iso._records(w, lba, size) if n not in ('\0', '\1')}


def read(w: Window, name: str) -> bytes:
    _, extent, size = files(w)[name]
    w.seek(extent * iso.SECTOR)
    return w.read(size)


if __name__ == '__main__':
    if sys.argv[1:2] != ['extract']:
        raise SystemExit(__doc__)
    image, out = (sys.argv[2:] + ['roms/base.iso', 'build/data'][len(sys.argv[2:]):])[:2]
    Path(out).mkdir(parents=True, exist_ok=True)
    with open(image, 'rb') as f:
        w = inner(f)
        for name, (_, extent, size) in files(w).items():
            w.seek(extent * iso.SECTOR)
            Path(out, name).write_bytes(w.read(size))
    print(len(list(Path(out).iterdir())), 'files in', out)
