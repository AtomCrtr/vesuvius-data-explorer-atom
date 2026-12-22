"""Ink detection (scrollprize/ink_9um) on published segments, before and after tifxyz_snap.

Usage: python docs/validation/T10_ink_after_snap.py SNAP_BINARY VILLA_DIR CHECKPOINT OUTPUT_DIR [SEGMENT ...]

Protocol frozen before any comparison: T10-encre-apres-snap.md. Needs torch and the villa clone.
"""

import io
import json
import re
import shutil
import sys
import time
import types
from pathlib import Path

import numpy as np
import requests
import tifffile
import torch
from PIL import Image
from scipy.ndimage import map_coordinates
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

from vesuvius_data_explorer.core.catalog import load_catalog
from vesuvius_data_explorer.core.tifxyz import load_tifxyz
from vesuvius_data_explorer.core.volume import open_levels

BUCKET = "https://vesuvius-challenge-open-data.s3.amazonaws.com/"
WINDOW, GRID, COVERAGE, AGREEMENT = (64, 96), 16, 0.6, 0.5
LAYERS = np.arange(6, 23) - 13.5  # The 17 of 28 published layers ink_9um reads; 13.5 is the surface.
SHIFTS, PATCH, STRIDE, CELL = (-3, 0, 3), 128, 64, 5  # CELL: pixels per reference cell (4 per node).
MIN_CONTROL, MARGIN = 0.85, 65  # MARGIN: outer pixels without full patch overlap, not scored.
Image.MAX_IMAGE_PIXELS = None


def published_maps(uri):
    prefix = uri.split("open-data/")[1].split("/mesh/")[0] + "/ink-detection/"
    keys = []
    for folder in (prefix, prefix + "downsampled/"):
        keys += re.findall(r"<Key>([^<]*)</Key>", requests.get(
            BUCKET, params={"list-type": 2, "delimiter": "/", "prefix": folder}, timeout=60).text)
    def pick(*words):
        return next((k for k in keys if all(w in k for w in words)), None)
    return (pick("downsampled/", "1.129um"), pick("downsampled/", "2.399um"),
            pick("ink9um-hybrid3d2d-s43-20k", ".tif"))


def fetch(key):
    reply = requests.get(BUCKET + key, timeout=600)
    reply.raise_for_status()
    return io.BytesIO(reply.content)


def references(keys, shape):
    size = (shape[1] * STEP // CELL, shape[0] * STEP // CELL)
    return np.stack([np.asarray(Image.open(fetch(k)).convert("L").resize(size, Image.BOX), dtype=float)
                     for k in keys])


def pick_window(maps, shape):
    """Window where the two fine maps agree best; None below AGREEMENT."""
    k, best = STEP // CELL, (AGREEMENT, None)
    both = (maps > 5).all(axis=0)
    for r in range(0, shape[0] - WINDOW[0] + 1, GRID):
        for c in range(0, shape[1] - WINDOW[1] + 1, GRID):
            box = (slice(r * k, (r + WINDOW[0]) * k), slice(c * k, (c + WINDOW[1]) * k))
            if both[box].mean() >= COVERAGE:
                value = np.corrcoef(maps[0][box][both[box]], maps[1][box][both[box]])[0, 1]
                if value > best[0]:
                    best = (value, (r, c))
    return best


def load_model(villa, checkpoint):
    sys.path.insert(0, str(villa / "ink-detection"))
    package = types.ModuleType("vesuvius")  # Skips the package's heavy optional imports.
    package.__path__ = [str(villa / "vesuvius/src/vesuvius")]
    sys.modules["vesuvius"] = package
    from koine_machines.inference.infer import build_repo_training_model_bundle
    from vesuvius.image_proc.intensity.normalization import normalize_robust

    payload = torch.load(checkpoint, map_location="cpu", weights_only=True)
    return build_repo_training_model_bundle(payload, checkpoint).model, normalize_robust


def predict(model, normalize, volume):
    window = torch.hann_window(PATCH, periodic=False)
    weight = torch.outer(window, window).clamp(min=1e-3).numpy()
    total, weights = np.zeros(volume.shape[1:]), np.zeros(volume.shape[1:])
    starts = [(y, x) for y in range(0, volume.shape[1] - PATCH + 1, STRIDE)
              for x in range(0, volume.shape[2] - PATCH + 1, STRIDE)
              if volume[:, y:y + PATCH, x:x + PATCH].any()]
    with torch.inference_mode():
        for i in range(0, len(starts), 8):
            batch = starts[i:i + 8]
            data = np.stack([normalize(volume[:, y:y + PATCH, x:x + PATCH].astype(np.float32))
                             for y, x in batch])
            out = model(torch.from_numpy(data)[:, None]).float().sigmoid().numpy()
            for (y, x), p in zip(batch, out.reshape(len(batch), PATCH, PATCH)):
                total[y:y + PATCH, x:x + PATCH] += p * weight
                weights[y:y + PATCH, x:x + PATCH] += weight
    return np.divide(total, weights, out=np.full(total.shape, np.nan), where=weights > 0)


def node_normals(p):
    """Unit normals at the grid nodes; interpolated between nodes by the caller."""
    normals = np.cross(np.gradient(p, axis=0), np.gradient(p, axis=1))
    with np.errstate(invalid="ignore"):
        return normals / np.linalg.norm(normals, axis=-1, keepdims=True)


def render(crop, dense, normals, shift):
    """17 uint8 layers along the published normals, deepest layer order as published; 0 = no surface."""
    ok = valid(dense) & valid(normals)
    points, directions = dense[ok], normals[ok]
    reach = np.abs(LAYERS).max() + max(map(abs, SHIFTS)) + 2
    low = np.maximum(np.floor(points.min(axis=0) - reach), 0).astype(int)
    high = np.minimum(np.ceil(points.max(axis=0) + reach) + 1, crop.shape).astype(int)
    box = np.asarray(crop[tuple(slice(a, b) for a, b in zip(low, high))])
    out = np.zeros((len(LAYERS), *dense.shape[:2]), dtype=np.uint8)
    for k, layer in enumerate(LAYERS):
        position = points - (layer + shift) * directions - low
        out[k][ok] = np.clip(np.rint(map_coordinates(
            box, position.T, order=1, output=np.float32)), 0, 255)
    return out


def cells(image):
    h, w = (n // CELL for n in image.shape)
    return image[:h * CELL, :w * CELL].reshape(h, CELL, w, CELL).mean(axis=(1, 3))


def run_window(uri, points, corner, window, maps, ink_key, array, tools, work):
    binary, model, normalize = tools
    r, c = corner
    p = np.asarray(points[r:r + window[0] + 1, c:c + window[1] + 1], dtype=float)
    start = time.perf_counter()
    dense = densify(p)
    d = dense.astype(float)
    normals = densify(node_normals(p)).astype(float)
    with np.errstate(invalid="ignore"):
        normals /= np.linalg.norm(normals, axis=-1, keepdims=True)
    crop, _ = local_crop(array, p, work / "raw.zarr")
    flip = inward_share(p, (array.shape[1] / 2, array.shape[2] / 2)) < 0.5
    write_segment(work / "in", dense[:, ::-1] if flip else dense)
    report, _ = snap(binary, work / "in", work / "raw.zarr", work / "out")
    moved = np.stack([tifffile.imread(work / "out" / f"{n}.tif") for n in "zyx"], axis=-1)
    if flip:
        moved = moved[:, ::-1]
    moved = np.where((moved > -0.5).all(axis=-1, keepdims=True), moved, np.nan).astype(float)
    snapped = np.where(valid(moved)[..., None], moved, d)
    shape = (window[0] * STEP, window[1] * STEP)
    crop_to = (slice(0, shape[0]), slice(0, shape[1]))
    images = {f"{name}{shift:+d}": predict(model, normalize, render(crop, surface, normals, shift)[
        (slice(None), *crop_to)]) for name, surface in (("published", d), ("snap", snapped))
        for shift in SHIFTS}
    official = tifffile.imread(fetch(ink_key))[r * STEP:r * STEP + shape[0], c * STEP:c * STEP + shape[1]]
    here = np.isfinite(images["published+0"]) & (official > 0)
    inside = np.zeros(shape, dtype=bool)
    inside[MARGIN:-MARGIN, MARGIN:-MARGIN] = True
    here &= inside
    k = STEP // CELL
    ref = maps[:, r * k:(r + window[0]) * k, c * k:(c + window[1]) * k]
    ink, blank = (ref > 127).all(axis=0), ((ref > 5) & (ref < 80)).all(axis=0)
    small = {name: cells(image) for name, image in images.items()}
    use = (cells(inside) == 1) & (ink | blank) & np.all([np.isfinite(x) for x in small.values()], axis=0)
    result = {"corner": [int(r), int(c)], "control": float(np.corrcoef(
        images["published+0"][here], official[here])[0, 1]),
        "ink_cells": int((ink & use).sum()), "blank_cells": int((blank & use).sum()),
        "snap_supported": report["first"]["supported"] / report["n_valid"],
        "auc": {name: auc(x[use], ink[use]) for name, x in small.items()},
        "seconds": time.perf_counter() - start}
    return result, small, ref


def summarize(records):
    rows = [r for r in records if r["control"] >= MIN_CONTROL]
    out = {"measured": len(rows), "excluded": [r["segment"] for r in records if r not in rows]}
    if len(rows) < 2:
        return out
    gains, chosen = [], []
    for i, row in enumerate(rows):
        others = rows[:i] + rows[i + 1:]
        shift = {n: max(SHIFTS, key=lambda s: np.mean([o["auc"][f"{n}{s:+d}"] for o in others]))
                 for n in ("published", "snap")}
        values = {n: row["auc"][f"{n}{s:+d}"] for n, s in shift.items()}
        chosen.append({"segment": row["segment"], "shift": shift, **values})
        gains.append(values["snap"] - values["published"])
    gains = np.array(gains)
    need = {11: 9, 10: 9, 9: 8}.get(len(rows), len(rows) + 1)
    up, down, median = int((gains > 0).sum()), int((gains < 0).sum()), float(np.median(gains))
    verdict = "no effect shown"
    if len(rows) < 9:
        verdict = "not conclusive"
    elif up >= need and median >= 0.02:
        verdict = "improves"
    elif down >= need and median <= -0.02:
        verdict = "degrades"
    zero = [r["auc"]["snap+0"] - r["auc"]["published+0"] for r in rows]
    return {**out, "chosen": chosen, "gains": gains.tolist(), "up": up, "down": down,
            "median_gain": median, "median_gain_shift_0": float(np.median(zero)), "verdict": verdict,
            "mean_auc": {k: float(np.mean([r["auc"][k] for r in rows])) for k in rows[0]["auc"]}}


def main():
    binary, villa, checkpoint, out = (Path(a).resolve() for a in sys.argv[1:5])
    out.mkdir(parents=True, exist_ok=True)
    catalog = load_catalog()
    volume = next(v for v in catalog.volumes if v.volume_id == VOLUME and v.codec == "standard"
                  and v.uri.startswith("s3://"))
    array = open_levels(volume.uri)[0][0]
    tools = (str(binary), *load_model(villa, checkpoint))
    for segment in sorted((s for s in catalog.segments if not s.superseded
                           and s.target_volume_id == VOLUME), key=lambda s: s.segment_id):
        target = out / f"{segment.segment_id}.json"
        if target.exists() or (sys.argv[5:] and segment.segment_id not in sys.argv[5:]):
            continue
        fine_1, fine_2, ink_key = published_maps(segment.uri)
        if not (fine_1 and fine_2 and ink_key):
            continue
        points = load_tifxyz(segment.uri, max_bytes=512 * 2**20).points
        maps = references((fine_1, fine_2), points.shape)
        agreement, corner = pick_window(maps, points.shape)
        if corner is None:
            print(segment.segment_id, "no window", flush=True)
            continue
        work = out / f"work_{segment.segment_id}"
        shutil.rmtree(work, ignore_errors=True)
        work.mkdir()
        result, small, ref = run_window(segment.uri, points, corner, WINDOW, maps, ink_key, array,
                                        tools, work)
        np.savez_compressed(out / f"{segment.segment_id}.npz", reference=ref.astype(np.uint8),
                            **{k: v.astype(np.float32) for k, v in small.items()})
        target.write_text(json.dumps({"segment": segment.segment_id, "agreement": agreement, **result}))
        shutil.rmtree(work)
        print(segment.segment_id, "done", flush=True)
    records = [json.loads(p.read_text()) for p in sorted(out.glob("2*.json"))]
    (out / "summary.json").write_text(json.dumps(summarize(records), indent=1))


if __name__ == "__main__":
    main()
