"""Run from the case directory with a new output path. No network or model training service."""
import argparse
import csv
import json
from pathlib import Path

import numpy as np
import sklearn
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split

CENTER = [(0, 0)]
AXES = [(-1, 0), (1, 0), (0, -1), (0, 1)]
CORNERS = [(-1, -1), (-1, 1), (1, -1), (1, 1)]


def shift(images, dy, dx):
    n = images.shape[1]
    canvas = np.pad(images, ((0, 0), (1, 1), (1, 1)))
    return canvas[:, 1-dy:1-dy+n, 1-dx:1-dx+n]


def predict(train, labels, queries):
    # All operands are small integers. Float64 represents every squared distance exactly.
    x = train.reshape(len(train), -1)
    norms = (x*x).sum(axis=1)
    result = []
    for batch in np.array_split(queries.reshape(len(queries), -1), 10):
        dist = norms - 2 * (batch @ x.T)  # query norm is constant across references
        result.extend(labels[dist.argmin(axis=1)])
    return np.asarray(result)


def summarize(a, b):
    # rows = original images, columns = related views
    delta = 100 * (b.astype(float) - a).mean(axis=1)
    rng = np.random.default_rng(73)
    draws = rng.choice(delta, size=(10000, len(delta))).mean(axis=1)
    return dict(base_hits=int(a.sum()), aug_hits=int(b.sum()), total=a.size,
                pp=float(delta.mean()), ci=np.percentile(draws, [2.5, 97.5]).tolist(),
                improved=int((delta > 0).sum()), worse=int((delta < 0).sum()),
                tied=int((delta == 0).sum()), flips_up=int((b & ~a).sum()),
                flips_down=int((a & ~b).sum()))


def run(out, revision):
    out.mkdir(parents=True, exist_ok=False)
    images, y = load_digits(return_X_y=True)
    images = images.reshape(-1, 8, 8).astype(np.float64)
    assert images.shape == (1797, 8, 8)
    train, test = train_test_split(np.arange(len(y)), test_size=.25, stratify=y, random_state=42)
    assert not set(train) & set(test)
    settings = {"original": CENTER, "axis": AXES, "diagonal": CORNERS}
    models = {"base": CENTER, "aug": CENTER + AXES}
    if revision:
        models["diaglib"] = CENTER + CORNERS
    summary = {}
    for condition, offsets in settings.items():
        if revision and condition != "diagonal":
            continue
        views = np.stack([shift(images[test], *o) for o in offsets], axis=1)
        hits = {}
        for name, directions in models.items():
            library = np.concatenate([shift(images[train], *d) for d in directions])
            labels = np.tile(y[train], len(directions))
            pred = predict(library, labels, views.reshape(-1, 8, 8)).reshape(len(test), -1)
            hits[name] = pred == y[test, None]
            # Independent direct distance check on the first image in each direction.
            for j in range(len(offsets)):
                direct = ((library - views[0, j])**2).sum(axis=(1, 2))
                assert pred[0, j] == labels[direct.argmin()]
            with (out / f"{condition}-{name}.csv").open("w", newline="") as f:
                writer = csv.writer(f, lineterminator="\n")
                writer.writerow(["view", "image", "offset", "truth", "pred", "hit"])
                for i, k in enumerate(test):
                    for j, (dy, dx) in enumerate(offsets):
                        writer.writerow([f"{k}:{j}", k, f"{dy}/{dx}", y[k], pred[i,j], int(hits[name][i,j])])
        summary[condition] = summarize(hits["base"], hits["aug"])
        if revision:
            summary["diaglib_minus_aug"] = summarize(hits["aug"], hits["diaglib"])
    text = json.dumps(summary, indent=2)
    (out / "summary.json").write_text(text + "\n")
    print("numpy", np.__version__, "sklearn", sklearn.__version__)
    print(text)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("out", type=Path)
    cli.add_argument("--revision", action="store_true", help="add a post-review matched-size comparison")
    args = cli.parse_args()
    run(args.out, args.revision)
