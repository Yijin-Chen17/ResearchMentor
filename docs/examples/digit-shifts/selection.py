"""Exploratory test of transferring a farthest-first selection rule to a small 1-NN library."""
import json

import numpy as np
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split

from study import AXES, CORNERS, predict, shift


def main():
    images, y = load_digits(return_X_y=True)
    train, test = train_test_split(np.arange(len(y)), test_size=.25, stratify=y, random_state=42)
    x = images.reshape(-1, 8, 8).astype(np.float64)
    base = x[train]
    pool = np.concatenate([shift(base, *d) for d in AXES + CORNERS])
    classes = np.tile(y[train], 8)
    z = pool.reshape(len(pool), -1)
    norms = (z*z).sum(axis=1)

    # Fixed original library. Candidate distances depend only on training inputs.
    ref = base.reshape(len(train), -1)
    ref_norms = (ref*ref).sum(axis=1)
    initial = np.concatenate([
        (ref_norms - 2 * (part @ ref.T)).min(axis=1) for part in np.array_split(z, 24)
    ]) + norms
    assert initial.min() >= 0

    def update(d, idx):
        return np.minimum(d, norms + norms[idx] - 2 * (z @ z[idx]))

    budget = 256
    chosen = []
    d = initial.copy()
    for _ in range(budget):
        idx = int(d.argmax())
        chosen.append(idx)
        d = update(d, idx)
    assert len(set(chosen)) == budget
    queries = np.concatenate([x[test]] + [shift(x[test], *o) for o in CORNERS])

    def evaluate(indices, distances):
        library = np.concatenate([base, pool[indices]])
        labels = np.concatenate([y[train], classes[indices]])
        predictions = predict(library, labels, queries).reshape(5, len(test))
        hits = predictions == y[test]
        return dict(radius_squared=int(distances.max()), original=int(hits[0].sum()),
                    diagonal=int(hits[1:].sum()), diagonal_prototypes=int(np.sum(np.array(indices) >= 4*len(train))))

    # Added after the first uniform comparison: hold direction counts and order fixed.
    directions = np.array(chosen) // len(train)
    result = dict(budget=budget, pool=len(pool), farthest=evaluate(chosen, d),
                  directions=np.bincount(directions, minlength=8).tolist(), random=[], matched=[])
    for arm in ("random", "matched"):
        for seed in range(20):
            rng = np.random.default_rng(seed)
            if arm == "random":
                indices = rng.choice(len(pool), size=budget, replace=False)
            else:
                indices = np.empty(budget, dtype=int)
                for j in range(8):
                    pos = directions == j
                    indices[pos] = j*len(train) + rng.choice(len(train), size=pos.sum(), replace=False)
                assert np.array_equal(indices // len(train), directions)
            d = initial.copy()
            for idx in indices:
                d = update(d, idx)
            result[arm].append(dict(seed=seed, **evaluate(indices, d)))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
