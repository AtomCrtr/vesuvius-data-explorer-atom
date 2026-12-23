"""Compare four published 9 um ink maps with the published map of a finer scan.

Usage: python docs/validation/ink_models_9um.py OUTPUT_DIR [SEGMENT ...]

Protocol frozen before any score on the judged segments: ENCRE-comparaison-modeles-9um.md.
"""

import io
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations
from pathlib import Path

import numpy as np
import requests
import tifffile
from PIL import Image

from vesuvius_data_explorer.core.catalog import load_catalog

BUCKET = "https://vesuvius-challenge-open-data.s3.amazonaws.com/"
MODELS = {"ink_9um": "ink9um-hybrid3d2d-s43-20k", "reader-v3": "reader-v3", "reader-v4": "reader-v4",
          "argus-v3": "argus-v3"}
FINE, FINEST = "new_canon_autoresearch_recipe", "mrg20736-1um-s1z2"
JUDGED = {
    "PHerc0841": ("20260220213127", "20260220214732", "20260221022814"),
    "PHerc0009B": ("20250510172639", "20250919125754", "20250919133208", "20250919140325"),
    "PHerc0343P": ("20250904233748", "20250905172054"),
    "PHerc0814": ("20250928235953", "20250929040153", "20250930083742", "20251001060526")}
CELL, SEARCH, MAX_SHIFT, MIN_GAIN = 5, 8, 2, 0.02
NEEDED = {13: 11, 12: 10, 11: 10, 10: 9, 9: 8}
Image.MAX_IMAGE_PIXELS = None


def fetch_map(key, size=None):
    """Published map averaged on the grid; without size, the grid is CELL pixels of this map."""
    reply = requests.get(BUCKET + key, timeout=600)
    reply.raise_for_status()
    image = Image.fromarray(tifffile.imread(io.BytesIO(reply.content)))
    size = size or (image.width // CELL, image.height // CELL)
    return np.asarray(image.resize(size, Image.BOX), dtype=float), size


def scores(value, ink):
    """AUC, average precision and blank share marked at 80 % recall. Ties share one threshold."""
    levels, inverse = np.unique(-value, return_inverse=True)
    hits = np.cumsum(np.bincount(inverse, ink, len(levels)))
    false = np.cumsum(np.bincount(inverse, ~ink, len(levels)))
    recall, blank = hits / hits[-1], false / false[-1]
    return {"auc": float(np.trapezoid(np.r_[0, recall], np.r_[0, blank])),
            "ap": float(np.sum(np.diff(np.r_[0, recall]) * hits / (hits + false))),
            "blank_at_80": float(blank[np.searchsorted(recall, 0.8)])}


def best_shift(reference, valid, prediction):
    """Shift (rows, columns) of the prediction that best matches the reference."""
    best = (-2.0, (0, 0))
    h, w = reference.shape
    for dy in range(-SEARCH, SEARCH + 1):
        for dx in range(-SEARCH, SEARCH + 1):
            a = (slice(max(dy, 0), h + min(dy, 0)), slice(max(dx, 0), w + min(dx, 0)))
            b = (slice(max(-dy, 0), h + min(-dy, 0)), slice(max(-dx, 0), w + min(-dx, 0)))
            use = valid[a] & valid[b]
            best = max(best, (float(np.corrcoef(reference[a][use], prediction[b][use])[0, 1]), (dy, dx)))
    return best


def measure(scroll, segment, prefix):
    listing = requests.get(BUCKET, params={"list-type": 2, "delimiter": "/", "prefix": prefix}, timeout=60).text
    keys = re.findall(r"<Key>([^<]*\.tif)</Key>", listing)
    found = {name: next((k for k in keys if tag in k), None)
             for name, tag in {**MODELS, "fine": FINE, "finest": FINEST}.items()}
    if not all(found[n] for n in (*MODELS, "fine")):
        return None
    first, size = fetch_map(found["ink_9um"])
    maps = {"ink_9um": first, **{n: fetch_map(found[n], size)[0] for n in MODELS if n != "ink_9um"}}
    common = np.all([m > 0 for m in maps.values()], axis=0)
    result = {"scroll": scroll, "segment": segment, "judged": segment in JUDGED.get(scroll, ())}
    for name in ("fine", "finest"):
        if not found[name]:
            continue
        reference = fetch_map(found[name], size)[0]
        valid = common & (reference > 5)
        mean = np.mean([(m - m[valid].mean()) / m[valid].std() for m in maps.values()], axis=0)
        correlation, shift = best_shift(reference, valid, mean)
        ink, blank = valid & (reference > 127), valid & (reference < 80)
        use = ink | blank
        result[name] = {"shift": shift, "correlation": correlation, "ink_cells": int(ink.sum()),
                        "blank_cells": int(blank.sum()),
                        "scores": {n: scores(m[use], ink[use]) for n, m in maps.items()}}
    return result


def medians(rows, reference="fine", metric="auc"):
    return {n: float(np.median([r[reference]["scores"][n][metric] for r in rows])) for n in MODELS}


def summarize(records):
    judged = [r for r in records if r["judged"]]
    rows = [r for r in judged if max(map(abs, r["fine"]["shift"])) <= MAX_SHIFT]
    out = {"measured": len(rows), "excluded": [r["segment"] for r in judged if r not in rows], "pairs": []}
    if not rows:
        return out
    for a, b in combinations(MODELS, 2):
        gap = np.array([r["fine"]["scores"][a]["auc"] - r["fine"]["scores"][b]["auc"] for r in rows])
        if np.median(gap) < 0:
            a, b, gap = b, a, -gap
        wins, verdict = int((gap > 0).sum()), "not separated"
        if len(rows) < min(NEEDED):
            verdict = "not conclusive"
        elif wins >= NEEDED[len(rows)]:
            verdict = "beats" if np.median(gap) >= MIN_GAIN else "consistent but small"
        out["pairs"].append({"a": a, "b": b, "wins": wins, "median_gap": float(np.median(gap)),
                             "verdict": verdict})
    out["median"] = {m: medians(rows, metric=m) for m in ("auc", "ap", "blank_at_80")}
    out["median_auc_by_scroll"] = {s: medians([r for r in rows if r["scroll"] == s])
                                   for s in JUDGED if any(r["scroll"] == s for r in rows)}
    finest = [r for r in rows if "finest" in r]
    out["median_auc_finest"] = medians(finest, "finest") if finest else None
    out["gap_to_ink_9um"] = {}
    for scroll in ("PHerc0009B", "PHerc0343P", "PHerc0814"):
        groups = {"seen": [r for r in records if r["scroll"] == scroll and not r["judged"]
                           and max(map(abs, r["fine"]["shift"])) <= MAX_SHIFT],
                  "judged": [r for r in rows if r["scroll"] == scroll]}
        out["gap_to_ink_9um"][scroll] = {g: {"n": len(v), **{n: float(np.median([
            r["fine"]["scores"][n]["auc"] - r["fine"]["scores"]["ink_9um"]["auc"] for r in v]))
            for n in MODELS if n != "ink_9um"}} for g, v in groups.items() if v}
    return out


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    todo = {}
    for s in load_catalog().segments:
        scroll = s.uri.split("open-data/")[-1].split("/")[0]
        if scroll in JUDGED and not s.superseded and (not sys.argv[2:] or s.segment_id in sys.argv[2:]):
            todo[scroll, s.segment_id] = s.uri.split("open-data/")[1].split("/mesh/")[0] + "/ink-detection/"

    def run(item):
        (scroll, segment), prefix = item
        target = out / f"{scroll}-{segment}.json"
        if not target.exists():
            result = measure(scroll, segment, prefix)
            if result is None:
                return
            target.write_text(json.dumps(result))
        print(scroll, segment, "done", flush=True)

    with ThreadPoolExecutor(3) as pool:
        list(pool.map(run, sorted(todo.items())))
    records = [json.loads(p.read_text()) for p in sorted(out.glob("PHerc*.json"))]
    (out / "summary.json").write_text(json.dumps(summarize(records), indent=1))


if __name__ == "__main__":
    main()
