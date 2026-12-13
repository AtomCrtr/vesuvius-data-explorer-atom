"""Spatial extension of phase 18. Invoke with plan/prepare/run/eval and the existing data root."""

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import phase18_eval as p
from scipy import ndimage

HERE = Path(__file__).resolve().parent
WORK = Path("data/phase19")
SIZE = 706


def check_plan():
    expected = {
        "plan.json": "e0f66271980e6726ca8a102b1c58bad3876c960a06ef83ba004a9ad5bbc67564",
        "protocol.md": "e5ecb8bcadc60f0b6df19b658172dee861832429413936a6571831acb6a2a432",
    }
    for suffix, digest in expected.items():
        raw = (HERE / ("phase19-" + suffix)).read_bytes().replace(b"\r\n", b"\n")
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError("Phase 19 plan changed")


def read(name):
    return json.loads((HERE / name).read_bytes())


def save(stage, data):
    (HERE / f"phase19-{stage}.json").write_text(
        json.dumps(data, indent=1, allow_nan=False) + "\n", encoding="utf8"
    )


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
        yield (
            *roi["native_origin_rc"],
            *(int(np.ceil(t * 1024)) + 6 for t in roi["steps_native_px"]),
        )


def clear(r, c, old):
    return all(
        r + SIZE + 64 <= y or c + SIZE + 64 <= x or y + h + 64 <= r or x + w + 64 <= c
        for y, x, h, w in old
    )


def select(mask, old):
    rows = []
    for r in range(0, mask.shape[0] - SIZE + 1, 64):
        counts = np.r_[0, mask[r : r + SIZE].sum(axis=0).cumsum(dtype=np.int64)]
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
            rows.append(
                (-len(cols), -sum(int(counts[x + SIZE] - counts[x]) for x in cols), r, cols)
            )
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
    import time

    import requests

    for attempt in range(4):
        try:
            with requests.get(
                url, headers={"Range": f"bytes={start}-{end - 1}"}, timeout=90, stream=True
            ) as resp:
                if resp.status_code != 206 or not resp.headers["Content-Range"].startswith(
                    f"bytes {start}-{end - 1}/"
                ):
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

    from concurrent.futures import ThreadPoolExecutor

    import phase13_eval as ev
    import tifffile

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
            if all((WORK / f"{f}-{y}-{k}.npy").exists() for y, _ in pts):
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
            for y in sorted(set(r for r, c in pts)):
                file = WORK / f"{f}-{y}-{k}.npy"
                if file.exists():
                    continue
                start = offset + 2 * y * mask.shape[1]
                raw = fetch(url, start, start + 2 * SIZE * mask.shape[1])
                strip = np.frombuffer(raw, dtype).reshape(SIZE, -1)
                np.save(file, np.stack([strip[:, c : c + SIZE] for r, c in pts if r == y]))
            print(f, k, flush=True)

        with ThreadPoolExecutor(4) as pool:
            list(
                pool.map(layer, range(int(np.floor(coords.min())), int(np.ceil(coords.max())) + 1))
            )

        for i, (y, x) in enumerate(pts):
            pos = [c for r, c in pts if r == y].index(x)

            if (WORK / (f"{f}-{i}-mask.npy")).exists():
                key = f"{f}-{i}"
                records[f][key] = {
                    "origin": [y, x],
                    "volume": p.sha(WORK / (key + ".npy")),
                    "mask": p.sha(WORK / (key + "-mask.npy")),
                }
                continue

            class Cache:
                def layer(self, k, r, c, h, w):
                    assert (r, c, h, w) == (y, x, SIZE, SIZE)
                    return np.load(WORK / f"{f}-{y}-{k}.npy", mmap_mode="r")[pos]

            vol, valid, origin, _ = ev.extract(Cache(), mask, (y + 336, x + 336), coords, prep)
            assert origin == [y, x]
            key = f"{f}-{i}"
            np.save(WORK / (key + ".npy"), vol)
            np.save(WORK / (key + "-mask.npy"), valid)
            records[f][key] = {
                "origin": origin,
                "volume": p.sha(WORK / (key + ".npy")),
                "mask": p.sha(WORK / (key + "-mask.npy")),
            }
    save("inputs", records)


def combine(volume, infer):
    size = volume.shape[1]
    weight = p.hann()
    acc = np.zeros((size, size))
    total = np.zeros_like(acc)
    sparse = np.zeros_like(acc)
    for r in range(0, size - 255, 128):
        for c in range(0, size - 255, 128):
            area = np.s_[r : r + 256, c : c + 256]
            score = infer(volume[:, area[0], area[1]])
            acc[area] += score * weight
            total[area] += weight
            if r % 256 == c % 256 == 0:
                sparse[area] = score
    if not (total > 0).all() or not np.isfinite(acc).all():
        raise ValueError("Invalid tile coverage")
    return (acc / total).astype("f4"), sparse.astype("f4"), total.astype("f4")


def run(root):
    import torch

    torch.backends.cudnn.benchmark = False
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.allow_tf32 = torch.backends.cuda.matmul.allow_tf32 = False
    infer = p.make_tile_infer(root / "phase6", torch.device("cuda:0"))
    manifest = {
        "torch": torch.__version__,
        "gpu": torch.cuda.get_device_name(),
        "inputs": hashlib.sha256(
            (HERE / "phase19-inputs.json").read_bytes().replace(b"\r\n", b"\n")
        ).hexdigest(),
        "maps": {},
    }
    for f, rows in read("phase19-inputs.json").items():
        if [r["origin"] for r in rows.values()] != read("phase19-plan.json")[f]:
            raise ValueError(f)
        for key, record in rows.items():
            name = WORK / (key + ".npy")
            if p.sha(name) != record["volume"]:
                raise ValueError(key)
            vol = np.load(name)
            assert vol.shape == (62, 1024, 1024)
            out128, out256, weight = combine(vol, infer)
            in128, in256, _ = combine(vol[::-1], infer)
            path = WORK / (key + ".npz")
            np.savez(path, out128=out128, out256=out256, in128=in128, in256=in256, weight=weight)
            manifest["maps"][key] = p.sha(path)
            print(key, flush=True)
    save("scores", manifest)


def auc(score, pos, neg):
    a, b = [np.bincount(p.binned(score[t]), minlength=4096) for t in (pos, neg)]
    value = p.ranking(a, b)[1]
    check = a @ (b.cumsum() - b / 2) / (a.sum() * b.sum())
    if not np.isclose(check, value, atol=1e-12, rtol=0):
        raise ValueError("AUC mismatch")
    return value


def results(rows):
    if not rows:
        return None
    d = {k: float(np.mean([r[k] for r in rows])) for k in rows[0]}
    d["order128"] = d["out128"] - d["in128"]
    d["order256"] = d["out256"] - d["in256"]
    d["overlap_out"] = d["out128"] - d["out256"]
    d["overlap_in"] = d["in128"] - d["in256"]
    return d


def evaluate(root):
    from phase12_ink_eval import sample_labels
    from PIL import Image

    Image.MAX_IMAGE_PIXELS = None
    manifest = read("phase19-scores.json")
    assert (
        manifest["inputs"]
        == hashlib.sha256(
            (HERE / "phase19-inputs.json").read_bytes().replace(b"\r\n", b"\n")
        ).hexdigest()
    )
    for key, digest in manifest["maps"].items():
        if p.sha(WORK / (key + ".npz")) != digest:
            raise ValueError(key)
    report = {"fragments": {}, "aggregate": {}}
    for f, rows in read("phase19-inputs.json").items():
        path = root / phase(f) / f.lower() / "inklabels.png"
        if f == "Frag4":
            path = root / "phase11/raw/inklabels.png"
        expected = read(phase(f) + "-eval.json")["fragments"][f]["labels"]["sha256"]
        if p.sha(path) != expected:
            raise ValueError(f)
        labels = np.asarray(Image.open(path).convert("L")) > 127
        assert list(labels.shape) == previous(f)["mask_shape"]
        far = ndimage.distance_transform_edt(~labels, sampling=3.24) > 301
        entries = {}
        for key, record in rows.items():
            mask = WORK / (key + "-mask.npy")
            assert p.sha(mask) == record["mask"]
            with np.load(WORK / (key + ".npz")) as maps:
                weight = maps["weight"]
                valid = ndimage.binary_erosion(np.load(mask), iterations=16) & (
                    weight >= weight.max() / 4
                )
                scores = {k: maps[k] for k in maps.files if k != "weight"}
                for score in scores.values():
                    valid &= np.isfinite(score)
                truth = sample_labels(labels, record["origin"], 0)
                pos = valid & truth
                neg = valid & sample_labels(far, record["origin"], 0)
                entry = {"ink": int(pos.sum()), "negative": int(neg.sum())}
                if min(entry.values()) >= 1000:
                    for t, n in [("T301", neg), ("T0", valid & ~truth)]:
                        entry[t] = {k: auc(s, pos, n) for k, s in scores.items()}
                entries[key] = entry
        item = {"regions": entries, "label_sha256": expected}
        for t in ("T301", "T0"):
            item[t] = results([e[t] for e in entries.values() if t in e])
        report["fragments"][f] = item
        print(f, item["T301"], flush=True)
    for t in ("T301", "T0"):
        by_f = {k: v[t] for k, v in report["fragments"].items() if v[t]}
        avg = results(list(by_f.values()))
        diff = np.array([v["order128"] for v in by_f.values()])
        draws = np.random.default_rng(319).choice(diff, size=(9999, len(diff))).mean(axis=1)
        avg["order128_ci"] = np.percentile(draws, [2.5, 97.5]).tolist()
        avg["without"] = {f: float(np.delete(diff, i).mean()) for i, f in enumerate(by_f)}
        report["aggregate"][t] = avg
    save("eval", report)


if __name__ == "__main__":
    if sys.argv[1] != "plan":
        check_plan()
    {"plan": plan, "prepare": prepare, "run": run, "eval": evaluate}[sys.argv[1]](Path(sys.argv[2]))
