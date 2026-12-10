"""English lettering for the sprite-sheet images (reference/gfx/text-images.tsv).

    /usr/bin/python3 tools/gfx/redraw.py [NAME ...]     # needs Pillow; reads roms/base.iso, writes src/gfx/NAME.png

Each entry of SHEETS maps a frame number of the SPD's FRM table to its English. A label is cleared and redrawn in the
colours sampled from the old one (tools/gfx/sheet.py). Pictures with an opaque background (ENTRY4) use relabel.py's
texture healing instead.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'tools' / d) for d in ('rom', 'gfx')]
import cvm  # noqa: E402
import relabel  # noqa: E402
import schedule  # noqa: E402
import screens  # noqa: E402
import sheet  # noqa: E402
import spd  # noqa: E402
from PIL import ImageFont  # noqa: E402

TITLE = ['New Game', 'Continue', 'Options', 'Album']
YES, NO = 'Yes', 'No'

# Colours for labels drawn over art (sheet.style() samples the ones on a transparent sheet by itself)
STYLES = {
    'white': {'top': (252, 252, 248), 'bottom': (232, 232, 226), 'outline': (150, 100, 86), 'glow': None},
    'teal': {'top': (125, 252, 205), 'bottom': (70, 190, 165), 'outline': (40, 100, 100), 'glow': None},
    'pale': {'top': (180, 240, 236), 'bottom': (150, 215, 215), 'outline': (120, 150, 150), 'glow': None},
    'ghost': {'top': (205, 240, 238), 'bottom': (190, 228, 228), 'outline': (190, 175, 170), 'glow': None},
    'engraved': {'top': (125, 70, 48), 'bottom': (100, 50, 35), 'outline': (245, 215, 182), 'glow': None},
    'stat': {'top': (205, 228, 242), 'bottom': (165, 198, 222), 'outline': (112, 46, 40), 'glow': None},
    'sign': {'top': (252, 244, 214), 'bottom': (238, 220, 178), 'outline': (115, 52, 28), 'glow': None},
    'plate_pink': {'top': (250, 200, 225), 'bottom': (232, 160, 200), 'outline': (90, 30, 25), 'glow': None},
    'plate_lilac': {'top': (226, 226, 255), 'bottom': (196, 196, 240), 'outline': (90, 30, 25), 'glow': None},
    'tab_pink': {'top': (250, 196, 200), 'bottom': (236, 160, 170), 'outline': (120, 60, 70), 'glow': None},
    'tab_grey': {'top': (190, 190, 190), 'bottom': (165, 165, 165), 'outline': (70, 70, 80), 'glow': None},
    'opt_plate': {'top': (255, 230, 235), 'bottom': (245, 180, 195), 'outline': (110, 40, 30), 'glow': None},
}


def heal(box, text, st, window=None, **kw):
    """A label baked onto art: refill box from window (default: the box's surroundings) and draw text."""
    if window is None:
        x, y, w, h = box
        window = (max(0, x - 30), y, x + w + 30, y + h)
    return text, dict(kw, st=st, heal=window)


STATS = ['Stamina', 'Intellect', 'Charm', 'Pride', 'Morals', 'Grace', 'Sensitivity', 'Kindness', 'Fame', 'Combat',
         'Sorcery', 'Sin', 'Fatigue', 'Height', 'Weight', 'Bust', 'Waist', 'Hips']

# key: frame number (its first part), (frame, part), or a box (x, y, w, h); value: text or (text, options)
SHEETS = {
    'TMENU2': {i: TITLE[i % 4] for i in range(8)} | {8 + i: TITLE[i] for i in range(4)},
    'ENTRY5': {
        0: ('Your surname? (up to 6 letters)', {'px': 14.5, 'width': 262}),
        1: ("Your daughter's name? (up to 6 letters)", {'px': 14.5, 'width': 262}),
        2: ("When is your daughter's birthday?", {'px': 17}),
        3: ("When is your daughter's birthday?", {'px': 17}),
        4: ("What is your daughter's blood type?", {'px': 17}),
        5: ("What is your daughter's blood type?", {'px': 17}),
        6: ('How old are you?', {'px': 17}),
        7: ('How old are you?', {'px': 17}),
        8: ('When is your birthday?', {'px': 17}),
        9: ('When is your birthday?', {'px': 17}),
        # unit glyphs, parts of frames 13 and 14: age, year, month, day
        (248, 131, 24, 23): ('yrs', {'px': 13}),
        (248, 154, 24, 23): ('/', {'px': 18}),
        (248, 176, 24, 23): ('/', {'px': 18}),
        (248, 199, 24, 23): ('', {}),
    },
    'ENTRY6': {3: YES, 4: YES, 5: NO, 6: NO},
    'W_DIALG': {3: YES, 4: YES, 5: NO, 6: NO},
    'W_SAVE': {(1, 1): ('Save', {'px': 17}), (2, 1): ('Load', {'px': 17}),
               (33, 1): 'Back', (34, 1): 'Back', (35, 1): 'Back'},
    'W_SHOP': {
        (245, 2, 39, 15): heal((245, 2, 39, 15), 'Cancel', 'white', window='sides', px=11),
        (245, 21, 39, 15): heal((245, 21, 39, 15), 'Cancel', 'teal', window='sides', px=11),
        (245, 40, 39, 15): heal((245, 40, 39, 15), 'Cancel', 'pale', window='sides', px=11),
        (245, 60, 39, 15): heal((245, 60, 39, 15), 'Cancel', 'ghost', window='sides', px=11),
        (185, 169, 44, 19): heal((185, 169, 44, 19), 'Buy', 'engraved', window='sides', px=14),
        (241, 169, 44, 19): heal((241, 169, 44, 19), 'Sell', 'engraved', window='sides', px=14),
    },
    'W_STAT1': {(3, 2 + 15 * i + (3 if i >= 10 else 0), 56, 12): heal(
        (3, 2 + 15 * i + (3 if i >= 10 else 0), 56, 12), s, 'stat', px=9.5, cx=2, anchor='lm', width=46,
        window=(58, 2 + 15 * i + (3 if i >= 10 else 0), 76, 14 + 15 * i + (3 if i >= 10 else 0)))
        for i, s in enumerate(STATS)},
    # the panel is drawn STAT2_EXTRA px further left (tools/build.py), which keeps these clear of the values
    'W_STAT2': {(6, y, 44, 16): heal((6, y, 44, 16), t, 'plate_lilac', window='rows', px=10, cx=1, anchor='lm',
                                     width=w) for y, t, w in [(8, 'Birthday', 41), (25, 'Blood Type', 47)]},
    'W_MONEY': {(10, 7, 40, 14): heal((10, 7, 40, 14), 'Money', 'plate_pink', window='sides', px=11)},
    'W_NAME': {2: 'Balanced', 3: 'Hearty', 4: 'Graceful', 5: 'Diet'},
    'W_OPT': {**{(f, 1): (t, {'px': 14}) for f, t in [(6, 'Message'), (7, 'Message'), (4, 'Voice'), (5, 'Voice'),
                                                         (2, 'Sound FX'), (3, 'Sound FX'), (0, 'Music'), (1, 'Music')]},
              **{f: (t, {'px': 11.5}) for f, t in zip(range(19, 28), ['Fast'] * 3 + ['Normal'] * 3 + ['Slow'] * 3)},
              (8, 1): 'Back', (9, 1): 'Back', (10, 1): 'Back', (11, 1): 'Back',
              (12, 90, 102, 19): heal((12, 90, 102, 19), 'Options', 'opt_plate', window='sides', px=15)},
    'W_PLACE': {(i, 1): t for i, t in enumerate([
        'Castle Gate', 'Courtyard', 'Audience Hall', 'Plaza', 'Market', 'Highway', 'Downtown', 'Item Shop',
        'Restaurant', 'Clothier', 'Fortune Teller', 'Church', 'Hospital', 'Dark Town', 'Demon Castle',
        'Infernal Shop', 'Pandemonium', "Chinese Orc's House", 'Dragon Valley', 'Hellfire Tavern'])}
,
    'W_MAP1': {(f, 1): heal(None, t, 'sign', window='rows') for f, t in [
        (1, 'Plaza'), (2, 'Market'), (3, 'Highway'), (5, 'Item Shop'), (7, 'Clothier'), (8, 'Church'),
        (9, 'Hospital'), (10, 'Dark Town'), (11, 'Demon Castle'), (12, 'Infernal Shop'),
        (13, 'Hellfire Tavern'), (16, 'Pandemonium')]}
    | {box: heal(box, t, 'sign', window='sides') for box, t in [
        ((20, 275, 46, 22), 'Castle'), ((22, 98, 60, 22), 'Downtown'), ((22, 66, 80, 22), 'Restaurant'),
        ((22, 4, 110, 22), "Chinese Orc's House"), ((22, 35, 92, 22), 'Dragon Valley')]},
    'W_MAP2': {(i, 1): 'Go Home' for i in range(4)},
    'W_SCHD2': {3: ('Study', {'st': 'white'}), 4: ('Work', {'st': 'white'}), 5: ('Rest', {'st': 'white'}),
                6: 'Study', 7: 'Work', 8: 'Rest',
                **{9 + i: (t, {'st': st, 'px': 10.5, 'outline': 0.6, 'width': 25}) for i, (t, st) in enumerate(
                    zip(['Study', 'Work', 'Rest'] * 3, ['tab_pink'] * 3 + ['teal'] * 3 + ['tab_grey'] * 3))},
                (4, 136, 39, 15): heal((4, 136, 39, 15), 'Cancel', 'white', window='sides', px=11),
                (51, 136, 39, 15): heal((51, 136, 39, 15), 'Cancel', 'teal', window='sides', px=11),
                (5, 288, 39, 15): heal((5, 288, 39, 15), 'Cancel', 'pale', window='sides', px=11),
                (52, 288, 39, 15): heal((52, 288, 39, 15), 'Cancel', 'ghost', window='sides', px=11)},
    'ALBUM3': {i: t for i, t in enumerate(['Events', 'Vacations', 'Endings'] * 4)}
    | {(250, 3 + 20 * i - (i == 3), 40, 14): heal((250, 3 + 20 * i - (i == 3), 40, 14), 'Back', st, px=12, window='sides')
       for i, st in enumerate(['engraved', 'stat', 'pale', 'ghost'])},
}

CLIPPED = ('W_DIALG', 'ENTRY5')

# ENTRY4: the confirm page's labels, right-aligned at x 195, on paper; the question in blue below
ENTRY4_LABELS = ["Daughter's name", "Daughter's birthday", "Daughter's blood type", 'Your surname', 'Your birthday',
                 'Your age']
ENTRY4_Y = [50, 72, 93, 115, 136, 158]


def entry4(im):
    relabel.heal_box(im, (82, 38, 200, 168), window=(205, 40, 400, 170))
    relabel.heal_box(im, (140, 172, 340, 202), window=(110, 205, 380, 232))
    f = ImageFont.truetype(sheet.SERIF, round(13 * relabel.SS))
    for s, y in zip(ENTRY4_LABELS, ENTRY4_Y):
        relabel.put_text(im, 197, y + 7, s, f, (92, 52, 24, 255), anchor='rs')
    st = {'top': (255, 255, 255), 'bottom': (150, 225, 250), 'outline': (20, 90, 170), 'glow': (230, 250, 255),
          'glow_a': 230}
    im.alpha_composite(sheet.draw_label(im.size, 'Is this correct?', st, px=17, outline=1.3, glow=1.4,
                                        center=(240, 187)))


def build(name: str, w) -> 'Image':
    d = cvm.read(w, name + '.SPD')
    base = spd.read(d)
    rgba = base.info['rgba']
    im = sheet.rgba_of(base)
    if name == 'ENTRY4':
        entry4(im)
    frames = spd.frames(d)
    screens.build(name, im, frames)
    if name == 'W_SCHD3':
        im = schedule.draw(im, frames)
    for k, v in SHEETS.get(name, {}).items():
        text, kw = v if isinstance(v, tuple) else (v, {})
        kw = dict(kw)
        if isinstance(kw.get('st'), str):
            kw['st'] = STYLES[kw['st']]
        if isinstance(k, int):
            box = frames[k][0][2:]
        elif len(k) == 2:
            box = frames[k[0]][k[1]][2:]
        else:
            box = k
        before = im.copy()
        sheet.relabel_frame(im, box, text, **kw)
        if name in CLIPPED:  # frames packed edge to edge: keep the lettering inside its own frame
            x, y, w, h = box
            before.paste(im.crop((x, y, x + w, y + h)), (x, y))
            im.paste(before)
    return sheet.to_palette(im, rgba)


def main():
    names = sys.argv[1:] or ['ENTRY4', 'W_SCHD3'] + list(SHEETS) + screens.NAMES
    w = cvm.inner(open(ROOT / 'roms/base.iso', 'rb'))
    (ROOT / 'src/gfx').mkdir(exist_ok=True)
    for n in names:
        build(n, w).save(ROOT / 'src/gfx' / f'{n}.png')
        print('wrote', n)


if __name__ == '__main__':
    main()
