"""For each of the 20 rows of figure_3K.csv, look for a NumPy legacy normal stream that it is a
linear function of: seeds 0-5000, every start position 0-285, Pearson r over the 15 values.
Prints the rows with r >= 0.97 and the best r found for the others (takes a minute or two).
Writes nothing; the output is saved as screen/scan_numpy_legacy.txt."""
import csv
from pathlib import Path

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view as swv

rows = list(csv.DictReader(open(Path(__file__).parent / "figure_3K.csv", encoding="utf-8")))
F = [f"{g}_{i}" for g in ("WT", "HET", "KO") for i in range(1, 6)]
names = [(r["table"], int(r["week"])) for r in rows]
V = np.array([[float(r[f]) for f in F] for r in rows])
V = V - V.mean(1, keepdims=True)
V /= np.linalg.norm(V, axis=1, keepdims=True)
best = [(0.0, None, None)] * len(rows)
hits = []
for s in range(5001):
    z = np.random.RandomState(s).standard_normal(300)
    W = swv(z, 15)
    W = W - W.mean(1, keepdims=True)
    W /= np.linalg.norm(W, axis=1, keepdims=True)
    C = W @ V.T                                   # (offsets, rows)
    for j in range(len(rows)):
        off = int(np.abs(C[:, j]).argmax())
        if abs(C[off, j]) > best[j][0]:
            best[j] = (abs(C[off, j]), s, off)
        for o in np.where(C[:, j] >= 0.97)[0]:
            hits.append((s, int(o), names[j]))
print("rows with r >= 0.97 (seed, start position, row):")
for h in hits:
    print("  ", h)
print("\nbest r per row (r, seed, start):")
for n, b in zip(names, best):
    print(f"   {n[0]:17s} week {n[1]:2d}: r = {b[0]:.3f}, seed {b[1]}, start {b[2]}")
