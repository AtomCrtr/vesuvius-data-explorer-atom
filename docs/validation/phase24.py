"""Phase 24. Run from repository root with stage and the historical data directory."""

import json
import sys
from pathlib import Path

import numpy as np
import phase19 as a
import phase20 as b
from scipy import ndimage as ndi

WORK = Path("data/phase24")


def save(name, value):
    (a.HERE / f"phase24-{name}.json").write_text(
        json.dumps(value, indent=1, allow_nan=False) + "\n", encoding="utf8"
    )


def plan(root):
    points = {}
    previous = a.read("phase21-plan.json")
    for f, pts in a.read("phase19-plan.json").items():
        old = list(a.boxes(f)) + [
            (r, c, 706, 706) for r, c in pts + previous[f] + a.read("phase22-plan.json")[f] + a.read("phase23-plan.json")[f]
        ]
        points[f] = a.select(a.mask_for(f, root), old)
    save("plan", points)


def download(root):
    from concurrent.futures import ThreadPoolExecutor

    import phase13_eval as ev
    import tifffile

    for f, pts in a.read("phase24-plan.json").items():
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


def prepare(root):
    import phase13_eval as ev

    data = {}
    for f, pts in a.read("phase24-plan.json").items():
        mask = a.mask_for(f, root)
        prep = a.previous(f)
        files = [WORK / f"{f}-raw-{k}.npy" for k in range(11, 54)]
        layers = [np.load(path, mmap_mode="r") for path in files]
        rows = {}
        for i, (y, x) in enumerate(pts):
            key = f"{f}-{i}"

            class Cache:
                def layer(self, k, r, c, h, w):
                    if (r, c, h, w) != (y, x, 706, 706) or not 11 <= k <= 53:
                        raise ValueError(key)
                    return layers[k - 11][i]

            volume, roi, origin, _ = ev.extract(
                Cache(), mask, (y + 336, x + 336), np.array(prep["z_out_layer_coords"]), prep
            )
            path = WORK / (key + ".npy")
            np.save(path, volume)
            np.save(WORK / (key + "-mask.npy"), roi)
            rows[key] = dict(
                origin=origin, volume=a.p.sha(path), mask=a.p.sha(WORK / (key + "-mask.npy"))
            )
            print(key, flush=True)
        data[f] = dict(regions=rows, raw={path.name: a.p.sha(path) for path in files})
    save("inputs", data)


def run(root):
    infer = b.gpu(root)
    manifest = {}
    for group in a.read("phase24-inputs.json").values():
        for key, row in group["regions"].items():
            volume = b.checked(WORK / (key + ".npy"), row["volume"])
            mask = b.checked(WORK / (key + "-mask.npy"), row["mask"])
            original, _, weight = a.combine(volume, infer)
            valid = (
                ndi.binary_erosion(mask, iterations=16)
                & (weight >= weight.max() / 4)
                & np.isfinite(original)
            )
            path = WORK / (key + ".npz")
            np.savez(path, original=original, valid=valid)
            manifest[key] = dict(sha256=a.p.sha(path), valid=int(valid.sum()))
            print(key, flush=True)
    save("scores", manifest)


if __name__=="__main__":
    WORK.mkdir(exist_ok=True,parents=True)
    {"plan":plan,"download":download,"prepare":prepare,"run":run}[sys.argv[1]](Path(sys.argv[2]))
