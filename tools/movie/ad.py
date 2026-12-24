"""The character intro: seven sliding captions (role and voice actor), tracked, erased and written in English, the job
cards' titles (cards.py), and subtitles for the song."""

from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import cards
import clean

FPS = 30000 / 1001
FONT = str(Path(__file__).resolve().parents[2] / 'src/font/Nunito-Bold.ttf')
PAD = 240  # captions slide in from off screen

# (start, end, a time the lines sit still, (box, English) per line); boxes are x0, y0, x1, y1 at that time
CAPTIONS = [
    (30.6, 36.9, 34.0, [((82, 176, 112, 199), 'Daughter'), ((34, 218, 164, 245), 'Nana Mizuki')]),
    (36.6, 43.0, 39.5, [((320, 180, 405, 207), 'Lise'), ((302, 215, 435, 244), 'Ayako Kawasumi')]),
    (42.6, 49.0, 46.5, [((35, 181, 207, 210), 'Christina'), ((54, 221, 188, 250), 'Rie Kugimiya')]),
    (49.0, 55.0, 52.0, [((313, 181, 400, 209), 'Marie'), ((261, 217, 424, 248), 'Maria Yamamoto')]),
    (55.0, 61.4, 57.5, [((74, 180, 192, 209), 'Charles'), ((60, 219, 194, 249), 'Takahiro Sakurai')]),
    (61.1, 67.4, 65.0, [((338, 182, 394, 209), 'Lee'), ((280, 219, 438, 251), 'Yumiko Kobayashi')]),
    (67.1, 73.2, 70.5, [((70, 180, 186, 209), 'Valois'), ((66, 217, 198, 247), 'Hiroki Takahashi')]),
]
AGAIN = {'Lee': (61.9, (150, 230))}  # a second time and place to follow a line from, where it is lost on the way

# The song: (start, end, place, English). While the captions above stand at the bottom, a line is at the top, on the
# side away from the character; elsewhere it is at the bottom.
SONG = [
    (2.9, 8.9, 'low', 'Cradled deep in the forest, a young girl lies asleep.'),
    (9.0, 15.6, 'low', 'What is it that she sees with those innocent eyes?'),
    (27.8, 31.2, 'left', 'She prays to the sky'),
    (31.3, 36.2, 'left', 'for the ache of old sorrows'),
    (36.6, 41.1, 'right', 'to melt from memory,'),
    (41.3, 44.9, 'right', 'and for all things'),
    (45.0, 49.3, 'left', 'to be at peace again.'),
    (53.3, 59.3, 'left', 'Flowers bloom, birds take wing,'),
    (59.7, 61.5, 'left', 'and life goes on,'),
    (61.7, 65.4, 'right', 'nurtured by the earth.'),
    (67.5, 72.9, 'left', 'This love that overflows in me'),
    (73.2, 79.8, 'low', 'I give to the wind that guides you on your way.'),
    (79.9, 86.6, 'low', 'Holding light and darkness close, the young girl sings.'),
    (86.9, 93.3, 'low', 'What is it that she weaves with those lips of hers?'),
    (93.6, 99.6, 'low', 'Her heart, so clear, is a mirror made of glass.'),
    (99.9, 105.8, 'low', 'She keeps it safe, so that it never clouds.'),
]
PLACES = {'low': (240, 254, 'mm'), 'left': (14, 18, 'lm'), 'right': (466, 18, 'rm')}
FADE = 0.2

def detail(image: np.ndarray) -> np.ndarray:
    """The thin strokes only, so the match follows the lettering over any background."""
    g = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY).astype(np.float32)
    return g - cv2.GaussianBlur(g, (0, 0), 3)


def english(text: str) -> Image.Image:
    font = ImageFont.truetype(FONT, 22)
    w = int(font.getlength(text)) + 24
    mask = Image.new('L', (w, 40))
    ImageDraw.Draw(mask).text((w / 2, 20), text, font=font, anchor='mm', fill=255, stroke_width=1)
    glow = mask.filter(ImageFilter.GaussianBlur(3)).point(lambda v: min(255, v * 3))
    out = Image.new('RGBA', (w, 40))
    out.paste((40, 200, 245, 255), mask=glow)
    thin = Image.new('L', (w, 40))
    ImageDraw.Draw(thin).text((w / 2, 20), text, font=font, anchor='mm', fill=255)
    out.paste((225, 253, 255, 255), mask=thin)
    return out



def sung(place: str, text: str) -> Image.Image:
    layer = Image.new('RGBA', (480, 272))
    x, y, anchor = PLACES[place]
    ImageDraw.Draw(layer).text((x, y), text, font=ImageFont.truetype(FONT, 17), anchor=anchor, fill='white',
                               stroke_width=2, stroke_fill=(20, 30, 60))
    return layer


def song(image: np.ndarray, t: float, made: list) -> np.ndarray:
    for (start, end, *_), layer in zip(SONG, made):
        if start <= t < end:
            strength = max(0.0, min(1.0, (t - start) / FADE, (end - t) / FADE))
            out = Image.fromarray(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
            out.paste(layer, (0, 0), layer.getchannel('A').point(lambda v: round(v * strength)))
            return cv2.cvtColor(np.asarray(out), cv2.COLOR_RGB2BGR)
    return image


class Line:
    def __init__(self, video, start, end, still, box, text):
        x0, y0, x1, y1 = box
        strokes = detail(video[round(still * FPS)])[y0:y1, x0:x1]
        self.template = strokes
        self.mask = cv2.dilate((strokes > 12).astype(np.uint8) * 255, np.ones((9, 9), np.uint8))
        self.text = english(text)
        self.size = (x1 - x0, y1 - y0)
        self.at = {}  # frame number: top left of the line
        self.follow(video, start, end, still, (x0, y0))
        if text in AGAIN:
            self.follow(video, start, end, *AGAIN[text])
        seen = sorted(self.at)
        for a, b in zip(seen, seen[1:]):  # where two lines cross, neither is found: straight on
            for n in range(a + 1, b):
                self.at[n] = tuple(round(p + (q - p) * (n - a) / (b - a)) for p, q in zip(self.at[a], self.at[b]))

    def follow(self, video, start, end, still, place):
        """Find the line in every frame it can be followed to from `place` at the time `still`, forwards and backwards."""
        middle = round(still * FPS)
        for frames in (range(middle, round(end * FPS)), range(middle - 1, round(start * FPS) - 1, -1)):
            last, speed, lost = place, (0, 0), 0
            for n in frames:
                found = self.find(video[n], (last[0] + speed[0], last[1] + speed[1]))
                if found:
                    speed = (found[0] - last[0], found[1] - last[1])
                    last, lost = found, 0
                    self.at[n] = found
                else:
                    lost += 1
                    if lost > 8:
                        break

    def find(self, image, guess):
        """Where the line is near `guess`, or None."""
        wide = cv2.copyMakeBorder(detail(image), PAD, PAD, PAD, PAD, cv2.BORDER_CONSTANT)
        w, h = self.size
        x, y = int(guess[0]) + PAD, int(guess[1]) + PAD
        x0, y0 = max(0, x - 45), max(0, y - 30)
        area = wide[y0:y + h + 30, x0:x + w + 45]
        if area.shape[0] < h or area.shape[1] < w:
            return None
        score = cv2.matchTemplate(area, self.template, cv2.TM_CCOEFF_NORMED)
        _, best, _, at = cv2.minMaxLoc(score)
        return (x0 + at[0] - PAD, y0 + at[1] - PAD) if best > 0.3 else None

    def hole(self, n: int, mask: np.ndarray) -> None:
        x, y = self.at[n]
        h, w = self.mask.shape
        ax, ay, bx, by = max(0, x), max(0, y), min(480, x + w), min(272, y + h)
        if bx > ax and by > ay:
            mask[ay:by, ax:bx] |= self.mask[ay - y:by - y, ax - x:bx - x]


def lines(video):
    return [Line(video, start, end, still, box, text)
            for start, end, still, parts in CAPTIONS for box, text in parts]


def draw(image: np.ndarray, n: int, made: list) -> np.ndarray:
    now = [line for line in made if n in line.at]
    if not now:
        return image
    mask = np.zeros(image.shape[:2], np.uint8)
    for line in now:
        line.hole(n, mask)
    out = Image.fromarray(cv2.cvtColor(clean.fill(image.copy(), mask), cv2.COLOR_BGR2RGB))
    for line in now:
        x, y = line.at[n]
        at = (x + line.size[0] // 2 - line.text.width // 2, y + line.size[1] // 2 - 20)
        out.paste(line.text, at, line.text)
    return cv2.cvtColor(np.asarray(out), cv2.COLOR_RGB2BGR)


def frames(video):
    made, plates, words = lines(video), cards.cards(video), [sung(*s[2:]) for s in SONG]
    for n, image in enumerate(video):
        yield song(cards.draw(draw(image, n, made), n, plates), n / FPS, words)


def preview(video, times):
    made = lines(video)
    for line in made:
        print(f'{line.text.width}px line tracked in {len(line.at)} frames, '
              f'{min(line.at, default=0) / FPS:.1f}-{max(line.at, default=0) / FPS:.1f}s')
    plates, words = cards.cards(video), [sung(*s[2:]) for s in SONG]
    return [song(cards.draw(draw(video[round(t * FPS)], round(t * FPS), made), round(t * FPS), plates), t, words) for t in times]
