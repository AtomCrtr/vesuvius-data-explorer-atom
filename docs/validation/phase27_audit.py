"""Directly recount all translated labels, without FFT or native-pixel weights."""

import sys
from pathlib import Path

import numpy as np
import phase19 as a
from PIL import Image


def audit(root):
    labels = np.array(Image.open(root / "phase14/frag6/inklabels.png").convert("L")) > 127
    maps = a.read("phase27-maps.json")
    for key, expected in maps.items():
        oy, ox = a.read("phase24-plan.json")["Frag6"][int(key[-1])]
        with np.load(f"data/phase24/{key}.npz") as z:
            pred = z["valid"] & (z["original"].astype(float) >= 0.221)
        i, j = np.where(pred[192:832, 192:832])
        y = np.rint(oy + 2 + (i + 192) * 2.215 / 3.24).astype(int)
        x = np.rint(ox + 2 + (j + 192) * 2.215 / 3.24).astype(int)
        initial = labels[y, x]
        for dy in range(-32, 33):
            for dx in range(-32, 33):
                shifted = labels[y + dy, x + dx]
                counts = [
                    np.count_nonzero(shifted & ~initial),
                    np.count_nonzero(initial & ~shifted),
                ]
                if counts != [m[dy + 32][dx + 32] for m in expected]:
                    raise ValueError(key, dy, dx)
        print(key, "4225 shifts verified")


if __name__ == "__main__":
    audit(Path(sys.argv[1]))
