#!/usr/bin/python3 -I
"""The build's gates. Every step reports what is wrong to one Report; tools/build.py stops at the end with the whole list.

  fail(gate, key, why)   stops the build unless src/text/known-problems.json allows it ("allowed": {"gate key": reason})
  count(what, n)         something not checked yet: stops the build only when n is above the recorded number ("counts")
  note(key, why)         worth a look, never stops: build/line-notes.txt

An allowed problem that no longer happens is reported, so the list shrinks. `build.py --accept REASON` writes the current
failures and counts into the file: for a baseline, never to get past a new fault.

The collector, the allowlist, the source, glyph, markers and style gates. The
build's own width checks report here instead of printing."""
import collections
import json
import re
import unicodedata
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
KNOWN = REPO / 'src/text/known-problems.json'
BUILD = REPO / 'build'
DRAWN = set(json.loads((Path(__file__).parent / 'widths.json').read_text('utf-8'))) | {'\n'}  # letters with a known width
KEYBOARD = {chr(0xFEE0 + c) for c in range(0x21, 0x7F)} | set('　’')      # name entry types full-width letters; the font has them all
CODES = re.compile(r'%[-+ 0#]*\d*(?:\.\d+)?[a-zA-Z%]')         # printf codes: a wrong one reads a random number or stops the game
EFFECT = re.compile(r'[+-]\d+')                              # what an item does: "Fatigue -5"
JP = re.compile(r'[ぁ-ゖァ-ヺ一-鿿々ｦ-ﾟ]')


class Report:
    def __init__(self):
        self.found, self.counts, self.notes = {}, {}, {}
        self.known = json.loads(KNOWN.read_text()) if KNOWN.exists() else {'allowed': {}, 'counts': {}}

    def fail(self, gate, key, why):
        self.found.setdefault(f'{gate} {key}', why)

    def count(self, what, n):
        self.counts[what] = self.counts.get(what, 0) + n

    def note(self, key, why):
        self.notes.setdefault(key, why)

    def accept(self, reason):
        old = self.known['allowed']
        self.known = {'allowed': {k: old[k] if old.get(k, '').endswith(f': {why}') else f'{reason}: {why}' for k, why in sorted(self.found.items())},
                      'counts': self.counts}
        KNOWN.write_text(json.dumps(self.known, ensure_ascii=False, indent=1) + '\n')

    def finish(self, stop=True):
        """Print the result; True if the build may go on."""
        allowed, was = self.known['allowed'], self.known['counts']
        new = {k: why for k, why in self.found.items() if not allowed.get(k, '').endswith(f': {why}')}
        BUILD.mkdir(exist_ok=True)
        (BUILD / 'line-notes.txt').write_text(''.join(f'{k}\t{why}\n' for k, why in self.notes.items()))
        (BUILD / 'problems.txt').write_text(''.join(f'{k}: {why}\n' for k, why in self.found.items()))
        per = collections.Counter(k.split()[0] for k in self.found)
        print(f'checks: {len(self.found)} problems ({", ".join(f"{g} {n}" for g, n in per.most_common()) or "none"}), '
              f'{len(self.found) - len(new)} of them listed; {len(self.notes)} notes in build/line-notes.txt')
        for what, n in self.counts.items():
            print(f'  {what}: {n}' + (f' (was {was[what]}: lower it with --accept)' if n < was.get(what, n) else ''))
        gone = [k for k in allowed if k not in self.found]
        if gone and stop:
            print(f'  {len(gone)} listed problems are fixed, take them out of {KNOWN.name}: ' + ', '.join(gone[:8])
                  + (' ...' if len(gone) > 8 else ''))
        over = [f'{what}: {n}, was {was.get(what, 0)}' for what, n in self.counts.items() if n > was.get(what, 0)]
        if not new and not over:
            return True
        print(f'{len(new) + len(over)} NEW PROBLEMS' + ('' if stop else ' (a test build: not stopped)'))
        for line in over + [f'{k}: {why}' for k, why in new.items()][:None if stop else 10]:
            print('  ' + line)
        return not stop



def style(jp, en):
    """House style rules a program can judge."""
    bad = []
    if not re.search(r'[A-Za-z0-9]', en):  # a box of only "...!" or "...!?": a silent gasp, kept like a silence box
        return ['more than three dots'] if re.search(r'\.{7,}', en) else []
    if re.search(r'\.{4,}', en) and not re.fullmatch(r'[.…\s]*', en):
        bad.append('more than three dots')
    if re.search(r'\.\.\.!(?!\?)', en):          # "...!?" is a cut-off question, like "...?"
        bad.append('"...!"')
    if re.match(r'\s*\.\.\.(?=\s*[A-Za-z])[^.?!]*!', en):
        bad.append('leading "..." before "!"')
    if re.search(r'[~*]', en) and not re.search(r'[~*〜～＊]', jp):
        bad.append('tilde or asterisk')
    if re.fullmatch(r'\.{7,}', en.strip()):
        bad.append('silence of more than six dots')
    return bad


def markers(jp, en):
    """What the English lost or added of the game's own codes."""
    bad = []
    old, new = ([code[-1] for code in CODES.findall(text) if code != '%%'] for text in (jp, en))  # %2d and %d read the same number
    if old != new:
        bad.append(f'codes {new}, the Japanese has {old}')
    if '%' in jp + en and '%' in CODES.sub('', en):
        bad.append('a lone %: write %% where the string has codes')
    if (old := EFFECT.findall(numbers(jp))) != (new := EFFECT.findall(numbers(en))):
        bad.append(f'effect numbers {new}, the Japanese has {old}')
    return bad


def numbers(text):
    """A text with ASCII digits and signs."""
    return unicodedata.normalize('NFKC', text).replace('−', '-')


def line(report, key, jp, en, font=frozenset()):
    """Gates on one line of English against its Japanese. font: the characters the Japanese game prints."""
    if not en.strip():                     # a label blanked on purpose
        return
    if JP.search(en):
        report.fail('source', key, 'Japanese in the English')
    if odd := sorted(set(en) - DRAWN - KEYBOARD - font):
        report.fail('glyph', key, f'the game never draws {"".join(odd)!r}')
    if faults := markers(jp, en):
        report.fail('markers', key, '; '.join(faults))
    if faults := style(jp, en):
        report.fail('style', key, '; '.join(faults))
