# Progress Prize submission draft — December 2026

**Not to be submitted: team lead's decision, 22 December 2026.** Kept for reference. Deadline was: 31 December 2026, 11:59 pm Pacific (1 January, 8:59 am in Paris).
[Rules and form](https://scrollprize.org/prizes). Name, team, e-mail and Discord name are filled in
by the team lead. Links point to `main`: merge and publish `v0.2.1` first.

## URL of the contribution

- https://github.com/AtomCrtr/vesuvius-data-explorer-atom (MIT)
- https://github.com/AtomCrtr/vesuvius-data-explorer-atom/blob/main/docs/en/alignment-map.md

## What is your contribution?

**`vesuvius-qc carte --recaler` moves the parts of a traced tifxyz segment that drifted off their
papyrus sheet back towards it.** Input: a tifxyz segment and its OME-Zarr volume. Output: a
corrected tifxyz with the same grid. It runs on CPU, from the CT alone, without a trained model.

On all 19 published segments of PHerc0814 volume `20250804134230`, it corrected 1,648 tiles that
had drifted by more than 25 µm. Their median drift fell from **31.3 to 14.4 µm**, and 94.7 % of
them improved.

**(1) The problem.** Published traces sit tens of µm off their sheet in places. Renders and ink
models sample a few dozen layers around the surface, so a 30 µm offset is several layers at these
voxel sizes.

**(2) How it works.** The surface is cut into tiles of 8 × 8 grid points. For each tile, the tool
measures the signed offset to the nearest sheet, with a reliability and an uncertainty. Reliable
tiles move along their normals. Every point of every other tile stays bit-identical, and these
regions are listed by severity for an annotator, in napari or as JSON.

**(3) How it fits existing work.** ScrollFiesta's `tifxyz_snap` also fits tifxyz segments to the
sheet. This tool adds a measured uncertainty, moves only the tiles the CT supports, and records the
provenance in `meta.json`.

We benchmarked both on nine published PHerc0814 segments, with a protocol committed before the
measurements. **`tifxyz_snap` (default mode) corrects better: its depth spread was lower on 9 of 9
segments with both tools' instruments.**

| Median over 9 segments | Published | This tool | `tifxyz_snap` |
|---|---:|---:|---:|
| Depth spread, our map (µm) | 12.6 | 4.7 | **1.7** |
| Depth spread, `tifxyz_snap` recto offset, IQR (µm) | 32.6 | 31.1 | **16.7** |
| Points moved | 0 % | 41 % | 97 % |
| Shift difference between neighbours, p95 (µm) | 0 | 4.6 | 40.8 |

This tool also improved all nine segments, though only slightly by the second instrument. It works
directly on published grids (one node per 20 voxels), which we had to upsample for `tifxyz_snap`, and
takes 2–10 s per segment on CPU once the CT is local. As a check
after `tifxyz_snap`, this map did not find imposed errors better than a signal from `tifxyz_snap`
itself ([trial, in French](T10-controle-apres-snap.md)).

**(4) Evidence.** Each selection rule and criterion was committed before its run.

- *Natural drift:* the 19 PHerc0814 segments above. The illustrated tile is the one with the
  largest drift *before* snapping. The CT cross-sections show the trace moving towards the sheet
  without jumping to another one, and fibres stay visible on the output surface.
- *Imposed 0–40 µm ramp*, on 8 new segments at about 1.1, 2.4 and 8.6–9.4 µm, 7 of them
  measurable: recovered on 89–100 % of reliable tiles, with a residual of 3.8–5.2 µm after
  snapping (below one sampling step).

**(5) Limits.**

- `tifxyz_snap` gives a more accurate correction where it can be run (see 3).
- The median reliability of snapped tiles dropped slightly on 4 of 8 new segments, which fails our
  own criterion.
- Snapped and frozen tiles meet at a step of up to 50 µm.
- There is no measurable sharpness gain on segments that are already well placed.
- Sheet switches are not detected as such on real data.
- A gain in ink detection is not shown. In a separate test on six EduceLab fragments, local
  recentring did not improve one 2.5D ink model (mean ROC-AUC 0.658 before, 0.654 after).

Report, data and scripts:
https://github.com/AtomCrtr/vesuvius-data-explorer-atom/blob/main/docs/validation/T10-carte-alignement.md

Ink test:
https://github.com/AtomCrtr/vesuvius-data-explorer-atom/blob/main/docs/PHASE21_RECALAGE.md

## Before submitting

- [ ] Merge into `main` and publish `v0.2.1` ([steps, in French](../publication.md)).
- [ ] Attach the side-by-side images: [CT cross-sections](t10-coupes-20250925204843.png),
      [flattened render](t10-rendu-20250925204843.png).
- [x] Same segments snapped with `tifxyz_snap`: [results, in French](T10-comparaison-tifxyz-snap-protocole.md).
- [x] Decide whether to submit: no.
