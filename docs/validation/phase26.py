"""Retrospective grid and texture diagnostics on phase 24 inputs."""

import json
import sys
from pathlib import Path

import numpy as np
import phase19 as a
import phase20 as b
import phase23 as prev
from scipy import ndimage as ndi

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


def frozen():
    import hashlib

    raw = (a.HERE / "phase26-protocol.md").read_bytes().replace(b"\r\n", b"\n")
    if (
        hashlib.sha256(raw).hexdigest()
        != "3a5f776734bb1d67e63603996bf3f60840d0b388e2c051ef8d244658df9476be"
    ):
        raise ValueError("Phase 26 protocol changed")


def top(score, valid):
    indices = np.flatnonzero(valid)
    order = np.argsort(-score.ravel()[indices], kind="stable")
    selected = np.zeros_like(valid, dtype=bool)
    selected.flat[indices[order[: len(indices) // 100]]] = True
    return selected


def texture(image):
    s = image.astype(float)
    y = ndi.gaussian_filter(s, 1.5, order=(1, 0))
    x = ndi.gaussian_filter(s, 1.5, order=(0, 1))
    xx, yy, xy = [ndi.gaussian_filter(v, 8) for v in (x * x, y * y, x * y)]
    anisotropy = np.hypot(xx - yy, 2 * xy) / np.maximum(xx + yy, 1e-12)
    contrast = np.sqrt(
        np.maximum(ndi.gaussian_filter(s * s, 8) - ndi.gaussian_filter(s, 8) ** 2, 0)
    )
    return dict(coherence=anisotropy, gradient=np.hypot(x, y), contrast=contrast)


def ratio(num, den):
    return float(num / den) if den else None


def largest(mask):
    labels, n = ndi.label(mask, structure=np.ones((3, 3)))
    if not n:
        return None
    return float(np.bincount(labels.ravel())[1:].max() / mask.sum())


def compare(features, first, second, scores=None):
    if scores is None:
        groups = np.zeros(first.shape, dtype=int)
    else:
        groups = np.floor(scores.astype(float) * 40).astype(int)
    bins = int(groups.max()) + 1
    counts = [np.bincount(groups[m], minlength=bins) for m in (first, second)]
    weight = np.minimum(*counts)
    weight[weight < 50] = 0
    result = dict(
        weight=int(weight.sum()),
        strata=int((weight > 0).sum()),
        covered=[int(c[weight > 0].sum()) for c in counts],
    )
    if not weight.any():
        return result
    for name, signal in features.items():
        means = []
        for mask, n in zip((first, second), counts):
            values = np.bincount(groups[mask], weights=signal[mask], minlength=bins)
            means.append(float(np.average(values / np.maximum(n, 1), weights=weight)))
        result[name] = means
    return result


def summarize_matches(matches):
    kept = [m for m in matches if m["weight"]]
    result = dict(
        regions=len(kept),
        weight=sum(m["weight"] for m in kept),
        strata=sum(m["strata"] for m in kept),
        covered=[sum(m["covered"][i] for m in kept) for i in range(2)],
    )
    for name in ("coherence", "gradient", "contrast"):
        if kept:
            result[name] = np.average(
                [m[name] for m in kept], axis=0, weights=[m["weight"] for m in kept]
            ).tolist()
    return result


def confusion(pred, valid, truth):
    return np.bincount(truth[valid].astype(int) * 2 + pred[valid], minlength=4).tolist()


def analyse(predictions, valid, truth, far, features, score):
    original = predictions[0] & valid
    votes = np.sum(predictions[1:], axis=0)
    kept = original & (votes >= 2)
    fp = original & ~truth
    tp = original & truth
    stats = dict(
        before=confusion(original, valid, truth),
        after=confusion(kept, valid, truth),
        far_fp=int((fp & far).sum()),
        far_kept=int((kept & far & ~truth).sum()),
        largest_fp=largest(fp),
        largest_kept_fp=largest(kept & ~truth),
        fp_votes=np.bincount(votes[fp], minlength=4).tolist(),
        tp_votes=np.bincount(votes[tp], minlength=4).tolist(),
        by_grid={
            k: dict(fp=int((fp & m).sum()), tp=int((tp & m).sum()))
            for k, m in zip(SHIFTS, predictions[1:])
        },
        matched=compare(features, fp, tp, score),
        background=compare(features, fp & far, valid & far & ~original & ~truth),
    )
    return stats


def summary(rows):
    before, after = [
        prev.metrics(np.sum([r[k] for r in rows], axis=0)) for k in ("before", "after")
    ]
    kept = ratio(after["tp"], before["tp"])
    removed = ratio(before["fp"] - after["fp"], before["fp"])
    return dict(
        before=before,
        after=after,
        kept_tp=kept,
        removed_fp=removed,
        passes=bool(
            kept is not None
            and removed is not None
            and kept >= 0.9
            and removed >= 0.25
            and after["f1"] > before["f1"]
        ),
        far_fp_share=ratio(sum(r["far_fp"] for r in rows), before["fp"]),
        far_kept_share=ratio(sum(r["far_kept"] for r in rows), after["fp"]),
        fp_votes=np.sum([r["fp_votes"] for r in rows], axis=0).tolist(),
        tp_votes=np.sum([r["tp_votes"] for r in rows], axis=0).tolist(),
        matched=summarize_matches([r["matched"] for r in rows]),
        background=summarize_matches([r["background"] for r in rows]),
    )


def evaluate(root):
    from phase12_ink_eval import sample_labels
    from PIL import Image

    Image.MAX_IMAGE_PIXELS = None
    hashes = a.read("phase26-scores.json")
    inputs = a.read("phase24-inputs.json")
    plan = a.read("phase24-plan.json")
    old = a.read("phase24-scores.json")
    if set(hashes) != set(old) or set(old) != {
        k for group in inputs.values() for k in group["regions"]
    }:
        raise ValueError("Missing or unexpected grid")
    for key, entry in hashes.items():
        if a.p.sha(WORK / (key + ".npz")) != entry["sha256"]:
            raise ValueError(key)
    rows = {}
    for f, group in inputs.items():
        path = root / (
            "phase11/raw/inklabels.png"
            if f == "Frag4"
            else a.phase(f) + "/" + f.lower() + "/inklabels.png"
        )
        if a.p.sha(path) != a.read(a.phase(f) + "-eval.json")["fragments"][f]["labels"]["sha256"]:
            raise ValueError(f)
        labels = np.asarray(Image.open(path).convert("L")) > 127
        if list(labels.shape) != a.previous(f)["mask_shape"]:
            raise ValueError(f)
        distant = ndi.distance_transform_edt(~labels, sampling=3.24) > 301
        for key, row in group["regions"].items():
            origin = row["origin"]
            if plan[f][int(key.split("-")[1])] != origin:
                raise ValueError(key)
            t = sample_labels(labels, origin, 0)
            far = sample_labels(distant, origin, 0)[CORE]
            vol = b.checked(BASE / (key + ".npy"), row["volume"])
            features = {k: v[CORE] for k, v in texture(vol[30:32].mean(axis=0)).items()}
            with (
                b.checked(BASE / (key + ".npz"), old[key]["sha256"]) as ref,
                np.load(WORK / (key + ".npz")) as z,
            ):
                valid = ref["valid"][CORE]
                scores = [ref["original"][CORE]] + [z[name] for name in SHIFTS]
                if not all(s.shape == valid.shape and np.isfinite(s[valid]).all() for s in scores):
                    raise ValueError(key)
                whole = top(ref["original"], ref["valid"])
                ranks = [top(s, valid) for s in scores]
                positive = [s.astype(float) >= T for s in scores]
                record = dict(
                    valid=int(valid.sum()),
                    whole=int(whole.sum()),
                    whole_hits=int((whole & t).sum()),
                    whole_in_core=int(whole[CORE].sum()),
                    whole_in_core_hits=int((whole[CORE] & t[CORE]).sum()),
                )
                for name, preds in (("threshold", positive), ("top", ranks)):
                    record[name] = analyse(preds, valid, t[CORE], far, features, scores[0])
                rows[key] = record
                print(key, flush=True)
    stats = {}
    for mode in ("threshold", "top"):
        parts = {
            f: summary([r[mode] for key, r in rows.items() if key.startswith(f + "-")])
            for f in inputs
        }
        overall = summary([r[mode] for r in rows.values()])
        without = {
            f: summary([r[mode] for key, r in rows.items() if not key.startswith(f + "-")])
            for f in inputs
        }
        stats[mode] = dict(overall=overall, fragments=parts, without=without)
    primary = stats["threshold"]
    decision = primary["overall"]["passes"] and all(
        r["passes"] for r in primary["without"].values()
    )
    save("eval", dict(regions=rows, summary=stats, candidate=decision))


if __name__ == "__main__":
    frozen()
    WORK.mkdir(exist_ok=True, parents=True)
    {"run": run, "eval": evaluate}[sys.argv[1]](Path(sys.argv[2]))
