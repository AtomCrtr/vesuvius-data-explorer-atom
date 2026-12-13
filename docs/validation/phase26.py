"""Retrospective grid and texture diagnostics on phase 24 inputs."""

import json
import sys
from pathlib import Path

import numpy as np
import phase19 as a
import phase20 as b

BASE = Path("data/phase24")
WORK = Path("data/phase26")
CORE = np.s_[192:832, 192:832]
SHIFTS = {"x": (0, 64), "y": (64, 0), "xy": (64, 64)}
T = 0.221


def save(name, data):
    (a.HERE / f"phase26-{name}.json").write_text(
        json.dumps(data, indent=1, allow_nan=False) + "\n", encoding="utf8"
    )


def grid(vol, infer, offset):
    weight = a.p.hann()
    acc = np.zeros((1024, 1024))
    total = np.zeros_like(acc)
    count = np.zeros_like(acc, dtype="u1")
    for y in range(offset[0], 769, 128):
        for x in range(offset[1], 769, 128):
            area = np.s_[y : y + 256, x : x + 256]
            acc[area] += weight * infer(vol[:, area[0], area[1]])
            total[area] += weight
            count[area] += 1
    if not (count[CORE] == 4).all():
        raise ValueError("Nonuniform coverage")
    result = (acc[CORE] / total[CORE]).astype("f4")
    if not np.isfinite(result).all():
        raise ValueError("Nonfinite map")
    return result


def run(root):
    infer = b.gpu(root)
    manifest = {}
    for frag in a.read("phase24-inputs.json").values():
        for key, row in frag["regions"].items():
            vol = b.checked(BASE / (key + ".npy"), row["volume"])
            path = WORK / (key + ".npz")
            diff = None
            if key in ("Frag1-0", "Frag5-0"):
                with b.checked(
                    BASE / (key + ".npz"), a.read("phase24-scores.json")[key]["sha256"]
                ) as ref:
                    diff = float(np.abs(grid(vol, infer, (0, 0)) - ref["original"][CORE]).max())
                    if diff > 1e-5:
                        raise ValueError("Control mismatch")
            maps = {name: grid(vol, infer, shift) for name, shift in SHIFTS.items()}
            np.savez(path, **maps)
            manifest[key] = dict(sha256=a.p.sha(path), control_max_difference=diff)
            print(key, diff, flush=True)
    save("scores", manifest)


if __name__ == "__main__":
    WORK.mkdir(exist_ok=True, parents=True)
    {"run": run}[sys.argv[1]](Path(sys.argv[2]))
