"""Retrospective checks. No threshold selection or model changes."""

import json
import sys
from pathlib import Path

import numpy as np
import phase25 as p
from PIL import Image
from scipy.stats import rankdata


def check(root):
    Image.MAX_IMAGE_PIXELS = None
    data = p.a.read("phase25-eval.json")
    results = {}
    for f, points in p.a.read("phase24-plan.json").items():
        loc = root / (
            "phase11/raw/inklabels.png"
            if f == "Frag4"
            else p.a.phase(f) + "/" + f.lower() + "/inklabels.png"
        )
        labels = np.array(Image.open(loc).convert("L")) > 127
        grid = 2 + np.arange(1024) * 2.215 / 3.24
        for i, (y, x) in enumerate(points):
            k = f"{f}-{i}"
            truth = labels[np.ix_(np.rint(grid + y).astype(int), np.rint(grid + x).astype(int))]
            with np.load(p.BASE / (k + ".npz")) as base, np.load(p.WORK / (k + ".npz")) as maps:
                valid = base["valid"]
                t = truth[valid]
                n = int(t.sum())
                for mode in p.MODES:
                    r = data["regions"][k][mode]
                    s = maps[mode][valid].astype(float)
                    confusion = np.bincount(2 * t + (s >= 0.221), minlength=4)
                    assert confusion.tolist() == [r[col] for col in ("tn", "fp", "fn", "tp")]
                    if n and n < len(t):
                        auc = (rankdata(s)[t].sum() - n * (n + 1) / 2) / (n * (len(t) - n))
                        assert abs(auc - r["roc"]) < 1e-12
                if k in p.CASES:
                    order = np.argsort(-maps["W2"][valid], kind="stable")
                    results[k] = {}
                    for pct in (1, 5, 10):
                        size = len(t) * pct // 100
                        hits = int(t[order[:size]].sum())
                        results[k][pct] = dict(
                            size=size, hits=hits, precision=hits / size, recall=hits / n
                        )
    return results


if __name__ == "__main__":
    result = check(Path(sys.argv[1]))
    print(json.dumps(result, indent=1))
    p.save("rank-audit", result)
