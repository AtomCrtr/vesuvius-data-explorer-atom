"""Phase 23. Run from repository root with stage and the historical data directory."""

import json
import sys
from pathlib import Path

import numpy as np
import phase19 as a
import phase20 as b
from scipy import ndimage as ndi

WORK = Path("data/phase23")


def save(name, value):
    (a.HERE / f"phase23-{name}.json").write_text(
        json.dumps(value, indent=1, allow_nan=False) + "\n", encoding="utf8"
    )


def plan(root):
    points = {}
    previous = a.read("phase21-plan.json")
    for f, pts in a.read("phase19-plan.json").items():
        old = list(a.boxes(f)) + [
            (r, c, 706, 706) for r, c in pts + previous[f] + a.read("phase22-plan.json")[f]
        ]
        points[f] = a.select(a.mask_for(f, root), old)
    save("plan", points)


def download(root):
    from concurrent.futures import ThreadPoolExecutor

    import phase13_eval as ev
    import tifffile

    for f, pts in a.read("phase23-plan.json").items():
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
    for f, pts in a.read("phase23-plan.json").items():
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
    for group in a.read("phase23-inputs.json").values():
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
        "plan.json": "ef193452e22e126d61a40f15071fbe56eea85978cf0e630676de75e4953e92b8",
        "protocol.md": "19c158c5edc664a649149b4ebccd350c5b579545add6dfe332ef87dc3e5ae72d",
    }.items():
        raw = (a.HERE / ("phase23-" + suffix)).read_bytes().replace(b"\r\n", b"\n")
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError(suffix)


def samples(root, stage):
    from phase12_ink_eval import sample_labels
    from PIL import Image

    Image.MAX_IMAGE_PIXELS = None
    folder = WORK.parent / stage
    inputs = a.read(stage + "-inputs.json")
    hashes = a.read(stage + "-scores.json")
    plan = a.read(stage + "-plan.json")
    coords = {f"{f}-{i}": pt for f, pts in plan.items() for i, pt in enumerate(pts)}
    if (
        set(hashes) != set(coords)
        or {k: r["origin"] for v in inputs.values() for k, r in v["regions"].items()} != coords
    ):
        raise ValueError("Unexpected validation coordinates")
    for k, item in hashes.items():
        if a.p.sha(folder / (k + ".npz")) != item["sha256"]:
            raise ValueError(k)
    for f, frag in inputs.items():
        path = root / a.phase(f) / f.lower() / "inklabels.png"
        if f == "Frag4":
            path = root / "phase11/raw/inklabels.png"
        if a.p.sha(path) != a.read(a.phase(f) + "-eval.json")["fragments"][f]["labels"]["sha256"]:
            raise ValueError(f)
        truth = np.asarray(Image.open(path).convert("L")) > 127
        if list(truth.shape) != a.previous(f)["mask_shape"]:
            raise ValueError(f)
        for k, r in frag["regions"].items():
            with np.load(folder / (k + ".npz")) as z:
                valid = z["valid"]
                scores = z["original"][valid].astype(float)
            if scores.size != hashes[k]["valid"] or not np.all((scores >= 0) & (scores <= 1)):
                raise ValueError(k)
            yield f, k, scores, sample_labels(truth, r["origin"], 0)[valid]


def metrics(counts):
    tn, fp, fn, tp = map(int, counts)

    def ratio(x, y):
        return x / y if y else None

    return dict(
        tn=tn,
        fp=fp,
        fn=fn,
        tp=tp,
        recall=ratio(tp, tp + fn),
        precision=ratio(tp, tp + fp),
        fpr=ratio(fp, tn + fp),
        f1=ratio(2 * tp, 2 * tp + fn + fp),
    )


def acceptable(m):
    return (
        m["precision"] is not None
        and m["fpr"] is not None
        and m["precision"] >= 1 / 3
        and m["fpr"] <= 0.03
    )


def select(curve):
    valid = [i for i, m in enumerate(curve) if acceptable(m)]
    return (
        max(valid, key=lambda i: (curve[i]["tp"], -curve[i]["fp"], i)) if valid else len(curve) - 1
    )


def logits(s):
    from scipy.special import logit

    return logit(np.clip(s, 1e-6, 1 - 1e-6))


def logistic(hist):
    from scipy.optimize import minimize
    from scipy.special import expit

    n, pos, x = hist[:, hist[0] > 0]
    x = x / n

    def loss(params):
        z = params[0] + params[1] * x
        residual = n * expit(z) - pos
        return float((n * np.logaddexp(0, z) - pos * z).sum() / n.sum()), np.array(
            [residual.sum(), x @ residual]
        ) / n.sum()

    result = minimize(
        loss,
        [0.0, 1.0],
        jac=True,
        method="L-BFGS-B",
        bounds=[(None, None), (0, None)],
        options={"ftol": 1e-14, "gtol": 1e-10},
    )
    if not result.success:
        raise ValueError(result.message)
    return dict(intercept=float(result.x[0]), slope=float(result.x[1]))


def fit(root):
    thresholds = np.arange(1, 501) / 1000
    counts = np.zeros((501, 2), dtype=np.int64)
    hist = np.zeros((3, 4096))
    for f, k, s, y in samples(root, "phase22"):
        group = np.searchsorted(thresholds, s, side="right")
        counts += np.bincount(group * 2 + y, minlength=1002).reshape(-1, 2)
        bins = np.minimum((s * 4096).astype(int), 4095)
        for j, w in enumerate((None, y, logits(s))):
            hist[j] += np.bincount(bins, weights=w, minlength=4096)
    below = counts.cumsum(axis=0)[:-1]
    curve = [
        metrics((tn, fp, fn, tp)) for (tn, fn), (fp, tp) in zip(below, counts.sum(axis=0) - below)
    ]
    i = select(curve)
    result = dict(
        threshold=float(thresholds[i]),
        selected=curve[i],
        reference=curve[-1],
        calibration=logistic(hist),
        feasible=sum(map(acceptable, curve)),
    )
    print(result)
    save("fit", result)


def get_fit():
    import hashlib

    raw = (a.HERE / "phase23-fit.json").read_bytes().replace(b"\r\n", b"\n")
    if (
        hashlib.sha256(raw).hexdigest()
        != "f4717e60ef2e97d2ac8316d5429e9cc2fd102bc7febe5d4dc52abba8cc2265d6"
    ):
        raise ValueError("Phase 23 fit changed")
    return json.loads(raw)


def classify(s, y, t):
    return np.bincount(y.astype(np.int64) * 2 + (s >= t), minlength=4)


def calibration_bins(s, y):
    idx = np.minimum((s * 10).astype(int), 9)
    return np.stack([np.bincount(idx, weights=w, minlength=10) for w in (None, s, y, (s - y) ** 2)])


def calibration_report(hist):
    n, score, truth, err = hist
    return dict(
        brier=float(err.sum() / n.sum()),
        ece=float(abs(score - truth).sum() / n.sum()),
        bins=[
            dict(
                index=i,
                count=int(m),
                mean=float(score[i] / m) if m else None,
                observed=float(truth[i] / m) if m else None,
            )
            for i, m in enumerate(n)
        ],
    )


def gains(groups):
    keys = list(groups)
    counts = np.array(list(groups.values()))
    pos = counts[:, 0, 2:].sum(axis=1)
    if not np.array_equal(pos, counts[:, 1, 2:].sum(axis=1)):
        raise ValueError("Different evaluation populations")
    delta = counts[:, 1, 3] - counts[:, 0, 3]
    draws = np.random.default_rng(323).integers(0, len(keys), (9999, len(keys)))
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


def paired(counts):
    return dict(reference=metrics(counts[0]), selected=metrics(counts[1]))


def evaluate(root):
    from scipy.special import expit

    config = get_fit()
    cal = config["calibration"]
    rows, groups = {}, {}
    hist = np.zeros((2, 4, 10))
    for f, k, s, y in samples(root, "phase23"):
        counts = np.array([classify(s, y, t) for t in (0.5, config["threshold"])])
        adjusted = expit(cal["intercept"] + cal["slope"] * logits(s))
        hist[0] += calibration_bins(s, y)
        hist[1] += calibration_bins(adjusted, y)
        rows[k] = paired(counts)
        groups[f] = groups.get(f, 0) + counts
    pooled = paired(sum(groups.values()))
    boot = gains(groups)
    passed = (
        boot["positive_fragments"] >= 4
        and acceptable(pooled["selected"])
        and boot["ci"][0] > 0
        and min(boot["without"].values()) > 0
    )
    result = dict(
        threshold=config["threshold"],
        pooled=pooled,
        bootstrap=boot,
        candidate=passed,
        fragments={k: paired(v) for k, v in groups.items()},
        regions=rows,
        raw=calibration_report(hist[0]),
        adjusted=calibration_report(hist[1]),
    )
    save("eval", result)
    print(pooled, boot, passed)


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
        "eval": evaluate,
    }[sys.argv[1]](Path(sys.argv[2]))
