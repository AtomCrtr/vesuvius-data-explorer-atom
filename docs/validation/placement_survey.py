"""Placement score of tifxyz surfaces on their volume, to choose which ones to read for ink first.

Usage: python docs/validation/placement_survey.py LIST OUTPUT.jsonl
LIST has one ``name<TAB>volume_id<TAB>tifxyz path or URI`` per line. Protocol: TRI-PLACEMENT.md. Resumable; run
one process per LIST part to go faster.
"""

import json
import shutil
import sys
from pathlib import Path

import numpy as np
from T10_compare_snap import local_crop, valid

from vesuvius_data_explorer.core.alignment_map import alignment_map, drift_voxels, reliable_tiles
from vesuvius_data_explorer.core.catalog import load_catalog
from vesuvius_data_explorer.core.tifxyz import load_tifxyz
from vesuvius_data_explorer.core.volume import open_levels

MAX_DRIFT_UM = 25


def measure(volume, path, work):
    px = volume.pixel_size_um
    surface = load_tifxyz(path, max_bytes=512 * 2**20)
    points = np.asarray(surface.points, float)
    try:
        crop, _ = local_crop(open_levels(volume.uri)[0][0], points, work)
        amap = alignment_map(surface, [crop], [crop.shape], pixel_size_um=px)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    found, drift = reliable_tiles(amap), np.abs(drift_voxels(amap)) * px
    tiles = int((amap.points > 0).sum())
    steps = [np.nanmedian(np.linalg.norm(np.diff(points, axis=k), axis=-1)) for k in (0, 1)]
    return {"tiles": tiles, "measurable": float(found.sum() / tiles),
            "median_drift_um": float(np.median(drift[found])) if found.any() else None,
            "drifted": float(np.mean(drift[found] > MAX_DRIFT_UM)) if found.any() else None,
            "score": float((found & (drift <= MAX_DRIFT_UM)).sum() / tiles),
            "area_cm2": float(valid(points).sum() * steps[0] * steps[1] * (px * 1e-4) ** 2)}


def main():
    out = Path(sys.argv[2])
    out.touch()
    done = {json.loads(line)["name"] for line in out.read_text().splitlines()}
    volumes = {v.volume_id: v for v in load_catalog().volumes if v.codec == "standard"}
    for line in Path(sys.argv[1]).read_text().splitlines():
        name, volume_id, path = line.split("\t")
        if name in done:
            continue
        record = {"name": name, **measure(volumes[volume_id], path, out.with_suffix(".zarr"))}
        with out.open("a") as handle:
            handle.write(json.dumps(record) + "\n")
        print(record, flush=True)


if __name__ == "__main__":
    main()
