"""Scenes as readable scripts: every line a label can print, in order, with its speaker, Japanese beside English.

    python3 -I tools/text/transcript.py 'en??' 'va01*'        # globs over labels -> build/transcript.md
    python3 -I tools/text/transcript.py '*' --out FILE.md

It reads the dumped script (reference/text), so every branch is listed, one after another, not just one play.
"""

import argparse
import csv
import fnmatch
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('patterns', nargs='+')
    ap.add_argument('--out', type=Path, default=ROOT / 'build/transcript.md')
    a = ap.parse_args()
    with open(ROOT / 'reference/workflow/glossary.tsv', encoding='utf-8') as f:
        names = {r[0]: r[1] for r in csv.reader(f, delimiter='\t', quoting=csv.QUOTE_NONE) if len(r) > 1}
    names |= {'var2': 'Daughter', 'var3': 'Surname', 'var0': '(father)'}
    english = json.loads((ROOT / 'src/text/script-en.json').read_text('utf-8')).get('ROOM.G2', {})
    out, label, done, total = [], None, 0, 0
    for r in json.loads((ROOT / 'reference/text/ROOM.G2.json').read_text('utf-8')):
        if r['kind'] not in ('text', 'choice', 'menu') or not any(fnmatch.fnmatchcase(r['label'], p) for p in a.patterns):
            continue
        if r['label'] != label:
            label = r['label']
            out += ['', f'## {label}', '']
        who = {'choice': '> choice', 'menu': '> menu'}.get(r['kind']) or names.get(r.get('speaker'), r.get('speaker'))
        jp = (r.get('before', '') + r['jp']).replace('\n', ' / ')
        en = english.get(r['id'])
        done, total = done + (en is not None), total + 1
        line = f"**{who or 'Narration'}:** " + (en.replace('\n', ' / ') if en is not None else '*(untranslated)*')
        out.append(f'- `{r["id"]}` {line}  \n  {jp}')
    if not total:
        raise SystemExit('no lines for those labels')
    a.out.parent.mkdir(exist_ok=True)
    a.out.write_text('\n'.join([f'# Transcript: {" ".join(a.patterns)} ({done}/{total} in English)', *out]) + '\n', 'utf-8')
    print(a.out, f'{done}/{total}')


if __name__ == '__main__':
    main()
