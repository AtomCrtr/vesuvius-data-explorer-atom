"""Diagnostic on the fixed phase 24 windows. Run from repository root."""

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import phase19 as a
import phase20 as b
import phase23 as prev
from scipy import ndimage as ndi

BASE = Path("data/phase24")
WORK = Path("data/phase25")
CASES = ("Frag1-0", "Frag5-0")
MODES = ("W2", "center", "scale", "both")


def frozen():
    raw = (a.HERE / "phase25-protocol.md").read_bytes().replace(b"\r\n", b"\n")
    if (
        hashlib.sha256(raw).hexdigest()
        != "28ef9326463089bf9cac37b0f69a13a5140e0a12db64abe253daadba18dd27a8"
    ):
        raise ValueError("Modified diagnostic protocol")


def save(name, data):
    (a.HERE / f"phase25-{name}.json").write_text(
        json.dumps(data, indent=1, allow_nan=False) + "\n", encoding="utf8"
    )


def settings(prep, mu, sd):
    center, scale = prep["w2_mean_u16"], prep["w2_std_u16"]
    if min(sd, scale) <= 0:
        raise ValueError("Flat CT")
    return dict(W2=(center, scale), center=(mu, scale), scale=(center, sd), both=(mu, sd))


def raw_layers(group):
    layers = {}
    for name, digest in group["raw"].items():
        path = BASE / name
        if a.p.sha(path) != digest:
            raise ValueError(name)
        layers[int(path.stem.split("-")[-1])] = np.load(path, mmap_mode="r")
    return layers


def prepare(root):
    from unittest.mock import patch

    import phase13_eval as ev
    from phase11_window import moments_u8

    result = {}
    for f, group in a.read("phase24-inputs.json").items():
        mask = a.mask_for(f, root)
        prep = a.previous(f)
        layers = raw_layers(group)
        for key, row in group["regions"].items():
            y, x = row["origin"]
            i = int(key.split("-")[1])
            local = mask[y : y + 706, x : x + 706]
            values = np.stack([layers[k][i][local] for k in prep["w2_depth_layers"]]).astype(float)
            mu, sd = float(values.mean()), float(values.std())

            class Cache:
                def layer(self, k, r, c, h, w):
                    if (r, c, h, w) != (y, x, 706, 706):
                        raise ValueError(key)
                    return layers[k][i]

            # Obtain the exact floating-point interpolation before the W2 transform.
            with patch.object(ev, "moments_u8", lambda volume, mean, std: volume):
                raw, roi, origin, _ = ev.extract(
                    Cache(), mask, (y + 336, x + 336), np.array(prep["z_out_layer_coords"]), prep
                )
            if origin != row["origin"] or not np.array_equal(
                roi, b.checked(BASE / (key + "-mask.npy"), row["mask"])
            ):
                raise ValueError("Mask or origin changed")
            info = dict(mean=mu, std=sd, central_std=float(layers[32][i][local].std()), variants={})
            for mode, (mean, std) in settings(prep, mu, sd).items():
                vol = moments_u8(raw, mean, std)
                if mode == "W2":
                    path = BASE / (key + ".npy")
                    if not np.array_equal(vol, b.checked(path, row["volume"])):
                        raise ValueError("W2 reproduction failed")
                else:
                    path = WORK / f"{key}-{mode}.npy"
                    np.save(path, vol)
                vals = vol[:, roi]
                info["variants"][mode] = dict(
                    mean=mean,
                    std=std,
                    sha256=a.p.sha(path),
                    zero=float((vals == 0).mean()),
                    above200=float((vals > 200).mean()),
                )
            result[key] = info
            print(key, round(mu), round(sd), flush=True)
    save("inputs", result)


def run(root):
    infer = b.gpu(root)
    result = {}
    for key, info in a.read("phase25-inputs.json").items():
        with b.checked(BASE / (key + ".npz"), a.read("phase24-scores.json")[key]["sha256"]) as ref:
            scores = {"W2": ref["original"]}
        repeat = None
        for mode, variant in info["variants"].items():
            if mode == "W2" and key not in CASES:
                continue
            path = BASE / (key + ".npy") if mode == "W2" else WORK / f"{key}-{mode}.npy"
            vol = b.checked(path, variant["sha256"])
            output = a.combine(vol, infer)[0]
            if mode == "W2":
                repeat = float(np.max(np.abs(output - scores["W2"])))
                if repeat > 1e-5:
                    raise ValueError("GPU control failed")
            else:
                scores[mode] = output
        dest = WORK / (key + ".npz")
        np.savez(dest, **scores)
        result[key] = dict(sha256=a.p.sha(dest), repeat=repeat)
        print(key, repeat, flush=True)
    save("scores", result)


def ranking(values, truth):
    # Sort distinct scores from high to low, grouping ties.
    positive = int(truth.sum())
    negative = len(truth) - positive
    if not positive or not negative:
        return None, None
    idx = np.argsort(values)[::-1]
    y = truth[idx]
    v = values[idx]
    ends = np.r_[np.flatnonzero(v[1:] != v[:-1]), len(v) - 1]
    tp = np.cumsum(y, dtype=np.int64)[ends]
    fp = ends + 1 - tp
    roc = np.sum(np.diff(fp, prepend=0) * (tp - 0.5 * np.diff(tp, prepend=0))) / (
        positive * negative
    )
    ap = np.sum(np.diff(tp, prepend=0) * tp / (ends + 1)) / positive
    return float(roc), float(ap)


def pearson(x, y):
    u = x.astype(float) - x.mean()
    v = y.astype(float) - y.mean()
    den = np.sqrt((u * u).sum() * (v * v).sum())
    return float((u * v).sum() / den) if den else None


def alignment(truth, ir, ct, mask):
    if not truth.shape == ir.shape == ct.shape == mask.shape:
        raise ValueError("Geometry mismatch")
    core = ndi.minimum_filter(mask.astype("u1"), size=65, mode="constant", cval=0) > 0
    y, x = np.nonzero(core)
    if not len(y):
        raise ValueError("Empty core")
    target = truth[core]
    gc = ndi.gaussian_gradient_magnitude(ct.astype(float), 2)[core]
    gi = ndi.gaussian_gradient_magnitude(ir.astype(float), 2)
    rows = []
    for dy in range(-32, 33, 8):
        for dx in range(-32, 33, 8):
            idx = (y + dy, x + dx)
            darkness = 255 - ir[idx]
            ink = np.bincount(darkness[target], minlength=256)
            bg = np.bincount(darkness[~target], minlength=256)
            rows.append(
                dict(dy=dy, dx=dx, ir_auc=a.p.ranking(ink, bg)[1], gradient_r=pearson(gc, gi[idx]))
            )
    result = dict(pixels=len(y), positive=int(target.sum()), zero=rows[40], shifts=rows)
    for k in ("ir_auc", "gradient_r"):
        available = [r for r in rows if r[k] is not None]
        result[k + "_best"] = max(available, key=lambda r: r[k]) if available else None
    return result


def geometry(root):
    import phase13_eval as ev
    import tifffile
    from phase12_ink_eval import sample_labels
    from PIL import Image

    checks = {}
    for key in CASES:
        f = key.split("-")[0]
        ev.use_protocol(a.HERE / (a.phase(f) + "-protocol.json"))
        mask = a.mask_for(f, root)
        surface = ev.Surface(f, mask.shape)
        path = a.p.fetch(surface.base + "ir.png", WORK / (f + "-ir.png"), [15000000])
        label = root / a.phase(f) / f.lower() / "inklabels.png"
        if a.p.sha(label) != a.read(a.phase(f) + "-eval.json")["fragments"][f]["labels"]["sha256"]:
            raise ValueError(f)
        with (
            surface.fs.open(surface.layer_url.format(32), "rb", block_size=65536) as handle,
            tifffile.TiffFile(handle) as tif,
        ):
            shape = tif.pages[0].shape
        ir = np.asarray(Image.open(path).convert("L"))
        truth = np.asarray(Image.open(label).convert("L")) > 127
        if not shape == mask.shape == truth.shape == ir.shape:
            raise ValueError("Different source shapes")
        group = a.read("phase24-inputs.json")[f]
        row = group["regions"][key]
        y, x = row["origin"]
        box = np.s_[y : y + 706, x : x + 706]
        layers = raw_layers(group)
        ct = np.mean([layers[k][0] for k in range(30, 35)], axis=0)
        info = alignment(truth[box], ir[box], ct, mask[box])
        grid = 2 + np.arange(1024) * 2.215 / 3.24
        coords = np.ix_(np.rint(grid + y).astype(int), np.rint(grid + x).astype(int))
        if not np.array_equal(truth[coords], sample_labels(truth, [y, x], 0)):
            raise ValueError("Label grid mismatch")
        with b.checked(BASE / (key + ".npz"), a.read("phase24-scores.json")[key]["sha256"]) as ref:
            valid = ref["valid"]
            t = truth[coords][valid]
            center = layers[32][0][np.ix_(coords[0].ravel() - y, coords[1].ravel() - x)][valid]
            info.update(
                ct_auc=ranking(center, t)[0],
                mean_ink=float(center[t].mean()),
                mean_bg=float(center[~t].mean()),
                ir_url=surface.base + "ir.png",
                ir_sha256=a.p.sha(path),
                shape=list(shape),
                label_grid_exact=True,
            )
        checks[key] = info
        print(key, info["zero"], info["ir_auc_best"], info["gradient_r_best"])
    save("geometry", checks)


def useful(ref, m):
    return bool(ref["recall"] is not None and m["recall"] > ref["recall"] and prev.acceptable(m))


def evaluate(root):
    manifest = a.read("phase25-scores.json")
    data = {}
    for f, key, s, y in prev.samples(root, "phase24"):
        row = dict(positive=int(y.sum()), valid=len(y), prevalence=float(y.mean()))
        with (
            b.checked(WORK / (key + ".npz"), manifest[key]["sha256"]) as z,
            np.load(BASE / (key + ".npz")) as base,
        ):
            valid = base["valid"]
            for mode in MODES:
                v = z[mode][valid].astype(float)
                if not np.isfinite(v).all() or (mode == "W2" and not np.array_equal(v, s)):
                    raise ValueError(key)
                m = prev.metrics(prev.classify(v, y, 0.221))
                roc, ap = ranking(v, y)
                row[mode] = dict(
                    **m,
                    roc=roc,
                    ap=ap,
                    detected=float((v >= 0.221).mean()),
                    quantiles=np.quantile(v, [0, 0.5, 0.95, 1]).tolist(),
                    useful=useful(row.get("W2", m), m),
                )
                if mode == "W2" and m != a.read("phase24-eval.json")["regions"][key]["fixed"]:
                    raise ValueError("Phase 24 discrepancy")
        data[key] = row
        print(key, flush=True)
    pooled = {}
    for name, keys in (("all", list(data)), ("others", [k for k in data if k not in CASES])):
        pooled[name] = {
            mode: prev.metrics(
                [sum(data[k][mode][col] for k in keys) for col in ("tn", "fp", "fn", "tp")]
            )
            for mode in MODES
        }
    save("eval", dict(regions=data, pooled=pooled))


if __name__ == "__main__":
    frozen()
    WORK.mkdir(exist_ok=True, parents=True)
    {"prepare": prepare, "run": run, "geometry": geometry, "eval": evaluate}[sys.argv[1]](
        Path(sys.argv[2])
    )
