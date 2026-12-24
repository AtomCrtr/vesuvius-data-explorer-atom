"""Run argus-v3 and reader-v3 on rendered surface volumes, in both layer orders.

Usage: python docs/validation/ink_survey.py INK_SWARM_CLONE VOLUME_DIR OUTPUT_DIR NAME=CHECKPOINT [...]

Protocol: LETTRES-PHerc0813.md. INK_SWARM_CLONE provides the network (official.py). VOLUME_DIR/<mesh>/ holds the
unpacked surface-volumes of the atlas. Needs torch. Never commit the maps of a scroll open to the First Letters prize.
"""

import sys
from pathlib import Path

import numpy as np
import torch
import zarr

TILE, STRIDE, DEPTH = 384, 192, 17


def load(network, path):
    stored = torch.load(path, map_location="cpu", weights_only=True)
    weights = {k.replace("module.", ""): v.float() for k, v in stored.get("model", stored).items()
               if ".all_modules." not in k}
    model = network("attn_max")
    model.load_state_dict(weights)
    return model.eval()


def normalize(tile):
    tile = tile.astype(np.float32)
    tile = np.clip(tile, *np.percentile(tile, (1, 99)))
    middle = np.median(tile)
    return ((tile - middle) / (np.median(np.abs(tile - middle)) * 1.4826 + 1e-3)).astype(np.float32)


@torch.inference_mode()
def predict(model, volume, valid):
    """Hann-blended ink probability, 0 where no tile was read."""
    height, width = valid.shape
    pad = (0, max(TILE - height, 0)), (0, max(TILE - width, 0))
    volume, valid = np.pad(volume, ((0, 0), *pad)), np.pad(valid, pad)
    rows, cols = (sorted({*range(0, n - TILE + 1, STRIDE), n - TILE}) for n in valid.shape)
    window = np.outer(*[np.hanning(TILE + 2)[1:-1]] * 2).astype(np.float32)
    total, weight = np.zeros(valid.shape, np.float32), np.zeros(valid.shape, np.float32)
    for y in rows:
        for x in cols:
            spot = slice(y, y + TILE), slice(x, x + TILE)
            if valid[spot].mean() < 0.05:
                continue
            tile = torch.from_numpy(normalize(volume[:, *spot]))[None, None]
            total[spot] += torch.sigmoid(model(tile))[0, 0].numpy() * window
            weight[spot] += window
    return (total / np.maximum(weight, 1e-6))[:height, :width]


def main():
    clone, volumes, out = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    sys.path.insert(0, clone)
    from official import OfficialInkNet

    out.mkdir(parents=True, exist_ok=True)
    for item in sys.argv[4:]:
        name, checkpoint = item.split("=", 1)
        model = load(OfficialInkNet, checkpoint)
        for folder in sorted(p for p in volumes.iterdir() if p.is_dir()):
            store = zarr.open_group(str(next(folder.glob("surface-volumes/*.zarr"))), mode="r")["0"]
            first = (store.shape[0] - DEPTH) // 2
            volume = np.asarray(store[first:first + DEPTH])
            valid = volume[DEPTH // 2] > 0
            for order, layers in (("normal", volume), ("reversed", volume[::-1].copy())):
                ink = predict(model, layers, valid)
                np.save(out / f"{folder.name}-{name}-{order}.npy", (ink * 255).astype(np.uint8))
                print(folder.name, name, order, "done", flush=True)


if __name__ == "__main__":
    main()
