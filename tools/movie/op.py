"""The opening: its narration captions erased and written in English."""

from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import captions
import clean

FPS = 30000 / 1001
FONT = str(Path(__file__).resolve().parents[2] / 'src/font/CrimsonPro-Bold.ttf')
FADE, SMEAR = 0.2, 0.55  # the English fades; the Japanese enters and leaves as a streaking smear


def lettering(text: str, centred: bool) -> Image.Image:
    lines = text.split('\n')
    font = ImageFont.truetype(FONT, 20)
    if len(lines) == 1 and font.getlength(text) > 420:  # two even lines rather than small print
        words = text.split(' ')
        cut = min(range(1, len(words)), key=lambda i: abs(len(' '.join(words[:i])) - len(' '.join(words[i:]))))
        lines = [' '.join(words[:cut]), ' '.join(words[cut:])]
    while max(font.getlength(s) for s in lines) > 464:
        font = ImageFont.truetype(FONT, font.size - 1)
    middle = 136 if centred else 215 if len(lines) > 1 else 228  # where the Japanese sits
    layer = Image.new('RGBA', (480, 272))
    draw = ImageDraw.Draw(layer)
    for n, s in enumerate(lines):
        draw.text((240, middle + (n - (len(lines) - 1) / 2) * 24), s, font=font, anchor='mm', fill='white',
                  stroke_width=2, stroke_fill=(10, 8, 12))
    return layer


class Caption:
    def __init__(self, video, i: int):
        a, b, text = captions.OP[i]
        self.a, self.b = a, b
        self.first, self.last = round(a * FPS), min(round(b * FPS), len(video) - 1)
        centred = i in captions.CENTRED
        inner = [video[round(t * FPS)] for t in np.linspace(a + 0.3 * (b - a), a + 0.7 * (b - a), 5)]
        self.mask = clean.white_letters(inner, *((105, 170) if centred else (180, 252)))
        ys, xs = np.nonzero(self.mask)
        self.smear = np.zeros_like(self.mask)  # the whole caption area, for the frames where it streaks in and out
        if len(xs):
            self.smear[max(0, ys.min() - 13):min(272, ys.max() + 14), max(0, xs.min() - 36):min(480, xs.max() + 37)] = 255
        else:
            print(f'caption {i}: no letters found')
        def lettered(image):  # still carrying (part of) this caption
            left = clean.white_letters([image]) & self.mask
            return np.count_nonzero(left) > 0.25 * np.count_nonzero(self.mask)

        spans = [(x * FPS, y * FPS) for x, y, _ in captions.OP]
        outside = [self.first - n for n in (12, 22, 34)] + [self.last + n for n in (12, 22, 34)]  # past the streaks
        self.borrower = clean.Borrower([video[n].copy() for n in outside if 0 <= n < len(video)
                                        and not any(x - 6 <= n < y + 6 for x, y in spans) and not lettered(video[n])])
        self.text = lettering(text, centred)

    def frame(self, image: np.ndarray, t: float) -> np.ndarray:
        steady = self.a + SMEAR <= t < self.b - SMEAR
        if steady:
            done = clean.fill(image, self.mask, self.borrower)
        else:
            done = self.borrower.fill(image, self.smear, slack=1.8)
            done = clean.smooth(image, self.smear) if done is None else done
        strength = max(0.0, min(1.0, (t - self.a - 0.15) / FADE, (self.b - 0.1 - t) / FADE))
        out = Image.fromarray(cv2.cvtColor(done, cv2.COLOR_BGR2RGB))
        out.paste(self.text, (0, 0), self.text.getchannel('A').point(lambda v: round(v * strength)))
        return cv2.cvtColor(np.asarray(out), cv2.COLOR_RGB2BGR)


def frames(video):
    """Every frame of the finished movie."""
    made = [Caption(video, i) for i in range(len(captions.OP))]
    for n, image in enumerate(video):
        t = n / FPS
        now = next((c for c in made if c.a <= t < c.b), None)
        yield now.frame(image.copy(), t) if now else image
