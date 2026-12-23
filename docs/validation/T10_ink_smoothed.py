"""Ink detection with the smoothed tifxyz_snap correction, on fresh windows.

Usage: python docs/validation/T10_ink_smoothed.py SNAP_BINARY VILLA_DIR CHECKPOINT TRIAL_DIR OUTPUT_DIR [SEGMENT ...]

Protocol frozen before any measurement: T10-encre-snap-lisse.md. TRIAL_DIR is the output of
T10_ink_after_snap.py, used only to avoid its windows.
"""

import json
import shutil
import sys
import time
from pathlib import Path

import numpy as np
import tifffile
from scipy.ndimage import gaussian_filter
from T10_check_after_snap import auc
from T10_compare_snap import (
    STEP,
    VOLUME,
    densify,
    inward_share,
    local_crop,
    snap,
    valid,
    write_segment,
)
from T10_ink_after_snap import (
    CELL,
    COVERAGE,
    GRID,
    MARGIN,
    MIN_CONTROL,
    WINDOW,
    cells,
    fetch,
    load_model,
    node_normals,
    predict,
    published_maps,
    references,
    render,
)

from vesuvius_data_explorer.core.catalog import load_catalog
from vesuvius_data_explorer.core.tifxyz import load_tifxyz
from vesuvius_data_explorer.core.volume import open_levels

AGREEMENT, SMOOTH, MIN_WEIGHT, MIN_GAIN = 0.45, 2 * STEP, 1e-3, 0.02
NEEDED = {11: 9, 10: 9, 9: 8}


def candidates(maps, shape, used):
    """Disjoint windows, best agreement of the two fine maps first."""
    k, scored = STEP // CELL, []
    both = (maps > 5).all(axis=0)
    for r in range(0, shape[0] - WINDOW[0] + 1, GRID):
        for c in range(0, shape[1] - WINDOW[1] + 1, GRID):
            box = (slice(r * k, (r + WINDOW[0]) * k), slice(c * k, (c + WINDOW[1]) * k))
            if both[box].mean() >= COVERAGE:
                value = np.corrcoef(maps[0][box][both[box]], maps[1][box][both[box]])[0, 1]
                if value >= AGREEMENT:
                    scored.append((float(value), r, c))
    taken, kept = [tuple(u) for u in used], []
    for value, r, c in sorted(scored, reverse=True):
        if all(abs(r - a) >= WINDOW[0] or abs(c - b) >= WINDOW[1] for a, b in taken):
            taken.append((r, c))
            kept.append((value, r, c))
    return kept


def measure(points, corner, size, maps, official, array, tools, work):
    """One window. Stops after the control when the published rendering fails it."""
    binary, model, normalize = tools
    (r, c), shape, start = corner, (size[0] * STEP, size[1] * STEP), time.perf_counter()
    p = np.asarray(points[r:r + size[0] + 1, c:c + size[1] + 1], dtype=float)
    dense = densify(p)
    d, normals = dense.astype(float), densify(node_normals(p)).astype(float)
    with np.errstate(invalid="ignore"):
        normals /= np.linalg.norm(normals, axis=-1, keepdims=True)
    crop, _ = local_crop(array, p, work / "raw.zarr")

    def ink_map(shift):
        surface = d + shift[..., None] * normals
        return predict(model, normalize, render(crop, surface, normals, 0)[:, :shape[0], :shape[1]])

    inside = np.zeros(shape, dtype=bool)
    inside[MARGIN:-MARGIN, MARGIN:-MARGIN] = True
    zero = np.zeros(d.shape[:2])
    published = ink_map(zero)
    target = official[r * STEP:r * STEP + shape[0], c * STEP:c * STEP + shape[1]]
    here = inside & np.isfinite(published) & (target > 0)
    result = {"corner": [int(r), int(c)],
              "control": float(np.corrcoef(published[here], target[here])[0, 1])}
    if not result["control"] >= MIN_CONTROL:
        return result

    flip = inward_share(p, (array.shape[1] / 2, array.shape[2] / 2)) < 0.5
    write_segment(work / "in", dense[:, ::-1] if flip else dense)
    snap(binary, work / "in", work / "raw.zarr", work / "out")
    moved = np.stack([tifffile.imread(work / "out" / f"{n}.tif") for n in "zyx"], axis=-1)
    moved = moved[:, ::-1] if flip else moved
    ok = (moved > -0.5).all(axis=-1) & valid(d) & valid(normals)
    raw = np.where(ok, ((moved - d) * normals).sum(axis=-1), 0.0)
    median = float(np.median(raw[ok]))
    weight = gaussian_filter(ok.astype(float), SMOOTH)
    smooth = np.where(weight > MIN_WEIGHT,
                      gaussian_filter(raw, SMOOTH) / np.maximum(weight, MIN_WEIGHT) - median, 0.0)
    small = {"published": cells(published), "smooth": cells(ink_map(smooth)),
             "inverted": cells(ink_map(-smooth)), "raw": cells(ink_map(raw))}
    k = STEP // CELL
    ref = maps[:, r * k:(r + size[0]) * k, c * k:(c + size[1]) * k]
    ink, blank = (ref > 127).all(axis=0), ((ref > 5) & (ref < 80)).all(axis=0)
    use = (cells(inside) == 1) & (ink | blank) & np.all([np.isfinite(x) for x in small.values()], axis=0)
    return {**result, "ink_cells": int((ink & use).sum()), "blank_cells": int((blank & use).sum()),
            "median_shift_vox": median, "smooth_p5_p95": np.percentile(smooth[ok], [5, 95]).tolist(),
            "auc": {name: float(auc(x[use], ink[use])) for name, x in small.items()},
            "seconds": time.perf_counter() - start}


def summarize(records):
    rows = [r for r in records if "auc" in r]
    out = {"measured": len(rows), "excluded": [r["segment"] for r in records if "auc" not in r]}
    if not rows:
        return {**out, "verdict": "not conclusive"}
    values = {n: np.array([r["auc"][n] for r in rows]) for n in rows[0]["auc"]}
    gains = values["smooth"] - values["published"]
    up, median = int((gains > 0).sum()), float(np.median(gains))
    verdict = "not confirmed"
    if len(rows) < min(NEEDED):
        verdict = "not conclusive"
    elif up >= NEEDED[len(rows)]:
        verdict = "confirmed" if median >= MIN_GAIN else "real but too small"
    return {**out, "up": up, "median_gain": median, "gains": gains.tolist(), "verdict": verdict,
            "median_auc": {n: float(np.median(v)) for n, v in values.items()},
            "median_gain_inverted": float(np.median(values["inverted"] - values["published"])),
            "median_gain_raw": float(np.median(values["raw"] - values["published"])),
            "smooth_beats_inverted": int((values["smooth"] > values["inverted"]).sum())}


def main():
    binary, villa, checkpoint, trial, out = (Path(a).resolve() for a in sys.argv[1:6])
    out.mkdir(parents=True, exist_ok=True)
    catalog = load_catalog()
    volume = next(v for v in catalog.volumes if v.volume_id == VOLUME and v.codec == "standard"
                  and v.uri.startswith("s3://"))
    array = open_levels(volume.uri)[0][0]
    tools = (str(binary), *load_model(villa, checkpoint))
    for segment in sorted((s for s in catalog.segments if not s.superseded
                           and s.target_volume_id == VOLUME), key=lambda s: s.segment_id):
        name = segment.segment_id
        target, previous = out / f"{name}.json", trial / f"{name}.json"
        if target.exists() or not previous.exists() or (sys.argv[6:] and name not in sys.argv[6:]):
            continue
        fine_1, fine_2, ink_key = published_maps(segment.uri)
        points = load_tifxyz(segment.uri, max_bytes=512 * 2**20).points
        maps = references((fine_1, fine_2), points.shape)
        official = tifffile.imread(fetch(ink_key))
        record = {"segment": name, "failed_control": []}
        for value, r, c in candidates(maps, points.shape, [json.loads(previous.read_text())["corner"]]):
            work = out / f"work_{name}"
            shutil.rmtree(work, ignore_errors=True)
            work.mkdir()
            result = measure(points, (r, c), WINDOW, maps, official, array, tools, work)
            shutil.rmtree(work)
            if "auc" in result:
                record.update(agreement=value, **result)
                break
            record["failed_control"].append({"agreement": value, **result})
            print(name, "control failed", result, flush=True)
        target.write_text(json.dumps(record))
        print(name, "done", flush=True)
    records = [json.loads(p.read_text()) for p in sorted(out.glob("2*.json"))]
    (out / "summary.json").write_text(json.dumps(summarize(records), indent=1))


if __name__ == "__main__":
    main()
