"""Build the patched disc image: build/princess-maker-4-en.iso from roms/base.iso and src/text/script-en.json.

    python3 -I tools/build.py [--text FILE.json] [--out FILE.iso]

The text file is {"ROOM.G2": {"<code offset hex>": "English", ...}, "ITEM_NAM.TXT": {"<line>": "English"}, "BOOT.BIN":
{"<file offset hex>": "English"}, ...}; script offsets come from tools/text/dump_script.py.
Files are rewritten in place. ROOM.G2 may grow over TEST.G2 (developers' script) that follows it on the disc.
"""

import argparse
import json
import shutil
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'tools' / d) for d in ('rom', 'text', 'exe', 'gfx')]
import boxes  # noqa: E402
import checks  # noqa: E402
import cvm  # noqa: E402
import dump_script  # noqa: E402
import g2  # noqa: E402
import iso  # noqa: E402
import menuwidth  # noqa: E402
import patch_eboot  # noqa: E402
import schedule  # noqa: E402
import spd  # noqa: E402
import wrap  # noqa: E402
from iso import SECTOR  # noqa: E402

TITLE = 'Princess Maker 4 Portable'  # the name the console shows
misfits = []  # lines too long for their box or page; listed after the build (none in a release)
SPILL = {'ROOM.G2': 'TEST.G2'}  # file: the unused file after it whose sectors it may take


def room(files: dict, name: str) -> int:
    """Bytes a file may use: up to the next file on the disc, or past the one it may spill over."""
    last = SPILL.get(name, name)
    after = min(e for _, e, _ in files.values() if e > files[last][1])
    return (after - files[name][1]) * SECTOR


def write(f, w, name: str, data: bytes) -> None:
    files = cvm.files(w)
    record, extent, _ = files[name]
    limit = room(files, name)
    if len(data) > limit:
        raise SystemExit(f'{name}: {len(data)} bytes, room for {limit}')
    w.seek(extent * SECTOR)
    f.write(data + b'\0' * (-len(data) % SECTOR))
    w.seek(record + 10)
    f.write(struct.pack('<I', len(data)) + struct.pack('>I', len(data)))
    print(f'{name}: {len(data)} of {limit} bytes')


def spaced(script: g2.Script, english: dict) -> dict:
    """English with a space on either side of every name or number the game prints between two pieces, and between two
    pieces printed on the same line."""
    out, last, fresh = dict(english), {}, dump_script.fresh(script)
    for off, (number, _, before) in dump_script.pages(script).items():
        at = f'{off:x}'
        if before and at in out:
            left = last.get(number)
            if left in out and out[left] and out[left][-1] not in ' \n("\'-':
                out[left] += ' '
            if out[at][:1].isalnum() and out[at].split()[0] != 'G':
                out[at] = ' ' + out[at]
        elif off not in fresh and number in last and at in out and out.get(last[number]):
            if not out[last[number]][-1].isspace() and not out[at][:1].isspace():
                out[last[number]] += ' '
        last[number] = at
    for off in dump_script.leads(script):
        if out.get(f'{off:x}', ' ')[-1] not in ' \n("\'-':
            out[f'{off:x}'] += ' '
    return out


def glued(script: g2.Script) -> dict:
    """{how many strings come before it: text} of the finished dialogue that touches a printed name or number without a space."""
    out, order = {}, [off for off, op, _ in script.code if op in g2.STRINGS]
    text = {off: arg.decode('cp932', 'replace') for off, op, arg in script.code if op in g2.STRINGS}
    letter = lambda c: c.isascii() and c.isalnum()
    after, before = dump_script.pages(script), dump_script.leads(script)
    for i, off in enumerate(order):
        t = text[off]
        if (off in after and after[off][2] and letter(t[:1]) and t.split()[0] != 'G') or (off in before and letter(t[-1:])):
            out[i] = t
    return out


def layout(script: g2.Script, english: dict):
    """English with the dialogue wrapped, and the strings to clear the screen before. Notes text that does not fit.
    A page is checked once all of it is there."""
    out, groups, problems, clears, fresh = dict(english), {}, [], set(), dump_script.fresh(script)
    for off, (number, kind, before) in dump_script.pages(script).items():
        groups.setdefault((number, kind), []).append((f'{off:x}', before.count('{'), off in fresh))
    for (_, kind), pieces in groups.items():
        ids = [i for i, _, _ in pieces]
        if all(i in english for i in ids):
            texts, names, new = [english[i] for i in ids], [n for _, n, _ in pieces], [f for _, _, f in pieces]
            cuts = wrap.screens(texts, names, new) if kind == 'full' else []
            clears.update(ids[c] for c in cuts)
            for a, b in zip([0, *cuts], [*cuts, len(ids)]):
                first = texts[a].lstrip('\n') if a else texts[a]
                done, bad = wrap.page([first, *texts[a + 1:b]], names[a:b], kind, new[a:b])
                out.update(zip(ids[a:b], done))
                if sum(map(len, done)) > wrap.LETTERS:
                    bad.append('too many letters for one screen')
                problems += [f'{ids[a]}: {p}' for p in bad]
    if problems:
        misfits.extend(problems)
    return out, clears


def fits(script: g2.Script, english: dict) -> None:
    """Notes a choice or menu item wider than the box its script last set up."""
    cells, width, setups = {}, None, {}
    for i, (_, op, arg) in enumerate(script.code):
        if op == 0x05 and arg == 0x118E:
            setups[i] = next(new for old, new in (boxes.WIDE, boxes.NARROW) if script.code[i - 2][2] in (old, new))
    starts = sorted(o for o, _ in script.labels)
    for i, new in setups.items():
        cells[max(o for o in starts if o <= script.code[i][0])] = new // 100
    problems = []
    for i, (off, op, arg) in enumerate(script.code):
        if op == 0x0A and arg in cells:
            width = cells[arg]
        text = english.get(f'{off:x}')
        call = next((a for _, o, a in script.code[i:i + 20] if o == 0x05), None) if op == 0x02 else None
        if text is not None and call in (0x118F, 0x1187):
            units = sum(map(menuwidth.px, text))
            limit = (width or boxes.WIDE[1] // 100) * 24
            if units > limit:
                problems.append(f'{off:x}: "{text}" is {units} wide, box {limit}')
    if problems:
        misfits.extend(problems)


def insert(data: bytes, english: dict) -> bytes:
    script = g2.Script(data)
    fits(script, english)
    todo, clears = layout(script, spaced(script, english))
    code = []
    for ins in script.code:
        if f'{ins[0]:x}' in clears:
            code += [[None, 0x06, None], [None, 0x05, 0x1002]]  # call 1002 (clear) with no arguments
        code.append(ins)
        text = todo.pop(f'{ins[0]:x}', None)
        if text is not None:
            if ins[1] not in g2.STRINGS:
                raise SystemExit(f'{ins[0]:x} is not a string')
            ins[2] = text.encode('cp932', 'replace')  # the glyph gate stops the build on a letter that is replaced
    if todo:
        raise SystemExit(f'no string at {sorted(todo)[:5]}')
    script.code = code
    return script.build()


def table(data: bytes, english: dict) -> bytes:
    """ITEM_NAM.TXT / ITEM_MSG.TXT: one CRLF line per item, line 0 empty. english maps line number to text."""
    lines = data.decode('cp932').split('\r\n')
    for key, text in english.items():
        i = int(key)
        if not 0 < i < len(lines) - (lines[-1] == ''):
            raise SystemExit(f'no line {i}')
        lines[i] = text.replace('\n', '\\n')
    return '\r\n'.join(lines).encode('cp932', 'replace')


def strings(data: bytes, english: dict) -> bytes:
    """BOOT.BIN strings by file offset; each must fit its original bytes plus the zero padding after them."""
    out = bytearray(data)
    for key, text in english.items():
        at = int(key, 16)
        end = data.index(0, at)
        room = end
        while room < len(data) and data[room] == 0:
            room += 1
        room -= at + 1  # keep one terminator
        new = text.encode('cp932', 'replace')
        if len(new) > room:
            raise SystemExit(f'BOOT.BIN {key}: {len(new)} bytes, room for {room}')
        out[at:at + room + 1] = new.ljust(room + 1, b'\0')
    return bytes(out)


def original(data: bytes, name: str, keys) -> dict:
    """{key: Japanese} of a text file's strings, keyed as in script-en.json."""
    if name == 'BOOT.BIN':
        return {k: data[int(k, 16):data.index(0, int(k, 16))].decode('cp932', 'replace') for k in keys}
    if name.endswith('.TXT'):
        return {str(i): text for i, text in enumerate(data.decode('cp932').split('\r\n'))}
    return {f'{off:x}': arg.decode('cp932', 'replace') for off, op, arg in g2.Script(data).code if op in g2.STRINGS}


def code(f, english: dict) -> None:
    """Write the patched BOOT.BIN in place of EBOOT.BIN (it is slightly smaller)."""
    _, extent, size = iso.find(f, 'PSP_GAME/SYSDIR/BOOT.BIN')
    f.seek(extent * SECTOR)
    data = strings(patch_eboot.patch(f.read(size)), english)
    record, extent, size = iso.find(f, 'PSP_GAME/SYSDIR/EBOOT.BIN')
    f.seek(extent * SECTOR)
    f.write(data.ljust(size, b'\0'))
    f.seek(record + 10)
    f.write(struct.pack('<I', len(data)) + struct.pack('>I', len(data)))


def param_sfo(data: bytes, title: str) -> bytes:
    """PARAM.SFO with its TITLE entry (UTF-8, room fixed by the entry's max length) set to title."""
    out = bytearray(data)
    keys, values, count = struct.unpack_from('<III', data, 8)
    for k in range(count):
        at = 20 + 16 * k
        name, _, _, room, offset = struct.unpack_from('<HHIII', data, at)
        if data[keys + name:data.index(0, keys + name)] == b'TITLE':
            raw = title.encode('utf-8') + b'\0'
            if len(raw) > room:
                raise SystemExit(f'PSP title too long: {title!r}')
            struct.pack_into('<I', out, at + 4, len(raw))
            out[values + offset:values + offset + room] = raw.ljust(room, b'\0')
            return bytes(out)
    raise SystemExit('PARAM.SFO has no TITLE')


def console_title(f) -> None:
    """The game's name in the PSP's own menu."""
    _, extent, size = iso.find(f, 'PSP_GAME/PARAM.SFO')
    f.seek(extent * SECTOR)
    data = param_sfo(f.read(size), TITLE)
    f.seek(extent * SECTOR)
    f.write(data)


def pictures(f, w) -> None:
    """Pack every src/gfx/NAME.png (paletted, same size and palette as the original) into NAME.SPD."""
    from PIL import Image
    for png in sorted((ROOT / 'src/gfx').glob('*.png')):
        name = png.stem + '.SPD'
        old = cvm.read(w, name)
        write(f, w, name, spd.write(old, Image.open(png), spd.read(old).info['rgba']))


def movies(f, w) -> None:
    """The subtitled videos tools/movie/make.py has made, over the originals (same size)."""
    for movie in sorted((ROOT / 'build/movie').glob('*.SFD')):
        write(f, w, movie.name, movie.read_bytes())


def widen(f, w) -> None:
    """Wider choice and menu boxes: the art, and the widths in the two scripts that set boxes up."""
    write(f, w, 'W_SLCT.SPD', boxes.art(cvm.read(w, 'W_SLCT.SPD')))
    for name in ('ROOM.G2', 'PRIME4.G2'):
        write(f, w, name, boxes.script(cvm.read(w, name)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--text', type=Path, default=ROOT / 'src/text/script-en.json')
    ap.add_argument('--out', type=Path, default=ROOT / 'build/princess-maker-4-en.iso')
    ap.add_argument('--accept', metavar='REASON', help='write the current problems to src/text/known-problems.json (a baseline only)')
    a = ap.parse_args()
    texts = json.loads(a.text.read_text('utf-8'))
    report = checks.Report()
    with open(ROOT / 'roms/base.iso', 'rb') as f:
        _, extent, size = iso.find(f, 'PSP_GAME/SYSDIR/BOOT.BIN')
        f.seek(extent * SECTOR)
        boot, w = f.read(size), cvm.inner(f)
        japanese = {name: original(boot if name == 'BOOT.BIN' else cvm.read(w, name), name, english) for name, english in texts.items()}
    font = {c for strings in japanese.values() for text in strings.values() for c in text}
    for name, english in texts.items():
        for key, text in english.items():
            if (jp := japanese[name].get(key)) is None:
                report.fail('fit', f'{name}:{key}', 'the game has no string there')
            else:
                checks.line(report, f'{name}:{key}', jp, text, font)
    shutil.copyfile(ROOT / 'roms/base.iso', a.out)
    with open(a.out, 'r+b') as f:
        code(f, texts.get('BOOT.BIN', {}))
        console_title(f)
        w = cvm.inner(f)
        for name, english in texts.items():
            if name == 'BOOT.BIN':
                continue
            data = cvm.read(w, name)
            before = len(misfits)
            if name.endswith('.TXT'):
                data = table(data, english)
            else:
                keys = [f'{off:x}' for off, op, _ in g2.Script(data).code if op in g2.STRINGS]
                data = insert(data, english)
                for i, text in glued(g2.Script(data)).items():
                    report.fail('join', f'{name}:{keys[i]}', f'no space beside a printed name: {text!r}')
            for m in misfits[before:]:
                key, _, why = m.partition(': ')
                report.fail('fit', f'{name}:{key}', why)
            write(f, w, name, data)
        pictures(f, w)
        movies(f, w)
        widen(f, w)
        write(f, w, 'W_STAT2.SPD', boxes.status(cvm.read(w, 'W_STAT2.SPD')))
        write(f, w, 'W_SCHD3.SPD', spd.set_frames(cvm.read(w, 'W_SCHD3.SPD'), schedule.layout()[1]))
    print(a.out)
    if not any((ROOT / 'build/movie').glob('*.SFD')):
        print('videos left in Japanese: make them first with tools/movie/make.py')
    if misfits:
        listing = a.out.with_suffix('.misfits.txt')
        listing.write_text('\n'.join(misfits) + '\n', 'utf-8')
        print(f'{len(misfits)} lines do not fit: {listing}')
    if a.accept:
        report.accept(a.accept)
    if not report.finish():
        a.out.unlink(missing_ok=True)
        raise SystemExit('build stopped: fix the problems above or list them with a reason in src/text/known-problems.json')


if __name__ == '__main__':
    main()
