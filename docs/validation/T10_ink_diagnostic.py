"""Post-hoc diagnostic: why does the surface snapped by tifxyz_snap lose ink?

Usage: python docs/validation/T10_ink_diagnostic.py SNAP_BINARY VILLA_DIR CHECKPOINT TRIAL_DIR OUTPUT_DIR SEGMENT ...

Decided after the results of T10_ink_after_snap.py (TRIAL_DIR is its output). Exploratory only.
"""

import json
import shutil
import sys
from pathlib import Path

import numpy as np
import tifffile
from scipy.ndimage import gaussian_filter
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
from T10_ink_after_snap import CELL, MARGIN, cells, load_model, node_normals, predict, render

from vesuvius_data_explorer.core.catalog import load_catalog
from vesuvius_data_explorer.core.tifxyz import load_tifxyz
from vesuvius_data_explorer.core.volume import open_levels

INSET, SIZE, SMOOTH = (12, 16), (40, 64), 2 * STEP  # Nodes, nodes, Gaussian sigma in voxels.


def diagnose(segment, trial, array, tools, work):
    binary, model, normalize = tools
    corner = json.loads((trial / f"{segment.segment_id}.json").read_text())["corner"]
    r, c = corner[0] + INSET[0], corner[1] + INSET[1]
    points = load_tifxyz(segment.uri, max_bytes=512 * 2**20).points
    p = np.asarray(points[r:r + SIZE[0] + 1, c:c + SIZE[1] + 1], dtype=float)
    k = STEP // CELL
    ref = np.load(trial / f"{segment.segment_id}.npz")["reference"][
        :, INSET[0] * k:(INSET[0] + SIZE[0]) * k, INSET[1] * k:(INSET[1] + SIZE[1]) * k]
    dense = densify(p)
    d, normals = dense.astype(float), densify(node_normals(p)).astype(float)
    normals /= np.linalg.norm(normals, axis=-1, keepdims=True)
    crop, _ = local_crop(array, p, work / "raw.zarr")
    flip = inward_share(p, (array.shape[1] / 2, array.shape[2] / 2)) < 0.5
    write_segment(work / "in", dense[:, ::-1] if flip else dense)
    snap(binary, work / "in", work / "raw.zarr", work / "out")
    moved = np.stack([tifffile.imread(work / "out" / f"{n}.tif") for n in "zyx"], axis=-1)
    moved = moved[:, ::-1] if flip else moved
    ok = (moved > -0.5).all(axis=-1) & valid(d) & valid(normals)
    shift = np.where(ok, ((moved - d) * normals).sum(axis=-1), 0.0)  # Along the normal, in voxels.
    median = float(np.median(shift[ok]))
    smooth = gaussian_filter(shift, SMOOTH) / np.maximum(gaussian_filter(ok.astype(float), SMOOTH), 1e-6)
    nodes = np.where(ok, shift, median)[::STEP, ::STEP]
    nodes = densify(np.repeat(nodes[..., None], 3, axis=-1))[..., 0]
    variants = {"published": 0 * shift, "published at snap median depth": 0 * shift + median,
                "snap": shift, "snap recentred": shift - median, "nodes recentred": nodes - median,
                "smooth recentred": smooth - median}
    shape = (SIZE[0] * STEP, SIZE[1] * STEP)
    inside = np.zeros(shape, dtype=bool)
    inside[MARGIN:-MARGIN, MARGIN:-MARGIN] = True
    images = {name: cells(predict(model, normalize, render(crop, d + s[..., None] * normals, normals, 0)[
        :, :shape[0], :shape[1]])) for name, s in variants.items()}
    ink, blank = (ref > 127).all(axis=0), ((ref > 5) & (ref < 80)).all(axis=0)
    use = (cells(inside) == 1) & (ink | blank) & np.all([np.isfinite(x) for x in images.values()], axis=0)
    return {"segment": segment.segment_id, "ink": int((ink & use).sum()), "blank": int((blank & use).sum()),
            "median_disp_vox": median, "disp_p5_p95": np.percentile(shift[ok], [5, 95]).tolist(),
            "neighbour_p95": float(np.percentile(np.abs(np.diff(shift[::STEP, ::STEP], axis=1)), 95)),
            "auc": {name: float(auc(x[use], ink[use])) for name, x in images.items()}}


def main():
    binary, villa, checkpoint, trial, out = (Path(a).resolve() for a in sys.argv[1:6])
    out.mkdir(parents=True, exist_ok=True)
    catalog = load_catalog()
    volume = next(v for v in catalog.volumes if v.volume_id == VOLUME and v.codec == "standard"
                  and v.uri.startswith("s3://"))
    array = open_levels(volume.uri)[0][0]
    tools = (str(binary), *load_model(villa, checkpoint))
    for name in sys.argv[6:]:
        segment = next(s for s in catalog.segments if s.segment_id == name and not s.superseded
                       and s.target_volume_id == VOLUME)
        work = out / f"work_{name}"
        shutil.rmtree(work, ignore_errors=True)
        work.mkdir()
        (out / f"{name}.json").write_text(json.dumps(diagnose(segment, trial, array, tools, work)))
        shutil.rmtree(work)


if __name__ == "__main__":
    main()
