"""Rebuild a movie with English in place of its burned-in Japanese.

    /usr/bin/python3 -I tools/movie/make.py op|ad|ed      # build/data/X.SFD -> build/movie/X.SFD

The frames come from the movie's own module (op.py, ad.py, ed.py: `frames(video)`). They are encoded with the same
frame types and put back byte for byte into the container (psmf.py), so audio, timing and indexes do not move.
Needs ffmpeg, Pillow, numpy and OpenCV.
"""

import importlib
import site
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.append(site.getusersitepackages())  # numpy and OpenCV (-I leaves them out)
import psmf  # noqa: E402
import video  # noqa: E402

W, H, FPS = 480, 272, 30000 / 1001
LATE = 6000  # how many bytes behind its original place a frame may end, inside a group of pictures
GOP_LATE = 2000  # the same for the last frame of a group: some originals are 37 bytes and cannot be matched
PASSES = 30


def zones(qp: list) -> str:
    out, start = [], 0
    for i in range(1, len(qp) + 1):
        if i == len(qp) or qp[i] != qp[start]:
            out.append(f'{start},{i - 1},q={qp[start]}')
            start = i
    return '/'.join(out)


def encode(raw: Path, qp: list, keys: list) -> list:
    """Access units. Constant-QP mode, as zones do not reach key frames in x264's default one; it holds every QP
    between those of I and B frames, so pbratio opens the range up to 51 (there are no B frames)."""
    params = f'qp=21:pbratio=32:ref=1:bframes=0:keyint=infinite:scenecut=0:aud=1:repeat-headers=1:zones={zones(qp)}'
    es = subprocess.run(
        ['ffmpeg', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '30000/1001',
         '-i', str(raw), '-vf', 'scale=out_range=full,format=yuvj420p', '-c:v', 'libx264', '-preset', 'medium',
         '-profile:v', 'main', '-level', '2.1', '-forced-idr', '1', '-force_key_frames',
         ','.join(f'{(k - 0.5) / FPS:.4f}' for k in keys[1:]), '-x264-params', params, '-f', 'h264', '-'],
        check=True, capture_output=True).stdout
    return [strip(u) for u in psmf.units(es)]


def strip(unit: bytes) -> bytes:
    """Without x264's SEI messages, every start code four bytes long."""
    at, p = [], unit.find(b'\0\0\1')
    while p >= 0:
        at.append(p - 1 if p and unit[p - 1] == 0 else p)
        p = unit.find(b'\0\0\1', p + 3)
    parts = [unit[a:b] for a, b in zip(at, at[1:] + [len(unit)])]
    parts = [p if p.startswith(b'\0\0\0') else b'\0' + p for p in parts]
    return b''.join(p for p in parts if p[4] & 31 != 6)


def pad(stream: bytearray, size: int) -> None:
    """Grow to size with a filler NAL, or trailing zeros where there is no room for one."""
    spare = size - len(stream)
    stream += b'\0\0\1\x0c' + b'\xff' * (spare - 5) + b'\x80' if spare >= 5 else bytes(spare)


def place(new: list, old: list, keys: set):
    """(stream, frames to shrink). Each frame starts where the original did, or right after a predecessor that ran
    over; it may end up to LATE bytes late (GOP_LATE where a group of pictures ends), but the stream ends where it did."""
    out, over, run, end = bytearray(), [], [], 0
    for i, (n, o) in enumerate(zip(new, old)):
        start, end = end, end + len(o)  # the original's place
        if len(out) < start:
            pad(out, start)
        run = run + [i] if len(out) > start else [i]
        out += n
        late = 0 if i + 1 == len(old) else GOP_LATE if i + 1 in keys else LATE
        if len(out) - end > late:
            over += run
            del out[end:]  # keeps the walk going; this pass is thrown away
    if not over:
        pad(out, end)
    return bytes(out), sorted(set(over))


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
    qp, before = [21] * len(old), 0
    for turn in range(PASSES):
        new = encode(raw, qp, keys)
        if len(new) != len(old):
            raise SystemExit(f'{len(new)} frames encoded, {len(old)} wanted')
        stream, over = place(new, old, set(keys))
        print(f'pass {turn + 1}: {len(over)} frames to shrink {over[:4]}, mean QP {sum(qp) / len(qp):.1f}', flush=True)
        if not over:
            break
        stuck = turn and len(over) > 0.9 * before  # then the small frames of a late run must shrink as well
        before = len(over)
        if turn > 5:  # shrinking one frame swells the next: take the frames after it along
            over = sorted({j for i in over for j in range(i, min(i + 30, len(old)))})
        for i in over:
            if stuck or len(new[i]) > 0.8 * len(old[i]):
                qp[i] = min(51, qp[i] + (2 if turn < 8 else 4))
    else:
        raise SystemExit('does not fit')
    out.write_bytes(psmf.replace(data, stream))
    raw.unlink()
    print(out)


if __name__ == '__main__':
    main()
