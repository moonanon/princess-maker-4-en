"""Replace one file in a PSP ISO 9660 image: append the new data at the end and repoint its directory record."""

import struct
from pathlib import Path

SECTOR = 2048


def _records(f, lba: int, size: int):
    f.seek(lba * SECTOR)
    data = f.read(size)
    pos = 0
    while pos < len(data):
        n = data[pos]
        if not n:  # records don't cross sectors
            pos = (pos // SECTOR + 1) * SECTOR
            continue
        name = data[pos + 33:pos + 33 + data[pos + 32]]
        extent, length = struct.unpack_from('<I4xI', data, pos + 2)
        yield lba * SECTOR + pos, name.split(b';')[0].decode('ascii', 'replace'), extent, length
        pos += n


def find(f, path: str):
    """(record offset, extent, length) of a file."""
    f.seek(16 * SECTOR + 156)
    root = f.read(34)
    record = (None, *struct.unpack_from('<I4xI', root, 2))
    for part in path.split('/'):
        record = next((r[0], r[2], r[3]) for r in _records(f, record[1], record[2]) if r[1].upper() == part.upper())
    return record


def replace(image: Path, path: str, source: Path) -> None:
    with open(image, 'r+b') as f:
        record = find(f, path)[0]
        end = f.seek(0, 2)
        lba = (end + SECTOR - 1) // SECTOR
        f.seek(lba * SECTOR)
        size = 0
        with open(source, 'rb') as src:
            while block := src.read(1 << 22):
                f.write(block)
                size += len(block)
        f.write(b'\0' * (-size % SECTOR))
        total = f.tell() // SECTOR
        f.seek(record + 2)
        f.write(struct.pack('<I', lba) + struct.pack('>I', lba) + struct.pack('<I', size) + struct.pack('>I', size))
        f.seek(16 * SECTOR + 80)  # volume size in sectors
        f.write(struct.pack('<I', total) + struct.pack('>I', total))
