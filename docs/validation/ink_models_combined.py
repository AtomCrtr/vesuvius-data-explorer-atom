"""Combine the published argus-v3 and reader-v4 ink maps to mark less blank papyrus.

Usage: python docs/validation/ink_models_combined.py tune|judge COMPARISON_DIR OUTPUT_DIR

Protocol: ENCRE-combinaison-argus-reader.md. COMPARISON_DIR is the output of ink_models_9um.py.
"tune" only reads segments seen in training. "judge" applies CHOSEN to the judged segments.
"""

import json
import re
import sys
from pathlib import Path

import numpy as np
import requests
from ink_models_9um import BUCKET, FINE, JUDGED, MAX_SHIFT, MODELS, NEEDED, fetch_map, scores
from scipy.ndimage import gaussian_filter
from scipy.stats import rankdata

from vesuvius_data_explorer.core.catalog import load_catalog

CANDIDATES = {
    **{f"mean_{w}": (lambda a, r, w=w: w * a + (1 - w) * r) for w in (0.3, 0.5, 0.7, 0.9)},
    "minimum": np.minimum,
    "geometric": lambda a, r: np.sqrt(a * r)}
CHOSEN = "mean_0.7"  # Lowest median on the 28 tuning segments, frozen before the judged ones.
MIN_GAIN = 0.03


def load(prefix):
    listing = requests.get(BUCKET, params={"list-type": 2, "delimiter": "/", "prefix": prefix}, timeout=60).text
    keys = re.findall(r"<Key>([^<]*\.tif)</Key>", listing)
    first, size = fetch_map(next(k for k in keys if MODELS["ink_9um"] in k))
    maps = {"ink_9um": first}
    for name, tag in {**MODELS, "fine": FINE}.items():
        if name not in maps:
            maps[name] = fetch_map(next(k for k in keys if tag in k), size)[0]
    return maps


def measure(prefix, names):
    maps = load(prefix)
    reference = maps.pop("fine")
    # Same cells as the comparison: all four models have a value.
    common = np.all([m > 0 for m in maps.values()], axis=0) & (reference > 5)
    ink = (reference > 127)[common]
    use = ink | (reference < 80)[common]

    def ranks(values):
        return rankdata(values) / len(values)

    argus, v3, v4 = (ranks(maps[n][common]) for n in ("argus-v3", "reader-v3", "reader-v4"))
    weight = np.maximum(gaussian_filter(common.astype(float), 1), 1e-6)
    smooth = (gaussian_filter(np.where(common, maps["argus-v3"], 0.0), 1) / weight)[common]
    values = {"argus-v3": argus, "reader-v4": v4, **{n: CANDIDATES[n](argus, v4) for n in names}}
    if len(names) == 1:
        values |= {"control: argus-v3 + reader-v3": CANDIDATES[names[0]](argus, v3),
                   "control: smoothed argus-v3": smooth}
    return {n: scores(v[use], ink[use]) for n, v in values.items()}


def verdict(rows, name):
    gain = np.array([r["scores"]["argus-v3"]["blank_at_80"] - r["scores"][name]["blank_at_80"] for r in rows])
    wins, median, label = int((gain > 0).sum()), float(np.median(gain)), "not shown"
    if len(rows) < min(NEEDED):
        label = "not conclusive"
    elif wins >= NEEDED[len(rows)]:
        label = "useful" if median >= MIN_GAIN else "consistent but small"
    return {"wins": wins, "of": len(rows), "median_reduction": median, "verdict": label}


def main():
    mode, comparison, out = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    judge = mode == "judge"
    if judge and CHOSEN is None:
        sys.exit("CHOSEN is not frozen yet")
    names = [CHOSEN] if judge else list(CANDIDATES)
    records = [json.loads(p.read_text()) for p in sorted(comparison.glob("PHerc*.json"))]
    kept = {(r["scroll"], r["segment"]) for r in records
            if r["judged"] == judge and max(map(abs, r["fine"]["shift"])) <= MAX_SHIFT}
    todo = {}  # Keyed by segment: the catalogue can list one several times.
    for s in load_catalog().segments:
        scroll = s.uri.split("open-data/")[-1].split("/")[0]
        if (scroll, s.segment_id) in kept and not s.superseded:
            assert (s.segment_id in JUDGED[scroll]) == judge
            todo[scroll, s.segment_id] = s.uri.split("open-data/")[1].split("/mesh/")[0] + "/ink-detection/"
    assert set(todo) == kept

    rows = [{"scroll": scroll, "segment": segment, "scores": measure(prefix, names)}
            for (scroll, segment), prefix in sorted(todo.items())]  # One at a time: a fine map can take 4 GB.
    medians = {n: {m: float(np.median([r["scores"][n][m] for r in rows])) for m in ("auc", "ap", "blank_at_80")}
               for n in rows[0]["scores"]}
    result = {"segments": len(rows), "medians": medians, "rows": rows}
    if judge:
        result |= {"chosen": CHOSEN, **verdict(rows, CHOSEN),
                   "controls": {n: verdict(rows, n) for n in medians if n.startswith("control")}}
    else:
        result["best"] = min(CANDIDATES, key=lambda n: medians[n]["blank_at_80"])
    (out / f"{mode}.json").write_text(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
