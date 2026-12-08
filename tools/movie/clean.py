"""Remove burned-in lettering from video frames (numpy, OpenCV).

A mask marks the letters; they are filled with the real picture borrowed from a caption-free frame of the same shot
(aligned by features) when one matches what surrounds the letters, otherwise with OpenCV's inpainting.
"""

import cv2
import numpy as np

K3, K7, K9, K15 = (np.ones((n, n), np.uint8) for n in (3, 7, 9, 15))


def white_letters(frames: list, top: int = 0, bottom: int = 272) -> np.ndarray:
    """Mask of white letters with a black outline that hold still through `frames` while the picture may move."""
    still = None
    for f in frames:
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        m = (g > 170).astype(np.uint8) & cv2.dilate((g < 80).astype(np.uint8), K7)
        still = m if still is None else still & m
    still[:top] = 0
    still[bottom:] = 0
    g = cv2.cvtColor(frames[len(frames) // 2], cv2.COLOR_BGR2GRAY)
    outline = ((g < 110) & (cv2.dilate(still, K7) > 0)).astype(np.uint8)
    return cv2.dilate(cv2.dilate(still, K3) | outline, K3) * 255


class Borrower:
    """Fills a frame from one of a few clean frames of the same shot."""

    def __init__(self, clean: list, limit: float = 11):
        self.orb = cv2.ORB_create(1500)
        self.match = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
        self.limit = limit
        self.clean = [(c, *self.orb.detectAndCompute(c, None)) for c in clean]

    def fill(self, frame: np.ndarray, mask: np.ndarray, slack: float = 1):
        """The frame with the masked pixels borrowed, or None when no clean frame fits."""
        wide = cv2.dilate(mask, K9)
        ring = (cv2.dilate(mask, K15) > 0) & (mask == 0)
        if not ring.any():
            return None
        points, marks = self.orb.detectAndCompute(frame, 255 - wide)
        size = (frame.shape[1], frame.shape[0])
        best = None
        for image, other, theirs in self.clean:
            warped = [image]  # a still shot needs no alignment
            if marks is not None and theirs is not None:
                found = self.match.match(theirs, marks)
                if len(found) >= 25:
                    move, _ = cv2.findHomography(np.float32([other[m.queryIdx].pt for m in found]),
                                                 np.float32([points[m.trainIdx].pt for m in found]), cv2.RANSAC, 2)
                    if move is not None:
                        warped.append(cv2.warpPerspective(image, move, size, borderMode=cv2.BORDER_REPLICATE))
            for w in warped:
                error = float(cv2.absdiff(w, frame)[ring].mean())
                if best is None or error < best[0]:
                    best = error, w
        if best is None or best[0] > self.limit * slack:
            return None
        return blend(frame, best[1], mask)


def blend(frame: np.ndarray, other: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """`other` where the mask is, with a soft edge."""
    soft = np.maximum(cv2.GaussianBlur(mask, (5, 5), 0), mask)[..., None] / 255.0
    return (frame * (1 - soft) + other * soft).astype(np.uint8)


def smooth(frame: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """For a large patch, where inpainting drags streaks across: fill at an eighth of the size and scale back up."""
    size = (frame.shape[1], frame.shape[0])
    small = (size[0] // 8, size[1] // 8)
    keep = (mask == 0).astype(np.float32)
    colour = cv2.resize(frame * keep[..., None], small, interpolation=cv2.INTER_AREA)
    weight = cv2.resize(keep, small, interpolation=cv2.INTER_AREA)
    coarse = (colour / np.maximum(weight, 1e-3)[..., None]).astype(np.uint8)
    coarse = cv2.inpaint(coarse, (weight < 0.5).astype(np.uint8) * 255, 3, cv2.INPAINT_NS)
    return blend(frame, cv2.resize(coarse, size, interpolation=cv2.INTER_CUBIC), mask)


def fill(frame: np.ndarray, mask: np.ndarray, borrower: Borrower | None = None) -> np.ndarray:
    if not mask.any():
        return frame
    out = borrower.fill(frame, mask) if borrower else None
    return out if out is not None else cv2.inpaint(frame, mask, 4, cv2.INPAINT_TELEA)
