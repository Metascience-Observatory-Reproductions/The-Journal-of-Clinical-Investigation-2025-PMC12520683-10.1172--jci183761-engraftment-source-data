"""Regenerate rows of the sheet 'Figure 3K' (jci-135-183761-s021.xlsx) with NumPy's legacy
generator (np.random.RandomState) and compare them with the published values in figure_3K.csv.

Each row of the sheet holds 15 values (WT x5, HET x5, KO x5) for one time point of one cell
population. A row is drawn as ONE call np.random.normal(mean, sd, 15): all three genotypes
come from the same normal distribution. Calls follow one another on the same seeded stream.

  seed 1  : All CD45.2 cells, weeks 4, 16, 12, 8   normal(25,2) normal(32,3) normal(40,4) normal(38,5)
  seed 42 : Myeloid cells,    weeks 4, 8, 16, 12   normal(16,4) normal(22,2) normal(29,1.5) normal(31,2.5)
  seed 42 : CD8 T cells, week 8 = the draws of Myeloid week 8 again, scaled normal(10,4)

Claimed (must reproduce, printed to 1 decimal): every cell of the 8 blocks above except Myeloid
week 16. Myeloid week 16 is reported separately (11 of 15 cells), and is not claimed.
Exit status is non-zero unless every claimed cell equals round(generated, 1).
NumPy only; writes compare.csv (claimed cells) and compare_partial.csv (Myeloid week 16).
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
COLS = "BCDEFGHIJKLMNOP"
GROUPS = [g for g in ("WT", "HET", "KO") for _ in range(5)]

rows = list(csv.DictReader(open(HERE / "figure_3K.csv", encoding="utf-8")))
PUB = {(r["table"], int(r["week"])): r for r in rows}
FIELDS = [f"{g}_{i}" for g in ("WT", "HET", "KO") for i in range(1, 6)]

GEN = {}   # (table, week) -> (block id, seed, stream positions, 15 generated values)

# --- seed 1: one program, four consecutive draws of 15 ------------------------------------
rs = np.random.RandomState(1)
for week, (mean, sd) in zip((4, 16, 12, 8), ((25, 2), (32, 3), (40, 4), (38, 5))):
    pos = f"{15 * len(GEN)}-{15 * len(GEN) + 14}"
    GEN[("All CD45.2 cells", week)] = ("seed1", 1, pos, rs.normal(mean, sd, 15))

# --- seed 42: Myeloid cells, weeks 4, 8, 16, 12 ----------------------------------------------
rs = np.random.RandomState(42)
n = 0
for week, (mean, sd) in zip((4, 8, 16, 12), ((16, 4), (22, 2), (29, 1.5), (31, 2.5))):
    GEN[("Myeloid cells", week)] = ("seed42", 42, f"{n}-{n + 14}", rs.normal(mean, sd, 15))
    n += 15

# --- seed 42 again: CD8 T cells, week 8 uses the same draws as Myeloid week 8 (15-29) -------
rs = np.random.RandomState(42)
rs.normal(0, 1, 15)                                   # skip stream positions 0-14
GEN[("CD8 T cells", 8)] = ("seed42", 42, "15-29", rs.normal(10, 4, 15))

CLAIMED = [k for k in GEN if k != ("Myeloid cells", 16)]
PARTIAL = [("Myeloid cells", 16)]


def compare(keys):
    out = []
    for key in keys:
        bid, seed, pos, g = GEN[key]
        r = PUB[key]
        for j in range(15):
            pub = float(r[FIELDS[j]])
            gen = float(g[j])
            d = pub - gen
            out.append({"table": key[0], "sheet_row": r["sheet_row"], "week": key[1],
                        "cell": f"{COLS[j]}{r['sheet_row']}", "group": GROUPS[j],
                        "seed": seed, "stream_positions": pos,
                        "published": r[FIELDS[j]], "generated": repr(gen),
                        "diff": "0" if d == 0 else f"{d:.2e}",
                        "ok": round(gen, 1) == pub})
    return out


def write(path, out):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, [k for k in out[0] if k != "ok"])
        w.writeheader()
        for o in out:
            w.writerow({k: v for k, v in o.items() if k != "ok"})


claimed = compare(CLAIMED)
partial = compare(PARTIAL)
write(HERE / "compare.csv", claimed)
write(HERE / "compare_partial.csv", partial)

for key in CLAIMED:
    sub = [o for o in claimed if (o["table"], o["week"]) == key]
    print(f"{key[0]}, week {key[1]} (seed {sub[0]['seed']}, positions {sub[0]['stream_positions']}): "
          f"{sum(o['ok'] for o in sub)} of {len(sub)} cells reproduced")
ok = sum(o["ok"] for o in claimed)
p_ok = sum(o["ok"] for o in partial)
print(f"Myeloid cells, week 16 (seed 42, positions 30-44), not claimed: {p_ok} of {len(partial)} cells equal "
      f"round(29 + 1.5 z, 1); the other {len(partial) - p_ok} differ (see compare_partial.csv)")
print(f"\n{ok} of {len(claimed)} claimed cells reproduced.")
sys.exit(0 if ok == len(claimed) else 1)
