#!/usr/bin/python3 -I
"""The build's gates. Every step reports what is wrong to one Report; tools/build.py stops at the end with the whole list.

  fail(gate, key, why)   stops the build unless src/text/known-problems.json allows it ("allowed": {"gate key": reason})
  count(what, n)         something not checked yet: stops the build only when n is above the recorded number ("counts")
  note(key, why)         worth a look, never stops: build/line-notes.txt

An allowed problem that no longer happens is reported, so the list shrinks. `build.py --accept REASON` writes the current
failures and counts into the file: for a baseline, never to get past a new fault.

The collector, the allowlist, the source and style gates. The
build's own width checks report here instead of printing."""
import collections
import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
KNOWN = REPO / 'src/text/known-problems.json'
BUILD = REPO / 'build'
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
        self.known = {'allowed': {k: old.get(k, f'{reason}: {why}') for k, why in sorted(self.found.items())},
                      'counts': self.counts}
        KNOWN.write_text(json.dumps(self.known, ensure_ascii=False, indent=1) + '\n')

    def finish(self, stop=True):
        """Print the result; True if the build may go on."""
        allowed, was = self.known['allowed'], self.known['counts']
        new = {k: why for k, why in self.found.items() if k not in allowed}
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
        over = [f'{what}: {n}, was {was[what]}' for what, n in self.counts.items() if n > was.get(what, n)]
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


def line(report, key, jp, en):
    """Gates on one line of English against its Japanese."""
    if not en.strip():                     # a label blanked on purpose
        return
    if JP.search(en):
        report.fail('source', key, 'Japanese in the English')
    if faults := style(jp, en):
        report.fail('style', key, '; '.join(faults))
