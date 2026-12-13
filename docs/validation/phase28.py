"""Cross-grid persistence outside translated annotations. No model fitting."""

import json
import sys
from pathlib import Path

import numpy as np
import phase19 as a
import phase26 as p
from PIL import Image
from scipy import ndimage as ndi

RADII = (0, 4, 8, 16, 32)
PRIMARY = ("Frag6-1", "Frag6-2")


def outside(labels, y, x, r):
    if (
        min(y.min(), x.min()) < r
        or y.max() + r >= labels.shape[0]
        or x.max() + r >= labels.shape[1]
    ):
        raise ValueError("Incomplete translation support")
    dist = ndi.distance_transform_cdt(~labels, metric="chessboard")
    sampled = dist[np.ix_(y, x)]
    return np.where(sampled < 0, np.inf, sampled)


def audit(labels, y, x, r):
    # A summed-area table tests every shift, including corners, without a distance transform.
    table = np.pad(labels, ((1, 0), (1, 0))).cumsum(0).cumsum(1)
    lo, hi = y[:, None] - r, y[:, None] + r + 1
    left, right = x - r, x + r + 1
    return table[hi, right] - table[lo, right] - table[hi, left] + table[lo, left] == 0


def catalog(mask, scores, yy, xx, minimum=256):
    ids, n = ndi.label(mask, structure=np.ones((3, 3)))
    sizes = np.bincount(ids.ravel(), minlength=n + 1)[1:]
    cases = []
    for i, (rows, cols) in enumerate(ndi.find_objects(ids), 1):
        if sizes[i - 1] < minimum:
            continue
        area = np.s_[rows, cols]
        field = np.where(ids[area] == i, scores[area], -np.inf)
        y, x = np.unravel_index(field.argmax(), field.shape)
        point = [int(yy[rows.start + y]), int(xx[cols.start + x])]
        cases.append(
            dict(
                pixels=int(sizes[i - 1]),
                native_yx=point,
                min_score=float(field[y, x]),
                core_box=[rows.start, cols.start, rows.stop, cols.stop],
            )
        )
    return dict(
        components=int(n),
        largest=int(sizes.max(initial=0)),
        cases=sorted(cases, key=lambda c: -c["pixels"]),
    )


def measure(scores, valid, dist, yy, xx):
    positive = np.asarray(scores, dtype=float) >= p.T
    fp = valid & positive[0] & (dist > 0)
    votes = positive[1:].sum(axis=0)
    counts = {str(r): np.bincount(votes[fp & (dist > r)], minlength=4).tolist() for r in RADII}
    stable = fp & (votes == 3) & (dist > 32)
    return dict(counts=counts, **catalog(stable, np.min(scores, axis=0), yy, xx))


def evaluate(root):
    Image.MAX_IMAGE_PIXELS = None
    baseline = a.read("phase26-eval.json")["regions"]
    original = a.read("phase24-scores.json")
    shifted = a.read("phase26-scores.json")
    rows = {}
    for frag, points in a.read("phase24-plan.json").items():
        path = root / (
            "phase11/raw/inklabels.png"
            if frag == "Frag4"
            else a.phase(frag) + "/" + frag.lower() + "/inklabels.png"
        )
        if (
            a.p.sha(path)
            != a.read(a.phase(frag) + "-eval.json")["fragments"][frag]["labels"]["sha256"]
        ):
            raise ValueError(frag)
        truth = np.asarray(Image.open(path).convert("L")) > 127
        for i, (y, x) in enumerate(points):
            key = f"{frag}-{i}"
            local = truth[y : y + 706, x : x + 706]
            axis = 2 + np.arange(192, 832) * 2.215 / 3.24
            yy, xx = [np.rint(o + axis).astype(int) for o in (y, x)]
            dist = outside(local, yy - y, xx - x, 32)
            for r in RADII:
                if not np.array_equal(dist > r, audit(local, yy - y, xx - x, r)):
                    raise ValueError((key, r))
            with (
                p.b.checked(p.BASE / (key + ".npz"), original[key]["sha256"]) as ref,
                p.b.checked(p.WORK / (key + ".npz"), shifted[key]["sha256"]) as maps,
            ):
                scores = [ref["original"][p.CORE]] + [maps[name] for name in p.SHIFTS]
                if not np.isfinite(scores).all():
                    raise ValueError(key)
                row = measure(scores, ref["valid"][p.CORE], dist, yy, xx)
            if row["counts"]["0"] != baseline[key]["threshold"]["fp_votes"]:
                raise ValueError("Phase 26 mismatch " + key)
            rows[key] = row
    if rows.keys() != baseline.keys():
        raise ValueError("Incomplete regions")
    groups = {}
    for name, keys in (("primary", PRIMARY), ("other", rows.keys() - set(PRIMARY)), ("all", rows)):
        groups[name] = {
            str(r): np.sum([rows[k]["counts"][str(r)] for k in keys], axis=0).tolist()
            for r in RADII
        }
    return dict(groups=groups, regions=rows)


if __name__ == "__main__":
    result = evaluate(Path(sys.argv[1]))
    (a.HERE / "phase28-eval.json").write_text(
        json.dumps(result, indent=1, allow_nan=False) + "\n", encoding="utf8"
    )
    print(result["groups"])
    for k, row in result["regions"].items():
        if sum(row["counts"]["0"]):
            print(
                k,
                row["counts"]["32"],
                row["components"],
                row["largest"],
                len(row["cases"]),
                sum(c["pixels"] for c in row["cases"]),
            )
