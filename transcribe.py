"""Transcribe the sheet 'Figure 3K' of the paper's Supporting data values workbook
(sources/jci-135-183761-s021.xlsx, from the PMC Open Access bucket) into figure_3K.csv.
Needs openpyxl; figure_3K.csv is already committed, so you only need this to re-check it."""
import csv
import openpyxl

wb = openpyxl.load_workbook("sources/jci-135-183761-s021.xlsx", data_only=True)
rows = [list(r) for r in wb["Figure 3K"].iter_rows(values_only=True)]
header = ["table", "sheet_row", "week"] + [f"{g}_{i}" for g in ("WT", "HET", "KO") for i in range(1, 6)]
out, table = [], None
for n, r in enumerate(rows, start=1):
    if isinstance(r[0], str) and r[0].startswith("Figure 3K"):
        table = r[0].split("(")[1].rstrip(")")
    elif isinstance(r[0], int):
        assert all(isinstance(v, (int, float)) for v in r[1:16])
        out.append([table, n, r[0]] + [repr(float(v)) if float(v) != int(v) else str(int(v)) for v in r[1:16]])
with open("figure_3K.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(header)
    w.writerows(out)
print(len(out), "rows written")
