"""Phase 22. Run from repository root with stage and the historical data directory."""

import json
import sys
from pathlib import Path

import numpy as np
import phase19 as a
import phase20 as b
from scipy import ndimage as ndi

WORK = Path("data/phase22")


def save(name, value):
    (a.HERE / f"phase22-{name}.json").write_text(
        json.dumps(value, indent=1, allow_nan=False) + "\n", encoding="utf8"
    )


def plan(root):
    points = {}
    previous = a.read("phase21-plan.json")
    for f, pts in a.read("phase19-plan.json").items():
        old = list(a.boxes(f)) + [(r, c, 706, 706) for r, c in pts + previous[f]]
        points[f] = a.select(a.mask_for(f, root), old)
    save("plan", points)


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


def frozen():
    import hashlib

    for suffix, digest in {
        "plan.json": "34adff27a04a53d557bb6937c2a28143e205b62b6b0a53a2fd3de29cf2b6753e",
        "protocol.md": "637c1aad6b5c7c04c13ce2686e610a27fb3ada2ea945ee979941d24ba8f12c14",
    }.items():
        raw = (a.HERE / ("phase22-" + suffix)).read_bytes().replace(b"\r\n", b"\n")
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError(suffix)


def prepare(root):
    import phase13_eval as ev

    data = {}
    for f, pts in a.read("phase22-plan.json").items():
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


def top_fifth(signal, valid):
    indices = np.flatnonzero(valid)
    selected = np.zeros_like(valid, dtype=bool)
    ranked = np.argsort(-signal.ravel()[indices], kind="stable")
    selected.flat[indices[ranked[: len(indices) // 5]]] = True
    return selected


def review_maps(original, mirror, valid):
    if original.shape != mirror.shape or valid.shape != original.shape or valid.ndim != 2:
        raise ValueError("Expected registered score maps")
    valid = valid & np.isfinite(original) & np.isfinite(mirror)
    mass = ndi.gaussian_filter(valid.astype(float), 8)
    data = dict(valid=valid)
    for name, value in (
        ("mirror", np.abs(original - mirror)),
        ("margin", 1 - 2 * np.abs(original - 0.5)),
    ):
        num = ndi.gaussian_filter(np.where(valid, value, 0.0).astype(float), 8)
        signal = np.divide(num, mass, out=np.zeros_like(num), where=mass > 0)
        data[name + "_top"] = top_fifth(signal, valid)
        data[name] = np.where(valid, signal, np.nan).astype("f4")
    return data


def paired(volume, infer):
    original, _, weight = a.combine(volume, infer)
    mirror = a.combine(volume[:, :, ::-1], infer)[0][:, ::-1]
    return original, mirror, weight


def run(root):
    infer = b.gpu(root)
    manifest = {}
    for fragment in a.read("phase22-inputs.json").values():
        for key, row in fragment["regions"].items():
            volume = b.checked(WORK / (key + ".npy"), row["volume"])
            mask = b.checked(WORK / (key + "-mask.npy"), row["mask"])
            original, mirror, weight = paired(volume, infer)
            valid = ndi.binary_erosion(mask, iterations=16) & (weight >= weight.max() / 4)
            maps = review_maps(original, mirror, valid)
            path = WORK / (key + ".npz")
            np.savez(path, original=original, flipped_back=mirror, **maps)
            manifest[key] = dict(
                sha256=a.p.sha(path),
                valid=int(maps["valid"].sum()),
                review=int(maps["mirror_top"].sum()),
            )
            print(key, flush=True)
    save("scores", manifest)


def captures(maps, truth, far):
    valid = maps["valid"]
    pred = maps["original"] >= 0.5
    fp = valid & pred & ~truth
    fn = valid & ~pred & truth
    errors = fp | fn
    row = dict(
        valid=int(valid.sum()),
        ink=int((valid & truth).sum()),
        errors=int(errors.sum()),
        fp_count=int(fp.sum()),
        fn_count=int(fn.sum()),
    )
    if row["valid"] < 1000 or row["errors"] < 100:
        return row
    for name, subset in (("all", errors), ("fp", fp), ("fn", fn), ("far", fn | (fp & far))):
        n = int(subset.sum())
        if n >= 100:
            row[name] = dict(
                count=n, **{k: int((maps[k + "_top"] & subset).sum()) for k in ("mirror", "margin")}
            )
    if min(row["ink"], row["valid"] - row["ink"]) >= 1000:
        row["both"] = row["all"]
    return row


def summary(rows, kind):
    parts = {}
    for f, group in rows.items():
        subset = [r[kind] for r in group.values() if kind in r]
        if subset:
            parts[f] = dict(
                n=len(subset),
                **{
                    k: float(np.mean([s[k] / s["count"] for s in subset]))
                    for k in ("mirror", "margin")
                },
            )
    result = dict(parts=parts, regions=sum(r["n"] for r in parts.values()))
    if not parts:
        return result
    m, h = np.array([(r["mirror"], r["margin"]) for r in parts.values()]).T
    gains = np.stack((m - 0.2, m - h, h - 0.2), axis=1)
    draws = np.random.default_rng(322).integers(0, len(m), size=(9999, len(m)))
    ci = np.percentile(gains[draws].mean(axis=1), [2.5, 97.5], axis=0)
    result.update(mirror=float(m.mean()), margin=float(h.mean()))
    for i, k in enumerate(("over_random", "over_margin", "margin_over_random")):
        result[k] = dict(
            mean=float(gains[:, i].mean()),
            ci=ci[:, i].tolist(),
            without={f: float(np.delete(gains[:, i], j).mean()) for j, f in enumerate(parts)}
            if len(parts) > 1
            else {},
        )
    return result


def evaluate(root):
    from phase12_ink_eval import sample_labels
    from PIL import Image

    Image.MAX_IMAGE_PIXELS = None
    manifests = a.read("phase22-scores.json")
    inputs = a.read("phase22-inputs.json")
    expected = {
        f"{f}-{i}": point
        for f, pts in a.read("phase22-plan.json").items()
        for i, point in enumerate(pts)
    }
    if (
        set(manifests) != set(expected)
        or {k: r["origin"] for v in inputs.values() for k, r in v["regions"].items()} != expected
    ):
        raise ValueError("Invalid spatial plan")
    for key, rec in manifests.items():
        if a.p.sha(WORK / (key + ".npz")) != rec["sha256"]:
            raise ValueError(key)
    rows = {}
    for f, fragment in inputs.items():
        label = root / a.phase(f) / f.lower() / "inklabels.png"
        if f == "Frag4":
            label = root / "phase11/raw/inklabels.png"
        if a.p.sha(label) != a.read(a.phase(f) + "-eval.json")["fragments"][f]["labels"]["sha256"]:
            raise ValueError(f)
        truth = np.asarray(Image.open(label).convert("L")) > 127
        if list(truth.shape) != a.previous(f)["mask_shape"]:
            raise ValueError(f)
        far = ndi.distance_transform_edt(~truth, sampling=3.24) > 301
        entries = {}
        for key, row in fragment["regions"].items():
            with np.load(WORK / (key + ".npz")) as z:
                valid = z["valid"]
                for name in ("mirror_top", "margin_top"):
                    if z[name].sum() != valid.sum() // 5 or (z[name] & ~valid).any():
                        raise ValueError(key)
                entries[key] = captures(
                    z, sample_labels(truth, row["origin"], 0), sample_labels(far, row["origin"], 0)
                )
        rows[f] = entries
        print(f, flush=True)
    stats = {k: summary(rows, k) for k in ("all", "fp", "fn", "far", "both")}
    main = stats["all"]
    accept = len(main["parts"]) >= 4 and all(
        min(main[k]["ci"][0], *main[k]["without"].values()) > 0
        for k in ("over_random", "over_margin")
    )
    save("eval", dict(regions=rows, summary=stats, candidate=accept))


def show(key):
    import napari

    key = str(key)
    record = a.read("phase22-scores.json")[key]
    with b.checked(WORK / (key + ".npz"), record["sha256"]) as z:
        viewer = napari.Viewer(title="Phase 22 · " + key + " · Indices de révision expérimentaux")
        viewer.add_image(
            np.where(z["valid"], z["original"], np.nan),
            name="Score initial",
            contrast_limits=(0, 1),
        )
        for mode, label in (
            ("margin", "Proximité du seuil"),
            ("mirror", "Écart après retournement"),
        ):
            viewer.add_image(z[mode], name=label, colormap="magma", visible=False)
            viewer.add_image(
                z[mode + "_top"].astype("f4"),
                name="20 % · " + label,
                contrast_limits=(0, 1),
                colormap="cyan" if mode == "margin" else "magenta",
                blending="additive",
                opacity=0.55,
                visible=mode == "margin",
            )
    napari.run()


if __name__ == "__main__":
    WORK.mkdir(exist_ok=True, parents=True)
    if sys.argv[1] != "plan":
        frozen()
    {
        "plan": plan,
        "download": download,
        "prepare": prepare,
        "run": run,
        "eval": evaluate,
        "show": show,
    }[sys.argv[1]](Path(sys.argv[2]))
