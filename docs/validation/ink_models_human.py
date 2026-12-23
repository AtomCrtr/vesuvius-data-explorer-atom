"""Score four published 9 um ink maps against hand-drawn letters.

Usage: python docs/validation/ink_models_human.py OUTPUT_DIR

Protocol frozen before any model score: ENCRE-annotations-humaines.md.
"""

import io
import json
import re
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
import requests
import tifffile
import zarr
from ink_models_9um import (
    BUCKET,
    CELL,
    FINE,
    MAX_SHIFT,
    MIN_GAIN,
    MODELS,
    best_shift,
    fetch_map,
    scores,
)
from PIL import Image
from scipy.ndimage import binary_dilation, map_coordinates
from scipy.spatial import cKDTree

HF = "https://huggingface.co/datasets/YoussefMoNader/ink-8um-pherc1447-surfaces/resolve/main/"
VOLUME = "20250521151220-8.64um"
LABELS = "ink-labels/2.403um-volume-20260319124803/20260918/"
SEGMENTS = {
    "PHerc0841": {"20260220213127": "w00", "20260220214732": "auto_grown_20260220144552896",
                  "20260221022814": "auto_grown_20260220174252405"},
    "PHerc1447": {"20260928183143": "w058", "20260928183144": "w060"}}
MAX_DISTANCE, NEEDED = 2.0, 5


def fetch(url):
    reply = requests.get(url, timeout=600)
    reply.raise_for_status()
    return io.BytesIO(reply.content)


def mesh(prefix):
    return np.dstack([tifffile.imread(fetch(f"{prefix}{axis}.tif")).astype(float) for axis in "xyz"])


def match(target, source):
    """Fractional source (row, column) and normal distance for every target vertex."""
    valid = (source > 0).all(-1)
    spots = np.argwhere(valid)
    wanted = (target > 0).all(-1)
    points = target[wanted]
    near = spots[cKDTree(source[valid]).query(points)[1]]
    hidden = np.where(valid[..., None], source, np.nan)
    down, right = (np.gradient(hidden, axis=a)[near[:, 0], near[:, 1]] for a in (0, 1))
    gap = points - source[near[:, 0], near[:, 1]]
    a, b, c = (down * down).sum(1), (down * right).sum(1), (right * right).sum(1)
    p, q = (gap * down).sum(1), (gap * right).sum(1)
    move = np.c_[c * p - b * q, a * q - b * p] / (a * c - b * b)[:, None]
    rest = np.linalg.norm(gap - move[:, :1] * down - move[:, 1:] * right, axis=1)
    rest[~(np.abs(move) <= 1.5).all(1)] = np.nan  # Beyond the edge of the source surface.
    out = np.full((*target.shape[:2], 3), np.nan)
    out[wanted] = np.c_[near + move, rest]
    return out


def carried(name, segment, size):
    """w058/w060 labels moved to the published flattening through 3D positions."""
    prefix = f"{BUCKET}PHerc1447/segments/{segment}-{name}/mesh/{segment}-on-{VOLUME}.tifxyz/"
    link = match(mesh(prefix), mesh(f"{HF}{name}/tifxyz/"))
    rows, cols = np.mgrid[:size[1] * CELL, :size[0] * CELL] + 0.5
    where = [rows / 20 - 0.5 / 20, cols / 20 - 0.5 / 20]
    row, col, distance = (map_coordinates(link[..., k], where, order=1, cval=np.nan) for k in range(3))
    inside = distance <= MAX_DISTANCE
    spot = [np.where(inside, axis * 4, -9) for axis in (row, col)]
    result = []
    for file, level in (("inklabels", 127), ("mask", 0)):
        image = np.asarray(Image.open(fetch(f"{HF}{name}/labels/{file}.png")).convert("L")) > level
        flat = map_coordinates(image.astype(np.float32), spot, order=0, cval=0.0)
        result.append(flat.reshape(size[1], CELL, size[0], CELL).mean((1, 3)))
    return (*result, {"distance_median": float(np.nanmedian(distance)),
                      "within_limit": float(inside[np.isfinite(distance)].mean())})


def team(prefix, size):
    result = []
    for name in ("inklabels", "supervision"):
        store = f"s3://vesuvius-challenge-open-data/{prefix}{LABELS}{name}.zarr"
        level = np.asarray(zarr.open_group(store, mode="r", storage_options={"anon": True})["2"]) > 0
        image = Image.fromarray(level.astype(np.float32))
        result.append(np.asarray(image.resize(size, Image.BOX), dtype=float))
    return (*result, {})


def threshold(value, ink):
    """Highest threshold that finds 80 % of the ink."""
    ranked = np.sort(value[ink])[::-1]
    return ranked[int(np.ceil(0.8 * len(ranked))) - 1]


def measure(scroll, segment, name):
    prefix = f"{scroll}/segments/{segment}-{name}/"
    query = {"list-type": 2, "delimiter": "/", "prefix": prefix + "ink-detection/"}
    keys = re.findall(r"<Key>([^<]*\.tif)</Key>", requests.get(BUCKET, params=query, timeout=60).text)
    first, size = fetch_map(next(k for k in keys if MODELS["ink_9um"] in k))
    maps = {"ink_9um": first}
    for model, tag in MODELS.items():
        if model not in maps:
            maps[model] = fetch_map(next(k for k in keys if tag in k), size)[0]
    label, zone, info = team(prefix, size) if scroll == "PHerc0841" else carried(name, segment, size)
    valid = np.all([m > 0 for m in maps.values()], axis=0) & (zone > 0.99)
    mean = np.mean([(m - m[valid].mean()) / m[valid].std() for m in maps.values()], axis=0)
    correlation, shift = best_shift(label, valid, mean)
    ink, blank = valid & (label >= 0.5), valid & (label < 0.1)
    far = blank & ~binary_dilation(label >= 0.1, np.ones((3, 3)), iterations=2)
    fine_key = next((k for k in keys if FINE in k), None)
    fine = fetch_map(fine_key, size)[0] if fine_key else None
    result = {"scroll": scroll, "segment": segment, "name": name, "shift": shift, "correlation": correlation,
              "ink_cells": int(ink.sum()), "blank_cells": int(blank.sum()), "far_cells": int(far.sum()),
              "zone_share": float(valid.sum() / (first > 0).sum()), "transfer": info, "scores": {}}
    contenders = {**maps, **({"fine map": fine} if fine_key else {})}
    for model, m in contenders.items():
        use = ink | blank
        row = scores(m[use], ink[use])
        marked = m >= threshold(m, ink)
        row["far_blank_at_80"] = float(marked[far].mean())
        dy, dx = best_shift(label, valid, m)[1]
        moved, kept = np.roll(m, (dy, dx), (0, 1)), use & np.roll(m > 0, (dy, dx), (0, 1))
        row |= {"own_shift": [dy, dx], "auc_own_shift": scores(moved[kept], ink[kept])["auc"]}
        if fine_key and model != "fine map":
            seen, empty = use & (fine > 127), use & (fine > 5) & (fine < 80)
            both = seen | empty
            row["blank_at_80_fine_reference"] = scores(m[both], seen[both])["blank_at_80"]
            row["false_marks_seen_by_fine_map"] = float((fine > 127)[blank & marked].mean())
        result["scores"][model] = row
    return result


def summarize(records):
    rows = [r for r in records if max(map(abs, r["shift"])) <= MAX_SHIFT]
    out = {"measured": len(rows), "excluded": [r["segment"] for r in records if r not in rows], "pairs": []}
    for a, b in combinations(MODELS, 2):
        gap = np.array([r["scores"][a]["auc"] - r["scores"][b]["auc"] for r in rows])
        if np.median(gap) < 0:
            a, b, gap = b, a, -gap
        wins, verdict = int((gap > 0).sum()), "not separated"
        if len(rows) < NEEDED:
            verdict = "not conclusive"
        elif wins == len(rows):
            verdict = "beats" if np.median(gap) >= MIN_GAIN else "consistent but small"
        out["pairs"].append({"a": a, "b": b, "wins": wins, "median_gap": float(np.median(gap)),
                             "verdict": verdict})
    out["median"] = {n: {k: float(np.median([r["scores"][n][k] for r in rows]))
                         for k in ("auc", "ap", "blank_at_80", "far_blank_at_80", "auc_own_shift")}
                     for n in MODELS}
    return out


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    records = []
    for scroll, names in SEGMENTS.items():
        for segment, name in names.items():
            records.append(measure(scroll, segment, name))
            print(scroll, segment, "done", flush=True)
    result = {"summary": summarize(records), "segments": records}
    (out / "human.json").write_text(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
