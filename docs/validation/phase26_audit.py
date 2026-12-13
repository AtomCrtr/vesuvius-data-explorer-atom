"""Recount all predictions using ordinal ranks and median votes."""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.stats import rankdata


def read(name):
    return json.loads(Path("docs/validation/phase" + name + ".json").read_text())


def check(root):
    Image.MAX_IMAGE_PIXELS = None
    ev = read("26-eval")["regions"]
    prior = read("25-rank-audit")
    for f, g in read("24-inputs").items():
        path = (
            "phase11/raw"
            if f == "Frag4"
            else ("phase13/" if f in ["Frag1", "Frag3"] else "phase14/") + f.lower()
        )
        im = np.asarray(Image.open(root / path / "inklabels.png").convert("L"))
        for k, r in g["regions"].items():
            y, x = r["origin"]
            axis = 2 + np.arange(192, 832) * 2.215 / 3.24
            t = im[np.rint(y + axis[:, None]).astype(int), np.rint(x + axis).astype(int)] > 127
            if k in prior:
                if [ev[k]["whole"], ev[k]["whole_hits"]] != [
                    prior[k]["1"][i] for i in ("size", "hits")
                ]:
                    raise ValueError(k)
            with np.load("data/phase24/" + k + ".npz") as source:
                z = dict(source)
            v = z["valid"][192:832, 192:832]
            t = t[v]
            with np.load("data/phase26/" + k + ".npz") as source:
                new = dict(source)
            s = np.stack(
                [z["original"][192:832, 192:832][v]] + [new[i][v] for i in ("x", "y", "xy")]
            ).astype(float)
            for mode, mask in [
                ("threshold", s >= 0.221),
                ("top", rankdata(-s, axis=1, method="ordinal") <= len(t) // 100),
            ]:
                for tag, p in [
                    ("before", mask[0]),
                    ("after", mask[0] & (np.median(mask[1:], axis=0) > 0)),
                ]:
                    if [(~p & ~t).sum(), (p & ~t).sum(), (~p & t).sum(), (p & t).sum()] != ev[k][
                        mode
                    ][tag]:
                        raise ValueError(k, mode, tag)
    print(len(ev) * 4, "confusion matrices verified")


if __name__ == "__main__":
    check(Path(sys.argv[1]))
