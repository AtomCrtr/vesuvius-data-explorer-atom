"""Frag6 registration and label sensitivity. Offsets in native row, column order."""

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import phase19 as a
import phase20 as b
from PIL import Image
from scipy import ndimage as ndi
from scipy.signal import fftconvolve

BASE = Path("data/phase24")
META = a.read("phase14-eval.json")["fragments"]["Frag6"]["labels"]
CASES = ("Frag6-1", "Frag6-2")
R = 32


def save(stage, obj):
    (a.HERE / f"phase27-{stage}.json").write_text(
        json.dumps(obj, indent=1, allow_nan=False) + "\n", encoding="utf8"
    )


def corr(image, kernel):
    return fftconvolve(image, kernel[::-1, ::-1], mode="valid")


def surface(ct, ir, mask, box, r=R):
    y, x, n = box
    area = np.s_[y : y + n, x : x + n]
    m = mask[area].astype(float)
    if m.sum() < 0.5 * n * n:
        raise ValueError("Insufficient support")
    ref = ct[area]
    centered = m * (ref - np.average(ref, weights=m))
    search = ir[y - r : y + n + r, x - r : x + n + r].astype(float)
    search -= search.mean()
    var = corr(search**2, m) - corr(search, m) ** 2 / m.sum()
    if var.min() <= 0 or not centered.any():
        raise ValueError("Constant features")
    return corr(search, centered) / np.sqrt((centered**2).sum() * var)


def peak(s):
    y, x = np.unravel_index(s.argmax(), s.shape)
    r = len(s) // 2
    return dict(dy=int(y - r), dx=int(x - r), score=float(s[y, x]), zero=float(s[r, r]))


def consistent(main, control, quadrants):
    def close(p):
        return max(abs(main[k] - p[k]) for k in ("dy", "dx")) <= 6

    return bool(
        main["score"] >= 0.1
        and max(abs(main["dy"]), abs(main["dx"])) < R
        and close(control)
        and sum(map(close, quadrants)) >= 3
    )


def origin(key):
    i = int(key.split("-")[1])
    pos = a.read("phase24-plan.json")["Frag6"][i]
    if pos != a.read("phase24-inputs.json")["Frag6"]["regions"][key]["origin"]:
        raise ValueError(key)
    return pos


def geometry(root, r=R):
    url = META["url"].replace("inklabels.png", "ir.png")
    path = a.p.fetch(url, Path("data/phase27/ir.png"), [100000000])
    digest = a.p.sha(path)
    if digest != "7d5f4e617fa46d9e8882e18ba4448b130fe06dbc5380f08c58137960b35c6c85":
        raise ValueError("Different IR")
    mask = a.mask_for("Frag6", root)
    ir = np.asarray(Image.open(path).convert("L"))
    if mask.shape != ir.shape:
        raise ValueError("Shape mismatch")
    raw = a.read("phase24-inputs.json")["Frag6"]["raw"]
    layers = []
    for z in range(30, 35):
        name = f"Frag6-raw-{z}.npy"
        layers.append(b.checked(BASE / name, raw[name]))
    result = {}
    for key in CASES:
        y, x = origin(key)
        box = np.s_[y : y + 706, x : x + 706]
        support = (
            ndi.minimum_filter(mask[box].astype("u1"), size=2 * (r + 16) + 1, mode="constant") > 0
        )
        ct = np.mean(layers, axis=0)[int(key[-1])]
        row = dict(pixels=int(support[137:569, 137:569].sum()))
        for sigma in (2, 4):
            features = [
                ndi.gaussian_gradient_magnitude(v.astype(float), sigma) for v in (ct, ir[box])
            ]
            full = surface(*features, support, (137, 137, 432), r)
            parts = [
                peak(surface(*features, support, (i, j, 216), r))
                for i in (137, 353)
                for j in (137, 353)
            ]
            row[str(sigma)] = dict(main=peak(full), quadrants=parts)
        if r == R:
            row["accepted"] = consistent(row["2"]["main"], row["4"]["main"], row["2"]["quadrants"])
        result[key] = row
    save("geometry" if r == R else "wide", dict(url=url, sha256=digest, regions=result))


def changes(labels, y, x, r=R):
    # Repeated coordinates count once per original model pixel.
    truth = labels[y, x]
    lo, hi = int(min(x.min(), y.min())), int(max(x.max(), y.max())) + 1
    window = labels[lo - r : hi + r, lo - r : hi + r].astype(float)
    counts = []
    for group in (~truth, truth):
        weights = np.zeros((hi - lo, hi - lo))
        np.add.at(weights, (y[group] - lo, x[group] - lo), 1)
        hits = np.rint(corr(window, weights)).astype(int)
        counts.append(hits)
    return np.stack([counts[0], truth.sum() - counts[1]])


def at(m, dy, dx):
    gain, loss = map(int, m[:, R + dy, R + dx])
    return dict(dy=dy, dx=dx, gain=gain, loss=loss, net=gain - loss)


def bounds(m):
    result = {}
    for radius in (4, 8, 16, 32):
        s = slice(R - radius, R + radius + 1)
        net = (m[0] - m[1])[s, s]
        row = {}
        for name, value in (("best", net.max()), ("worst", net.min())):
            pts = np.argwhere(net == value) - radius
            dy, dx = pts[np.sum(pts**2, axis=1).argmin()]
            row[name] = at(m, int(dy), int(dx))
        result[str(radius)] = row
    return result


def evaluate(root):
    path = root / "phase14/frag6/inklabels.png"
    if a.p.sha(path) != META["sha256"]:
        raise ValueError("Wrong labels")
    labels = np.asarray(Image.open(path).convert("L")) > 127
    geom = a.read("phase27-geometry.json")["regions"]
    result = {}
    maps = {}
    axis = 2 + np.arange(192, 832) * 2.215 / 3.24
    core = np.s_[192:832, 192:832]
    for key in CASES:
        oy, ox = origin(key)
        digest = a.read("phase24-scores.json")[key]["sha256"]
        with b.checked(BASE / (key + ".npz"), digest) as z:
            valid = z["valid"][core]
            pred = (z["original"][core].astype(float) >= 0.221) & valid
        yy, xx = [np.rint(o + axis).astype(int) - o for o in (oy, ox)]
        local = labels[oy : oy + 706, ox : ox + 706]
        t = local[np.ix_(yy, xx)]
        before = np.bincount(2 * t[valid].astype(int) + pred[valid], minlength=4).tolist()
        if before != a.read("phase26-eval.json")["regions"][key]["threshold"]["before"]:
            raise ValueError("Phase 26 mismatch")
        i, j = np.where(pred)
        y, x = yy[i], xx[j]
        m = changes(local, y, x)
        if m[:, R, R].any():
            raise ValueError("Origin mismatch")
        maps[key] = m
        p = geom[key]["2"]["main"]
        result[key] = dict(before=before, peak=at(m, p["dy"], p["dx"]), bounds=bounds(m))
    save("eval", dict(regions=result, common=bounds(sum(maps.values()))))
    save("maps", {k: v.tolist() for k, v in maps.items()})


if __name__ == "__main__":
    raw = (a.HERE / "phase27-protocol.md").read_text(encoding="utf8").encode()
    if (
        hashlib.sha256(raw).hexdigest()
        != "7ee5654e04563cc9270e769858392a86a16542283adf3b99fcf2448d00d05ca1"
    ):
        raise ValueError("Protocol changed")
    if sys.argv[1] in ("geometry", "wide"):
        geometry(Path(sys.argv[2]), R if sys.argv[1] == "geometry" else 96)
    elif sys.argv[1] == "eval":
        evaluate(Path(sys.argv[2]))
    else:
        raise ValueError("Expected geometry, wide or eval")
