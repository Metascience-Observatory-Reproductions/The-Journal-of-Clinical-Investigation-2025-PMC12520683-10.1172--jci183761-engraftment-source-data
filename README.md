# Reproducing data in "Jab1 promotes immune evasion and progression in acute myeloid leukemia models under oxidative stress" with a random number generator

**Summary**

- In the supporting-data workbook of this paper, sheet `Figure 3K`, **120 cells** are reproduced exactly (to the printed 1 decimal) by NumPy's legacy generator, `np.random.seed(1)` and `np.random.seed(42)`: 8 rows of 15 values, each drawn as `np.random.normal(mean, sd, 15)`.
- The rows are the source data of Figure 3K, the secondary-transplantation engraftment time courses (percent donor CD45.2 cells, myeloid cells and CD8 T cells at weeks 4, 8, 12 and 16). The paper presents them as measurements: "Values for all data points in graphs are reported in the Supporting Data Values file."
- Each row holds 5 WT, 5 HET and 5 KO values. All 15 come from a single normal distribution with round parameters (for example `25 + 2z`, `38 + 5z`), so the generator has no genotype effect built in.
- One more row (Myeloid cells, week 16) matches the same seed-42 stream in 11 of its 15 cells; the other 4 differ. It is reported but not counted as reproduced.
- The CD8 T cells week-8 row uses exactly the same draws as the Myeloid cells week-8 row (r = 0.9998 between the two rows of the sheet).

## Paper

Zhang N, Wang Q, Chen G, Liu L, Wang Z, Ma L, Liang Y, Wu J, Li X, Liu X, Zhou F. "Jab1 promotes immune evasion and progression in acute myeloid leukemia models under oxidative stress." *The Journal of Clinical Investigation* 2025; 135(20): e183761.
[doi:10.1172/JCI183761](https://doi.org/10.1172/JCI183761) · [Europe PMC](https://europepmc.org/article/PMC/PMC12520683).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

The values are in `jci-135-183761-s021.xlsx`, listed in the article as "Supporting data values" (open access, PMC Open Access bucket). Its sheet `Figure 3K` holds five tables of 4 rows × 15 values: All CD45.2 cells, Myeloid cells, B cells, CD4 T cells, CD8 T cells. Each row is one week (4, 8, 12, 16), with 5 columns each under the headings WT, HET and KO. `figure_3K.csv` is a transcription of the whole sheet (20 rows; `transcribe.py` rebuilds it from the workbook).

What the paper says about it:

- Results: "Jab1-deficient HSCs sustained multilineage engraftment over 16 weeks with reconstitution efficiency comparable with controls".
- Figure 3 legend, panels J and K: "Secondary competitive bone marrow transplantation assays demonstrate that Jab1-KO HSCs maintain long-term reconstitution capacity", with "n ≥ 6 per group, by unpaired 2-tailed Student’s t test".
- Methods: "Random allocation of mice was performed across the experimental groups." This is about allocating mice, not about the data.
- Data availability: "Values for all data points in graphs are reported in the Supporting Data Values file."

No sentence in the paper says that any of these values were simulated or generated.

## Finding

One seeded program per seed draws the rows in a fixed order, 15 values per call:

```python
import numpy as np

rs = np.random.RandomState(1)                       # All CD45.2 cells
wk4  = rs.normal(25, 2, 15); wk16 = rs.normal(32, 3, 15)
wk12 = rs.normal(40, 4, 15); wk8  = rs.normal(38, 5, 15)

rs = np.random.RandomState(42)                      # Myeloid cells
wk4  = rs.normal(16, 4, 15); wk8  = rs.normal(22, 2, 15)
wk16 = rs.normal(29, 1.5, 15)                       # 11 of 15 cells match (see Not explained)
wk12 = rs.normal(31, 2.5, 15)

rs = np.random.RandomState(42); rs.normal(0, 1, 15) # CD8 T cells, week 8: same draws as Myeloid week 8
cd8_wk8 = rs.normal(10, 4, 15)
```

- **Ranges.** Every row is a normal draw with its own mean and SD. Means are whole numbers (25, 32, 40, 38, 16, 22, 31, 10) and SDs are 2, 3, 4, 5, 4, 2, 2.5, 4. The values are printed to 1 decimal (a trailing `.0` is dropped by the workbook, e.g. `37`).
- **One distribution per row.** The 15 values of a row (WT, HET and KO columns in order) are 15 consecutive draws of one call. No genotype-specific mean is used.
- **Stream positions.** Seed 1: week 4 at 0–14, week 16 at 15–29, week 12 at 30–44, week 8 at 45–59. Seed 42: week 4 at 0–14, week 8 at 15–29, week 16 at 30–44, week 12 at 45–59. CD8 T cells week 8 reuses seed 42 positions 15–29. The rows are not drawn in week order.
- **Derived columns.** There are none; every claimed cell is a direct draw, rounded to 1 decimal.
- **Not stated.** The paper does not say the values were simulated.

Run `python replay.py` (NumPy only); it writes `compare.csv` and `compare_partial.csv` and exits non-zero on any mismatch. `Rscript replay.R` rebuilds the same stream in base R. Last lines:

    120 of 120 claimed cells reproduced.

## Published vs generated values

First and fifth value of each genotype for the 8 reproduced rows (all 120 pairs are in `compare.csv`, with the exact generated values):

<table>
<tr><th rowspan="2">Row (sheet rows)</th><th rowspan="2">Seed, positions, recipe</th><th rowspan="2"></th><th colspan="2">WT</th><th colspan="2">HET</th><th colspan="2">KO</th></tr>
<tr><th>1st</th><th>5th</th><th>1st</th><th>5th</th><th>1st</th><th>5th</th></tr>
<tr><td rowspan="2">All CD45.2 cells, week 4 (row 3)</td><td rowspan="2">1, 0-14, <code>25 + 2z</code></td><td>published</td><td>28.2</td><td>26.7</td><td>20.4</td><td>24.5</td><td>27.9</td><td>27.3</td></tr>
<tr><td>generated</td><td>28.2</td><td>26.7</td><td>20.4</td><td>24.5</td><td>27.9</td><td>27.3</td></tr>
<tr><td rowspan="2">All CD45.2 cells, week 8 (row 4)</td><td rowspan="2">1, 45-59, <code>38 + 5z</code></td><td>published</td><td>34.8</td><td>41.1</td><td>39.5</td><td>37.0</td><td>40.9</td><td>42.4</td></tr>
<tr><td>generated</td><td>34.8</td><td>41.1</td><td>39.5</td><td>37.0</td><td>40.9</td><td>42.4</td></tr>
<tr><td rowspan="2">All CD45.2 cells, week 12 (row 5)</td><td rowspan="2">1, 30-44, <code>40 + 4z</code></td><td>published</td><td>37.2</td><td>37.3</td><td>39.9</td><td>43.0</td><td>39.2</td><td>40.2</td></tr>
<tr><td>generated</td><td>37.2</td><td>37.3</td><td>39.9</td><td>43.0</td><td>39.2</td><td>40.2</td></tr>
<tr><td rowspan="2">All CD45.2 cells, week 16 (row 6)</td><td rowspan="2">1, 15-29, <code>32 + 3z</code></td><td>published</td><td>28.7</td><td>33.7</td><td>28.7</td><td>34.7</td><td>29.9</td><td>33.6</td></tr>
<tr><td>generated</td><td>28.7</td><td>33.7</td><td>28.7</td><td>34.7</td><td>29.9</td><td>33.6</td></tr>
<tr><td rowspan="2">Myeloid cells, week 4 (row 10)</td><td rowspan="2">42, 0-14, <code>16 + 4z</code></td><td>published</td><td>18.0</td><td>15.1</td><td>15.1</td><td>18.2</td><td>14.1</td><td>9.1</td></tr>
<tr><td>generated</td><td>18.0</td><td>15.1</td><td>15.1</td><td>18.2</td><td>14.1</td><td>9.1</td></tr>
<tr><td rowspan="2">Myeloid cells, week 8 (row 11)</td><td rowspan="2">42, 15-29, <code>22 + 2z</code></td><td>published</td><td>20.9</td><td>19.2</td><td>24.9</td><td>20.9</td><td>22.2</td><td>21.4</td></tr>
<tr><td>generated</td><td>20.9</td><td>19.2</td><td>24.9</td><td>20.9</td><td>22.2</td><td>21.4</td></tr>
<tr><td rowspan="2">Myeloid cells, week 12 (row 12)</td><td rowspan="2">42, 45-59, <code>31 + 2.5z</code></td><td>published</td><td>29.2</td><td>26.6</td><td>31.8</td><td>33.6</td><td>33.3</td><td>33.4</td></tr>
<tr><td>generated</td><td>29.2</td><td>26.6</td><td>31.8</td><td>33.6</td><td>33.3</td><td>33.4</td></tr>
<tr><td rowspan="2">CD8 T cells, week 8 (row 32)</td><td rowspan="2">42, 15-29, <code>10 + 4z</code></td><td>published</td><td>7.8</td><td>4.4</td><td>15.9</td><td>7.8</td><td>10.4</td><td>8.8</td></tr>
<tr><td>generated</td><td>7.8</td><td>4.4</td><td>15.9</td><td>7.8</td><td>10.4</td><td>8.8</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. **Group size.** The legend says "n ≥ 6 per group"; every row of the sheet has 5 values per genotype.
2. **Printed p-values.** Figure 3K prints a p-value for each HET and KO comparison with WT. For the two populations read (All CD45.2 and Myeloid, 16 values read by eye from the PDF), 0 of 16 agree with a Student t-test on the sheet values to 0.005, and none agrees under Welch, Mann–Whitney or paired tests. Example: Myeloid week 4, KO vs WT, is 0.034 on the sheet values; the figure prints P=0.5244.
3. **Genotype differences.** A one-way ANOVA per row gives p < 0.05 in 1 of 20 rows (Myeloid week 4, p = 0.039); the median p is 0.55.
4. **Identical draws in two populations.** Myeloid week 8 and CD8 T cells week 8 have r = 0.9998 (CD8 = −34.50 + 2.02 × Myeloid). The other 9 week-8 pairs of populations have r between −0.08 and 0.84.
5. **Plotted means follow the sheet.** The week-8 All CD45.2 group means are 40.4 (WT), 36.3 (HET) and 41.5 (KO), as in the plotted curves of Figure 3K (about 40, 36, 41). The panel's error bars and per-point values were not checked.
6. **B cells vs CD4 T cells.** In each week the 15 values of the two rows correlate at r = 0.96, 0.84, 0.95 and 0.95. No generator explains these rows (see below).

## Not explained

- **Myeloid cells, week 16 (row 13).** 11 of 15 cells equal `round(29 + 1.5 z, 1)` for seed 42, positions 30–44; the 4 that differ are D13 (published 32, generated 29.0), J13 (26 vs 27.0), L13 (33 vs 30.1) and O13 (26.5 vs 28.5). `partial_block.py` tries the same recipe on 572,285 other windows (seeds 0–2000, any start up to 285): the best has 4 of 15 cells equal and none has 5 or more (`screen/partial_block.txt`). Possible explanations include later edits to those cells; this is not established.
- **The other 11 rows** (All B cells, all CD4 T cells, CD8 T cells weeks 4, 12 and 16) were not reproduced. Evidence: `rngdetect screen` of all 20 rows against every generator and seed of the main index (CPU, ordered, sorted and trend passes) filed only the 8 hits above (`screen/rows_as_cols.screen.json`); `scan_numpy_legacy.py` finds no NumPy legacy window with r ≥ 0.97 for them in seeds 0–5000 (`screen/scan_numpy_legacy.txt`). Their link to each other (B cells vs CD4 T cells, observation 6) is unexplained; so is the order of the draws.
- **Other sheets.** The detector's screen of the whole workbook (842 sequences) filed findings only for `Figure 3K`.
- **The published p-values** (observation 2) do not follow from the sheet; the source of the printed numbers is unknown.

## Open checks

- No earlier version of the work (thesis, preprint) was searched for.
- The printed p-values were read from the PDF by eye, not extracted from the file.
- The primary-transplantation data (Supplemental Figure 9, C–I) and the raw flow-cytometry files were not available here.
- Which mice, and how many, contributed to each row (5 per genotype in the sheet, "n ≥ 6" in the legend) is not documented in the paper.

## Technical notes

- The stream is NumPy's legacy `RandomState` (Mersenne Twister, polar Box–Muller normals with a cached second value). `normal(mean, sd, 15)` equals `mean + sd * z` for 15 consecutive standard-normal draws `z`, so the 15-value calls are consecutive stream blocks. The kit below calls this alignment `even`; 15 is odd, so the cached value carries from one call to the next, which is why one stream must be drawn in order.
- Seeds 1 and 42, the stream positions and the round parameters were first found by the detector's fit (see the generator table below); `replay.py` rebuilds them as the sequential program above and compares at 1 decimal (stricter than the kit, which accepted integer-looking cells within ±0.5).
- In the generator table below, "row '4'", "row '8'" and so on are the week labels in the first column; seed 1 blocks are the All CD45.2 table (sheet rows 3–6), seed 42 blocks the Myeloid table (sheet rows 10–13). The kit lists 7 blocks (105 cells); this repository adds the CD8 T cells week-8 row (sheet row 32, 15 cells) that shares seed 42 positions 15–29, which makes 120.
- The paper says its statistics used "R 4.2.2 and GraphPad Prism". R's own `rnorm` does not give this stream; `replay.R` imitates NumPy's generator in base R.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match; it does not establish how or why the values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper presents as data or results exactly from a standard random-number generator with a well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the authors probably used that language), so you do not need to trust any detection tool: run them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every cell it reports as reproduced equals the published value, and any published cell that does not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's output. It does not show how they got there. There can be innocent explanations, such as a placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed anonymisation. The sections above state what the paper says about the values and what is still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | jci-135-183761-s021.xlsx [Figure 3K], row '8' | `np.random.seed(1)`, then `np.random.normal(38, 5, 60)` | — | 45–59 | 15 of 15 |
| F1B2 | jci-135-183761-s021.xlsx [Figure 3K], row '12' | `np.random.seed(1)`, then `np.random.normal(40, 4, 45)` | — | 30–44 | 15 of 15 |
| F1B3 | jci-135-183761-s021.xlsx [Figure 3K], row '16' | `np.random.seed(1)`, then `np.random.normal(32, 3, 30)` | — | 15–29 | 15 of 15 |
| F1B4 | jci-135-183761-s021.xlsx [Figure 3K], row '4' | `np.random.seed(1)`, then `np.random.normal(25, 2, 15)` | — | 0–14 | 15 of 15 |
| F2B1 | jci-135-183761-s021.xlsx [Figure 3K], row '12' | `np.random.seed(42)`, then `np.random.normal(31, 2.5, 60)` | — | 45–59 | 15 of 15 |
| F2B2 | jci-135-183761-s021.xlsx [Figure 3K], row '4' | `np.random.seed(42)`, then `np.random.normal(16, 4, 15)` | — | 0–14 | 15 of 15 |
| F2B3 | jci-135-183761-s021.xlsx [Figure 3K], row '8' | `np.random.seed(42)`, then `np.random.normal(22, 2, 30)` | — | 15–29 | 15 of 15 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `figure_3K.csv` | sheet `Figure 3K` transcribed (20 rows) |
| `transcribe.py` | rebuilds `figure_3K.csv` from the workbook in `sources/` (needs openpyxl) |
| `replay.py`, `replay.R` | regenerate the 120 claimed cells (NumPy; base R) |
| `compare.csv`, `compare_partial.csv` | published, generated, diff for the claimed cells; for Myeloid week 16 |
| `checks.py` | the supporting observations |
| `scan_numpy_legacy.py`, `partial_block.py` | search for other matching rows and for chance matches; output in `screen/` |
| `screen/` | `rngdetect screen` output for the 20 rows and the saved script outputs |
| `requirements.txt`, `.gitignore` | `sources/` (the downloaded workbook) is not committed |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
Rscript replay.R
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Acknowledgements). "This work was supported by the National Natural Science Foundation of China (Grant Nos. 82370176 and 82500204), the Key Research and Development Program of Hubei Province (Grant No. 2023BCB025), and the Natural Science Foundation of Chongqing, China (Grant No. CSTB2025NSCQ-GPX1181)."
