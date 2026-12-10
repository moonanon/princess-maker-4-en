"""Put translated lines into src/text/script-en.json.

    python3 -I tools/text/import_text.py FILE.json [--replace]

FILE is {id: English} or {"lines": {id: {"text": English}}}; ids are ROOM.G2 code offsets in hex. Lines already in the script
are kept unless --replace.
"""

import argparse
import json
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PLAIN = str.maketrans({'’': "'", '‘': "'", '“': '"', '”': '"', '—': '-', '–': '-', '…': '...'})
SYMBOLS = '♪㍍'  # the game draws the second one as a heart


def plain(s: str) -> str:
    """Letters the game's font and cp932 have."""
    return ''.join(c if c in SYMBOLS else unicodedata.normalize('NFKD', c).encode('ascii', 'ignore').decode()
                   for c in s.translate(PLAIN)).strip()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('file', type=Path)
    ap.add_argument('--replace', action='store_true')
    a = ap.parse_args()
    lines = json.loads(a.file.read_text('utf-8'))
    lines = {k: v['text'] for k, v in lines['lines'].items()} if 'lines' in lines else lines
    path = ROOT / 'src/text/script-en.json'
    english = json.loads(path.read_text('utf-8'))
    room, added = english['ROOM.G2'], 0
    for key, text in lines.items():
        at = f'{int(key, 16):x}'
        if (a.replace or at not in room) and plain(text):
            room[at], added = plain(text), added + 1
    path.write_text(json.dumps(english, ensure_ascii=False, indent=0) + '\n', 'utf-8')
    print(added, 'lines imported')


if __name__ == '__main__':
    main()
