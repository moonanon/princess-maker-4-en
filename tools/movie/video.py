"""A movie's frames as a memory-mapped array (decoded once into build/movie/NAME.bgr)."""

import subprocess
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SOURCES = {'op': 'OP', 'ad': 'AD', 'ed': 'ED'}


def load(name: str) -> np.ndarray:
    source = ROOT / f'build/data/{SOURCES[name]}.SFD'
    raw = ROOT / f'build/movie/{SOURCES[name]}.bgr'
    raw.parent.mkdir(exist_ok=True)
    if not raw.exists():
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', str(source), '-fps_mode', 'passthrough', '-f',
                        'rawvideo', '-pix_fmt', 'bgr24', str(raw)], check=True)
    return np.memmap(raw, np.uint8, 'r').reshape(-1, 272, 480, 3)


def sheet(out: str, pairs: list) -> None:
    rows = [np.hstack([a, np.full((272, 4, 3), 255, np.uint8), b]) for a, b in pairs]
    cv2.imwrite(out, np.vstack([np.vstack([r, np.full((4, r.shape[1], 3), 255, np.uint8)]) for r in rows]))
