"""Does the T10 map flag what ScrollFiesta's tifxyz_snap leaves misplaced?

Usage: python docs/validation/T10_check_after_snap.py TIFXYZ_SNAP_BINARY OUTPUT_DIR [SEGMENT ...]

Protocol frozen before any run on real data: T10-controle-apres-snap.md.
"""

import json
import shutil
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
import tifffile
from scipy.stats import rankdata
from T10_compare_snap import (
    MAX_POINTS,
    STEP,
    VOLUME,
    densify,
    inward_share,
    local_crop,
    moved_nodes,
    snap,
    valid,
    write_segment,
)

from vesuvius_data_explorer.core.alignment import grid_normals
from vesuvius_data_explorer.core.alignment_map import (
    DEFAULT_MAX_DRIFT_UM,
    DEFAULT_MIN_RELIABILITY,
    alignment_map,
    drift_voxels,
)
from vesuvius_data_explorer.core.catalog import load_catalog
from vesuvius_data_explorer.core.tifxyz import load_tifxyz
from vesuvius_data_explorer.core.volume import open_levels

TILE, BLOCK, WINDOW = 8, 32, (64, 96)
AMPLITUDES_UM, SEEDS, ERROR_UM, BUDGET = (-90, -60, -30, 30, 60, 90), (0, 1), 25.0, 0.2
SIGNALS = ("t10", "s1_unsupported", "s2_displacement")


def best_window(points):
    """Tile-aligned window with the most valid points; the first one on ties."""
    count = np.pad(valid(points).astype(int).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    h, w = WINDOW
    best = max(((count[r + h, c + w] - count[r, c + w] - count[r + h, c] + count[r, c], -r, -c)
                for r in range(0, points.shape[0] - h + 1, TILE)
                for c in range(0, points.shape[1] - w + 1, TILE)))
    return -best[1], -best[2]


def imposed_shift(seed):
    """Per-point shift (µm): one plateau per block, cosine taper over its outer tile."""
    t = np.minimum(np.arange(BLOCK) + 0.5, BLOCK - np.arange(BLOCK) - 0.5) / TILE
    ramp = 0.5 - 0.5 * np.cos(np.pi * np.clip(t, 0, 1))
    amplitudes = np.random.default_rng(seed).permutation(AMPLITUDES_UM).reshape(
        WINDOW[0] // BLOCK, WINDOW[1] // BLOCK)
    return np.kron(amplitudes, np.outer(ramp, ramp))


def tiles(values, reduce):
    """``reduce`` over each tile of a per-point (or per-node, STEP times denser) array."""
    size = TILE * round(values.shape[0] / WINDOW[0])  # A dense grid has 63 * STEP + 1 rows.
    rows, cols = WINDOW[0] // TILE, WINDOW[1] // TILE
    out = np.full((rows, cols), np.nan)
    for r in range(rows):
        for c in range(cols):
            part = values[r * size:(r + 1) * size, c * size:(c + 1) * size]
            out[r, c] = reduce(part)
    return out


def finite_median(part):
    part = part[np.isfinite(part)]
    return np.median(part) if part.size else np.nan


def auc(score, bad):
    ranks = rankdata(score)
    n, m = bad.sum(), (~bad).sum()
    return float((ranks[bad].sum() - n * (n + 1) / 2) / (n * m)) if n and m else None


def recall_at_budget(score, bad):
    """Expected share of the bad tiles in the top ``BUDGET``, ties shared evenly."""
    k = BUDGET * len(score)
    order = -np.sort(-score)
    limit = order[int(np.ceil(k)) - 1]
    above, tied = score > limit, score == limit
    share = (k - above.sum()) / tied.sum()
    return float((bad[above].sum() + share * bad[tied].sum()) / bad.sum()) if bad.any() else None


def t10_score(amap, px):
    with np.errstate(invalid="ignore", divide="ignore"):
        score = np.maximum(np.abs(drift_voxels(amap)) * px / DEFAULT_MAX_DRIFT_UM,
                           DEFAULT_MIN_RELIABILITY / np.maximum(amap.reliability, 1e-9))
    return np.where(np.isfinite(score), score, 1e9)


def run_segment(segment, array, px, binary, work):
    surface = load_tifxyz(segment.uri, max_bytes=512 * 2**20)
    r0, c0 = best_window(surface.points)
    points = np.asarray(surface.points[r0:r0 + WINDOW[0], c0:c0 + WINDOW[1]], dtype=float)
    normals = np.nan_to_num(grid_normals(points))
    shifted = [points + (imposed_shift(s) / px)[..., None] * normals for s in SEEDS]
    crop, _ = local_crop(array, np.concatenate([points, *shifted]), work / "raw.zarr")
    flip = inward_share(points, (array.shape[1] / 2, array.shape[2] / 2)) < 0.5

    def correct(p, name):
        dense = densify(p)
        write_segment(work / f"in_{name}", dense[:, ::-1] if flip else dense)
        report, seconds = snap(binary, work / f"in_{name}", work / "raw.zarr", work / name)
        rasters = [tifffile.imread(work / f"{name}_{k}.tif") for k in ("recto_after", "disp")]
        if flip:
            rasters = [x[:, ::-1] for x in rasters]
        inside = valid(dense)
        missing = np.where(inside, ~np.isfinite(rasters[0]), np.nan)
        moved = np.where(inside, np.abs(rasters[1]), np.nan)
        fixed = moved_nodes(work / name, p, flip)
        amap = alignment_map(replace(surface, points=fixed), [crop], [crop.shape], pixel_size_um=px)
        return fixed, amap, missing, moved, {
            "supported": report["first"]["supported"] / report["n_valid"], "seconds": seconds}

    reference, ref_map, *_, info = correct(points, "reference")
    ref_score = t10_score(ref_map, px)
    trusted = ref_score <= 1
    result = {"segment": segment.segment_id, "window": [int(r0), int(c0)],
              "points": int(valid(points).sum()), "flipped": bool(flip),
              "reference": {**info, "flagged_share": float(np.mean(ref_score[ref_map.points > 0] > 1)),
                            "trusted_tiles": int(trusted.sum())}, "draws": []}
    for seed, p in zip(SEEDS, shifted):
        fixed, amap, missing, moved, info = correct(p, f"draw_{seed}")
        error = tiles(np.abs(((fixed - reference) * normals).sum(-1)) * px, finite_median)
        imposed = tiles(np.where(valid(p), np.abs(imposed_shift(seed)), np.nan), finite_median)
        keep = trusted & np.isfinite(error) & (amap.points > 0)
        rows = {"error_um": error, "imposed_um": imposed, "t10": t10_score(amap, px),
                "s1_unsupported": tiles(missing, np.nanmean),
                "s2_displacement": tiles(moved, finite_median)}
        result["draws"].append({"seed": seed, **info, "tiles": {
            k: [round(float(x), 4) for x in np.nan_to_num(v[keep])] for k, v in rows.items()}})
    return result


def evaluate(record):
    data = {k: np.concatenate([d["tiles"][k] for d in record["draws"]])
            for k in ("error_um", *SIGNALS)}
    error, bad = data["error_um"], data["error_um"] > ERROR_UM
    flagged = data["t10"] > 1
    out = {"segment": record["segment"], "tiles": len(bad), "bad": int(bad.sum()),
           "evaluable": bool(bad.sum() >= 5 and (~bad).sum() >= 5),
           "auc": {k: auc(data[k], bad) for k in SIGNALS},
           "recall_20": {k: recall_at_budget(data[k], bad) for k in SIGNALS},
           "flagged": int(flagged.sum()), "flagged_bad": int((flagged & bad).sum()), "by_error": {}}
    for low, high in ((25, 50), (50, 75), (75, np.inf)):
        part = (error > low) & (error <= high)
        out["by_error"][f">{low}"] = [int((part & flagged).sum()), int(part.sum())]
    return out


def summarize(records):
    rows = [evaluate(r) for r in records]
    good = [r for r in rows if r["evaluable"]]
    summary = {"segments": rows, "evaluable": len(good)}
    if good:
        summary["median_auc"] = {k: float(np.median([r["auc"][k] for r in good])) for k in SIGNALS}
        summary["median_recall_20"] = {k: float(np.median([r["recall_20"][k] for r in good]))
                                       for k in SIGNALS}
        summary["t10_beats_both"] = sum(
            r["auc"]["t10"] > max(r["auc"][k] for k in SIGNALS[1:]) for r in good)
        summary["conclusive"] = len(good) >= 7
        summary["useful"] = (summary["conclusive"] and summary["median_recall_20"]["t10"] >= 0.4
                             and summary["t10_beats_both"] >= 7)
    return summary


def main():
    binary, out = str(Path(sys.argv[1]).resolve()), Path(sys.argv[2]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    catalog = load_catalog()
    volume = next(v for v in catalog.volumes if v.volume_id == VOLUME and v.codec == "standard"
                  and v.uri.startswith("s3://"))
    array = open_levels(volume.uri)[0][0]
    for segment in sorted((s for s in catalog.segments if not s.superseded
                           and s.target_volume_id == VOLUME), key=lambda s: s.segment_id):
        target = out / f"{segment.segment_id}.json"
        if target.exists() or (sys.argv[3:] and segment.segment_id not in sys.argv[3:]):
            continue
        points = load_tifxyz(segment.uri, max_bytes=512 * 2**20).points
        spacing = np.nanmedian(np.linalg.norm(np.diff(points, axis=1), axis=-1))
        if valid(points).sum() <= MAX_POINTS or round(float(spacing)) != STEP:
            continue
        work = out / f"work_{segment.segment_id}"
        shutil.rmtree(work, ignore_errors=True)
        work.mkdir()
        target.write_text(json.dumps(run_segment(segment, array, volume.pixel_size_um, binary, work)))
        shutil.rmtree(work)
        print(segment.segment_id, "done", flush=True)
    records = [json.loads(p.read_text()) for p in sorted(out.glob("2*.json"))]
    (out / "summary.json").write_text(json.dumps(summarize(records), indent=1))


if __name__ == "__main__":
    main()
