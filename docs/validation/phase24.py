"""Phase 24. Run from repository root with stage and the historical data directory."""

import json
import sys
from pathlib import Path

import numpy as np
import phase19 as a
import phase20 as b
import phase23 as prev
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
            (r, c, 706, 706)
            for r, c in pts
            + previous[f]
            + a.read("phase22-plan.json")[f]
            + a.read("phase23-plan.json")[f]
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


def frozen():
    import hashlib

    for suffix, digest in {
        "plan.json": "548718dba2dc6181d740ccd1c7b61b7b4ab56f613cb17e4f9a11b6189345de7a",
        "protocol.md": "7669ec18538b9f14d4b5c86c36e50abe037457f182c896d82be3ddd81068971a",
    }.items():
        raw = (a.HERE / ("phase24-" + suffix)).read_bytes().replace(b"\r\n", b"\n")
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError(suffix)


def features(volume, scores, valid):
    if not valid.any() or scores.shape != valid.shape or volume.shape[1:] != valid.shape:
        raise ValueError("Invalid spatial support")
    ct = volume[30:32].mean(axis=0)[valid]
    low, high = np.quantile(ct, [0.1, 0.9])
    values = np.array([high - low, np.quantile(scores[valid].astype(float), 0.95)])
    if not np.isfinite(values).all():
        raise ValueError("Invalid feature")
    return values


def inputs(stage):
    groups = a.read(stage + "-inputs.json")
    hashes = a.read(stage + "-scores.json")
    for f, pts in a.read(stage + "-plan.json").items():
        for i, origin in enumerate(pts):
            key = f"{f}-{i}"
            rec = groups[f]["regions"][key]
            if rec["origin"] != origin:
                raise ValueError(key)
            folder = WORK.parent / stage
            vol = b.checked(folder / (key + ".npy"), rec["volume"])
            with b.checked(folder / (key + ".npz"), hashes[key]["sha256"]) as data:
                yield f, key, features(vol, data["original"], data["valid"])


def curve(s, y):
    bins = np.searchsorted(np.arange(1, 501) / 1000, s.astype(float), side="right")
    counts = np.bincount(bins * 2 + y.astype(int), minlength=1002).reshape(-1, 2)
    tn, fn = counts.cumsum(axis=0)[:-1].T
    return np.stack((tn, counts[:, 0].sum() - tn, fn, counts[:, 1].sum() - fn), axis=1)


def normalize(x, model):
    return np.clip((np.asarray(x) - model["center"]) / model["scale"], -2, 2)


def thresholds(z, params):
    const, beta, gamma = np.asarray(params).T
    return np.clip(
        np.rint(const + z[..., 0, None] * beta + z[..., 1, None] * gamma), 120, 500
    ).astype(int)


def predict(x, model):
    if model["params"] is None:
        return 235
    return int(thresholds(normalize(x, model), model["params"]).item())


def train(x, curves):
    import itertools

    q1, med, q3 = np.quantile(x, [0.25, 0.5, 0.75], axis=0)
    model = dict(center=med.tolist(), scale=np.where(q3 > q1, q3 - q1, 1.0).tolist())
    coeff = (-60, -30, -15, 15, 30, 60)
    params = list(itertools.product(range(150, 351, 5), coeff, coeff))
    indices = thresholds(normalize(x, model), params) - 1
    counts = curves[np.arange(len(x))[:, None], indices].sum(axis=0)
    eligible = [i for i, row in enumerate(counts) if prev.acceptable(prev.metrics(row))]

    def rank(i):
        _, fp, _, tp = counts[i]
        u, beta, gamma = params[i]
        return (-tp, fp, abs(beta) + abs(gamma), u, beta, gamma)

    best = min(eligible, key=rank) if eligible else None
    fixed = [prev.metrics(row) for row in curves.sum(axis=0)]
    model.update(
        params=params[best] if eligible else None,
        feasible=len(eligible),
        fixed=prev.select(fixed) + 1 if any(map(prev.acceptable, fixed)) else 235,
        fixed_fallback=not any(map(prev.acceptable, fixed)),
    )
    return model


def choices(x, model):
    return dict(reference=235, adaptive=predict(x, model), fixed=model["fixed"], initial=500)


def pool(records):
    return {name: np.sum([r[name] for r in records], axis=0) for name in records[0]}


def metrics(record):
    return {k: prev.metrics(v) for k, v in record.items()}


def applications(x, curves, model):
    return pool(
        [{k: table[t - 1] for k, t in choices(v, model).items()} for v, table in zip(x, curves)]
    )


def fit(root):
    groups = []
    x = []
    tables = []
    for stage in ("phase22", "phase23"):
        lookup = {k: v for f, k, v in inputs(stage)}
        for f, k, s, y in prev.samples(root, stage):
            groups.append(f)
            x.append(lookup[k])
            tables.append(curve(s, y))
    groups, x, tables = map(np.asarray, (groups, x, tables))
    if len(x) != 48:
        raise ValueError("Incorrect development population")
    model = train(x, tables)
    folds = {}
    held = []
    for f in sorted(set(groups.tolist())):
        test = groups == f
        fold = train(x[~test], tables[~test])
        result = applications(x[test], tables[test], fold)
        folds[f] = dict(model=fold, metrics=metrics(result))
        held.append(result)
    out = dict(
        model=model,
        development=metrics(applications(x, tables, model)),
        cross_validation=metrics(pool(held)),
        folds=folds,
    )
    print(model, out["development"], out["cross_validation"])
    save("fit", out)


def gains(groups):
    keys = list(groups)
    counts = np.array(list(groups.values()))
    pos = counts[:, 0, 2:].sum(axis=1)
    if not np.array_equal(pos, counts[:, 1, 2:].sum(axis=1)):
        raise ValueError("Different evaluation populations")
    delta = counts[:, 1, 3] - counts[:, 0, 3]
    draws = np.random.default_rng(324).integers(0, len(keys), (9999, len(keys)))
    denominator = pos[draws].sum(axis=1)
    ok = denominator > 0
    values = delta[draws].sum(axis=1)[ok] / denominator[ok]
    without = {
        k: float((delta.sum() - delta[i]) / (pos.sum() - pos[i])) if pos.sum() > pos[i] else None
        for i, k in enumerate(keys)
    }
    return dict(
        positive_fragments=int((pos > 0).sum()),
        defined_draws=int(ok.sum()),
        gain=float(delta.sum() / pos.sum()) if pos.sum() else None,
        ci=np.percentile(values, [2.5, 97.5]).tolist() if len(values) else None,
        without=without,
        macro_recall=[float(np.mean(counts[pos > 0, i, 3] / pos[pos > 0])) for i in range(2)]
        if pos.sum()
        else None,
    )


def decisions():
    import hashlib

    raw = (a.HERE / "phase24-fit.json").read_bytes().replace(b"\r\n", b"\n")
    if (
        hashlib.sha256(raw).hexdigest()
        != "c624586ae837aadd49cf549a7998049da83d452f48e6a34cc652b707301d81a1"
    ):
        raise ValueError("Phase 24 fit changed")
    model = json.loads(raw)["model"]
    return {
        key: dict(features=x.tolist(), thresholds=choices(x, model))
        for f, key, x in inputs("phase24")
    }


def freeze(root):
    save("thresholds", decisions())


def evaluate(root):
    locked = a.read("phase24-thresholds.json")
    if locked != decisions():
        raise ValueError("Frozen thresholds differ from the label-free calculation")
    groups = {}
    regions = {}
    for f, k, s, y in prev.samples(root, "phase24"):
        counts = {
            mode: prev.classify(s, y, t / 1000) for mode, t in locked[k]["thresholds"].items()
        }
        regions[k] = metrics(counts)
        groups.setdefault(f, []).append(counts)
    totals = {f: pool(values) for f, values in groups.items()}
    combined = metrics(pool(list(totals.values())))
    boot = gains({f: [r["reference"], r["adaptive"]] for f, r in totals.items()})
    candidate = (
        boot["positive_fragments"] >= 4
        and prev.acceptable(combined["adaptive"])
        and boot["ci"][0] > 0
        and min(boot["without"].values()) > 0
        and combined["adaptive"]["tp"] > combined["fixed"]["tp"]
    )
    out = dict(
        candidate=candidate,
        pooled=combined,
        bootstrap=boot,
        fragments={f: metrics(r) for f, r in totals.items()},
        regions=regions,
    )
    print(combined, boot, candidate)
    save("eval", out)


if __name__ == "__main__":
    WORK.mkdir(exist_ok=True, parents=True)
    if sys.argv[1] != "plan":
        frozen()
    {
        "plan": plan,
        "download": download,
        "prepare": prepare,
        "run": run,
        "fit": fit,
        "freeze": freeze,
        "eval": evaluate,
    }[sys.argv[1]](Path(sys.argv[2]))
