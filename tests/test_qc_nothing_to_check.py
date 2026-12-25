"""A QC tool must not answer « all good » when it verified nothing, or accept impossible inputs."""
import json

import numpy as np
import pytest
import tifffile
import zarr

from vesuvius_data_explorer.cli import main
from vesuvius_data_explorer.qc import run_surface, run_volume


def results(report):
    return {r["check_id"]: r for r in report["results"]}


def volume(path, value):
    root = zarr.open_group(str(path), mode="w")
    root.create_array("0", shape=(32, 64, 64), dtype="uint8", chunks=(32, 32, 32))
    if value is None:
        root["0"][:] = np.random.default_rng(0).integers(20, 220, (32, 64, 64), dtype="uint8")
    else:
        root["0"][:] = value
    return root


def segment(folder, coordinates):
    folder.mkdir()
    for name, values in zip("xyz", coordinates):
        tifffile.imwrite(folder / f"{name}.tif", values.astype("float32"))
    (folder / "meta.json").write_text(json.dumps({"format": "tifxyz", "scale": [0.05, 0.05]}))
    return folder


def grid(z, shift=0.0):
    rows, cols = np.mgrid[0:8, 0:8].astype(float)
    return cols * 4 + 8 + shift, rows * 4 + 8 + shift, np.full((8, 8), z)


def test_volume_made_only_of_background_is_warned(tmp_path):
    result = results(run_volume(volume(tmp_path / "empty.zarr", 0), samples=4))["volume.background"]
    assert (result["status"], result["value"]) == ("warn", 100)


def test_surface_without_any_valid_point_is_warned(tmp_path):
    folder = segment(tmp_path / "invalid", [np.full((8, 8), -1.0)] * 3)
    assert results(run_surface(folder))["surface.valid"]["status"] == "warn"


def test_surface_entirely_outside_its_volume_is_warned(tmp_path):
    folder = segment(tmp_path / "away", grid(900.0, shift=1000.0))
    report = run_surface(folder, volume_shape=(32, 64, 64))
    assert results(report)["surface.bounds"]["status"] == "warn"


@pytest.mark.parametrize("command,option", [
    ("surface", "--pixel-size-um=-2.4"), ("surface", "--pixel-size-um=0"),
    ("carte", "--pixel-size-um=-2.4"), ("carte", "--pixel-size-um=nan"),
    ("carte", "--derive-max=-5"), ("carte", "--deplacement-max=-5"),
])
def test_impossible_measures_are_refused(tmp_path, capsys, command, option):
    folder = segment(tmp_path / "seg", grid(16.0))
    volume(tmp_path / "v.zarr", None)
    extra = ["-o", str(tmp_path / "map")] if command == "carte" else []
    assert main([command, str(folder), "--volume", str(tmp_path / "v.zarr"), option, *extra]) == 2
    assert option.split("=")[0] in capsys.readouterr().err


def test_missing_output_folders_are_created(tmp_path):
    volume(tmp_path / "v.zarr", None)
    report, page = tmp_path / "new" / "r.json", tmp_path / "other" / "r.html"
    assert main(["volume", str(tmp_path / "v.zarr"), "-o", str(report), "--html", str(page)]) == 0
    assert report.is_file() and page.is_file()
