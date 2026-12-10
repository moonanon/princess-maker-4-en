"""The character intro: seven sliding captions (role and voice actor), tracked, erased and written in English."""

from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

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


class Line:
    def __init__(self, video, start, end, still, box, text):
        x0, y0, x1, y1 = box
        strokes = detail(video[round(still * FPS)])[y0:y1, x0:x1]
        self.template = strokes
        self.mask = cv2.dilate((strokes > 12).astype(np.uint8) * 255, np.ones((9, 9), np.uint8))
        self.text = english(text)
        self.size = (x1 - x0, y1 - y0)
        self.at = {}  # frame number: top left of the line
        middle = round(still * FPS)
        for frames in (range(middle, round(end * FPS)), range(middle - 1, round(start * FPS) - 1, -1)):
            last, speed, lost = (x0, y0), (0, 0), 0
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
    made = lines(video)
    for n, image in enumerate(video):
        yield draw(image, n, made)


def preview(video, times):
    made = lines(video)
    for line in made:
        print(f'{line.text.width}px line tracked in {len(line.at)} frames, '
              f'{min(line.at, default=0) / FPS:.1f}-{max(line.at, default=0) / FPS:.1f}s')
    return [draw(video[round(t * FPS)], round(t * FPS), made) for t in times]
