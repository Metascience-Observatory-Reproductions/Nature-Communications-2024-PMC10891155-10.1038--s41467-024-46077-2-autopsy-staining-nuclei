"""Consistency checks on the Fig. 6 Source Data (SD_FIG6.xlsx, Sheet1) of Li et al. 2024.

Prints numbered observations. Uses PMC10891155-SD_FIG6.csv (the transcribed sheet), the
re-implementation of MATLAB's randn in replay.py, the saved screen output in screen/, and
figure_comparison.csv (written by make_overlays.py).

Run:  python checks.py     (needs numpy and scipy)
"""

import csv
import json
from pathlib import Path

import numpy as np
from scipy import stats

from replay import BLOCKS, CLAIMED, matlab_randn

HERE = Path(__file__).resolve().parent
ROWS = list(csv.DictReader(open(HERE / "PMC10891155-SD_FIG6.csv", encoding="utf-8")))
COLS = ["SSIM", "PSNR", "# of nuclei (VS)", "# of nuclei (HS)", "Average nuclei size (VS)",
        "Average nuclei size (HS)"]
Y = {c: np.array([float(r[c]) for r in ROWS]) for c in COLS}
TEXT = {c: [r[c] for r in ROWS] for c in COLS}
FIRST70 = slice(0, 70)      # sheet rows 2-71
LAST30 = slice(70, 100)     # sheet rows 72-101
z = matlab_randn(30000)
n = 0


def obs(title):
    global n
    n += 1
    print(f"\n{n}. {title}")


obs("The generator constants are the mean and SD of the column's first 70 rows (sheet rows 2-71)")
for col, first, a, b, rule in BLOCKS:
    m, s = float(Y[col][FIRST70].mean()), float(Y[col][FIRST70].std(ddof=1))
    print(f"   {col:26s} a = {a!r:22s} mean(rows 2-71) = {m!r:22s} diff {a - m:+.1e}")
    print(f"   {'':26s} b = {b!r:22s} SD(rows 2-71)   = {s!r:22s} diff {b - s:+.1e}")
print("   (the size columns' rows 2-71 are printed at 5 decimals, which moves their mean by at most 5e-6)")


obs("Stored precision: the last 30 rows are written with more digits than the first 70")
for c in COLS:
    def digits(t):
        t = t.split("e")[0].lstrip("-")
        if "." not in t:
            return 0
        return len(t.split(".")[1])
    d1 = sorted({digits(t) for t in TEXT[c][FIRST70]})
    d2 = sorted({digits(t) for t in TEXT[c][LAST30]})
    print(f"   {c:26s} decimals in rows 2-71: {d1}   rows 72-101: {d2}")


obs("Cells of rows 72-101 that are not reproduced differ from the draw at their own row by "
    "a round amount")
for col, first, a, b, rule in BLOCKS:
    if col == "# of nuclei (VS)":
        continue
    parts = []
    for r in range(72, 102):
        if r in CLAIMED[col]:
            continue
        d = Y[col][r - 2] - (a + b * z[first + r - 72])
        fmt = {"15 digits": "+.12f", "round": "+.3f", "7 decimals": "+.7f"}[rule]
        parts.append(f"row {r}: {d:{fmt}}")
    print(f"   {col} ({len(parts)} cells): " + "; ".join(parts))


obs("'# of nuclei (VS)': 15 reproduced cells, 8 at their own row's draw and 7 elsewhere in draws 210-239")
col, first, a, b, rule = BLOCKS[0]
own = [r for r, d in CLAIMED[col].items() if d == first + r - 72]
moved = [(r, d) for r, d in CLAIMED[col].items() if d != first + r - 72]
print(f"   at their own row: rows {sorted(own)}")
print("   elsewhere: " + ", ".join(f"row {r} = draw {d} (row {d - first + 72}'s)" for r, d in sorted(moved)))
g = np.round(a + b * z)
vals = Y[col][LAST30]
counts = []
for p0 in range(0, len(z) - 30):
    w = set(g[p0:p0 + 30].tolist())
    counts.append(sum(v in w for v in vals))
counts = np.array(counts)
others = np.r_[counts[:180], counts[241:]]
print(f"   cells of rows 72-101 equal to some draw of a 30-draw window: window 210-239: {counts[210]}; "
      f"other windows (0-29999, away from 180-240): max {others.max()}, mean {others.mean():.2f}")


obs("PSNR (rows 72-101) is not reproduced by this stream")
m, s = Y["PSNR"][FIRST70].mean(), Y["PSNR"][FIRST70].std(ddof=1)
gen = m + s * z
hits = sum(np.any(np.abs(gen - v) <= 1e-11) for v in Y["PSNR"][LAST30])
print(f"   with mean and SD of rows 2-71 as constants: {hits} of 30 cells equal any of draws 0-29999 (within 1e-11)")
yb = Y["PSNR"][LAST30]
I, J = np.triu_indices(30, 1)
best = 0
for p0 in range(0, 1200):
    zz = z[p0:p0 + 30]
    bb = (yb[I] - yb[J]) / (zz[I] - zz[J])
    aa = yb[I] - bb * zz[I]
    k = (np.abs(aa[:, None] + bb[:, None] * zz[None, :] - yb[None, :]) < 1e-9).sum(1)
    best = max(best, int(k.max()))
print(f"   free a + b * z through any two cells, any 30-draw window starting at 0-1199: "
      f"at most {best} cells on one line (2 = only the two that define it)")
for f in sorted((HERE / "screen").glob("*.screen.json")):
    d = json.loads(f.read_text())
    found = []
    for h in d["hits"]:
        found.append(f"{h['family']}: {h['generator']} seed {h['seed']} draws "
                     f"{h['offset']}-{h['offset'] + h['n'] - 1}")
    print(f"   rngdetect screen of {f.name.replace('.screen.json', '.csv')}: {d['n_sequences']} columns, "
          f"{len(d['hits'])} hits" + (" (" + "; ".join(found) + ")" if found else ""))


obs("The P values printed in Fig. 6 (0.0751 for # of nuclei, 0.1318 for average size) "
    "are not those of a paired t-test on the source data")
for lab, sl in [("all 100 rows", slice(0, 100)), ("rows 2-71", FIRST70), ("rows 72-101", LAST30)]:
    for x, y, printed in [("# of nuclei (VS)", "# of nuclei (HS)", 0.0751),
                          ("Average nuclei size (VS)", "Average nuclei size (HS)", 0.1318)]:
        u, v = Y[x][sl], Y[y][sl]
        print(f"   {lab:13s} {x[:-5]:22s} (printed {printed}): paired t {stats.ttest_rel(u, v).pvalue:.4g}; "
              f"Student {stats.ttest_ind(u, v).pvalue:.4g}; Welch {stats.ttest_ind(u, v, equal_var=False).pvalue:.4g}; "
              f"Wilcoxon {stats.wilcoxon(u, v).pvalue:.4g}")


obs("Means quoted in the text ('0.82 and 20.32' for SSIM and PSNR)")
for c in ["SSIM", "PSNR"]:
    print(f"   {c}: mean of 100 rows {Y[c].mean():.4f}; rows 2-71 {Y[c][FIRST70].mean():.4f}; "
          f"rows 72-101 {Y[c][LAST30].mean():.4f}")


obs("Row 57 holds round values in three columns")
r57 = ROWS[55]
print("   row 57: " + "; ".join(f"{c} = {r57[c]}" for c in COLS))


obs("Fig. 6 box plots compared with the source data (figure_comparison.csv, from make_overlays.py)")
fc = HERE / "figure_comparison.csv"
if fc.exists():
    for r in csv.DictReader(open(fc, encoding="utf-8")):
        print(f"   {r['panel']:32s} {r['statistic']:14s} from file {float(r['from_file']):10.4f}   "
              f"read off figure {float(r['read_off_figure']):10.4f}   diff {float(r['diff']):+8.4f}   "
              f"(1 pixel = {float(r['pixel_size']):.4f})")
else:
    print("   figure_comparison.csv not found; run make_overlays.py (needs the article PDF in sources/)")
