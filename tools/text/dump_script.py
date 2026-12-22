"""Dump every Japanese string to reference/text/*.json and check that each script rebuilds byte-identical.

    python3 -I tools/text/dump_script.py [roms/base.iso]

ROOM.G2.json / PRIME4.G2.json: [{id (code offset, hex), kind, label, speaker, jp}]. kind: text (dialogue), name
(name plate), choice, menu, string (call 1801), format (printf), suffix, other.
"page" (text only) numbers the pages: pieces with the same number share a box, "before" is
what the game prints in front of the piece ({name} = daughter, {surname}, {value} = anything else), "full" marks text-only screens.
"voice" is the line's VOICE.AFS clip number. ITEM_*.TXT.json: line lists. BOOT.BIN.json: strings in the executable.
"""

import json
import re
import sys
from bisect import bisect_right
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'tools' / d) for d in ('rom', 'text')]
import cvm  # noqa: E402
import g2  # noqa: E402
import iso  # noqa: E402

OUT = ROOT / 'reference' / 'text'
KINDS = {0x2100: 'name', 0x118F: 'choice', 0x1187: 'menu', 0x1801: 'string', 0x1807: 'format', 0x1805: 'suffix'}
CALL, TEXT, PUSH, JMP, GOSUB, END = 0x05, 0x01, 0x02, 0x07, 0x0A, 0x0E


def japanese(b: bytes) -> bool:
    return any(c >= 0x80 for c in b)


# subroutines that only draw; the text around them shares one box
DRAWS = 'funcChar', 'funcCharNP', 'funcFace', 'PassiveOfsValue', 'funcClearAddParamValue', 'item_GetPassive'


def pages(script: g2.Script) -> dict:
    """{code offset of a dialogue string: (page, 'box' or 'full', inserted)}. A page ends at a button wait, a clear, a
    window change, a return, a jump (what follows it is the other branch) or a label. inserted: the variable or format the game
    prints right before the string."""
    names = {n: o for o, n in script.labels}
    starts = set(names.values())
    quiet = {names[n] for n in DRAWS if n in names}
    number, kind, before, out = 0, 'box', '', {}
    for i, (off, op, arg) in enumerate(script.code):
        if (off in starts or op in (END, JMP) or op == GOSUB and arg not in quiet
                or op == CALL and arg in (0x1002, 0x1020, 0x1040, 0x1105, 0x2100)):
            number, before = number + 1, ''
        if off in starts or op == END:
            kind = 'box'
        if op == GOSUB and arg == names['TextFull']:
            kind = 'full'
        elif op == CALL and arg == 0x1020:  # select window: 2 is the text-only screen
            kind = 'full' if script.code[i - 1][2] == 2 else 'box'
        elif op == CALL and arg == 0x100A:
            value = script.code[i - 1][2]
            before += {2: '{name}', 3: '{surname}'}.get(value, '{value}') if script.code[i - 1][1] == 0x42 else '{value}'
        elif op == TEXT:
            out[off] = number, kind, before
            before = ''
    return out


def leads(script: g2.Script) -> set:
    """Code offsets of the dialogue strings right after which the game prints a name or number in the same page."""
    page, last, out = pages(script), None, set()
    names = {o for o, _ in script.labels}
    for off, op, arg in script.code:
        if op in (END, JMP) or off in names:
            last = None
        elif op == TEXT:
            last = off if off in page else None
        elif op == CALL and arg == 0x100A and last is not None:
            out.add(last)
            last = None
        elif op == CALL and arg in (0x1002, 0x1020, 0x1040, 0x1105, 0x2100):
            last = None
    return out


def fresh(script: g2.Script) -> set:
    """Offsets of the dialogue strings that start a new line by themselves: call 1104 waits, then breaks the line."""
    out, broke = set(), False
    for off, op, arg in script.code:
        if op == CALL and arg == 0x1104:
            broke = True
        elif op == TEXT:
            if broke:
                out.add(off)
            broke = False
    return out


def units(script: g2.Script):
    page = pages(script)
    labels = sorted(script.labels)
    starts = [o for o, _ in labels]
    speaker = voice = None
    for i, (off, op, arg) in enumerate(script.code):
        if op == END:
            speaker = voice = None
        call = next((a for _, o, a in script.code[i:i + 20] if o == CALL), None) if op == PUSH else None
        if op == CALL and arg == 0x2100:
            _, o, a = script.code[i - 1]
            speaker = a.decode('cp932') if o == PUSH else f'var{a:x}' if isinstance(a, int) else '?'
        if call == 0x1620:
            voice = arg.decode('cp932')
        if not (op == TEXT or op == PUSH and japanese(arg)):
            continue
        at = bisect_right(starts, off) - 1
        unit = {'id': f'{off:x}', 'kind': 'text' if op == TEXT else KINDS.get(call, 'other'),
                'label': labels[at][1] if at >= 0 else ''}
        if op == TEXT:
            unit['speaker'] = speaker
            unit['page'], kind, before = page[off]
            if before:
                unit['before'] = before
            if kind == 'full':
                unit['full'] = True
            if voice:
                unit['voice'] = voice
            voice = None
        unit['jp'] = arg.decode('cp932')
        yield unit


def executable(d: bytes):
    """NUL-terminated strings with kana or kanji in .data (file offset 0xFF000 on is the game's own)."""
    for m in re.finditer(rb'(?<=\0)(?:[\x81-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]|[\x20-\x7e\n])+(?=\0)', d[0xFF000:0x1092E4]):
        try:
            text = m.group().decode('cp932')
        except UnicodeDecodeError:
            continue
        if re.search('[ぁ-んァ-ヶ一-龠]{2}', text):
            yield {'id': f'{0xFF000 + m.start():x}', 'jp': text}


def save(name: str, rows: list) -> None:
    (OUT / f'{name}.json').write_text(json.dumps(rows, ensure_ascii=False, indent=1) + '\n', 'utf-8')


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with open(sys.argv[1] if len(sys.argv) > 1 else ROOT / 'roms/base.iso', 'rb') as f:
        w = cvm.inner(f)
        for name in ('PRIME4.G2', 'ROOM.G2'):
            data = cvm.read(w, name)
            script = g2.Script(data)
            if script.build() != data:
                raise SystemExit(f'{name}: rebuild differs')
            rows = list(units(script))
            save(name, rows)
            print(name, 'rebuilds identical;', dict(Counter(r['kind'] for r in rows)))
        for name in ('ITEM_NAM.TXT', 'ITEM_MSG.TXT'):
            rows = cvm.read(w, name).decode('cp932').split('\r\n')
            save(name, rows)
            print(name, len(rows))
        _, extent, size = iso.find(f, 'PSP_GAME/SYSDIR/BOOT.BIN')
        f.seek(extent * iso.SECTOR)
        rows = list(executable(f.read(size)))
        save('BOOT.BIN', rows)
        print('BOOT.BIN', len(rows))


if __name__ == '__main__':
    main()
