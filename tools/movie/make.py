"""Rebuild a movie with English in place of its burned-in Japanese.

    /usr/bin/python3 -I tools/movie/make.py op|ad|ed      # build/data/X.SFD -> build/movie/X.SFD

The frames come from the movie's own module (op.py, ad.py, ed.py: `frames(video)`). They are encoded with the same
key frames and put back byte for byte into the container (psmf.py), so audio, timing and indexes do not move.
Needs ffmpeg, Pillow, numpy and OpenCV.
"""

import importlib
import itertools
import site
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.append(site.getusersitepackages())  # numpy and OpenCV (-I leaves them out)
import numpy as np  # noqa: E402
import psmf  # noqa: E402
import video  # noqa: E402

W, H, FPS = 480, 272, 30000 / 1001
LATE = 6000  # bytes a frame may end after the original's end, inside a group of pictures

# The headers follow the originals', for the PSP's decoder: HRD parameters with their buffering and picture timing SEI
# messages, no weighted prediction, full range with no colour description.
X264 = ('ref=1:bframes=0:weightp=0:keyint=infinite:scenecut=0:aud=1:repeat-headers=1:nal-hrd=vbr:pic-struct=1:'
        'vbv-maxrate=2000:vbv-bufsize=2000:sar=1/1:overscan=show:videoformat=undef')


def nals(unit: bytes) -> list:
    at, p = [], unit.find(b'\0\0\1')
    while p >= 0:
        at.append(p - 1 if p and unit[p - 1] == 0 else p)
        p = unit.find(b'\0\0\1', p + 3)
    return [unit[a:b] for a, b in zip(at, at[1:] + [len(unit)])]


def encode(frames, crf: int, odd: int) -> list:
    """Access units of one group of pictures at one quality. Neighbouring groups need different idr_pic_ids: an odd one
    is encoded after a throwaway key frame."""
    data = (frames[0].tobytes() if odd else b'') + frames.tobytes()
    es = subprocess.run(
        ['nice', 'ffmpeg', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r',
         '30000/1001', '-i', '-', '-fps_mode', 'passthrough', '-vf', 'scale=out_range=full,format=yuvj420p', '-c:v',
         'libx264', '-preset', 'medium', '-crf', str(crf), '-profile:v', 'main', '-level', '2.1', '-forced-idr', '1',
         '-force_key_frames', f'0,{0.5 / FPS:.4f}' if odd else '0', '-threads', '1', '-x264-params', X264, '-f',
         'h264', '-'], input=data, check=True, capture_output=True).stdout
    out = []
    for u in psmf.units(es):  # without x264's version message (SEI type 5); the timing messages stay
        parts = [(p, p[p.index(1) + 1:]) for p in nals(u)]  # start codes as x264 writes them, as in the originals
        out.append(b''.join(p for p, body in parts if not (body[0] & 31 == 6 and body[1] == 5)))
    return out[1:] if odd else out


def place(new: list, old: list):
    """A group's stream, or None. A frame starts where the original did, earlier where the frames after it need the room,
    or right after one that ran over; the group ends exactly where it did. Gaps are zero bytes: the originals have no
    filler data units."""
    ends = list(itertools.accumulate(map(len, old)))
    starts, room = [], ends[-1]
    for n, o, end in zip(reversed(new), reversed(old), reversed(ends)):
        room = min(end - len(o), room - len(n))
        starts.append(room)
    out = bytearray()
    for n, start, end in zip(new, reversed(starts), ends):
        out += bytes(max(0, start - len(out)))
        out += n
        if len(out) - end > LATE:
            return None
    return bytes(out) + bytes(ends[-1] - len(out)) if len(out) <= ends[-1] else None


def group(job) -> tuple:
    frames, old, odd = job
    for crf in range(19, 52):
        new = encode(frames, crf, odd)
        if len(new) != len(old):
            raise SystemExit(f'{len(new)} frames encoded, {len(old)} wanted')
        if 5 not in psmf.nal_types(new[0]):
            raise SystemExit('a group does not start with a key frame')
        if (stream := place(new, old)) is not None:
            return crf, stream
    raise SystemExit(f'a group of {len(old)} frames does not fit')


def main():
    name = sys.argv[1]
    source = video.ROOT / f'build/data/{video.SOURCES[name]}.SFD'
    out = video.ROOT / f'build/movie/{video.SOURCES[name]}.SFD'
    data = source.read_bytes()
    old = psmf.units(psmf.video(data))
    keys = [i for i, u in enumerate(old) if 5 in psmf.nal_types(u)]
    frames = video.load(name)
    if len(frames) != len(old):
        raise SystemExit(f'{len(frames)} frames decoded, {len(old)} in the stream')
    raw = out.with_suffix('.new')
    with open(raw, 'wb') as f:
        for image in importlib.import_module(name).frames(frames):
            f.write(image.tobytes())
    print('frames drawn', flush=True)
    done = np.memmap(raw, np.uint8, 'r').reshape(-1, H, W, 3)
    jobs = [(done[a:b], old[a:b], k % 2) for k, (a, b) in enumerate(zip(keys, keys[1:] + [len(old)]))]
    with ThreadPoolExecutor(6) as pool:
        groups = list(pool.map(group, jobs))
    print(f'{len(groups)} groups, quality (CRF) {sorted(q for q, _ in groups)}')
    stream = b''.join(g for _, g in groups)
    out.write_bytes(psmf.replace(data, stream))
    raw.unlink()
    print(out)


if __name__ == '__main__':
    main()
