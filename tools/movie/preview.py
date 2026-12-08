"""Contact sheet of a processed movie: before | after at chosen times.

    /usr/bin/python3 -I tools/movie/preview.py op OUT.png SECONDS...
"""

import importlib
import site
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent)]
sys.path.append(site.getusersitepackages())  # numpy and OpenCV (-I leaves them out)
import video  # noqa: E402

name, out, times = sys.argv[1], sys.argv[2], [float(t) for t in sys.argv[3:]]
module = importlib.import_module(name)
source = video.load(name)
done = module.preview(source, times) if hasattr(module, 'preview') else None
if done is None:
    caps = [module.Caption(source, i) for i, (a, b, _) in enumerate(module.captions.OP)
            if any(a <= t < b for t in times)]
    done = [next((c.frame(source[round(t * module.FPS)].copy(), t) for c in caps if c.a <= t < c.b),
                 source[round(t * module.FPS)]) for t in times]
video.sheet(out, [(source[round(t * 30000 / 1001)], d) for t, d in zip(times, done)])
