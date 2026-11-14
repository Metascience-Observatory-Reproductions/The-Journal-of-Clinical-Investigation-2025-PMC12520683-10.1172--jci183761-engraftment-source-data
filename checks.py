"""Consistency checks on figure_3K.csv that need no random-number generator (NumPy + SciPy)."""
import csv
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "figure_3K.csv", encoding="utf-8")))
F = [f"{g}_{i}" for g in ("WT", "HET", "KO") for i in range(1, 6)]
V = {(r["table"], int(r["week"])): np.array([float(r[f]) for f in F]) for r in rows}
TABLES = list(dict.fromkeys(r["table"] for r in rows))
WEEKS = (4, 8, 12, 16)

print("1. Group sizes. The caption of Figure 3, J and K says n >= 6 per group.")
print(f"   Each of the {len(V)} rows holds {len(F)} values: 5 WT, 5 HET, 5 KO (columns WT_1..WT_5, HET_1..HET_5, KO_1..KO_5).")

print("\n2. Genotype differences inside each row (one-way ANOVA, 5 per group): p-values")
ps = {}
for t in TABLES:
    ps[t] = [stats.f_oneway(v[:5], v[5:10], v[10:]).pvalue for v in (V[(t, w)] for w in WEEKS)]
    print(f"   {t:17s} " + "  ".join(f"wk{w}: {p:.3f}" for w, p in zip(WEEKS, ps[t])))
allp = [p for t in TABLES for p in ps[t]]
print(f"   {sum(p < 0.05 for p in allp)} of {len(allp)} rows have p < 0.05; median p = {np.median(allp):.2f}")

print("\n3. Printed p-values of Figure 3K (read by eye from the PDF, page 7) against Student t-tests on the sheet values")
fig = {("All CD45.2 cells", "HET"): [0.9045, 0.5706, 0.2633, 0.5663], ("All CD45.2 cells", "KO"): [0.4549, 0.4173, 0.8633, 0.2526],
       ("Myeloid cells", "HET"): [0.6054, 0.8473, 0.9476, 0.8677], ("Myeloid cells", "KO"): [0.5244, 0.3715, 0.6771, 0.1094]}
agree = total = 0
alt = {"Welch": 0, "Mann-Whitney": 0, "paired": 0}
for (t, g), printed in fig.items():
    sl = slice(5, 10) if g == "HET" else slice(10, 15)
    calc = [stats.ttest_ind(V[(t, w)][:5], V[(t, w)][sl]).pvalue for w in WEEKS]
    print(f"   {t:17s} WT vs {g:3s} printed " + " ".join(f"{p:.4f}" for p in printed)
          + " | computed " + " ".join(f"{p:.4f}" for p in calc))
    agree += sum(abs(a - b) < 0.005 for a, b in zip(printed, calc))
    total += 4
    for w, p in zip(WEEKS, printed):
        a, b = V[(t, w)][:5], V[(t, w)][sl]
        alt["Welch"] += abs(stats.ttest_ind(a, b, equal_var=False).pvalue - p) < 0.005
        alt["Mann-Whitney"] += abs(stats.mannwhitneyu(a, b).pvalue - p) < 0.005
        alt["paired"] += abs(stats.ttest_rel(a, b).pvalue - p) < 0.005
print(f"   {agree} of {total} printed p-values agree with the t-test on the sheet to 0.005")
print("   other tests on the same 16 comparisons, number agreeing to 0.005: " + ", ".join(f"{k} {v}" for k, v in alt.items()))

print("\n4. Myeloid week 4: KO mean in the sheet vs the plotted KO mean (about 12.5 in the figure)")
print(f"   sheet KO mean {V[('Myeloid cells', 4)][10:].mean():.2f}, WT mean {V[('Myeloid cells', 4)][:5].mean():.2f}, "
      f"t-test p = {stats.ttest_ind(V[('Myeloid cells', 4)][:5], V[('Myeloid cells', 4)][10:]).pvalue:.3f} (figure prints P=0.5244)")

print("\n5. Two rows from different cell populations with identical draws")
m, c = V[("Myeloid cells", 8)], V[("CD8 T cells", 8)]
slope, icpt, r, *_ = stats.linregress(m, c)
print(f"   Myeloid week 8 vs CD8 T cells week 8: Pearson r = {r:.4f}; CD8 = {icpt:.2f} + {slope:.2f} * Myeloid")
others = [stats.pearsonr(V[(t1, 8)], V[(t2, 8)])[0] for i, t1 in enumerate(TABLES) for t2 in TABLES[i + 1:]
          if {t1, t2} != {"Myeloid cells", "CD8 T cells"}]
print(f"   the other {len(others)} week-8 pairs of populations: r from {min(others):.2f} to {max(others):.2f}")

print("\n6. B cells vs CD4 T cells, same week (Pearson r over the 15 values)")
for w in WEEKS:
    rr = stats.pearsonr(V[("B cells", w)], V[("CD4 T cells", w)])[0]
    print(f"   week {w:2d}: r = {rr:.2f}")
print("   (Not reproduced by any generator; listed as an unexplained observation in the README.)")

print("\n7. Plotted means follow the sheet: week-8 All CD45.2 group means (figure shows about 40, 36, 41)")
v = V[("All CD45.2 cells", 8)]
print(f"   WT {v[:5].mean():.1f}, HET {v[5:10].mean():.1f}, KO {v[10:].mean():.1f}")
