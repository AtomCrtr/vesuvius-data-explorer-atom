"""Spatial extension of phase 18. Invoke with plan/prepare/run/eval and the existing data root."""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

import phase18_eval as p

HERE = Path(__file__).resolve().parent
WORK = Path("data/phase19")
SIZE = 706


def read(name):
    return json.loads((HERE / name).read_bytes())


def save(stage, data):
    (HERE / f"phase19-{stage}.json").write_text(json.dumps(data, indent=1, allow_nan=False) + "\n", encoding="utf8")


def phase(f):
    return "phase13" if f in ("Frag1", "Frag3", "Frag4") else "phase14"


def previous(f):
    return read(f"{phase(f)}-prepare-{f.lower()}.json")


def mask_for(f, root):
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    path = root / phase(f) / f.lower() / "mask.png"
    if p.sha(path) != previous(f)["mask_sha256"]:
        raise ValueError(f)
    return np.asarray(Image.open(path)) > 0


def boxes(f):
    for r, c in previous(f)["patches_rc"]:
        yield r - 336, c - 336, 706, 706
    for roi in read(f"phase16-prepare-{f.lower()}.json")["rois"]:
        yield (*roi["native_origin_rc"], *(int(np.ceil(t * 1024)) + 6 for t in roi["steps_native_px"]))


def clear(r, c, old):
    return all(r + SIZE + 64 <= y or c + SIZE + 64 <= x or
               y + h + 64 <= r or x + w + 64 <= c for y, x, h, w in old)


def select(mask, old):
    rows = []
    for r in range(0, mask.shape[0] - SIZE + 1, 64):
        counts = np.r_[0, mask[r:r + SIZE].sum(axis=0).cumsum(dtype=np.int64)]
        candidates = []
        for c in range(0, mask.shape[1] - SIZE + 1, 64):
            if clear(r, c, old):
                n = int(counts[c + SIZE] - counts[c])
                if n >= SIZE**2 * 0.8:
                    candidates.append((-n, c))
        cols = []
        for neg, c in sorted(candidates):
            if all(abs(c - x) >= SIZE + 64 for x in cols):
                cols.append(c)
            if len(cols) == 3:
                break
        if cols:
            rows.append((-len(cols), -sum(int(counts[x + SIZE] - counts[x]) for x in cols), r, cols))
    points = []
    for _, _, r, cols in sorted(rows):
        if all(abs(r - y) >= max(SIZE + 64, mask.shape[0] // 3) for y, x in points):
            points.extend([[r, c] for c in cols])
        if len(set(y for y, x in points)) == 2:
            break
    return points


def plan(root):
    data = {}
    for i in range(1, 7):
        f = f"Frag{i}"
        mask = mask_for(f, root)
        pts = select(mask, list(boxes(f)))
        print(f, mask.shape, pts)
        data[f] = pts
    save("plan", data)



def fetch(url, start, end):
    import requests
    import time
    for attempt in range(4):
        try:
            with requests.get(url, headers={"Range": f"bytes={start}-{end-1}"}, timeout=90, stream=True) as resp:
                if resp.status_code != 206 or not resp.headers["Content-Range"].startswith(f"bytes {start}-{end-1}/"):
                    raise IOError((url, resp.status_code, resp.headers.get("Content-Range")))
                block = resp.content
                if len(block) != end - start:
                    raise IOError(url)
                return block
        except (OSError, requests.RequestException):
            if attempt == 3:
                raise
            time.sleep(2**attempt)


def prepare(root):
    import io
    import tifffile
    from concurrent.futures import ThreadPoolExecutor
    import phase13_eval as ev

    WORK.mkdir(exist_ok=True, parents=True)
    records = {}
    for f, pts in read("phase19-plan.json").items():
        mask = mask_for(f, root)
        prep = previous(f)
        ev.use_protocol(HERE / (phase(f) + "-protocol.json"))
        surface = ev.Surface(f, mask.shape)
        records[f] = {}
        assert pts == select(mask, list(boxes(f)))
        coords = np.array(prep["z_out_layer_coords"])

        def layer(k):
            url = surface.layer_url.format(k)
            with tifffile.TiffFile(io.BytesIO(fetch(url, 0, 4096))) as tif:
                page = tif.pages[0]
                if page.shape != mask.shape or len(page.dataoffsets) != 1 or page.compression != 1:
                    raise ValueError(url)
                offset = int(page.dataoffsets[0])
                dtype = np.dtype(page.dtype).newbyteorder(tif.byteorder)
                assert dtype.itemsize == 2
            for y in sorted(set(r for r, c in pts)):
                file = WORK / f"{f}-{y}-{k}.npy"
                if file.exists():
                    continue
                start = offset + 2 * y * mask.shape[1]
                raw = fetch(url, start, start + 2 * SIZE * mask.shape[1])
                strip = np.frombuffer(raw, dtype).reshape(SIZE, -1)
                np.save(file, np.stack([strip[:, c:c+SIZE] for r, c in pts if r == y]))
            print(f, k, flush=True)

        with ThreadPoolExecutor(4) as pool:
            list(pool.map(layer, range(int(np.floor(coords.min())), int(np.ceil(coords.max())) + 1)))

        for i, (y, x) in enumerate(pts):
            pos = [c for r, c in pts if r == y].index(x)

            class Cache:
                def layer(self, k, r, c, h, w):
                    assert (r, c, h, w) == (y, x, SIZE, SIZE)
                    return np.load(WORK / f"{f}-{y}-{k}.npy", mmap_mode="r")[pos]

            vol, valid, origin, _ = ev.extract(Cache(), mask, (y + 336, x + 336), coords, prep)
            assert origin == [y, x]
            key = f"{f}-{i}"
            np.save(WORK / (key + ".npy"), vol)
            np.save(WORK / (key + "-mask.npy"), valid)
            records[f][key] = {"origin": origin, "volume": p.sha(WORK / (key + ".npy")),
                               "mask": p.sha(WORK / (key + "-mask.npy"))}
    save("inputs", records)
