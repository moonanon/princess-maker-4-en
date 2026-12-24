"""The job cards that cross the end of the character intro: their titles in English, on the moving cards.

Every card is the same green plate. A title is taken off with the plate of the card whose title is shortest, the English
is lettered on it, and the result follows the card through every frame it can be seen in (place, size and tilt).
The Tavern card's title is never in the picture."""

from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONT = str(Path(__file__).resolve().parents[2] / 'src/font/Nunito-Bold.ttf')
CARDS = [  # a frame that shows it whole, left, top and right edge of the plate there, the title
    (2500, 208, 93, 294, 'Market'),
    (2530, 140, 69, 238, 'Art Assistant'),
    (2562, 145, 99, 243, 'Housework'),
    (2600, 210, 83, 317, 'Tutor'),
    (2652, 312, 41, 386, 'Woodcutter'),
    (2690, 219, 100, 292, 'Babysitting'),
    (2730, 218, 74, 312, 'Church'),
    (2762, 170, 152, 259, 'Maid'),
    (2800, 175, 129, 270, 'Diner'),
    (2846, 104, 122, 217, 'Inn'),
    (2900, 144, 20, 256, 'Maid Tavern'),
    (2962, 185, 43, 268, 'Casino'),
    (2990, 115, 85, 191, 'Shady Tavern'),
]
PLAIN = 9                      # the card the empty plate is made from
W, H, EDGE = 400, 132, 24      # the top of a plate, drawn large; EDGE is what is kept around it
BAND = (30, 20, 370, 106)      # of that, what a title may cover: inside the frame, above the pictures
INK, LINE = (176, 228, 128), (84, 134, 92)
LEAST = 0.80                   # how well a card must match to be followed on


def grey(image: np.ndarray) -> np.ndarray:
    return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY).astype(np.float32)


def upright(image: np.ndarray, x0: float, y0: float, x1: float, tilt=0.0) -> tuple:
    """The top of a plate, W wide, and the map from there to the image."""
    s = (x1 - x0) / W
    back = np.float32([[s, 0, x0 - EDGE * s], [tilt * s, s, y0 - EDGE * s - tilt * s * EDGE]])
    return cv2.warpAffine(image, back, (W + 2 * EDGE, H + 2 * EDGE), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP,
                          borderMode=cv2.BORDER_REPLICATE), back


FINE = np.array([[4, 0, 1.5], [0, 4, 1.5], [0, 0, 1]])  # a point of the plate at a quarter of the size, on the large one


def settle(large: np.ndarray, image: np.ndarray, back: np.ndarray, mask=None) -> tuple:
    """(how well it matches, the map) after fitting place, size and tilt. Compared at about the size the cards have on screen."""
    small = cv2.resize(large, None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA)
    whole = np.vstack([back, [0, 0, 1]])
    good, now = cv2.findTransformECC(small, image, (whole @ FINE)[:2].astype(np.float32), cv2.MOTION_AFFINE,
                                     (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 100, 1e-5), mask, 3)
    return good, (np.vstack([now, [0, 0, 1]]) @ np.linalg.inv(FINE))[:2].astype(np.float32)


def lay(plain: np.ndarray, image: np.ndarray, x0: int, y0: int, x1: int) -> np.ndarray:
    """The map from the plain plate to a card about there: the best of many sizes and tilts, judged by frame and ornaments."""
    seen = np.zeros(plain.shape[:2], np.uint8)
    seen[EDGE:EDGE + 118, EDGE:EDGE + W] = 255
    seen[EDGE + 14:EDGE + 100, EDGE + 40:EDGE + 360] = 0
    area = cv2.resize(image[max(0, y0 - 14):y0 + 60, max(0, x0 - 14):x1 + 14], None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    left, up, best = max(0, x0 - 14), max(0, y0 - 14), (9e9, None)
    for wide in np.arange(x1 - x0 - 5, x1 - x0 + 5.5, 0.5):
        s = wide / W
        for tilt in np.arange(-0.08, 0.081, 0.01):
            to = np.float32([[2 * s, 0, 0], [2 * s * tilt, 2 * s, max(0, -tilt) * 2 * wide]])
            size = round(2 * s * plain.shape[1]), round(2 * s * plain.shape[0] + abs(tilt) * 2 * wide)
            model = cv2.warpAffine(plain, to, size, flags=cv2.INTER_AREA)
            mask = cv2.warpAffine(seen, to, size, flags=cv2.INTER_NEAREST)
            rows = min(size[1], area.shape[0])
            if size[0] > area.shape[1]:
                continue
            found = cv2.matchTemplate(area, model[:rows], cv2.TM_SQDIFF, mask=mask[:rows])
            low, _, at, _ = cv2.minMaxLoc(found)
            low /= (mask > 0).sum()
            if low < best[0]:
                best = low, np.float32([[s, 0, left + at[0] / 2], [s * tilt, s, up + (at[1] + to[1, 2]) / 2]])
    return best[1]


def follow(video, frame: int, model: np.ndarray, back: np.ndarray, least: float) -> dict:
    """Frame number: map from the upright plate to that frame, while the title is in the picture."""
    like, at = grey(model), {}
    for way in (1, -1):
        last, before, n = back, None, frame if way > 0 else frame - 1
        while 0 <= n < len(video):
            image = grey(video[n])
            guess = last.copy()
            if before is not None:
                guess += last - before
            guess = nudge(like, image, guess)
            try:
                good, now = settle(like, image, guess)
            except cv2.error:
                break
            if good < least:
                break
            at[n], before, last = now, last if n != frame else None, now
            corners = now @ np.float32([[EDGE + x, EDGE + y, 1] for x in (BAND[0], BAND[2]) for y in (BAND[1], BAND[3])]).T
            if corners[0].max() < 0 or corners[0].min() > 480 or corners[1].max() < 0 or corners[1].min() > 272:
                break
            n += way
    for way in (1, -1):  # the last sliver of a title at the picture's edge is too little to match: straight on
        end = max(at) if way > 0 else min(at)
        step = (at[end] - at[end - 3 * way]) / 3
        for k in range(1, 5):
            at[end + k * way] = at[end] + step * k
    return at


def nudge(like, image, guess):
    """The guess moved to the best place near it, by up to 14 pixels."""
    s = guess[0, 0]
    small = cv2.resize(like, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    h, w = small.shape
    pad = 160
    wide = cv2.copyMakeBorder(image, pad, pad, pad, pad, cv2.BORDER_REPLICATE)
    x, y = round(guess[0, 2]) + pad, round(guess[1, 2]) + pad
    area = wide[max(0, y - 14):y + h + 14, max(0, x - 14):x + w + 14]
    if area.shape[0] < h or area.shape[1] < w:
        return guess
    _, _, _, best = cv2.minMaxLoc(cv2.matchTemplate(area, small, cv2.TM_CCOEFF_NORMED))
    out = guess.copy()
    out[0, 2] += max(0, x - 14) + best[0] - x
    out[1, 2] += max(0, y - 14) + best[1] - y
    return out


def empty(plate: np.ndarray) -> np.ndarray:
    """The plate without its title: the plain green from below the letters."""
    x0, x1, y0, y1 = EDGE + 120, EDGE + 282, EDGE + 22, EDGE + 104
    out = plate.astype(np.float32)
    fill = out.copy()
    fill[y0:y1, x0:x1] = np.median(out[y1:y1 + 3, x0 + 30:x1 - 30].reshape(-1, 3), 0)
    share = np.zeros(out.shape[:2], np.float32)
    share[y0:y1, x0:x1] = 1
    share = cv2.GaussianBlur(share, (0, 0), 3)[..., None]
    out = out * (1 - share) + fill * share
    return out.clip(0, 255).astype(np.uint8)


def title(plate: np.ndarray, own: np.ndarray, text: str) -> np.ndarray:
    """BGRA: the band of the plate with the English on it, clear where the card's own picture stands before it."""
    size = next(s for s in range(66, 20, -1) if ImageFont.truetype(FONT, s).getlength(text) <= 316)
    image = Image.fromarray(cv2.cvtColor(plate, cv2.COLOR_BGR2RGB))
    ImageDraw.Draw(image).text((EDGE + W / 2, EDGE + 62), text, font=ImageFont.truetype(FONT, size), anchor='mm', fill=INK,
                               stroke_width=7, stroke_fill=LINE)
    ImageDraw.Draw(image).text((EDGE + W / 2, EDGE + 62), text, font=ImageFont.truetype(FONT, size), anchor='mm', fill=INK,
                               stroke_width=1, stroke_fill=INK)
    clear = np.zeros(plate.shape[:2], np.uint8)
    x0, y0, x1, y1 = BAND
    clear[EDGE + y0:EDGE + y1, EDGE + x0:EDGE + x1] = 255
    leaves = ((own[..., 0] < 105) & (own[..., 1] > own[..., 0] + 45)).astype(np.uint8)
    leaves = cv2.morphologyEx(leaves, cv2.MORPH_OPEN, np.ones((13, 13), np.uint8))
    clear[cv2.dilate(leaves, np.ones((9, 9), np.uint8)) > 0] = 0
    clear = cv2.GaussianBlur(clear, (0, 0), 2)
    return np.dstack([cv2.cvtColor(np.asarray(image), cv2.COLOR_RGB2BGR), clear])


def cards(video) -> list:
    """(title, {frame: map}, the new top of the plate) for every card."""
    n, x0, y0, x1, _ = CARDS[PLAIN]
    plain, back = upright(video[n], x0, y0, x1)
    out = []
    for n, x0, y0, x1, text in CARDS:
        _, back = upright(video[n], x0, y0, x1)
        back = lay(plain, video[n], x0, y0, x1)
        own = cv2.warpAffine(video[n], back, (W + 2 * EDGE, H + 2 * EDGE), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP,
                             borderMode=cv2.BORDER_REPLICATE)
        inner = own[EDGE:, EDGE:-EDGE]
        shift = np.float32([[1, 0, EDGE], [0, 1, EDGE]])
        full = np.vstack([back, [0, 0, 1]]) @ np.vstack([shift, [0, 0, 1]])
        at = follow(video, n, inner, full[:2].astype(np.float32), LEAST)
        undo = np.linalg.inv(np.vstack([shift, [0, 0, 1]]))
        at = {k: (np.vstack([m, [0, 0, 1]]) @ undo)[:2] for k, m in at.items()}
        out.append((text, at, title(empty(plain), own, text)))
    return out


def draw(image: np.ndarray, n: int, made: list) -> np.ndarray:
    for _, at, plate in made:
        if n in at:
            # shrinking to the card's size: half steps first, or thin letters break up
            half = cv2.resize(plate, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)
            to = at[n].copy()
            to[:, :2] *= 2
            over = cv2.warpAffine(half, to, (480, 272), flags=cv2.INTER_AREA).astype(np.float32)
            a = over[..., 3:] / 255
            image = (image * (1 - a) + over[..., :3] * a).round().clip(0, 255).astype(np.uint8)
    return image
