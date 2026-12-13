"""Run from repository root with stage and historical data directory."""

import json
import sys
from pathlib import Path

import numpy as np
import phase19 as a
from scipy import ndimage, stats

WORK = Path("data/phase20")
ORDERS = ("out", "in")
CORE = np.s_[128:896:4, 128:896:4]


def save(stage, data):
    (a.HERE / f"phase20-{stage}.json").write_text(
        json.dumps(data, indent=1, allow_nan=False) + "\n", encoding="utf8"
    )


def checked(path, expected):
    if a.p.sha(path) != expected:
        raise ValueError(f"Hash mismatch: {path}")
    return np.load(path)


def gpu(root):
    import torch

    torch.backends.cudnn.benchmark = False
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.allow_tf32 = torch.backends.cuda.matmul.allow_tf32 = False
    return a.p.make_tile_infer(root / "phase6", torch.device("cuda:0"))


def shifted(volume, infer):
    out = np.empty((768, 768), dtype=np.float32)
    for y in range(0, 768, 256):
        for x in range(0, 768, 256):
            out[y : y + 256, x : x + 256] = infer(volume[:, y + 128 : y + 384, x + 128 : x + 384])
    return out


def agreement(ref, test, valid):
    x, y = ref[CORE][valid[CORE]], test[::4, ::4][valid[CORE]]
    if not len(x) or np.ptp(x) == 0 or np.ptp(y) == 0:
        return None
    r = float(stats.spearmanr(x, y).statistic)
    return r if np.isfinite(r) else None


def margin(out, inside):
    return 0.0 if out is None or inside is None else inside - out


def choose(margins):
    return "in" if np.median(margins) > 0 else "out"


def select(root):
    infer = gpu(root)
    hashes = a.read("phase19-scores.json")["maps"]
    report = {}
    for f, rows in a.read("phase19-inputs.json").items():
        items = {}
        for key, rec in rows.items():
            vol = checked(a.WORK / (key + ".npy"), rec["volume"])
            mask = checked(a.WORK / (key + "-mask.npy"), rec["mask"])
            valid = ndimage.binary_erosion(mask, iterations=16)
            maps = {order: shifted(v, infer) for order, v in zip(ORDERS, (vol, vol[::-1]))}
            path = WORK / (key + ".npz")
            np.savez(path, **maps)
            with checked(a.WORK / (key + ".npz"), hashes[key]) as ref:
                r = [agreement(ref[o + "256"], maps[o], valid) for o in ORDERS]
            delta = margin(*r)
            texture = [
                float(np.median([s[valid].std() for s in end])) for end in (vol[:13], vol[-13:])
            ]
            items[key] = dict(
                out=r[0],
                inside=r[1],
                margin=delta,
                choice=choose([delta]),
                texture=texture,
                sha256=a.p.sha(path),
            )
            print(key, r, flush=True)
        margins = [row["margin"] for row in items.values()]
        report[f] = dict(regions=items, median=float(np.median(margins)), choice=choose(margins))
    save("choices", report)


def prepare(root):
    import phase13_eval as ev
    import tifffile

    mask = a.mask_for("Frag3", root)
    prep = a.previous("Frag3")
    points = a.read("phase19-plan.json")["Frag3"]
    inputs = a.read("phase19-inputs.json")["Frag3"]
    surface = ev.Surface("Frag3", mask.shape)
    coords = np.array(prep["z_out_layer_coords"])
    files = {}
    for k in (8, 9, 10, 54, 55, 56):
        url = surface.layer_url.format(k)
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
        for y in sorted(set(r for r, c in points)):
            path = WORK / f"Frag3-{y}-{k}.npy"
            start = offset + 2 * y * mask.shape[1]
            raw = a.fetch(url, start, start + 2 * a.SIZE * mask.shape[1])
            strip = np.frombuffer(raw, dtype).reshape(a.SIZE, -1)
            np.save(path, np.stack([strip[:, c : c + a.SIZE] for r, c in points if r == y]))
            files[path.name] = a.p.sha(path)
        print(k, flush=True)

    for i, (y, x) in enumerate(points):
        key = f"Frag3-{i}"
        pos = [c for r, c in points if r == y].index(x)

        class Cache:
            def layer(self, k, r, c, h, w):
                assert (r, c, h, w) == (y, x, a.SIZE, a.SIZE)
                folder = a.WORK if 11 <= k <= 53 else WORK
                return np.load(folder / f"Frag3-{y}-{k}.npy", mmap_mode="r")[pos]

        for shift in (0, -3, 3):
            vol, _, _, _ = ev.extract(Cache(), mask, (y + 336, x + 336), coords + shift, prep)
            if shift == 0:
                base = checked(a.WORK / (key + ".npy"), inputs[key]["volume"])
                if not np.array_equal(vol, base):
                    raise ValueError("Nominal reconstruction failed")
            else:
                path = WORK / f"{key}_{shift}.npy"
                np.save(path, vol)
                files[path.name] = a.p.sha(path)
        print(key, flush=True)
    save("inputs", files)


def depth(root):
    infer = gpu(root)
    out = {}
    for name, digest in a.read("phase20-inputs.json").items():
        if "_" not in name:
            continue
        vol = checked(WORK / name, digest)
        scores = {o: a.combine(v, infer)[0] for o, v in zip(ORDERS, (vol, vol[::-1]))}
        path = (WORK / name).with_suffix(".npz")
        np.savez(path, **scores)
        out[path.name] = a.p.sha(path)
        print(name, flush=True)
    save("depth", out)


def compare(choices, baseline, t):
    parts = {}
    for f, item in choices.items():
        rows = []
        for key, decision in item["regions"].items():
            ref = baseline[f]["regions"][key]
            if t not in ref:
                continue
            s = ref[t]
            rows.append(
                [s["out128"], s["in128"], s[item["choice"] + "128"], s[decision["choice"] + "128"]]
            )
        parts[f] = dict(zip(("out", "in", "fragment", "region"), np.mean(rows, axis=0).tolist()))
    mean = {k: float(np.mean([r[k] for r in parts.values()])) for k in parts["Frag3"]}
    deltas = {f: r["fragment"] - r["out"] for f, r in parts.items()}
    leave = {f: float(np.mean([d for k, d in deltas.items() if k != f])) for f in parts}
    return dict(parts=parts, mean=mean, gain=mean["fragment"] - mean["out"], without=leave)


def evaluate(root):
    from phase12_ink_eval import sample_labels
    from PIL import Image

    choices = a.read("phase20-choices.json")
    baseline = a.read("phase19-eval.json")["fragments"]
    result = {t: compare(choices, baseline, t) for t in ("T301", "T0")}
    result["candidate"] = (
        min(result["T301"]["gain"], result["T0"]["gain"], *result["T301"]["without"].values()) > 0
    )
    base = baseline["Frag3"]
    path = root / "phase13/frag3/inklabels.png"
    if a.p.sha(path) != base["label_sha256"]:
        raise ValueError(path)
    labels = np.asarray(Image.open(path).convert("L")) > 127
    far = ndimage.distance_transform_edt(~labels, sampling=3.24) > 301
    hashes = a.read("phase20-depth.json")
    previous = a.read("phase19-scores.json")["maps"]
    data = {}
    for key, rec in a.read("phase19-inputs.json")["Frag3"].items():
        original = base["regions"][key]
        if "T301" not in original:
            continue
        truth = sample_labels(labels, rec["origin"], 0)
        distant = sample_labels(far, rec["origin"], 0)
        mask = checked(a.WORK / (key + "-mask.npy"), rec["mask"])
        with checked(a.WORK / (key + ".npz"), previous[key]) as z:
            w = z["weight"]
            valid = ndimage.binary_erosion(mask, iterations=16) & (w >= w.max() / 4)
            scores = {0: {o: z[o + "128"] for o in ORDERS}}
        for shift in (-3, 3):
            name = f"{key}_{shift}.npz"
            with checked(WORK / name, hashes[name]) as z:
                scores[shift] = {o: z[o] for o in ORDERS}
        if not all(np.isfinite(s[valid]).all() for pair in scores.values() for s in pair.values()):
            raise ValueError("Invalid maps")
        assert int((valid & truth).sum()) == original["ink"]
        assert int((valid & distant).sum()) == original["negative"]
        data[key] = {}
        for t, neg in (("T301", distant), ("T0", ~truth)):
            row = {
                str(k): {o: a.auc(s, valid & truth, valid & neg) for o, s in pair.items()}
                for k, pair in scores.items()
            }
            for o in ORDERS:
                if abs(row["0"][o] - original[t][o + "128"]) > 1e-12:
                    raise ValueError("Nominal AUC mismatch")
            data[key][t] = row
    result["depth_regions"] = data
    result["depth_mean"] = {
        t: {
            k: {o: float(np.mean([r[t][k][o] for r in data.values()])) for o in ORDERS}
            for k in ("-3", "0", "3")
        }
        for t in ("T301", "T0")
    }
    save("eval", result)


if __name__ == "__main__":
    WORK.mkdir(exist_ok=True, parents=True)
    a.check_plan()
    {"select": select, "prepare": prepare, "depth": depth, "eval": evaluate}[sys.argv[1]](
        Path(sys.argv[2])
    )
