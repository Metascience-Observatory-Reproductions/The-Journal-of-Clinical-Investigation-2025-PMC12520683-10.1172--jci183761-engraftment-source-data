"""How unusual is the Myeloid week-16 partial match? Count the cells of that row equal to
round(29 + 1.5 z, 1) for the draws z at seed 42, positions 30-44, and for every other
(seed 0-2000, start 0-285) NumPy legacy window with the same a, b.  Output saved in
screen/partial_block.txt."""
import csv
from pathlib import Path

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view as swv

rows = list(csv.DictReader(open(Path(__file__).parent / "figure_3K.csv", encoding="utf-8")))
F = [f"{g}_{i}" for g in ("WT", "HET", "KO") for i in range(1, 6)]
pub = np.array([float(r[f]) for f in F for r in rows if r["table"] == "Myeloid cells" and r["week"] == "16"])
counts = {}
for s in range(2001):
    W = swv(np.random.RandomState(s).standard_normal(300), 15)
    G = np.round(29 + 1.5 * W, 1)
    n = (G == pub).sum(1)
    for o in range(len(n)):
        counts[(s, o)] = int(n[o])
target = counts.pop((42, 30))
vals = np.array(list(counts.values()))
print(f"seed 42, positions 30-44: {target} of 15 cells equal")
print(f"{len(vals)} other windows (seeds 0-2000, starts 0-285): maximum {vals.max()} of 15; "
      f"windows with >= 5 cells equal: {(vals >= 5).sum()}; mean {vals.mean():.2f}")
r = [x for x in rows if x["table"] == "Myeloid cells" and x["week"] == "16"][0]
g = np.round(29 + 1.5 * np.random.RandomState(42).standard_normal(45)[30:], 1)
print("cells that differ (cell, published, generated):",
      [(f"{'BCDEFGHIJKLMNOP'[i]}{r['sheet_row']}", pub[i], float(g[i])) for i in range(15) if pub[i] != g[i]])
