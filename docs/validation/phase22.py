"""Phase 22. Run from repository root with stage and the historical data directory."""
import sys
import json
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi

import phase19 as a
import phase20 as b
import phase21 as c

WORK = Path("data/phase22")


def save(name, value):
    (a.HERE / f"phase22-{name}.json").write_text(json.dumps(value, indent=1, allow_nan=False)+"\n", encoding="utf8")


def plan(root):
    points = {}
    previous = a.read("phase21-plan.json")
    for f, pts in a.read("phase19-plan.json").items():
        old = list(a.boxes(f)) + [(r,c,706,706) for r,c in pts + previous[f]]
        points[f] = a.select(a.mask_for(f,root), old)
    save("plan",points)


def download(root):
    from concurrent.futures import ThreadPoolExecutor

    import phase13_eval as ev
    import tifffile

    for f, pts in a.read("phase22-plan.json").items():
        mask = a.mask_for(f, root)
        ev.use_protocol(a.HERE / (a.phase(f) + "-protocol.json"))
        surface = ev.Surface(f, mask.shape)

        def layer(k):
            url = surface.layer_url.format(k)
            file = WORK / f"{f}-raw-{k}.npy"
            if file.exists():
                return
            with (
                surface.fs.open(url, "rb", block_size=65536) as handle,
                tifffile.TiffFile(handle) as tif,
            ):
                page = tif.pages[0]
                if page.shape != mask.shape or len(page.dataoffsets) != 1 or page.compression != 1:
                    raise ValueError(url)
                offset = int(page.dataoffsets[0])
                dtype = np.dtype(page.dtype).newbyteorder(tif.byteorder)
                assert dtype.itemsize == 2
            blocks = {}
            for y in sorted(set(r for r, c in pts)):
                start = offset + 2 * y * mask.shape[1]
                raw = a.fetch(url, start, start + 2 * a.SIZE * mask.shape[1])
                strip = np.frombuffer(raw, dtype).reshape(a.SIZE, -1)
                for r, c in pts:
                    if y == r:
                        blocks[r, c] = strip[:, c : c + a.SIZE].copy()
            tmp = file.with_suffix(".tmp.npy")
            np.save(tmp, np.stack([blocks[r, c] for r, c in pts]))
            tmp.replace(file)
            print(f, k, flush=True)

        with ThreadPoolExecutor(4) as pool:
            list(pool.map(layer, range(11, 54)))



if __name__ == "__main__":
    WORK.mkdir(exist_ok=True,parents=True)
    {"plan":plan,"download":download}[sys.argv[1]](Path(sys.argv[2]))
