"""Local CT registration. Run from repository root with stage and historical data directory."""

import json
import sys
from pathlib import Path

import numpy as np
import phase19 as a
import phase20 as b
from scipy import ndimage as ndi

WORK = Path("data/phase21")


def save(name, value):
    (a.HERE / f"phase21-{name}.json").write_text(
        json.dumps(value, indent=1, allow_nan=False) + "\n", encoding="utf8"
    )


def plan(root):
    points = {}
    for f, pts in a.read("phase19-plan.json").items():
        old = list(a.boxes(f)) + [(r, c, 706, 706) for r, c in pts]
        points[f] = a.select(a.mask_for(f, root), old)
    save("plan", points)


def download(root):
    from concurrent.futures import ThreadPoolExecutor

    import phase13_eval as ev
    import tifffile

    for f, pts in a.read("phase21-plan.json").items():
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
            list(pool.map(layer, range(8, 57)))


def frozen():
    import hashlib

    for suffix, expected in {
        "plan.json": "63440166c4d90e5925951630e418542f48514547629b0094ba9557af1e0aaa0e",
        "protocol.md": "277c8f94bea782a465302dd6405a3afaa16525a0998bc8176277b9e4e7475989",
    }.items():
        raw = (a.HERE / ("phase21-" + suffix)).read_bytes().replace(b"\r\n", b"\n")
        if hashlib.sha256(raw).hexdigest() != expected:
            raise ValueError(suffix)


def registration(profile, mask):
    """Residual position in native planes from the CT falling edge, relative to the ROI median."""
    if profile.shape != (17, *mask.shape):
        raise ValueError("Expected planes 24 through 40")
    mass = ndi.gaussian_filter(mask.astype(float), 12)
    smooth = ndi.gaussian_filter(profile.astype(float) * mask, (1, 12, 12)) / np.maximum(
        mass, 1e-12
    )
    slopes = (smooth[2:-4] - smooth[4:-2]) / 2
    idx = slopes.argmax(axis=0)
    y, x = np.indices(idx.shape)
    peak = slopes[idx, y, x]
    good = mask & (peak > 0) & (idx > 0) & (idx < 10)
    i = np.clip(idx, 1, 9)
    left, right = slopes[i - 1, y, x], slopes[i + 1, y, x]
    frac = 0.5 * (right - left) / np.maximum(2 * peak - left - right, 1e-12)
    z = 27 + idx + np.clip(frac, -0.5, 0.5)
    median = float(np.median(z[good])) if good.any() else None
    residual = np.where(good, z - (median if median is not None else 32), 0.0)
    field = ndi.gaussian_filter(residual, 16) / np.maximum(
        ndi.gaussian_filter(good.astype(float), 16), 1e-12
    )
    return np.where(good, np.clip(field, -3, 3), 0.0).astype("f4"), median, good


def resample(block, planes, grid, field, prep):
    from phase11_window import moments_u8

    shift = ndi.map_coordinates(field, grid, order=1)
    if min(planes) + shift.min() < 8 or max(planes) + shift.max() > 56:
        raise ValueError("Depth outside the measured stack")
    data = np.empty((len(planes), *shift.shape), dtype=np.uint8)
    coords = np.empty((3, *shift.shape), dtype=float)
    coords[1:] = grid
    for i, z in enumerate(planes):
        coords[0] = (float(z) - 8) + shift.astype(float)
        sample = ndi.map_coordinates(block, coords, order=1, output=np.float32)
        data[i] = moments_u8(sample, prep["w2_mean_u16"], prep["w2_std_u16"])
    return data


def prepare(root):
    grid = np.array(np.meshgrid(*([2 + np.arange(1024) * 2.215 / 3.24] * 2), indexing="ij"))
    records = {}
    for f, points in a.read("phase21-plan.json").items():
        mask = a.mask_for(f, root)
        prep = a.previous(f)
        files = [WORK / f"{f}-raw-{k}.npy" for k in range(8, 57)]
        sources = [np.load(path, mmap_mode="r") for path in files]
        rows = {}
        for i, (y, x) in enumerate(points):
            key = f"{f}-{i}"
            local = mask[y : y + 706, x : x + 706]
            block = np.stack([layer[i] for layer in sources])
            field, median, good = registration(block[16:33], local)
            roi = ndi.map_coordinates(local.astype("u1"), grid, order=0) > 0
            values = np.abs(field[local])
            row = {
                "origin": [y, x],
                "edge_median": median,
                "reliable": float(good.sum() / local.sum()),
                "mean_abs_um": float(values.mean() * 3.24),
                "p95_abs_um": float(np.percentile(values, 95) * 3.24),
                "at_limit": float((values >= 3).mean()),
            }
            for kind, arr in (
                ("mask", roi),
                ("field", field),
                ("nominal", np.zeros_like(field)),
                ("local", field),
            ):
                path = WORK / f"{key}-{kind}.npy"
                if kind in ("nominal", "local"):
                    arr = resample(block, prep["z_out_layer_coords"], grid, arr, prep)
                np.save(path, arr)
                row[kind] = a.p.sha(path)
            rows[key] = row
            print(key, row["mean_abs_um"], flush=True)
        records[f] = {"raw_sha256": {path.name: a.p.sha(path) for path in files}, "regions": rows}
    save("inputs", records)


def run(root):
    infer = b.gpu(root)
    manifest = {}
    for f, fragment in a.read("phase21-inputs.json").items():
        for key, row in fragment["regions"].items():
            maps = {}
            for kind in ("nominal", "local"):
                volume = b.checked(WORK / f"{key}-{kind}.npy", row[kind])
                maps[kind], _, weight = a.combine(volume, infer)
                if f == "Frag3":
                    maps[kind + "_in"] = a.combine(volume[::-1], infer)[0]
            path = WORK / (key + ".npz")
            np.savez(path, weight=weight, **maps)
            manifest[key] = a.p.sha(path)
            print(key, flush=True)
    save("scores", manifest)


def summarize(parts):
    if not parts:
        return {"fragments": 0}
    nominal, local = np.array(list(parts.values())).T
    diff = local - nominal
    rng = np.random.default_rng(321)
    draws = rng.choice(diff, (9999, len(diff))).mean(axis=1)
    return dict(
        fragments=len(diff),
        nominal=float(nominal.mean()),
        local=float(local.mean()),
        gain=float(diff.mean()),
        ci=np.percentile(draws, [2.5, 97.5]).tolist(),
        without={k: float(np.delete(diff, i).mean()) for i, k in enumerate(parts)}
        if len(parts) > 1
        else {},
    )


def evaluate(root):
    from phase12_ink_eval import sample_labels
    from PIL import Image

    Image.MAX_IMAGE_PIXELS = None
    checks = a.read("phase21-scores.json")
    inputs = a.read("phase21-inputs.json")
    expected = {
        f"{f}-{i}" for f, pts in a.read("phase21-plan.json").items() for i in range(len(pts))
    }
    if (
        set(checks) != expected
        or {k for item in inputs.values() for k in item["regions"]} != expected
    ):
        raise ValueError("Missing or unexpected maps")
    for key, digest in checks.items():
        if a.p.sha(WORK / (key + ".npz")) != digest:
            raise ValueError(key)
    report = {}
    for f, fragment in inputs.items():
        label = root / a.phase(f) / f.lower() / "inklabels.png"
        if f == "Frag4":
            label = root / "phase11/raw/inklabels.png"
        digest = a.read(a.phase(f) + "-eval.json")["fragments"][f]["labels"]["sha256"]
        if a.p.sha(label) != digest:
            raise ValueError(f)
        truth = np.asarray(Image.open(label).convert("L")) > 127
        if list(truth.shape) != a.previous(f)["mask_shape"]:
            raise ValueError(f)
        far = ndi.distance_transform_edt(~truth, sampling=3.24) > 301
        entries = {}
        for key, row in fragment["regions"].items():
            mask = b.checked(WORK / f"{key}-mask.npy", row["mask"])
            with np.load(WORK / (key + ".npz")) as z:
                weight = z["weight"]
                valid = ndi.binary_erosion(mask, iterations=16) & (weight >= weight.max() / 4)
                scores = {k: z[k] for k in z.files if k != "weight"}
            if not all(np.isfinite(s[valid]).all() for s in scores.values()):
                raise ValueError(key)
            pos = valid & sample_labels(truth, row["origin"], 0)
            neg = valid & sample_labels(far, row["origin"], 0)
            r = dict(ink=int(pos.sum()), negative=int(neg.sum()))
            if min(r.values()) >= 1000:
                for t, n in (("T301", neg), ("T0", valid & ~pos)):
                    r[t] = {k: a.auc(s, pos, n) for k, s in scores.items()}
            entries[key] = r
        included = [r for r in entries.values() if "T301" in r]
        frag = dict(regions=entries, labels_sha256=digest, included=len(included))
        if included:
            for t in ("T301", "T0"):
                frag[t] = {k: float(np.mean([r[t][k] for r in included])) for k in included[0][t]}
        report[f] = frag
        print(f, frag["included"], frag.get("T301"), flush=True)
    agg = {
        t: summarize({f: (r[t]["nominal"], r[t]["local"]) for f, r in report.items() if t in r})
        for t in ("T301", "T0")
    }
    ref = agg["T301"]
    keep = (
        ref["fragments"] >= 4 and min(ref["ci"][0], *ref["without"].values(), agg["T0"]["gain"]) > 0
    )
    save("eval", dict(fragments=report, aggregate=agg, candidate=keep))


if __name__ == "__main__":
    WORK.mkdir(exist_ok=True, parents=True)
    if sys.argv[1] != "plan":
        frozen()
    {"plan": plan, "download": download, "prepare": prepare, "run": run, "eval": evaluate}[
        sys.argv[1]
    ](Path(sys.argv[2]))
