"""What each ending asks for, read from the game's own files (build/data; run tools/rom/cvm.py extract first).

    python3 -I tools/text/endings.py

GetEndingNo in ROOM.G2 goes through the endings in ORDER and takes the first whose tests all pass. Each ending has 18
stat tests in endingTbl (stats listed in endingParamTbl), packed in PRIME4.G2M: a count n > 0 repeats the next value n
times, n < 0 is followed by -n values, n = 0 ends (the rest is zero). A test of 400 means "at least 400", -99 "at most
99", 1003 "at most stat 3", 0 none. The event and job tests are code in GetEndingNo; ENDINGS.md lists them.
"""

import struct
from pathlib import Path

ORDER = '39 05 10 17 02 14 04 42 34 01 30 18 21 08 12 25 22 38 15 07 36 19 23 26 35 37 31 27 29 24 13 16 28 20 32 03 33'.split()
STATS = {0: 'Stamina', 1: 'Intellect', 2: 'Charm', 3: 'Pride', 4: 'Morals', 5: 'Grace', 6: 'Sensitivity', 7: 'Kindness',
         8: 'Fame', 9: 'Combat', 10: 'Sorcery', 11: 'Sin', 18: 'Demon', 19: 'Trust (Father)', 20: 'Trust (Charles)',
         21: 'Trust (Valois)', 22: 'Trust (Lee)', 26: 'Trust (Cube)'}


def unpack(data: bytes, at: int, count: int) -> list:
    out = []
    while len(out) < count:
        n, value = struct.unpack_from('<2i', data, at)
        if abs(n) > count - len(out):
            raise ValueError('no table here')
        if n > 0:
            out += [value] * n
            at += 8
        elif n < 0:
            out += struct.unpack_from(f'<{-n}i', data, at + 4)
            at += 4 - 4 * n
        else:  # the rest is zero
            out += [0] * (count - len(out))
    return out


def table() -> dict:
    data = (Path(__file__).resolve().parents[2] / 'build/data/PRIME4.G2M').read_bytes()
    for start in range(0x1000, 0x1400):  # 1340 constants; the stats tested are numbers 656 to 673
        try:
            values = unpack(data, start, 1340)
        except (ValueError, struct.error):
            continue
        if len(values) == 1340 and sorted(values[656:674]) == sorted(STATS):
            stats, tests = values[656:674], values[674:]
            return {e: {s: t for s, t in zip(stats, tests[18 * i:18 * i + 18]) if t} for i, e in enumerate(ORDER)}
    raise SystemExit('ending table not found')


def words(stat: int, test: int) -> str:
    if test >= 1000:
        return f'{STATS[stat]} no higher than {STATS[test - 1000]}'
    return f'{STATS[stat]} {test}+' if test > 0 else f'{STATS[stat]} {-test} or less'


if __name__ == '__main__':
    for ending, tests in table().items():
        print(f'en{ending}:', ', '.join(words(*t) for t in tests.items()) or 'no tests')
