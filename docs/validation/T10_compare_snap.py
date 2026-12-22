"""T10 against ScrollFiesta's tifxyz_snap on the same published segments and CT.

Usage: python docs/validation/T10_compare_snap.py TIFXYZ_SNAP_BINARY OUTPUT_DIR [SEGMENT ...]

Protocol frozen before any run: T10-comparaison-tifxyz-snap-protocole.md. One JSON per segment in
OUTPUT_DIR, then ``summary.json`` over the segments present. Without SEGMENT, runs the whole sample.
"""

import json
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np
import tifffile
import zarr

from vesuvius_data_explorer.core.alignment_map import (
    DEFAULT_MAX_SHIFT_UM,
    alignment_map,
    field_on_grid,
    reliable_tiles,
    snap_field,
    snap_points,
)
from vesuvius_data_explorer.core.catalog import load_catalog
from vesuvius_data_explorer.core.tifxyz import load_tifxyz
from vesuvius_data_explorer.core.volume import open_levels

VOLUME, STEP, MAX_POINTS = "20250804134230", 20, 60_000
PAD, CHUNK = 45, 128  # Voxels kept around the surface: beyond both tools' reach.
# Optional build of tifxyz_snap with TXR_OUTER_ITERS = TXR_PCG_MAX_ITERS = 1: instrument B only reads the
# measurement made before any move, which that build reproduces exactly about six times faster.
MEASURE_BINARY = os.environ.get("SNAP_MEASURE_BINARY")
VARIANTS = ("published", "t10", "snap_recto", "snap_midline")


def valid(points):
    return np.isfinite(points).all(axis=-1)


def densify(points):
    """Bilinear interpolation to one node per voxel; NaN outside cells with four valid corners."""
    rows, cols = points.shape[:2]
    out = np.full(((rows - 1) * STEP + 1, (cols - 1) * STEP + 1, 3), np.nan, dtype=np.float32)
    t = np.arange(STEP + 1, dtype=np.float32) / STEP
    for r in range(rows - 1):
        top, bottom = points[r], points[r + 1]
        ok = valid(top[:-1]) & valid(top[1:]) & valid(bottom[:-1]) & valid(bottom[1:])
        for c in np.flatnonzero(ok):
            a = top[c] + t[:, None] * (top[c + 1] - top[c])
            b = bottom[c] + t[:, None] * (bottom[c + 1] - bottom[c])
            out[r * STEP:(r + 1) * STEP + 1, c * STEP:(c + 1) * STEP + 1] = (
                a[None] + t[:, None, None] * (b - a)[None])
    return out


def write_segment(folder, dense):
    folder.mkdir(parents=True)
    filled = np.where(valid(dense)[..., None], dense, -1).astype(np.float32)
    for k, name in enumerate("zyx"):
        tifffile.imwrite(folder / f"{name}.tif", filled[..., k])
    (folder / "meta.json").write_text(json.dumps(
        {"format": "tifxyz", "type": "seg", "uuid": folder.name, "scale": [1.0, 1.0]}))


def inward_share(points, centre):
    """Share of nodes whose tifxyz_snap 'inward' normal (dP/dcol x dP/drow, zyx) faces the axis."""
    normal = np.cross(np.gradient(points, axis=1), np.gradient(points, axis=0))
    towards = np.array([0, *centre]) - points
    towards[..., 0] = 0
    dot = (normal * towards).sum(axis=-1)
    return float(np.mean(dot[np.isfinite(dot)] > 0))


def local_crop(array, points, folder):
    """Uncompressed uint8 zarr v2 with the chunks around the surface, read once from S3."""
    base = points[valid(points)]
    corners = np.stack(np.meshgrid(*[(-PAD, 0, PAD)] * 3, indexing="ij"), -1).reshape(-1, 3)
    limits = np.array(array.shape) - 1
    keys = np.unique(np.concatenate(
        [np.clip(base + d, 0, limits).astype(int) // CHUNK for d in corners]), axis=0)
    root = zarr.open_group(str(folder), mode="w", zarr_format=2)
    crop = root.create_array("0", shape=array.shape, chunks=(CHUNK,) * 3, dtype="u1", compressors=None,
                             fill_value=0, chunk_key_encoding={"name": "v2", "separator": "/"},
                             config={"write_empty_chunks": True})

    def copy(key):
        box = tuple(slice(int(k) * CHUNK, min((int(k) + 1) * CHUNK, n))
                    for k, n in zip(key, array.shape))
        crop[box] = array[box]

    with ThreadPoolExecutor(32) as pool:
        list(pool.map(copy, keys))
    return crop, len(keys)


def snap(binary, source, raw, out, *options):
    start = time.perf_counter()
    run = subprocess.run([binary, str(source), str(raw), str(out), *options],
                         capture_output=True, text=True, check=False)
    if run.returncode:
        raise RuntimeError(f"tifxyz_snap {options}: {run.stderr[-600:]}")
    report = json.loads(Path(f"{out}_snap_report.json").read_text())
    return report, time.perf_counter() - start


def moved_nodes(out, published, flip):
    dense = np.stack([tifffile.imread(out / f"{n}.tif") for n in "zyx"], axis=-1)
    if flip:
        dense = dense[:, ::-1]
    nodes = dense[::STEP, ::STEP].astype(float)
    keep = (nodes > -0.5).all(axis=-1) & valid(published)
    return np.where(keep[..., None], nodes, published)


def compare(segment, array, px, binary, work):
    surface = load_tifxyz(segment.uri, max_bytes=512 * 2**20)
    points = np.asarray(surface.points, dtype=float)
    start = time.perf_counter()
    crop, chunks = local_crop(array, points, work / "raw.zarr")
    result = {"segment": segment.segment_id, "points": int(valid(points).sum()), "chunks": chunks,
              "seconds": {"download": time.perf_counter() - start}, "errors": {}}
    share = inward_share(points, (array.shape[1] / 2, array.shape[2] / 2))
    flip = share < 0.5
    result["inward_share"], result["flipped"] = share, flip

    def measure(p):
        return alignment_map(replace(surface, points=p), [crop], [crop.shape], pixel_size_um=px)

    def dense_segment(p, name):
        dense = densify(p)
        write_segment(work / name, dense[:, ::-1] if flip else dense)
        return work / name

    start = time.perf_counter()
    maps = {"published": measure(points)}
    field = snap_field(maps["published"], max_shift=DEFAULT_MAX_SHIFT_UM / px)
    variants = {"published": points, "t10": snap_points(
        points, field_on_grid(field, maps["published"], points.shape[:2]))}
    result["seconds"]["t10"] = time.perf_counter() - start

    source = dense_segment(points, "in_published")
    reports = {}
    for name, options in (("snap_recto", ()), ("snap_midline", ("--midline",))):
        try:
            report, seconds = snap(binary, source, work / "raw.zarr", work / name, *options)
            result["seconds"][name] = seconds
            result.setdefault("snap_reports", {})[name] = {k: report[k] for k in (
                "n_valid", "first", "last", "outer_iters", "n_capped_total", "recto_offset_before",
                "recto_offset_after", "displacement", "parameters_used", "raw_chunks")}
            variants[name] = moved_nodes(work / name, points, flip)
        except (RuntimeError, OSError, KeyError) as exc:
            result["errors"][name] = str(exc)
    prior = work / "snap_recto_prior.json"
    for name in variants:
        if name != "published":
            maps[name] = measure(variants[name])
        folder = source if name == "published" else dense_segment(variants[name], f"in_{name}")
        try:
            reports[name], _ = snap(MEASURE_BINARY or binary, folder, work / "raw.zarr", work / f"check_{name}",
                                    "--prior", str(prior))
        except (RuntimeError, OSError) as exc:
            result["errors"][f"B_{name}"] = str(exc)
        for path in (folder, work / f"check_{name}"):
            shutil.rmtree(path, ignore_errors=True)

    before = maps["published"]
    base = reliable_tiles(before)
    for amap in maps.values():
        base &= np.isfinite(amap.offset)
    with np.errstate(invalid="ignore"):
        drifted = base & (np.abs(before.offset - before.reference) * px > 25)
    result["tiles"], result["tiles_drifted"] = int(base.sum()), int(drifted.sum())
    for name, p in variants.items():
        offset = maps[name].offset * px
        centred = np.abs(offset - np.median(offset[base])) if base.any() else offset
        shift = np.linalg.norm(p - points, axis=-1) * px
        shift = shift[np.isfinite(shift)]
        delta = p - points
        steps = np.concatenate([np.linalg.norm(np.diff(delta, axis=k), axis=-1).ravel() for k in (0, 1)])
        steps = steps[np.isfinite(steps)] * px
        row = {"A_mad_um": float(np.median(centred[base])) if base.any() else None,
               "A_mad_drifted_um": float(np.median(centred[drifted])) if drifted.any() else None,
               "A_median_um": float(np.median(offset[base])) if base.any() else None,
               "A_reliability": float(np.median(maps[name].reliability[base])) if base.any() else None,
               "moved_share": float(np.mean(shift > 0.1 * px)), "shift_median_um": float(np.median(shift)),
               "shift_max_um": float(shift.max()), "step_p95_um": float(np.quantile(steps, 0.95)),
               "step_max_um": float(steps.max())}
        if name in reports:
            h = reports[name]["recto_offset_before"]
            row.update(B_iqr_um=(h["p75"] - h["p25"]) * px, B_p5_p95_um=(h["p95"] - h["p5"]) * px,
                       B_median_um=h["p50"] * px, B_nodes=h["n"])
        result[name] = row
    return result


def summarize(records):
    summary = {"segments": len(records), "medians": {}, "wins": {}}
    keys = ("A_mad_um", "A_mad_drifted_um", "B_iqr_um", "moved_share", "shift_median_um", "shift_max_um",
            "step_p95_um", "step_max_um")
    for name in VARIANTS:
        rows = [r[name] for r in records if name in r]
        summary["medians"][name] = {k: float(np.median(v)) for k in keys
                                    if (v := [row[k] for row in rows if row.get(k) is not None])}
    for a in VARIANTS:
        for b in VARIANTS:
            if a != b:
                summary["wins"][f"{a} < {b}"] = {k: sum(
                    r.get(a, {}).get(k) is not None and r.get(b, {}).get(k) is not None
                    and r[a][k] < r[b][k] for r in records) for k in ("A_mad_um", "B_iqr_um")}
    return summary


def main():
    binary, out = str(Path(sys.argv[1]).resolve()), Path(sys.argv[2]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    catalog = load_catalog()
    volume = next(v for v in catalog.volumes if v.volume_id == VOLUME and v.codec == "standard"
                  and v.uri.startswith("s3://"))
    array = open_levels(volume.uri)[0][0]
    for segment in sorted((s for s in catalog.segments if not s.superseded
                           and s.target_volume_id == VOLUME), key=lambda s: s.segment_id):
        if sys.argv[3:] and segment.segment_id not in sys.argv[3:]:
            continue
        points = load_tifxyz(segment.uri, max_bytes=512 * 2**20).points
        spacing = np.nanmedian(np.linalg.norm(np.diff(points, axis=1), axis=-1))
        if valid(points).sum() > MAX_POINTS or round(float(spacing)) != STEP:
            continue
        if (out / f"{segment.segment_id}.json").exists():  # Resume after an interruption.
            continue
        work = out / f"work_{segment.segment_id}"
        shutil.rmtree(work, ignore_errors=True)
        work.mkdir()
        record = compare(segment, array, volume.pixel_size_um, binary, work)
        (out / f"{segment.segment_id}.json").write_text(json.dumps(record, indent=1))
        shutil.rmtree(work)
        print(json.dumps(record), flush=True)
    records = [json.loads(p.read_text()) for p in sorted(out.glob("2*.json"))]
    (out / "summary.json").write_text(json.dumps(summarize(records), indent=1))


if __name__ == "__main__":
    main()
